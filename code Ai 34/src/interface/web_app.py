"""
Web App Interface for SuperAI
FastAPI-based web interface
"""

from fastapi import FastAPI

class WebApp:
    """Web application interface for SuperAI."""
    
    def __init__(self):
        self.app = FastAPI(title="SuperAI", description="The Ultimate AI Assistant")
    
    def create_app(self):
        """Create FastAPI application."""
        return self.app
