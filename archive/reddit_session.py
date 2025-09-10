#!/usr/bin/env python3
# Reddit HTTP session and request handling

import requests
import time
import random
import logging
from typing import Dict, Optional, List

class RedditSession:
    def __init__(self):
        self.session: Optional[requests.Session] = None
        self.request_history: List[float] = []
        self.logger = logging.getLogger(__name__)
        self.delay_base = 1.0
        self.delay_range = (0.5, 2.0)
        self.setup_session()
        
    def setup_session(self):
        # Configure session with anti-detection measures
        self.session = requests.Session()
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        self.session.headers.update(headers)
        
    def adaptive_delay(self):
        # Implement adaptive delays based on request history
        base_delay = 2.0
        recent_requests = [req for req in self.request_history[-10:] if time.time() - req < 60]
        
        if len(recent_requests) > 5:
            delay = base_delay * 2
        else:
            delay = base_delay
            
        jitter = random.uniform(0.5, 1.5)
        total_delay = delay * jitter
        
        time.sleep(total_delay)
        self.request_history.append(time.time())
        
    def is_rate_limited(self, response):
        # Check if response indicates rate limiting
        if response.status_code == 429:
            return True
        if 'rate' in response.text.lower() and 'limit' in response.text.lower():
            return True
        return False
        
    def make_request(self, url: str, params: Optional[Dict] = None) -> Optional[requests.Response]:
        # Make HTTP request with rate limiting and error handling
        if not self.session:
            self.setup_session()
        
        assert self.session is not None, "Session should be initialized"
        
        try:
            self.adaptive_delay()
            
            response = self.session.get(url, params=params, timeout=30)
            
            if self.is_rate_limited(response):
                self.logger.warning(f"Rate limited on {url}, waiting longer...")
                time.sleep(60)
                response = self.session.get(url, params=params, timeout=30)
            
            response.raise_for_status()
            return response
            
        except requests.exceptions.Timeout:
            self.logger.error(f"Timeout accessing {url}")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed for {url}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error accessing {url}: {e}")
            return None
