#!/usr/bin/env python3
"""
Master AI Launcher - All AI Systems in One Command
Launch any AI system with numbered options and continuous operation
"""

import subprocess
import sys
import os
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table

console = Console()

class MasterAILauncher:
    """Master launcher for all AI systems."""
    
    def __init__(self):
        self.ai_systems = {
            "1": {
                "name": "🎬 YouTube AI",
                "script": "youtube_ai.py",
                "description": "Learn from YouTube videos with smart content extraction"
            },
            "2": {
                "name": "🚀 Ultimate AI",
                "script": "ultimate_ai.py", 
                "description": "Best overall AI with web search + YouTube learning"
            },
            "3": {
                "name": "🛒 Product Search AI",
                "script": "product_search_ai.py",
                "description": "E-commerce search on Flipkart & Amazon"
            },
            "4": {
                "name": "🧠 Smart AI",
                "script": "smart_ai.py",
                "description": "Intelligent AI with web search capabilities"
            },
            "5": {
                "name": "⚡ Ultra Fast AI",
                "script": "ultra_fast_ai.py",
                "description": "Maximum speed AI with caching"
            },
            "6": {
                "name": "💨 Fast AI",
                "script": "fast_ai.py",
                "description": "Simple and fast AI responses"
            },
            "7": {
                "name": "🌐 Web Scraper AI",
                "script": "web_scraper_ai.py",
                "description": "AI with advanced web scraping capabilities"
            },
            "8": {
                "name": "📱 Streamlit Web App",
                "script": "streamlit run streamlit_app.py",
                "description": "Beautiful web interface for SuperAI"
            },
            "9": {
                "name": "🎛️ SuperAI CLI",
                "script": "main.py start --interface cli",
                "description": "Full-featured SuperAI command line interface"
            }
        }
    
    def display_banner(self):
        """Display the master launcher banner."""
        banner = Text("🤖 MASTER AI LAUNCHER 🤖", style="bold cyan")
        subtitle = Text("All Your AI Systems in One Place!", style="italic")
        
        panel = Panel.fit(
            f"{banner}\n{subtitle}",
            border_style="cyan",
            padding=(1, 2)
        )
        console.print(panel)
    
    def display_menu(self):
        """Display the AI systems menu."""
        
        # Create table
        table = Table(title="🎯 Available AI Systems", show_header=True, header_style="bold magenta")
        table.add_column("Option", style="bold green", width=8)
        table.add_column("AI System", style="bold blue", width=25)
        table.add_column("Description", style="white", width=50)
        
        # Add AI systems
        for key, ai in self.ai_systems.items():
            table.add_row(key, ai["name"], ai["description"])
        
        # Add special options
        table.add_row("", "", "")  # Separator
        table.add_row("test", "🧪 Test All Systems", "Run comprehensive system tests")
        table.add_row("0", "❌ Exit", "Exit the launcher")
        
        console.print(table)
    
    def display_capabilities(self):
        """Display system capabilities."""
        console.print("\n🌟 **SYSTEM CAPABILITIES:**")
        console.print("• 🎬 **YouTube Learning** - Extract and learn from any YouTube video")
        console.print("• 🛒 **Product Search** - Find products on Flipkart & Amazon with prices")
        console.print("• 🔍 **Web Search** - Real-time web search and content analysis")
        console.print("• 🧠 **Local AI** - Privacy-first processing with Ollama models")
        console.print("• ⚡ **Fast Responses** - Optimized for speed and efficiency")
        console.print("• 🌐 **Web Interface** - Beautiful Streamlit-based UI")
        console.print("• 🎛️ **CLI Interface** - Rich terminal experience")
    
    def launch_ai(self, choice: str):
        """Launch the selected AI system."""
        
        if choice == "0":
            console.print("\n👋 [bold blue]Goodbye! Thanks for using Master AI Launcher![/bold blue]")
            return False
        
        elif choice == "test":
            return self.run_tests()
        
        elif choice in self.ai_systems:
            ai = self.ai_systems[choice]
            console.print(f"\n🚀 [bold green]Starting {ai['name']}...[/bold green]")
            console.print(f"📝 {ai['description']}")
            console.print("=" * 60)
            
            try:
                # Handle special cases
                if choice == "8":  # Streamlit
                    subprocess.run(["streamlit", "run", "streamlit_app.py"], cwd=os.getcwd())
                elif choice == "9":  # SuperAI CLI
                    subprocess.run(["python"] + ai["script"].split(), cwd=os.getcwd())
                else:
                    subprocess.run(["python", ai["script"]], cwd=os.getcwd())
                
                console.print(f"\n✅ [bold green]{ai['name']} finished.[/bold green]")
                
            except KeyboardInterrupt:
                console.print(f"\n⏹️ [bold yellow]{ai['name']} stopped by user.[/bold yellow]")
            except Exception as e:
                console.print(f"\n❌ [bold red]Error running {ai['name']}: {e}[/bold red]")
        
        else:
            console.print(f"\n❌ [bold red]Invalid option: {choice}[/bold red]")
            console.print("Please choose a valid option from the menu.")
        
        return True
    

    
    def run_tests(self):
        """Run system tests."""
        console.print("\n🧪 [bold magenta]Running System Tests...[/bold magenta]")
        console.print("=" * 60)
        
        try:
            subprocess.run(["python", "test_all.py"], cwd=os.getcwd())
            console.print("\n✅ [bold green]Tests completed![/bold green]")
        except KeyboardInterrupt:
            console.print("\n⏹️ [bold yellow]Tests stopped by user.[/bold yellow]")
        except Exception as e:
            console.print(f"\n❌ [bold red]Test error: {e}[/bold red]")
        
        return True
    
    def run(self):
        """Main launcher loop."""
        self.display_banner()
        self.display_capabilities()
        
        while True:
            console.print("\n" + "=" * 80)
            self.display_menu()
            
            try:
                choice = console.input("\n[bold cyan]🎯 Select AI System (1-9, demo, test, 0 to exit): [/bold cyan]").strip().lower()
                
                if not self.launch_ai(choice):
                    break
                    
                # Ask if user wants to continue
                console.print("\n" + "-" * 60)
                continue_choice = console.input("\n[bold yellow]🔄 Launch another AI system? (y/n): [/bold yellow]").strip().lower()
                
                if continue_choice not in ['y', 'yes', '']:
                    console.print("\n👋 [bold blue]Thanks for using Master AI Launcher![/bold blue]")
                    break
                    
            except KeyboardInterrupt:
                console.print("\n\n👋 [bold blue]Goodbye![/bold blue]")
                break
            except Exception as e:
                console.print(f"\n❌ [bold red]Launcher error: {e}[/bold red]")
                console.print("Please try again.")

def main():
    """Main function."""
    try:
        launcher = MasterAILauncher()
        launcher.run()
    except KeyboardInterrupt:
        console.print("\n👋 [bold blue]Goodbye![/bold blue]")
    except Exception as e:
        console.print(f"\n❌ [bold red]Fatal error: {e}[/bold red]")
        sys.exit(1)

if __name__ == "__main__":
    main()
