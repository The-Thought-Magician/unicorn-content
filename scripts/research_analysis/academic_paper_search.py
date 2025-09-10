#!/usr/bin/env python3
# Academic paper search functionality using Semantic Scholar API

import time
import requests
import logging

class AcademicPaperSearch:
    def __init__(self):
        self.semantic_scholar_base = "https://api.semanticscholar.org/graph/v1"
        self.logger = logging.getLogger(__name__)
        
    def search_academic_papers(self, query, limit=5):
        # Search academic papers using Semantic Scholar API
        url = f"{self.semantic_scholar_base}/paper/search"
        params = {
            'query': query,
            'limit': limit,
            'fields': 'title,abstract,year,authors,citationCount,url,venue'
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json().get('data', [])
        except requests.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            return []
            
    def extract_business_keywords(self, content):
        # Extract key business concepts from research content
        business_keywords = []
        
        key_phrases = [
            "business model", "market opportunity", "competitive advantage",
            "customer acquisition", "revenue model", "digital transformation",
            "startup strategy", "entrepreneurship", "innovation management",
            "e-commerce", "fintech", "saas", "marketing strategy",
            "freelancing", "remote work", "digital nomad"
        ]
        
        content_lower = content.lower()
        for phrase in key_phrases:
            if phrase in content_lower:
                business_keywords.append(phrase)
                
        return business_keywords[:3]  # Top 3 most relevant
        
    def validate_insights_with_research(self, keywords):
        # Find academic papers that validate business insights
        validated_insights = []
        
        for keyword in keywords:
            papers = self.search_academic_papers(keyword)
            
            if papers:
                insight = {
                    'keyword': keyword,
                    'academic_backing': []
                }
                
                for paper in papers:
                    paper_info = {
                        'title': paper.get('title', 'N/A'),
                        'year': paper.get('year', 'N/A'),
                        'citations': paper.get('citationCount', 0),
                        'authors': [author.get('name', 'N/A') for author in paper.get('authors', [])],
                        'abstract': paper.get('abstract', 'N/A'),
                        'venue': paper.get('venue', 'N/A'),
                        'url': paper.get('url', 'N/A')
                    }
                    insight['academic_backing'].append(paper_info)
                    
                validated_insights.append(insight)
            
            time.sleep(1)  # Rate limiting for free API
            
        return validated_insights
