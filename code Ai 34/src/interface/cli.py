"""
CLI Interface for SuperAI
Command-line interface implementation
"""

from rich.console import Console

console = Console()

class CLI:
    """Command-line interface for SuperAI."""
    
    def __init__(self):
        self.console = console
    
    def display_banner(self):
        """Display CLI banner."""
        self.console.print("🤖 SuperAI CLI Interface", style="bold blue")
    
    def get_input(self, prompt: str = "You: ") -> str:
        """Get user input."""
        return self.console.input(f"[bold green]{prompt}[/bold green]")
    
    def display_response(self, response: str, provider: str = "AI"):
        """Display AI response."""
        self.console.print(f"[bold blue]{provider}:[/bold blue] {response}")
    
    def display_error(self, error: str):
        """Display error message."""
        self.console.print(f"[bold red]Error:[/bold red] {error}")
    
    def display_info(self, info: str):
        """Display info message."""
        self.console.print(f"[bold yellow]Info:[/bold yellow] {info}")
