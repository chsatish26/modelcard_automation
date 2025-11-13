"""
Web Search Module
Performs web searches and content fetching using DuckDuckGo
"""

import logging
import requests
from typing import List, Dict, Optional
from urllib.parse import quote_plus, urlparse
from duckduckgo_search import DDGS
import time


class WebSearcher:
    """Handle web searches and content fetching"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.search_config = config.get('web_search', {})
        self.enabled = self.search_config.get('enabled', True)
        self.max_results = self.search_config.get('max_results', 10)
        self.timeout = self.search_config.get('timeout', 30)
        self.user_agent = self.search_config.get('user_agent', 'Research-Agent/1.0')
        
    def search(self, query: str, max_results: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Perform a web search using DuckDuckGo
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of search results with title, link, and snippet
        """
        if not self.enabled:
            self.logger.warning("Web search is disabled in configuration")
            return []
        
        max_results = max_results or self.max_results
        results = []
        
        try:
            self.logger.info(f"Searching for: {query}")
            
            with DDGS() as ddgs:
                search_results = ddgs.text(query, max_results=max_results)
                
                for result in search_results:
                    results.append({
                        'title': result.get('title', ''),
                        'link': result.get('link', ''),
                        'snippet': result.get('body', ''),
                        'source': 'duckduckgo'
                    })
            
            self.logger.info(f"Found {len(results)} search results")
            
        except Exception as e:
            self.logger.error(f"Error during web search: {str(e)}")
        
        return results
    
    def fetch_url_content(self, url: str) -> Optional[Dict[str, str]]:
        """
        Fetch content from a specific URL
        
        Args:
            url: URL to fetch
            
        Returns:
            Dictionary with URL and content, or None if error
        """
        try:
            self.logger.info(f"Fetching content from: {url}")
            
            headers = {
                'User-Agent': self.user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
            }
            
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            
            # Try to extract text content (basic extraction)
            content = self._extract_text_from_html(response.text)
            
            return {
                'url': url,
                'content': content,
                'status': response.status_code
            }
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error fetching URL {url}: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error fetching URL {url}: {str(e)}")
            return None
    
    def fetch_configured_links(self, links: List[str]) -> List[Dict[str, str]]:
        """
        Fetch content from configured web links
        
        Args:
            links: List of URLs to fetch
            
        Returns:
            List of fetched content
        """
        fetched_content = []
        
        for link in links:
            # Add delay to be respectful to servers
            time.sleep(1)
            
            content = self.fetch_url_content(link)
            if content:
                fetched_content.append(content)
        
        self.logger.info(f"Successfully fetched {len(fetched_content)} out of {len(links)} URLs")
        return fetched_content
    
    def _extract_text_from_html(self, html_content: str) -> str:
        """
        Extract text from HTML content (basic extraction)
        
        Args:
            html_content: Raw HTML string
            
        Returns:
            Extracted text
        """
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except ImportError:
            self.logger.warning("BeautifulSoup not available, returning raw HTML")
            return html_content
        except Exception as e:
            self.logger.error(f"Error extracting text from HTML: {str(e)}")
            return html_content
    
    def search_and_fetch(self, query: str, max_results: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Search for a query and fetch content from top results
        
        Args:
            query: Search query
            max_results: Maximum number of results to fetch
            
        Returns:
            List of fetched content with URLs
        """
        search_results = self.search(query, max_results)
        fetched_content = []
        
        for result in search_results[:3]:  # Fetch top 3 results
            time.sleep(1)  # Be respectful to servers
            
            content = self.fetch_url_content(result['link'])
            if content:
                content['title'] = result['title']
                content['snippet'] = result['snippet']
                fetched_content.append(content)
        
        return fetched_content
    
    def get_combined_web_content(self, web_contents: List[Dict[str, str]]) -> str:
        """
        Combine web content into a single formatted string
        
        Args:
            web_contents: List of web content dictionaries
            
        Returns:
            Combined formatted content
        """
        combined = []
        
        for idx, content in enumerate(web_contents, 1):
            combined.append(f"\n=== Web Source {idx}: {content.get('url', 'Unknown')} ===")
            if 'title' in content:
                combined.append(f"Title: {content['title']}")
            combined.append(content.get('content', '')[:5000])  # Limit content length
            combined.append('\n')
        
        return '\n'.join(combined)
