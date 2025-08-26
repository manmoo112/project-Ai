#!/usr/bin/env python3
"""
AI Launcher - Choose your AI experience
"""

import subprocess
import sys
import os


def show_menu():
    """Show AI selection menu."""

    print("🤖 AI Assistant Launcher")
    print("=" * 40)
    print("Choose your AI experience:")
    print()
    print("1. 🚀 UltimateAI    - Best overall (Web search + AI)")
    print("2. 🎬 YouTubeAI     - Learn from YouTube videos")
    print("3. 🧠 SmartAI       - Web search + Knowledge")
    print("4. ⚡ UltraFastAI   - Maximum speed + caching")
    print("5. 💨 FastAI        - Simple and fast")
    print("6. 🎛️  SuperAI       - Full-featured system")
    print()
    print("0. ❌ Exit")
    print("=" * 40)


def launch_ai(choice):
    """Launch the selected AI."""

    ai_scripts = {
        "1": ("ultimate_ai.py", "🚀 UltimateAI"),
        "2": ("youtube_ai.py", "🎬 YouTubeAI"),
        "3": ("smart_ai.py", "🧠 SmartAI"),
        "4": ("ultra_fast_ai.py", "⚡ UltraFastAI"),
        "5": ("fast_ai.py", "💨 FastAI"),
        "6": ("main.py start --interface cli", "🎛️ SuperAI")
    }

    if choice in ai_scripts:
        script, name = ai_scripts[choice]
        print(f"\n🚀 Starting {name}...")
        print("=" * 40)

        try:
            if choice == "6":
                # Special handling for SuperAI
                subprocess.run(["python"] + script.split(), cwd=os.getcwd())
            else:
                subprocess.run(["python", script], cwd=os.getcwd())
        except KeyboardInterrupt:
            print(f"\n👋 {name} stopped.")
        except Exception as e:
            print(f"❌ Error starting {name}: {e}")

    elif choice == "0":
        print("👋 Goodbye!")
        sys.exit(0)

    else:
        print("❌ Invalid choice. Please try again.")


def main():
    """Main launcher function."""

    # Check if Ollama is running
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        if response.status_code != 200:
            print("⚠️  Warning: Ollama might not be running properly.")
    except Exception:
        print("❌ Cannot connect to Ollama.")
        print("Please start Ollama first: ollama serve")
        print()
        choice = input("Continue anyway? (y/n): ")
        if choice.lower() != 'y':
            sys.exit(1)

    while True:
        try:
            show_menu()
            choice = input("\nSelect AI (1-5, 0 to exit): ").strip()
            launch_ai(choice)

            if choice != "0":
                print("\n" + "=" * 40)
                input("Press Enter to return to menu...")
                print()

        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break

if __name__ == "__main__":
    main()
