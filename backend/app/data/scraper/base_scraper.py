"""
Base Scraper - Common functionality for all scrapers
"""
import asyncio
import aiohttp
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, urlparse
import time
import random
from datetime import datetime
import logging


class BaseScraper(ABC):
    """Base class for all web scrapers"""
    
    def __init__(self, delay: float = 1.0, max_retries: int = 3):
        self.delay = delay
        self.max_retries = max_retries
        self.session = None
        self.logger = logging.getLogger(__name__)
        
        # User agents for rotation
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:89.0) Gecko/20100101 Firefox/89.0'
        ]
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            connector=aiohttp.TCPConnector(limit=10)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def _make_request(self, url: str, **kwargs) -> Optional[aiohttp.ClientResponse]:
        """Make HTTP request with retry logic and rate limiting"""
        headers = kwargs.get('headers', {})
        headers.update({
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        kwargs['headers'] = headers
        
        for attempt in range(self.max_retries):
            try:
                # Rate limiting
                await asyncio.sleep(self.delay + random.uniform(0, 0.5))
                
                if self.session:
                    async with self.session.get(url, **kwargs) as response:
                        if response.status == 200:
                            return response
                        elif response.status == 429:  # Rate limited
                            await asyncio.sleep(5 * (attempt + 1))
                            continue
                        else:
                            self.logger.warning(f"HTTP {response.status} for {url}")
                            
            except aiohttp.ClientError as e:
                self.logger.error(f"Request error for {url}: {e}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)
                    
        return None
    
    async def _get_page_content(self, url: str) -> Optional[str]:
        """Get page content as string"""
        response = await self._make_request(url)
        if response:
            try:
                return await response.text()
            except Exception as e:
                self.logger.error(f"Error reading content from {url}: {e}")
        return None
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
            
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove common unwanted characters
        unwanted_chars = ['\t', '\n', '\r', '\xa0']
        for char in unwanted_chars:
            text = text.replace(char, ' ')
            
        # Remove multiple spaces
        text = ' '.join(text.split())
        
        return text.strip()
    
    def _extract_urls(self, text: str, base_url: str) -> List[str]:
        """Extract and normalize URLs from text"""
        import re
        
        # Find all URLs
        url_pattern = r'href=[\'"]?([^\'" >]+)'
        urls = re.findall(url_pattern, text)
        
        # Normalize URLs
        normalized_urls = []
        for url in urls:
            if url.startswith('http'):
                normalized_urls.append(url)
            elif url.startswith('/'):
                normalized_urls.append(urljoin(base_url, url))
            elif not url.startswith('#'):
                normalized_urls.append(urljoin(base_url, url))
                
        return normalized_urls
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and accessible"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False
    
    def _get_domain(self, url: str) -> str:
        """Extract domain from URL"""
        try:
            return urlparse(url).netloc
        except Exception:
            return ""
    
    def _generate_id(self, data: Dict) -> str:
        """Generate unique ID for data item"""
        import hashlib
        import json
        
        # Create a deterministic ID from data
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.md5(data_str.encode()).hexdigest()
    
    def _add_metadata(self, data: Dict, source_url: str, category: str) -> Dict:
        """Add common metadata to scraped data"""
        metadata = {
            'source_url': source_url,
            'category': category,
            'scraped_at': datetime.now().isoformat(),
            'scraper': self.__class__.__name__
        }
        
        # Add ID if not present
        if 'id' not in data:
            data['id'] = self._generate_id(data)
            
        # Merge metadata
        data.update(metadata)
        
        return data
    
    @abstractmethod
    async def scrape(self) -> List[Dict]:
        """Main scraping method - must be implemented by subclasses"""
        pass
    
    async def scrape_with_limit(self, limit: int = 100) -> List[Dict]:
        """Scrape with a limit on number of items"""
        data = await self.scrape()
        return data[:limit] if len(data) > limit else data
    
    async def scrape_and_save(self, output_path: str, limit: int = 100):
        """Scrape data and save to file"""
        import json
        
        data = await self.scrape_with_limit(limit)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        self.logger.info(f"Saved {len(data)} items to {output_path}")
        
        return data


class ScraperManager:
    """Manages multiple scrapers and coordinates data collection"""
    
    def __init__(self):
        self.scrapers = []
        self.logger = logging.getLogger(__name__)
        
    def add_scraper(self, scraper: BaseScraper):
        """Add a scraper to the manager"""
        self.scrapers.append(scraper)
        
    async def run_all_scrapers(self, limits: Dict[str, int] = None) -> Dict[str, List[Dict]]:
        """Run all scrapers and collect data"""
        if limits is None:
            limits = {}
            
        results = {}
        
        for scraper in self.scrapers:
            scraper_name = scraper.__class__.__name__
            limit = limits.get(scraper_name, 100)
            
            try:
                self.logger.info(f"Running {scraper_name}...")
                data = await scraper.scrape_with_limit(limit)
                results[scraper_name] = data
                self.logger.info(f"{scraper_name} collected {len(data)} items")
                
            except Exception as e:
                self.logger.error(f"Error running {scraper_name}: {e}")
                results[scraper_name] = []
                
        return results
    
    async def run_scraper_by_category(self, category: str, limit: int = 100) -> List[Dict]:
        """Run scrapers that collect specific category data"""
        all_data = []
        
        for scraper in self.scrapers:
            try:
                data = await scraper.scrape_with_limit(limit)
                # Filter by category if scraper supports it
                filtered_data = [item for item in data if item.get('category') == category]
                all_data.extend(filtered_data)
                
            except Exception as e:
                self.logger.error(f"Error running scraper {scraper.__class__.__name__}: {e}")
                
        return all_data
    
    def get_summary(self, results: Dict[str, List[Dict]]) -> Dict:
        """Get summary of scraping results"""
        summary = {}
        
        for scraper_name, data in results.items():
            summary[scraper_name] = {
                'total_items': len(data),
                'categories': list(set(item.get('category', 'unknown') for item in data)),
                'sources': list(set(item.get('source_url', '') for item in data if item.get('source_url')))
            }
            
        return summary
