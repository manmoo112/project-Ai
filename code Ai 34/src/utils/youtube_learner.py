"""
YouTube Learning Utility
Extract and learn from YouTube video content
"""

import asyncio
import aiohttp
import re
import json
import os
from typing import Dict, List, Optional, Any
from urllib.parse import urlparse, parse_qs
import subprocess
from pathlib import Path


class YouTubeLearner:
    """YouTube video content extractor and learner."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('youtube_learning', {})
        self.enabled = self.config.get('enabled', True)
        self.max_length = self.config.get('max_video_length', 3600)
        self.download_path = Path(self.config.get('download_path', 'data/youtube_videos'))
        self.cache_transcripts = self.config.get('cache_transcripts', True)

        # Create download directory
        self.download_path.mkdir(parents=True, exist_ok=True)

        # Find yt-dlp executable
        self.yt_dlp_path = self._find_yt_dlp()

        # Cache for transcripts
        self.transcript_cache = {}
        self.cache_file = self.download_path / "transcript_cache.json"
        self._load_cache()

    def _find_yt_dlp(self) -> Optional[str]:
        """Find yt-dlp executable path."""
        import shutil

        # Try to find yt-dlp in PATH first
        yt_dlp_path = shutil.which('yt-dlp')
        if yt_dlp_path:
            return yt_dlp_path

        # Try common installation locations
        possible_paths = [
            # User installation
            os.path.expanduser('~\\AppData\\Roaming\\Python\\Python312\\Scripts\\yt-dlp.exe'),
            os.path.expanduser('~\\AppData\\Roaming\\Python\\Python311\\Scripts\\yt-dlp.exe'),
            os.path.expanduser('~\\AppData\\Roaming\\Python\\Python310\\Scripts\\yt-dlp.exe'),
            # System installation
            'C:\\Python312\\Scripts\\yt-dlp.exe',
            'C:\\Python311\\Scripts\\yt-dlp.exe',
            'C:\\Python310\\Scripts\\yt-dlp.exe',
            # Program Files
            'C:\\Program Files\\Python312\\Scripts\\yt-dlp.exe',
            'C:\\Program Files\\Python311\\Scripts\\yt-dlp.exe',
        ]

        for path in possible_paths:
            if os.path.exists(path):
                return path

        return None

    def _load_cache(self):
        """Load transcript cache from file."""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    self.transcript_cache = json.load(f)
        except Exception as e:
            print(f"Error loading transcript cache: {e}")
            self.transcript_cache = {}
    
    def _save_cache(self):
        """Save transcript cache to file."""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.transcript_cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving transcript cache: {e}")
    
    def is_youtube_url(self, url: str) -> bool:
        """Check if URL is a YouTube video."""
        youtube_patterns = [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]+)'
        ]
        
        for pattern in youtube_patterns:
            if re.search(pattern, url):
                return True
        return False
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract YouTube video ID from URL."""
        patterns = [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]+)',
            r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    async def get_video_info(self, video_id: str) -> Dict[str, Any]:
        """Get basic video information."""
        try:
            # Use yt-dlp to get video info (if available)
            if not self.yt_dlp_path:
                return await self._get_basic_info_fallback(video_id)

            cmd = [self.yt_dlp_path, '--dump-json', '--no-download', f'https://www.youtube.com/watch?v={video_id}']
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                info = json.loads(stdout.decode())
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'description': info.get('description', ''),
                    'uploader': info.get('uploader', 'Unknown'),
                    'view_count': info.get('view_count', 0),
                    'upload_date': info.get('upload_date', ''),
                }
            else:
                # Fallback: basic info extraction
                return await self._get_basic_info_fallback(video_id)
                
        except Exception as e:
            print(f"Error getting video info: {e}")
            return await self._get_basic_info_fallback(video_id)
    
    async def _get_basic_info_fallback(self, video_id: str) -> Dict[str, Any]:
        """Fallback method to get basic video info."""
        try:
            url = f"https://www.youtube.com/watch?v={video_id}"
            async with aiohttp.ClientSession() as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        
                        # Extract title
                        title_match = re.search(r'<title>([^<]+)</title>', html)
                        title = title_match.group(1) if title_match else "Unknown Video"
                        title = title.replace(' - YouTube', '')
                        
                        return {
                            'title': title,
                            'duration': 0,
                            'description': '',
                            'uploader': 'Unknown',
                            'view_count': 0,
                            'upload_date': '',
                        }
        except Exception as e:
            print(f"Fallback info extraction failed: {e}")
        
        return {
            'title': f'YouTube Video {video_id}',
            'duration': 0,
            'description': '',
            'uploader': 'Unknown',
            'view_count': 0,
            'upload_date': '',
        }
    
    async def get_transcript(self, video_id: str) -> Optional[str]:
        """Get video transcript/captions."""
        # Check cache first
        if self.cache_transcripts and video_id in self.transcript_cache:
            return self.transcript_cache[video_id]
        
        transcript = None
        
        try:
            # Try using yt-dlp to get auto-generated captions
            transcript = await self._get_transcript_yt_dlp(video_id)
            
            if not transcript:
                # Try alternative method
                transcript = await self._get_transcript_alternative(video_id)
            
            # Cache the transcript
            if transcript and self.cache_transcripts:
                self.transcript_cache[video_id] = transcript
                self._save_cache()
            
            return transcript
            
        except Exception as e:
            print(f"Error getting transcript: {e}")
            return None
    
    async def _get_transcript_yt_dlp(self, video_id: str) -> Optional[str]:
        """Get transcript using yt-dlp."""
        try:
            if not self.yt_dlp_path:
                return None

            cmd = [
                self.yt_dlp_path,
                '--write-auto-sub',
                '--write-sub',
                '--sub-lang', 'en',
                '--skip-download',
                '--output', str(self.download_path / f'{video_id}.%(ext)s'),
                f'https://www.youtube.com/watch?v={video_id}'
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await process.communicate()
            
            # Look for subtitle files
            subtitle_files = list(self.download_path.glob(f'{video_id}*.vtt'))
            if subtitle_files:
                with open(subtitle_files[0], 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Clean VTT format
                    transcript = self._clean_vtt_content(content)
                    # Clean up subtitle file
                    subtitle_files[0].unlink()
                    return transcript
            
        except Exception as e:
            print(f"yt-dlp transcript extraction failed: {e}")
        
        return None
    
    async def _get_transcript_alternative(self, video_id: str) -> Optional[str]:
        """Alternative method to get transcript using multiple approaches."""
        try:
            # Method 1: Try youtube-transcript-api
            transcript = await self._get_transcript_api(video_id)
            if transcript:
                return transcript

            # Method 2: Extract from video metadata and description
            metadata_content = await self._extract_metadata_content(video_id)
            if metadata_content:
                return metadata_content

            # Method 3: Use video title and description for learning
            basic_content = await self._extract_basic_content(video_id)
            if basic_content:
                return basic_content

            return None
        except Exception as e:
            print(f"Alternative transcript extraction failed: {e}")
            return None

    async def _get_transcript_api(self, video_id: str) -> Optional[str]:
        """Try to get transcript using youtube-transcript-api."""
        try:
            # Try to import and use youtube-transcript-api
            from youtube_transcript_api import YouTubeTranscriptApi

            # Get available transcripts
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            # Try to get English transcript first
            try:
                transcript = transcript_list.find_transcript(['en'])
                transcript_data = transcript.fetch()

                # Combine all text
                full_text = ' '.join([item['text'] for item in transcript_data])
                return full_text

            except:
                # Try auto-generated transcript
                try:
                    transcript = transcript_list.find_generated_transcript(['en'])
                    transcript_data = transcript.fetch()
                    full_text = ' '.join([item['text'] for item in transcript_data])
                    return full_text
                except:
                    # Try any available transcript
                    for transcript in transcript_list:
                        try:
                            transcript_data = transcript.fetch()
                            full_text = ' '.join([item['text'] for item in transcript_data])
                            return full_text
                        except:
                            continue

        except ImportError:
            print("youtube-transcript-api not available, trying other methods...")
        except Exception as e:
            print(f"Transcript API failed: {e}")

        return None

    async def _extract_metadata_content(self, video_id: str) -> Optional[str]:
        """Extract content from video metadata, description, and comments."""
        try:
            # Get video page content
            url = f"https://www.youtube.com/watch?v={video_id}"
            async with aiohttp.ClientSession() as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return self._parse_video_content(html)
        except Exception as e:
            print(f"Metadata extraction failed: {e}")

        return None

    def _parse_video_content(self, html: str) -> Optional[str]:
        """Parse video content from HTML."""
        try:
            import re

            content_parts = []

            # Extract title
            title_match = re.search(r'"title":"([^"]+)"', html)
            if title_match:
                title = title_match.group(1).replace('\\u0026', '&')
                content_parts.append(f"Video Title: {title}")

            # Extract description
            desc_patterns = [
                r'"description":{"simpleText":"([^"]+)"}',
                r'"shortDescription":"([^"]+)"',
                r'<meta name="description" content="([^"]+)"'
            ]

            for pattern in desc_patterns:
                desc_match = re.search(pattern, html)
                if desc_match:
                    description = desc_match.group(1).replace('\\n', ' ').replace('\\u0026', '&')
                    if len(description) > 50:  # Only use substantial descriptions
                        content_parts.append(f"Video Description: {description}")
                        break

            # Extract video tags/keywords
            tags_match = re.search(r'"keywords":\[([^\]]+)\]', html)
            if tags_match:
                tags = tags_match.group(1).replace('"', '').replace(',', ', ')
                content_parts.append(f"Video Tags: {tags}")

            # Extract channel info
            channel_match = re.search(r'"ownerChannelName":"([^"]+)"', html)
            if channel_match:
                channel = channel_match.group(1)
                content_parts.append(f"Channel: {channel}")

            # Extract view count and duration if available
            views_match = re.search(r'"viewCount":"(\d+)"', html)
            if views_match:
                views = int(views_match.group(1))
                content_parts.append(f"Views: {views:,}")

            if content_parts:
                return '\n'.join(content_parts)

        except Exception as e:
            print(f"Content parsing failed: {e}")

        return None

    async def _extract_basic_content(self, video_id: str) -> Optional[str]:
        """Extract basic content for learning even without transcript."""
        try:
            # Get video info we already have
            video_info = await self.get_video_info(video_id)

            content_parts = []

            # Use title for content understanding
            title = video_info.get('title', '')
            if title and title != 'Unknown':
                content_parts.append(f"Video Topic: {title}")

                # Analyze title for content type
                title_lower = title.lower()
                if any(word in title_lower for word in ['tutorial', 'how to', 'guide', 'learn']):
                    content_parts.append("Content Type: Educational/Tutorial")
                elif any(word in title_lower for word in ['review', 'comparison', 'vs']):
                    content_parts.append("Content Type: Review/Comparison")
                elif any(word in title_lower for word in ['news', 'update', 'announcement']):
                    content_parts.append("Content Type: News/Updates")
                elif any(word in title_lower for word in ['music', 'song', 'album']):
                    content_parts.append("Content Type: Music/Entertainment")
                else:
                    content_parts.append("Content Type: General Video")

            # Use description
            description = video_info.get('description', '')
            if description:
                # Take first 500 characters of description
                desc_preview = description[:500]
                content_parts.append(f"Description Preview: {desc_preview}")

            # Add channel context
            uploader = video_info.get('uploader', '')
            if uploader and uploader != 'Unknown':
                content_parts.append(f"Creator: {uploader}")

            # Add duration context
            duration = video_info.get('duration', 0)
            if duration > 0:
                minutes = duration // 60
                seconds = duration % 60
                content_parts.append(f"Duration: {minutes}:{seconds:02d}")

                # Categorize by length
                if duration < 300:  # 5 minutes
                    content_parts.append("Length Category: Short-form content")
                elif duration < 1200:  # 20 minutes
                    content_parts.append("Length Category: Medium-form content")
                else:
                    content_parts.append("Length Category: Long-form content")

            if content_parts:
                return '\n'.join(content_parts)

        except Exception as e:
            print(f"Basic content extraction failed: {e}")

        return None
    
    def _clean_vtt_content(self, vtt_content: str) -> str:
        """Clean VTT subtitle content to extract text."""
        lines = vtt_content.split('\n')
        text_lines = []
        
        for line in lines:
            line = line.strip()
            # Skip VTT headers, timestamps, and empty lines
            if (line and 
                not line.startswith('WEBVTT') and 
                not line.startswith('NOTE') and
                not re.match(r'^\d+$', line) and
                not re.match(r'^\d{2}:\d{2}:\d{2}\.\d{3} --> \d{2}:\d{2}:\d{2}\.\d{3}', line)):
                
                # Remove HTML tags and clean text
                clean_line = re.sub(r'<[^>]+>', '', line)
                clean_line = re.sub(r'&[a-zA-Z]+;', '', clean_line)
                
                if clean_line:
                    text_lines.append(clean_line)
        
        return ' '.join(text_lines)
    
    async def learn_from_video(self, url: str) -> Dict[str, Any]:
        """Learn from a YouTube video."""
        if not self.enabled:
            return {'error': 'YouTube learning is disabled'}
        
        if not self.is_youtube_url(url):
            return {'error': 'Not a valid YouTube URL'}
        
        video_id = self.extract_video_id(url)
        if not video_id:
            return {'error': 'Could not extract video ID'}
        
        try:
            # Get video info
            video_info = await self.get_video_info(video_id)
            
            # Check video length
            if video_info.get('duration', 0) > self.max_length:
                return {
                    'error': f'Video too long ({video_info.get("duration", 0)}s). Maximum allowed: {self.max_length}s'
                }
            
            # Get transcript
            transcript = await self.get_transcript(video_id)
            
            if not transcript:
                return {
                    'error': 'Could not extract transcript from video',
                    'video_info': video_info,
                    'suggestion': 'This video might not have captions available'
                }
            
            # Prepare learning content
            learning_content = {
                'video_id': video_id,
                'url': url,
                'video_info': video_info,
                'transcript': transcript,
                'word_count': len(transcript.split()),
                'learning_summary': self._create_learning_summary(video_info, transcript)
            }
            
            return learning_content
            
        except Exception as e:
            return {'error': f'Failed to learn from video: {str(e)}'}
    
    def _create_learning_summary(self, video_info: Dict[str, Any], transcript: str) -> str:
        """Create a learning summary from video info and transcript."""
        title = video_info.get('title', 'Unknown')
        uploader = video_info.get('uploader', 'Unknown')
        duration = video_info.get('duration', 0)
        
        # Create summary
        summary = f"Video: {title}\n"
        summary += f"Creator: {uploader}\n"
        summary += f"Duration: {duration // 60}:{duration % 60:02d}\n\n"
        
        # Add transcript preview (first 500 characters)
        if transcript:
            preview = transcript[:500]
            if len(transcript) > 500:
                preview += "..."
            summary += f"Content Preview:\n{preview}\n\n"
            summary += f"Full transcript available ({len(transcript.split())} words)"
        
        return summary
