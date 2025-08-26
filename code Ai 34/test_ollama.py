#!/usr/bin/env python3
"""
Simple test script to verify Ollama integration works.
"""

import asyncio
import yaml
from src.providers.ollama_provider import OllamaProvider


async def test_ollama():
    """Test Ollama provider directly."""

    print("🧪 Testing Ollama Provider...")

    # Load config
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        ollama_config = config.get('ollama', {})
    except Exception:
        ollama_config = {
            'host': 'http://localhost:11434',
            'timeout': 120,
            'models': {
                'general': 'llama3:latest',
                'fast': 'tinyllama:latest'
            }
        }

    # Create provider
    provider = OllamaProvider(ollama_config)

    # Test availability
    print("🔍 Checking Ollama availability...")
    is_available = await provider.is_available()
    print(f"✅ Ollama available: {is_available}")

    if not is_available:
        print("❌ Ollama is not available. Please check if it's running.")
        return

    # List models
    print("📋 Listing available models...")
    models = await provider.list_models()
    print(f"Available models: {models}")

    # Test simple generation
    print("🤖 Testing simple generation...")
    try:
        response = await provider.generate_response(
            message="Hello! Please respond with just 'Hi there!' and nothing else.",
            model="tinyllama:latest"
        )
        print(f"✅ Response: {response}")
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return

    print("🎉 All tests passed! Ollama integration is working.")

if __name__ == "__main__":
    asyncio.run(test_ollama())
