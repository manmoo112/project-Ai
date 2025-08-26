#!/usr/bin/env python3
"""
Comprehensive test script for all SuperAI components
Tests imports, basic functionality, and error handling.
"""

import sys
import asyncio
import traceback


def test_imports():
    """Test all imports."""
    print("🧪 Testing Imports...")

    tests = [
        ("Main SuperAI", "from src.core.ai_manager import AIManager"),
        ("Types", "from src.core.types import AIRequest, AIResponse, TaskType"),
        ("Ollama Provider", "from src.providers.ollama_provider import OllamaProvider"),
        ("OpenAI Provider", "from src.providers.openai_provider import OpenAIProvider"),
        ("Anthropic Provider", "from src.providers.anthropic_provider import AnthropicProvider"),
        ("Google Provider", "from src.providers.google_provider import GoogleProvider"),
        ("Request Analyzer", "from src.utils.request_analyzer import RequestAnalyzer"),
        ("Memory Manager", "from src.utils.memory_manager import MemoryManager"),
        ("CLI Interface", "from src.interface.cli import CLI"),
        ("Web App", "from src.interface.web_app import WebApp"),
        ("FastAI", "import fast_ai"),
        ("UltraFastAI", "import ultra_fast_ai"),
        ("SmartAI", "import smart_ai"),
        ("UltimateAI", "import ultimate_ai"),
        ("Launch AI", "import launch_ai"),
        ("Streamlit App", "import streamlit_app"),
    ]

    passed = 0
    failed = 0

    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print(f"  ✅ {name}")
            passed += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            failed += 1

    print(f"\n📊 Import Results: {passed} passed, {failed} failed")
    return failed == 0


def test_ollama_connection():
    """Test Ollama connection."""
    print("\n🔗 Testing Ollama Connection...")

    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model['name'] for model in data.get('models', [])]
            print(f"  ✅ Ollama connected - Models: {models}")
            return True
        else:
            print(f"  ❌ Ollama responded with status {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ Ollama connection failed: {e}")
        return False


async def test_ai_manager():
    """Test AI Manager functionality."""
    print("\n🤖 Testing AI Manager...")

    try:
        import yaml
        from src.core.ai_manager import AIManager
        from src.core.types import AIRequest

        # Load config
        try:
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
        except Exception:
            config = {
                'ollama': {
                    'host': 'http://localhost:11434',
                    'timeout': 30,
                    'models': {'general': 'tinyllama:latest'}
                }
            }

        # Initialize AI Manager
        ai_manager = AIManager(config)
        print("  ✅ AI Manager initialized")

        # Test Ollama
        ollama_status = await ai_manager.test_ollama()
        if ollama_status:
            print("  ✅ Ollama test passed")
        else:
            print("  ⚠️  Ollama test failed")

        # Test model listing
        models = await ai_manager.list_models()
        print(f"  ✅ Available models: {models}")

        return True

    except Exception as e:
        print(f"  ❌ AI Manager test failed: {e}")
        traceback.print_exc()
        return False


def test_fast_ai_scripts():
    """Test fast AI scripts."""
    print("\n⚡ Testing Fast AI Scripts...")

    scripts = [
        ("FastAI", "fast_ai.FastAI"),
        ("UltraFastAI", "ultra_fast_ai.UltraFastAI"),
        ("SmartAI", "smart_ai.SmartAI"),
        ("UltimateAI", "ultimate_ai.UltimateAI"),
    ]

    passed = 0
    failed = 0

    for name, class_path in scripts:
        try:
            module_name, class_name = class_path.split('.')
            module = __import__(module_name)
            ai_class = getattr(module, class_name)
            ai_instance = ai_class()
            print(f"  ✅ {name} initialized")
            passed += 1
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            failed += 1

    print(f"\n📊 Fast AI Results: {passed} passed, {failed} failed")
    return failed == 0


def test_config_files():
    """Test configuration files."""
    print("\n⚙️ Testing Configuration Files...")

    files = [
        ("config.yaml", "yaml"),
        ("requirements.txt", "text"),
        ("requirements-core.txt", "text"),
        ("README.md", "text"),
    ]

    passed = 0
    failed = 0

    for filename, file_type in files:
        try:
            with open(filename, 'r') as f:
                content = f.read()
                if file_type == "yaml":
                    import yaml
                    yaml.safe_load(content)
                print(f"  ✅ {filename} - {len(content)} chars")
                passed += 1
        except FileNotFoundError:
            print(f"  ⚠️  {filename} not found")
        except Exception as e:
            print(f"  ❌ {filename}: {e}")
            failed += 1

    print(f"\n📊 Config Results: {passed} passed, {failed} failed")
    return failed == 0


async def main():
    """Run all tests."""
    print("🚀 SuperAI Comprehensive Test Suite")
    print("=" * 50)

    results = []

    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Ollama Connection", test_ollama_connection()))
    results.append(("AI Manager", await test_ai_manager()))
    results.append(("Fast AI Scripts", test_fast_ai_scripts()))
    results.append(("Config Files", test_config_files()))

    # Summary
    print("\n" + "=" * 50)
    print("📋 Test Summary:")

    passed_tests = 0
    total_tests = len(results)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} {test_name}")
        if passed:
            passed_tests += 1

    print(f"\n🎯 Overall: {passed_tests}/{total_tests} tests passed")

    if passed_tests == total_tests:
        print("🎉 All tests passed! Your SuperAI system is ready!")
    else:
        print("⚠️  Some tests failed. Check the errors above.")

    return passed_tests == total_tests

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n👋 Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        traceback.print_exc()
        sys.exit(1)
