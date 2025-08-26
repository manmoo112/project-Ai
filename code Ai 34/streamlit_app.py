#!/usr/bin/env python3
"""
Streamlit Web App for SuperAI
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import asyncio
import yaml
import uuid
from src.core.ai_manager import AIManager
from src.core.types import AIRequest

# Configure Streamlit
st.set_page_config(
    page_title="SuperAI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def load_ai_manager():
    """Load and cache the AI manager."""
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except Exception:
        config = {}

    return AIManager(config)


def init_session_state():
    """Initialize session state variables."""
    if 'session_id' not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())

    if 'messages' not in st.session_state:
        st.session_state.messages = []

    if 'ai_manager' not in st.session_state:
        st.session_state.ai_manager = load_ai_manager()


def main():
    """Main Streamlit app."""

    # Initialize
    init_session_state()

    # Header
    st.title("🤖 SuperAI")
    st.markdown("*The Ultimate AI Assistant - Combining Local & Cloud AI*")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        # AI Preferences
        prefer_local = st.checkbox("Prefer Local Models (Privacy)", value=False)
        max_tokens = st.slider("Max Response Length", 100, 1000, 500)
        temperature = st.slider("Creativity Level", 0.0, 1.0, 0.7, 0.1)

        st.divider()

        # Controls
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.rerun()

        if st.button("📊 Test AI"):
            with st.spinner("Testing AI connections..."):
                try:
                    ollama_status = asyncio.run(st.session_state.ai_manager.test_ollama())
                    if ollama_status:
                        st.success("✅ Ollama Online")
                    else:
                        st.error("❌ Ollama Offline")
                except Exception as e:
                    st.error(f"❌ Error: {e}")

    # Main chat area
    st.subheader("💬 Chat")

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message["role"] == "assistant" and "metadata" in message:
                with st.expander("Response Details", expanded=False):
                    metadata = message["metadata"]
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.write(f"**Provider:** {metadata.get('provider', 'Unknown')}")
                    with col2:
                        st.write(f"**Model:** {metadata.get('model', 'Unknown')}")
                    with col3:
                        st.write(f"**Time:** {metadata.get('response_time', 0):.2f}s")

    # Chat input
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Create AI request
                    request = AIRequest(
                        message=prompt,
                        session_id=st.session_state.session_id,
                        prefer_local=prefer_local,
                        max_tokens=max_tokens
                    )

                    # Get response
                    response = asyncio.run(st.session_state.ai_manager.process_request(request))

                    # Display response
                    st.markdown(response.content)

                    # Add to chat history
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response.content,
                        "metadata": {
                            "provider": response.provider,
                            "model": response.model,
                            "response_time": response.response_time,
                            "confidence": response.confidence
                        }
                    })

                except Exception as e:
                    error_msg = f"Sorry, I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })

        # Rerun to update the interface
        st.rerun()

    # Footer
    st.divider()
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            SuperAI v1.0 - Powered by Local & Cloud AI<br>
            Built with ❤️ for maximum AI power and privacy
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
