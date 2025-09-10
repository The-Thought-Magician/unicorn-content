#!/usr/bin/env python3
# Google Search API integration

import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()

class GoogleSearchClient:
    def __init__(self):
        self.google_api_key = os.getenv('GOOGLE_API_KEY')
        self.google_search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
        self.logger = logging.getLogger(__name__)
        
    def search_web(self, query, num_results=5):
        # Search web using Google Custom Search API
        if not self.google_api_key or not self.google_search_engine_id:
            self.logger.warning("Google Search API credentials not configured")
            return []
            
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': self.google_search_engine_id,
                'q': query,
                'num': num_results
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            results = []
            for item in response.json().get('items', []):
                results.append({
                    'title': item.get('title', ''),
                    'link': item.get('link', ''),
                    'snippet': item.get('snippet', '')
                })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Google search failed: {e}")
            return []
