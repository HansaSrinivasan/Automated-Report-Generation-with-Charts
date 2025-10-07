"""
Web Scraper Module
Fetches additional information from web sources to enhance report content.
"""

import requests
from bs4 import BeautifulSoup
import urllib.parse
import time
import logging
from typing import List, Dict, Any, Optional
import re
from urllib.robotparser import RobotFileParser

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebScraper:
    """
    A class to scrape web content for additional information to enhance reports.
    
    Features:
    - Search for relevant content based on keywords
    - Extract text from web pages
    - Respect robots.txt files
    - Handle rate limiting and errors gracefully
    """
    
    def __init__(self, max_pages: int = 5, delay: float = 1.0):
        """
        Initialize the WebScraper.
        
        Args:
            max_pages (int): Maximum number of pages to scrape
            delay (float): Delay between requests in seconds
        """
        self.max_pages = max_pages
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        logger.info("WebScraper initialized")
    
    def scrape_related_content(self, query: str, search_engines: List[str] = None) -> str:
        """
        Scrape web content related to the given query.
        
        Args:
            query (str): Search query
            search_engines (List[str]): List of search engines to use
            
        Returns:
            str: Combined scraped content
        """
        if search_engines is None:
            search_engines = ['google', 'bing']
        
        logger.info(f"Scraping content for query: {query}")
        
        all_content = []
        
        for search_engine in search_engines:
            try:
                # Get search results
                search_results = self._get_search_results(query, search_engine)
                
                # Scrape content from each result
                for result in search_results[:self.max_pages]:
                    content = self._scrape_page_content(result['url'])
                    if content:
                        all_content.append({
                            'url': result['url'],
                            'title': result['title'],
                            'content': content
                        })
                    
                    # Respect rate limiting
                    time.sleep(self.delay)
                    
            except Exception as e:
                logger.error(f"Error scraping from {search_engine}: {str(e)}")
                continue
        
        # Combine all content
        combined_content = self._combine_content(all_content)
        logger.info(f"Scraped content from {len(all_content)} pages")
        
        return combined_content
    
    def _get_search_results(self, query: str, search_engine: str) -> List[Dict[str, str]]:
        """
        Get search results from a specific search engine.
        
        Args:
            query (str): Search query
            search_engine (str): Search engine name
            
        Returns:
            List[Dict[str, str]]: List of search results
        """
        if search_engine == 'google':
            return self._get_google_results(query)
        elif search_engine == 'bing':
            return self._get_bing_results(query)
        else:
            logger.warning(f"Unsupported search engine: {search_engine}")
            return []
    
    def _get_google_results(self, query: str) -> List[Dict[str, str]]:
        """
        Get search results from Google.
        
        Args:
            query (str): Search query
            
        Returns:
            List[Dict[str, str]]: List of search results
        """
        try:
            # Use a simple search approach (in production, consider using Google Custom Search API)
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # Extract search results (this is a simplified approach)
            for result in soup.find_all('div', class_='g')[:self.max_pages]:
                link = result.find('a')
                if link and link.get('href'):
                    title = result.find('h3')
                    if title:
                        results.append({
                            'url': link['href'],
                            'title': title.get_text()
                        })
            
            return results
            
        except Exception as e:
            logger.error(f"Error getting Google results: {str(e)}")
            return []
    
    def _get_bing_results(self, query: str) -> List[Dict[str, str]]:
        """
        Get search results from Bing.
        
        Args:
            query (str): Search query
            
        Returns:
            List[Dict[str, str]]: List of search results
        """
        try:
            search_url = f"https://www.bing.com/search?q={urllib.parse.quote(query)}"
            
            response = self.session.get(search_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            results = []
            
            # Extract search results
            for result in soup.find_all('li', class_='b_algo')[:self.max_pages]:
                link = result.find('a')
                if link and link.get('href'):
                    title = result.find('h2')
                    if title:
                        results.append({
                            'url': link['href'],
                            'title': title.get_text()
                        })
            
            return results
            
        except Exception as e:
            logger.error(f"Error getting Bing results: {str(e)}")
            return []
    
    def _scrape_page_content(self, url: str) -> Optional[str]:
        """
        Scrape content from a specific URL.
        
        Args:
            url (str): URL to scrape
            
        Returns:
            Optional[str]: Scraped content or None if failed
        """
        try:
            # Check robots.txt
            if not self._can_scrape(url):
                logger.warning(f"Robots.txt disallows scraping: {url}")
                return None
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text content
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Limit content length
            if len(text) > 5000:
                text = text[:5000] + "..."
            
            return text
            
        except Exception as e:
            logger.error(f"Error scraping page {url}: {str(e)}")
            return None
    
    def _can_scrape(self, url: str) -> bool:
        """
        Check if we can scrape a URL based on robots.txt.
        
        Args:
            url (str): URL to check
            
        Returns:
            bool: True if scraping is allowed
        """
        try:
            parsed_url = urllib.parse.urlparse(url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            
            rp = RobotFileParser()
            rp.set_url(robots_url)
            rp.read()
            
            return rp.can_fetch('*', url)
            
        except Exception as e:
            logger.warning(f"Could not check robots.txt for {url}: {str(e)}")
            return True  # Default to allowing if we can't check
    
    def _combine_content(self, content_list: List[Dict[str, str]]) -> str:
        """
        Combine scraped content into a single string.
        
        Args:
            content_list (List[Dict[str, str]]): List of content dictionaries
            
        Returns:
            str: Combined content
        """
        if not content_list:
            return ""
        
        combined = []
        combined.append("=== WEB INFORMATION ===\n")
        
        for i, content in enumerate(content_list, 1):
            combined.append(f"Source {i}: {content['title']}")
            combined.append(f"URL: {content['url']}")
            combined.append(f"Content: {content['content']}")
            combined.append("\n" + "="*50 + "\n")
        
        return "\n".join(combined)
    
    def search_news_articles(self, query: str, max_articles: int = 3) -> str:
        """
        Search for news articles related to the query.
        
        Args:
            query (str): Search query
            max_articles (int): Maximum number of articles to fetch
            
        Returns:
            str: Combined news content
        """
        try:
            # This is a simplified implementation
            # In production, consider using news APIs like NewsAPI
            news_query = f"{query} news"
            return self.scrape_related_content(news_query, ['google'])
            
        except Exception as e:
            logger.error(f"Error searching news articles: {str(e)}")
            return ""
    
    def search_academic_papers(self, query: str, max_papers: int = 3) -> str:
        """
        Search for academic papers related to the query.
        
        Args:
            query (str): Search query
            max_papers (int): Maximum number of papers to fetch
            
        Returns:
            str: Combined academic content
        """
        try:
            # This is a simplified implementation
            # In production, consider using academic APIs like arXiv API
            academic_query = f"{query} research paper academic"
            return self.scrape_related_content(academic_query, ['google'])
            
        except Exception as e:
            logger.error(f"Error searching academic papers: {str(e)}")
            return ""
    
    def get_web_summary(self, content: str) -> Dict[str, Any]:
        """
        Generate a summary of the scraped web content.
        
        Args:
            content (str): Scraped web content
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if not content:
            return {'sources': 0, 'word_count': 0, 'char_count': 0}
        
        # Count sources (rough estimate)
        source_count = content.count('Source ')
        
        # Count words and characters
        word_count = len(content.split())
        char_count = len(content)
        
        return {
            'sources': source_count,
            'word_count': word_count,
            'char_count': char_count,
            'has_content': bool(content.strip())
        }

