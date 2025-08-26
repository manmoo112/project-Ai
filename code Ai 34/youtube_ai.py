#!/usr/bin/env python3
"""
YouTube AI - Learn from YouTube Videos
Extract transcripts, analyze content, and learn from any YouTube video!
"""

import asyncio
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn

from src.core.ai_manager import AIManager
from src.core.types import AIRequest

console = Console()

class YouTubeAI:
    """AI with YouTube video learning capabilities."""
    
    def __init__(self):
        # Initialize AI Manager with YouTube learning
        try:
            import yaml
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
        except:
            config = {
                'ollama': {
                    'host': 'http://localhost:11434',
                    'timeout': 30,
                    'models': {'general': 'tinyllama:latest'}
                },
                'youtube_learning': {
                    'enabled': True,
                    'max_video_length': 3600,
                    'cache_transcripts': True
                }
            }
        
        self.ai_manager = AIManager(config)
    
    async def process_request(self, user_input: str) -> str:
        """Process user request with YouTube learning."""
        
        request = AIRequest(
            message=user_input,
            session_id="youtube_learning_session"
        )
        
        response = await self.ai_manager.process_request(request)
        return response.content

async def main():
    """Main interactive loop."""
    
    # Display banner
    banner = Text("🎬 YOUTUBE AI 🎬", style="bold red")
    subtitle = Text("Learn from YouTube Videos with AI!", style="italic")
    
    panel = Panel.fit(
        f"{banner}\n{subtitle}",
        border_style="red",
        padding=(1, 2)
    )
    console.print(panel)
    
    # Display capabilities
    console.print("\n🎯 **WHAT I CAN DO:**")
    console.print("• 📺 Extract transcripts from YouTube videos")
    console.print("• 🧠 Analyze and summarize video content")
    console.print("• 📝 Answer questions about video content")
    console.print("• 🔍 Find key insights and learnings")
    console.print("• 💡 Provide detailed explanations")
    console.print("• 🤖 Answer any other questions too!")
    
    console.print("\n💡 **EXAMPLE REQUESTS:**")
    console.print("• 'Learn from this video: https://youtube.com/watch?v=dQw4w9WgXcQ'")
    console.print("• 'Analyze this tutorial: https://youtu.be/kqtD5dpn9C8'")
    console.print("• 'Summarize the key points from: [YouTube URL]'")
    console.print("• 'What does this video teach: [YouTube URL]'")
    console.print("• 'Extract key insights from: [YouTube URL]'")
    
    console.print("\n📋 **SUPPORTED FEATURES:**")
    console.print("• 🌍 Multiple languages (EN, HI, ES, FR, DE)")
    console.print("• ⚡ Fast transcript extraction")
    console.print("• 💾 Smart caching for repeated videos")
    console.print("• 🎯 Intelligent content analysis")
    
    console.print("\n" + "=" * 60)
    
    # Initialize YouTube AI
    youtube_ai = YouTubeAI()
    
    while True:
        try:
            # Get user input
            user_input = console.input("\n[bold green]🤔 What video would you like to learn from?[/bold green] ")
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                console.print("\n[bold blue]👋 Happy learning![/bold blue]")
                break
            
            if not user_input.strip():
                continue
            
            # Show processing indicator
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
                transient=True,
            ) as progress:
                
                # Determine processing type
                if 'youtube.com' in user_input or 'youtu.be' in user_input:
                    task = progress.add_task("🎬 Processing YouTube video...", total=None)
                else:
                    task = progress.add_task("🤖 Processing request...", total=None)
                
                start_time = time.time()
                
                # Process the request
                response = await youtube_ai.process_request(user_input)
                
                response_time = time.time() - start_time
            
            # Display response
            console.print(f"\n[bold blue]🤖 Results:[/bold blue] ({response_time:.1f}s)")
            
            # Create response panel
            response_panel = Panel(
                response,
                border_style="blue",
                padding=(1, 2),
                title="📺 YouTube AI Response",
                title_align="left"
            )
            console.print(response_panel)
            
            console.print("\n" + "=" * 60)
            
        except KeyboardInterrupt:
            console.print("\n[bold blue]👋 Happy learning![/bold blue]")
            break
        except Exception as e:
            console.print(f"\n[bold red]❌ Error:[/bold red] {str(e)}")
            console.print("Please try again or check your input.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold blue]👋 Goodbye![/bold blue]")
    except Exception as e:
        console.print(f"\n[bold red]❌ Fatal error:[/bold red] {str(e)}")
        console.print("Please check your setup and try again.")
