# SuperAI - The Ultimate AI Assistant

**Combine the power of ALL AI models in one intelligent system!**

SuperAI is a revolutionary AI assistant that combines your local Ollama models with YouTube video learning capabilities to give you the most powerful, flexible, and privacy-conscious AI experience possible.

## Features

### Multi-AI Intelligence
- **Local AI Models**: Use your Ollama models (Llama3, Phi, TinyLlama) for privacy
- **YouTube Learning**: Learn from any YouTube video with transcript extraction
- **Smart Routing**: Automatically chooses the best AI for each task
- **Fallback System**: Never get stuck - always has a working AI

### Intelligent Task Routing
- **YouTube Videos** → Extract transcripts and learn from content
- **Code Tasks** → Phi (local) for fast code generation
- **Creative Writing** → Llama3 for creative content
- **Quick Questions** → TinyLlama (fast local responses)
- **Privacy-Sensitive** → Local models only

### Privacy First
- **Local Processing**: Keep sensitive data on your machine
- **Smart Privacy Detection**: Automatically uses local models for private content
- **No Data Leakage**: You control what goes to cloud services

### Performance Optimized
- **Memory Management**: Optimized for your 16GB RAM
- **Model Switching**: Intelligent model selection based on task complexity
- **Caching**: Smart response caching for faster interactions
- **Parallel Processing**: Handle multiple requests efficiently

### Multiple Interfaces
- **Web Interface**: Beautiful Streamlit-based chat interface
- **CLI Interface**: Rich terminal experience with colors and formatting
- **API Ready**: Easy to integrate with other applications

## Installation

### Prerequisites
- **Python 3.8+**
- **16GB RAM**
- **Ollama installed**

### Quick Setup

1. **Clone or download this project**
2. **Run the setup script**:
   ```bash
   python setup.py
   ```
3. **Start SuperAI**:
   ```bash
   python main.py start
   ```
4. **Open your browser** to `http://localhost:8000`

## Usage

### Web Interface
```bash
# Start web interface (default)
python main.py start

# Custom port
python main.py start --port 8080
```

### CLI Interface
```bash
# Start CLI interface
python main.py start --interface cli

# Start both web and CLI
python main.py start --interface both
```

### Fast AI Options
```bash
# Ultra-fast AI with web search
python ultimate_ai.py

# Smart AI with web search
python smart_ai.py

# Maximum speed AI
python ultra_fast_ai.py

# Simple fast AI
python fast_ai.py

# Choose your AI
python launch_ai.py
```

### Test Your Setup
```bash
# Test all AI connections
python main.py test

# List available models
python main.py models

# Run comprehensive tests
python test_all.py
```

## Configuration

Edit `config.yaml` to customize your SuperAI:

### Configure YouTube Learning
```yaml
youtube_learning:
  enabled: true
  max_video_length: 3600  # 1 hour max
  supported_formats: ["mp4", "webm", "mkv"]
  transcript_languages: ["en", "hi", "es", "fr", "de"]
  download_path: "data/youtube_videos"
  cache_transcripts: true
  auto_summarize: true
```

## Smart Features

### Automatic Task Detection
SuperAI automatically detects what you're asking for:

- **"Learn from this video: youtube.com/..."** → YouTube learning mode
- **"Write a Python function..."** → Code generation mode
- **"Review this code..."** → Code review mode
- **"Tell me a story..."** → Creative writing mode
- **"What is 2+2?"** → Quick question mode
- **"My personal data..."** → Privacy mode (local only)

### Intelligent Model Selection
- **YouTube videos** → TinyLlama with transcript analysis
- **Fast responses** → TinyLlama (local)
- **Code tasks** → Phi (local) for fast generation
- **Complex reasoning** → Local models with enhanced context
- **Privacy-sensitive** → Local models only

### Memory & Context
- **Conversation memory**: Remembers your chat history
- **Context switching**: Maintains context across sessions
- **User preferences**: Learns your preferences over time

## Performance Features

### Optimized for Your System
- **Memory management**: Uses max 12GB (leaves 4GB for system)
- **Concurrent requests**: Handles 3 simultaneous requests
- **Model caching**: Keeps frequently used models in memory
- **Smart timeouts**: Prevents hanging requests

### Real-time Statistics
- Response times for each AI provider
- Token usage tracking
- Provider usage statistics
- Error monitoring

## Advanced Usage

### CLI Commands
```bash
/help          # Show all commands
/settings      # Modify preferences
/stats         # Show performance stats
/models        # List available models
/clear         # Clear conversation
/test          # Test connections
```

### Web Interface Features
- **Model selection**: Choose specific models
- **Privacy toggle**: Force local-only mode
- **Response settings**: Adjust creativity and length
- **Export conversations**: Save your chats
- **Real-time status**: See which AIs are online

## Privacy & Security

### Local-First Approach
- **Default privacy**: Sensitive content stays local
- **Smart detection**: Automatically identifies private content
- **User control**: You decide what goes to cloud services

### Data Handling
- **No logging**: Private conversations aren't stored in cloud
- **Local storage**: Conversation history stored locally
- **Encryption ready**: Easy to add encryption for stored data

## What Makes SuperAI Special?

### Best of Both Worlds
- **Local privacy** + **Cloud power**
- **Fast responses** + **Advanced capabilities**
- **Cost effective** + **High quality**

### Intelligent Routing
- Automatically chooses the best AI for each task
- Learns from your usage patterns
- Optimizes for speed, quality, and privacy

### Seamless Experience
- One interface for all AI models
- Consistent experience across different AIs
- No need to switch between different AI services

### Future-Proof
- Easy to add new AI providers
- Modular architecture
- Extensible and customizable

## Perfect For

- **Developers**: Code generation, review, debugging
- **Writers**: Creative writing, editing, brainstorming  
- **Students**: Research, learning, problem-solving
- **Professionals**: Analysis, documentation, communication
- **Privacy-conscious users**: Local AI processing
- **Power users**: Maximum AI capabilities

## License

MIT License - Use it however you want!

---

**Ready to experience the most powerful AI assistant ever created?**

```bash
python setup.py
python main.py start
```

**Welcome to the future of AI!**
