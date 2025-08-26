#!/usr/bin/env python3
"""
SuperAI Setup Script
Installs dependencies and configures the system for optimal performance.
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False


def check_python_version():
    """Check if Python version is compatible."""
    print("🐍 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} is compatible")
    return True


def check_ollama():
    """Check if Ollama is installed and running."""
    print("\n🤖 Checking Ollama installation...")
    try:
        result = subprocess.run("ollama list", shell=True, check=True, capture_output=True, text=True)
        print("✅ Ollama is installed and running")
        print("Available models:")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError:
        print("❌ Ollama is not installed or not running")
        print("Please install Ollama from: https://ollama.ai")
        return False


def install_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing Python dependencies...")

    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False

    # Install core requirements first
    if not run_command(f"{sys.executable} -m pip install -r requirements-core.txt", "Installing core dependencies"):
        return False

    return True


def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")

    directories = [
        "data",
        "logs",
        "models",
        "cache"
    ]

    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

    return True


def setup_config():
    """Setup configuration file."""
    print("\n⚙️ Setting up configuration...")

    if Path("config.yaml").exists():
        print("✅ Configuration file already exists")
        return True

    # Copy default config
    try:
        import shutil
        if Path("config.yaml.example").exists():
            shutil.copy("config.yaml.example", "config.yaml")
        print("✅ Configuration file created")
        return True
    except Exception as e:
        print(f"❌ Failed to create config file: {e}")
        return False


def test_installation():
    """Test the installation."""
    print("\n🧪 Testing installation...")

    try:
        # Test imports
        from src.core.ai_manager import AIManager
        from src.providers.ollama_provider import OllamaProvider
        print("✅ Core modules imported successfully")

        # Test basic functionality
        import yaml
        with open("config.yaml", 'r') as f:
            config = yaml.safe_load(f)

        ai_manager = AIManager(config)
        print("✅ AI Manager initialized successfully")

        return True

    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False


def main():
    """Main setup function."""
    print("🚀 SuperAI Setup")
    print("=" * 50)

    # Check prerequisites
    if not check_python_version():
        sys.exit(1)

    if not check_ollama():
        print("\n⚠️  Warning: Ollama not detected. SuperAI will work with cloud AI only.")
        response = input("Continue setup? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)

    # Setup steps
    steps = [
        (create_directories, "Creating directories"),
        (install_dependencies, "Installing dependencies"),
        (setup_config, "Setting up configuration"),
        (test_installation, "Testing installation")
    ]

    for step_func, step_name in steps:
        if not step_func():
            print(f"\n❌ Setup failed at: {step_name}")
            sys.exit(1)

    # Success message
    print("\n" + "=" * 50)
    print("🎉 SuperAI setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit config.yaml to add your API keys (optional)")
    print("2. Run: python main.py start")
    print("3. Open your browser to http://localhost:8000")
    print("\nFor CLI interface, run: python main.py start --interface cli")
    print("\nEnjoy your powerful AI assistant! 🤖")

if __name__ == "__main__":
    main()
