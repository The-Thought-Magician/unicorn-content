#!/usr/bin/env python3
# Gemini API setup and configuration

import os
import logging
from dotenv import load_dotenv
try:
    import google.generativeai as genai
except ImportError:
    genai = None

load_dotenv()

class GeminiClient:
    def __init__(self):
        self.model = None
        self.logger = logging.getLogger(__name__)
        self.setup_gemini()
        
    def setup_gemini(self):
        # Initialize Gemini API with configuration
        if genai is None:
            self.logger.error("google.generativeai package not found")
            raise ImportError("google.generativeai package not available")
            
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            self.logger.error("GEMINI_API_KEY not found in environment")
            raise ValueError("GEMINI_API_KEY not found")
        
        try:
            genai.configure(api_key=api_key)  # type: ignore
            self.model = genai.GenerativeModel('gemini-pro')  # type: ignore
            self.logger.info("Gemini API initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini API: {e}")
            raise
    
    def generate_content(self, prompt: str) -> str:
        # Generate content using Gemini API
        if not self.model:
            raise RuntimeError("Gemini model not initialized")
            
        try:
            response = self.model.generate_content(prompt)  # type: ignore
            return response.text  # type: ignore
        except Exception as e:
            self.logger.error(f"Content generation failed: {e}")
            raise
