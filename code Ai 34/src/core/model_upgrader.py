"""
Model Auto-Upgrade System for Ollama AI Models

This module provides intelligent auto-upgrading functionality that:
- Tracks model versions and checks for updates
- Manages information freshness and cache invalidation
- Automatically updates old information with current data
- Provides seamless model migration and comparison
"""

import asyncio
import json
import time
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import aiohttp
import aiofiles

from .types import AIRequest, AIResponse


class ModelInfo:
    """Information about a model version."""
    
    def __init__(self, name: str, version: str, size: int, modified: datetime, digest: str):
        self.name = name
        self.version = version
        self.size = size
        self.modified = modified
        self.digest = digest
        self.capabilities = {}
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'version': self.version,
            'size': self.size,
            'modified': self.modified.isoformat(),
            'digest': self.digest,
            'capabilities': self.capabilities
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModelInfo':
        model = cls(
            name=data['name'],
            version=data['version'],
            size=data['size'],
            modified=datetime.fromisoformat(data['modified']),
            digest=data['digest']
        )
        model.capabilities = data.get('capabilities', {})
        return model


class InformationFreshnessTracker:
    """Tracks the freshness of cached information and determines when updates are needed."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.freshness_rules = {
            'real_time': timedelta(minutes=5),      # Real-time data (prices, news)
            'dynamic': timedelta(hours=1),          # Dynamic content (weather, stocks)
            'semi_static': timedelta(days=1),       # Semi-static (general knowledge)
            'static': timedelta(days=7),            # Static content (historical facts)
            'model_knowledge': timedelta(days=30)   # Model's base knowledge
        }
        self.cache_metadata = {}
        
    def classify_information_type(self, query: str, context: str = "") -> str:
        """Classify information type based on query content."""
        query_lower = query.lower()
        
        # Real-time indicators
        real_time_keywords = ['price', 'current', 'now', 'today', 'latest', 'live', 'real-time']
        if any(keyword in query_lower for keyword in real_time_keywords):
            return 'real_time'
            
        # Dynamic content indicators
        dynamic_keywords = ['weather', 'stock', 'news', 'trending', 'recent']
        if any(keyword in query_lower for keyword in dynamic_keywords):
            return 'dynamic'
            
        # Semi-static content
        semi_static_keywords = ['how to', 'tutorial', 'guide', 'explanation']
        if any(keyword in query_lower for keyword in semi_static_keywords):
            return 'semi_static'
            
        # Default to static for general knowledge
        return 'static'
    
    def is_information_fresh(self, cache_key: str, info_type: str = None) -> bool:
        """Check if cached information is still fresh."""
        if cache_key not in self.cache_metadata:
            return False
            
        metadata = self.cache_metadata[cache_key]
        cached_time = datetime.fromisoformat(metadata['timestamp'])
        info_type = info_type or metadata.get('type', 'static')
        
        max_age = self.freshness_rules.get(info_type, self.freshness_rules['static'])
        return datetime.now() - cached_time < max_age
    
    def mark_information_cached(self, cache_key: str, info_type: str, model_version: str):
        """Mark information as cached with metadata."""
        self.cache_metadata[cache_key] = {
            'timestamp': datetime.now().isoformat(),
            'type': info_type,
            'model_version': model_version
        }
    
    def invalidate_by_model_version(self, old_version: str):
        """Invalidate all cache entries from an old model version."""
        to_remove = []
        for cache_key, metadata in self.cache_metadata.items():
            if metadata.get('model_version') == old_version:
                to_remove.append(cache_key)
        
        for key in to_remove:
            del self.cache_metadata[key]


class ModelAutoUpgrader:
    """Main class for managing automatic model upgrades and information updates."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.ollama_host = config.get('ollama', {}).get('host', 'http://localhost:11434')
        self.upgrade_config = config.get('auto_upgrade', {})
        
        # Initialize components
        self.freshness_tracker = InformationFreshnessTracker(config)
        self.logger = logging.getLogger(__name__)
        
        # State management
        self.model_registry = {}
        self.upgrade_history = []
        self.last_check_time = None
        
        # Configuration
        self.check_interval = timedelta(hours=self.upgrade_config.get('check_interval_hours', 24))
        self.auto_upgrade_enabled = self.upgrade_config.get('enabled', True)
        self.backup_old_models = self.upgrade_config.get('backup_old_models', True)
        
        # File paths
        self.data_dir = Path('data/model_upgrades')
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.registry_file = self.data_dir / 'model_registry.json'
        self.freshness_file = self.data_dir / 'freshness_metadata.json'
        
    async def initialize(self):
        """Initialize the upgrader system."""
        await self._load_state()
        await self._discover_current_models()
        
    async def _load_state(self):
        """Load saved state from disk."""
        try:
            if self.registry_file.exists():
                async with aiofiles.open(self.registry_file, 'r') as f:
                    data = json.loads(await f.read())
                    self.model_registry = {
                        name: ModelInfo.from_dict(info) 
                        for name, info in data.items()
                    }
                    
            if self.freshness_file.exists():
                async with aiofiles.open(self.freshness_file, 'r') as f:
                    self.freshness_tracker.cache_metadata = json.loads(await f.read())
                    
        except Exception as e:
            self.logger.warning(f"Failed to load state: {e}")
            
    async def _save_state(self):
        """Save current state to disk."""
        try:
            # Save model registry
            registry_data = {
                name: model.to_dict() 
                for name, model in self.model_registry.items()
            }
            async with aiofiles.open(self.registry_file, 'w') as f:
                await f.write(json.dumps(registry_data, indent=2))
                
            # Save freshness metadata
            async with aiofiles.open(self.freshness_file, 'w') as f:
                await f.write(json.dumps(self.freshness_tracker.cache_metadata, indent=2))
                
        except Exception as e:
            self.logger.error(f"Failed to save state: {e}")
            
    async def _discover_current_models(self):
        """Discover currently installed models."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.ollama_host}/api/tags") as response:
                    if response.status == 200:
                        data = await response.json()
                        for model_data in data.get('models', []):
                            model_info = ModelInfo(
                                name=model_data['name'],
                                version=model_data.get('details', {}).get('parameter_size', 'unknown'),
                                size=model_data.get('size', 0),
                                modified=datetime.fromisoformat(model_data['modified_at'].replace('Z', '+00:00')),
                                digest=model_data.get('digest', '')
                            )
                            self.model_registry[model_info.name] = model_info
                            
        except Exception as e:
            self.logger.error(f"Failed to discover models: {e}")

    async def check_for_updates(self) -> List[str]:
        """Check for available model updates."""
        if not self.auto_upgrade_enabled:
            return []

        available_updates = []

        try:
            # Check each registered model for updates
            for model_name, current_model in self.model_registry.items():
                if await self._has_model_update(model_name, current_model):
                    available_updates.append(model_name)

            self.last_check_time = datetime.now()
            await self._save_state()

        except Exception as e:
            self.logger.error(f"Failed to check for updates: {e}")

        return available_updates

    async def _has_model_update(self, model_name: str, current_model: ModelInfo) -> bool:
        """Check if a specific model has an update available."""
        try:
            # For Ollama, we can check if there's a newer version by pulling
            # This is a simplified check - in practice, you might want to check
            # a registry or compare timestamps
            async with aiohttp.ClientSession() as session:
                # Check if model exists in remote registry
                pull_url = f"{self.ollama_host}/api/pull"
                data = {"name": model_name, "stream": False}

                async with session.post(pull_url, json=data) as response:
                    if response.status == 200:
                        # If pull succeeds, there might be an update
                        # Compare with current model info
                        return True

        except Exception as e:
            self.logger.debug(f"Update check failed for {model_name}: {e}")

        return False

    async def upgrade_model(self, model_name: str) -> bool:
        """Upgrade a specific model to the latest version."""
        if not self.auto_upgrade_enabled:
            self.logger.info("Auto-upgrade is disabled")
            return False

        try:
            self.logger.info(f"Starting upgrade for model: {model_name}")

            # Backup current model info if enabled
            if self.backup_old_models and model_name in self.model_registry:
                await self._backup_model_info(model_name)

            # Pull the latest version
            success = await self._pull_model_update(model_name)

            if success:
                # Update registry with new model info
                await self._update_model_registry(model_name)

                # Invalidate old cache entries
                old_version = self.model_registry.get(model_name, ModelInfo("", "", 0, datetime.now(), "")).version
                self.freshness_tracker.invalidate_by_model_version(old_version)

                # Log upgrade
                self.upgrade_history.append({
                    'model': model_name,
                    'timestamp': datetime.now().isoformat(),
                    'success': True
                })

                await self._save_state()
                self.logger.info(f"Successfully upgraded model: {model_name}")
                return True
            else:
                self.logger.error(f"Failed to upgrade model: {model_name}")
                return False

        except Exception as e:
            self.logger.error(f"Error upgrading model {model_name}: {e}")
            return False

    async def _backup_model_info(self, model_name: str):
        """Backup current model information."""
        if model_name in self.model_registry:
            backup_file = self.data_dir / f"{model_name}_backup_{int(time.time())}.json"
            model_data = self.model_registry[model_name].to_dict()

            async with aiofiles.open(backup_file, 'w') as f:
                await f.write(json.dumps(model_data, indent=2))

    async def _pull_model_update(self, model_name: str) -> bool:
        """Pull the latest version of a model."""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=300)) as session:
                pull_url = f"{self.ollama_host}/api/pull"
                data = {"name": model_name, "stream": False}

                async with session.post(pull_url, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('status') == 'success'

        except Exception as e:
            self.logger.error(f"Failed to pull model {model_name}: {e}")

        return False

    async def _update_model_registry(self, model_name: str):
        """Update the model registry with new model information."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.ollama_host}/api/tags") as response:
                    if response.status == 200:
                        data = await response.json()
                        for model_data in data.get('models', []):
                            if model_data['name'] == model_name:
                                model_info = ModelInfo(
                                    name=model_data['name'],
                                    version=model_data.get('details', {}).get('parameter_size', 'unknown'),
                                    size=model_data.get('size', 0),
                                    modified=datetime.fromisoformat(model_data['modified_at'].replace('Z', '+00:00')),
                                    digest=model_data.get('digest', '')
                                )
                                self.model_registry[model_name] = model_info
                                break

        except Exception as e:
            self.logger.error(f"Failed to update registry for {model_name}: {e}")

    async def should_refresh_information(self, query: str, cache_key: str, context: str = "") -> bool:
        """Determine if cached information should be refreshed."""
        # Classify the type of information
        info_type = self.freshness_tracker.classify_information_type(query, context)

        # Check if information is still fresh
        if not self.freshness_tracker.is_information_fresh(cache_key, info_type):
            return True

        # Check if the model used for this cache entry has been upgraded
        if cache_key in self.freshness_tracker.cache_metadata:
            cached_model_version = self.freshness_tracker.cache_metadata[cache_key].get('model_version')
            current_model_version = self._get_current_model_version()

            if cached_model_version != current_model_version:
                return True

        return False

    def _get_current_model_version(self) -> str:
        """Get the current primary model version."""
        primary_model = self.config.get('ollama', {}).get('models', {}).get('general', 'tinyllama:latest')
        if primary_model in self.model_registry:
            return self.model_registry[primary_model].version
        return 'unknown'

    async def mark_information_processed(self, query: str, cache_key: str, model_name: str):
        """Mark information as processed with current model version."""
        info_type = self.freshness_tracker.classify_information_type(query)
        model_version = self.model_registry.get(model_name, ModelInfo("", "", 0, datetime.now(), "")).version
        self.freshness_tracker.mark_information_cached(cache_key, info_type, model_version)
        await self._save_state()

    async def run_scheduled_check(self):
        """Run a scheduled check for model updates."""
        if not self.auto_upgrade_enabled:
            return

        # Check if it's time for a scheduled check
        if (self.last_check_time and
            datetime.now() - self.last_check_time < self.check_interval):
            return

        self.logger.info("Running scheduled model update check...")

        try:
            # Check for updates
            available_updates = await self.check_for_updates()

            if available_updates:
                self.logger.info(f"Found updates for models: {available_updates}")

                # Auto-upgrade if enabled
                if self.upgrade_config.get('auto_install', False):
                    for model_name in available_updates:
                        await self.upgrade_model(model_name)
                else:
                    self.logger.info("Auto-install disabled. Updates available but not installed.")
            else:
                self.logger.info("No model updates available")

        except Exception as e:
            self.logger.error(f"Scheduled check failed: {e}")

    async def get_upgrade_status(self) -> Dict[str, Any]:
        """Get current upgrade system status."""
        return {
            'auto_upgrade_enabled': self.auto_upgrade_enabled,
            'last_check_time': self.last_check_time.isoformat() if self.last_check_time else None,
            'next_check_time': (self.last_check_time + self.check_interval).isoformat() if self.last_check_time else None,
            'registered_models': list(self.model_registry.keys()),
            'recent_upgrades': self.upgrade_history[-10:],  # Last 10 upgrades
            'cache_entries': len(self.freshness_tracker.cache_metadata),
            'freshness_rules': {k: str(v) for k, v in self.freshness_tracker.freshness_rules.items()}
        }

    async def force_refresh_cache(self, cache_keys: List[str] = None):
        """Force refresh of specific cache entries or all cache."""
        if cache_keys is None:
            # Clear all cache metadata
            self.freshness_tracker.cache_metadata.clear()
            self.logger.info("Cleared all cache metadata")
        else:
            # Clear specific cache entries
            for key in cache_keys:
                if key in self.freshness_tracker.cache_metadata:
                    del self.freshness_tracker.cache_metadata[key]
            self.logger.info(f"Cleared cache for keys: {cache_keys}")

        await self._save_state()

    async def compare_models(self, model1: str, model2: str) -> Dict[str, Any]:
        """Compare two models and their capabilities."""
        comparison = {
            'model1': model1,
            'model2': model2,
            'comparison_time': datetime.now().isoformat(),
            'differences': {}
        }

        if model1 in self.model_registry and model2 in self.model_registry:
            m1 = self.model_registry[model1]
            m2 = self.model_registry[model2]

            comparison['differences'] = {
                'size_difference': m2.size - m1.size,
                'version_difference': f"{m1.version} -> {m2.version}",
                'modified_difference': (m2.modified - m1.modified).total_seconds(),
                'digest_changed': m1.digest != m2.digest
            }

        return comparison

    async def migrate_cache_to_new_model(self, old_model: str, new_model: str):
        """Migrate cache entries from old model to new model."""
        migrated_count = 0

        for cache_key, metadata in self.freshness_tracker.cache_metadata.items():
            if metadata.get('model_version') == old_model:
                metadata['model_version'] = new_model
                metadata['migrated_at'] = datetime.now().isoformat()
                migrated_count += 1

        self.logger.info(f"Migrated {migrated_count} cache entries from {old_model} to {new_model}")
        await self._save_state()

    def get_information_freshness_report(self) -> Dict[str, Any]:
        """Generate a report on information freshness."""
        now = datetime.now()
        report = {
            'total_entries': len(self.freshness_tracker.cache_metadata),
            'by_type': {},
            'by_freshness': {'fresh': 0, 'stale': 0},
            'oldest_entry': None,
            'newest_entry': None
        }

        oldest_time = None
        newest_time = None

        for cache_key, metadata in self.freshness_tracker.cache_metadata.items():
            # Count by type
            info_type = metadata.get('type', 'unknown')
            report['by_type'][info_type] = report['by_type'].get(info_type, 0) + 1

            # Check freshness
            if self.freshness_tracker.is_information_fresh(cache_key):
                report['by_freshness']['fresh'] += 1
            else:
                report['by_freshness']['stale'] += 1

            # Track oldest and newest
            entry_time = datetime.fromisoformat(metadata['timestamp'])
            if oldest_time is None or entry_time < oldest_time:
                oldest_time = entry_time
                report['oldest_entry'] = cache_key

            if newest_time is None or entry_time > newest_time:
                newest_time = entry_time
                report['newest_entry'] = cache_key

        return report
