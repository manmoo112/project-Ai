#!/usr/bin/env python3
"""
SuperAI - The Ultimate AI Assistant
Combines local Ollama models with cloud AI services for maximum power and flexibility.
"""

import asyncio
import logging

import typer
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from src.core.ai_manager import AIManager
from src.interface.web_app import WebApp
from src.interface.cli import CLI

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Rich console for beautiful output
console = Console()

app = typer.Typer(help="SuperAI - The Ultimate AI Assistant")


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file."""
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        console.print(f"[red]Config file {config_path} not found![/red]")
        return {}


def display_banner():
    """Display the SuperAI banner."""
    banner = Text("SuperAI", style="bold blue")
    subtitle = Text("The Ultimate AI Assistant - Combining Local & Cloud AI", style="italic")

    panel = Panel.fit(
        f"{banner}\n{subtitle}",
        border_style="blue",
        padding=(1, 2)
    )
    console.print(panel)

@app.command()
def start(
    config: str = typer.Option("config.yaml", help="Configuration file path"),
    interface: str = typer.Option("web", help="Interface type: web, cli, or both"),
    port: int = typer.Option(8000, help="Web interface port"),
    host: str = typer.Option("localhost", help="Web interface host")
):
    """Start the SuperAI system."""
    display_banner()

    # Load configuration
    config_data = load_config(config)
    if not config_data:
        console.print("[red]Failed to load configuration. Using defaults.[/red]")
        config_data = {}

    # Initialize AI Manager
    console.print("[yellow]Initializing AI Manager...[/yellow]")
    ai_manager = AIManager(config_data)

    # Start the appropriate interface
    if interface in ["web", "both"]:
        console.print(f"[green]Starting web interface on {host}:{port}[/green]")
        web_app = WebApp(ai_manager, config_data)

        if interface == "both":
            # Start web app in background and CLI in foreground
            import threading
            web_thread = threading.Thread(
                target=lambda: web_app.run(host=host, port=port)
            )
            web_thread.daemon = True
            web_thread.start()

            console.print("[green]Web interface started. Starting CLI...[/green]")
            cli = CLI(ai_manager)
            cli.run()
        else:
            web_app.run(host=host, port=port)

    elif interface == "cli":
        console.print("[green]Starting CLI interface...[/green]")
        cli = CLI(ai_manager)
        cli.run()

    else:
        console.print(f"[red]Unknown interface type: {interface}[/red]")
        raise typer.Exit(1)

@app.command()
def test():
    """Test the AI system connectivity."""
    display_banner()
    console.print("[yellow]Testing AI system...[/yellow]")

    config_data = load_config()
    ai_manager = AIManager(config_data)

    # Test Ollama connection
    console.print("[blue]Testing Ollama connection...[/blue]")
    try:
        result = asyncio.run(ai_manager.test_ollama())
        if result:
            console.print("[green]✓ Ollama connection successful[/green]")
        else:
            console.print("[red]✗ Ollama connection failed[/red]")
    except Exception as e:
        console.print(f"[red]✗ Ollama error: {e}[/red]")

    # Test cloud AI services
    console.print("[blue]Testing cloud AI services...[/blue]")
    cloud_results = asyncio.run(ai_manager.test_cloud_services())

    for service, status in cloud_results.items():
        if status:
            console.print(f"[green]✓ {service} connection successful[/green]")
        else:
            console.print(f"[yellow]- {service} not configured or failed[/yellow]")

@app.command()
def models():
    """List available AI models."""
    display_banner()
    console.print("[yellow]Available AI Models:[/yellow]")

    config_data = load_config()
    ai_manager = AIManager(config_data)

    models_info = asyncio.run(ai_manager.list_models())

    for provider, models in models_info.items():
        console.print(f"\n[bold blue]{provider.upper()}:[/bold blue]")
        for model in models:
            console.print(f"  • {model}")

if __name__ == "__main__":
    app()
