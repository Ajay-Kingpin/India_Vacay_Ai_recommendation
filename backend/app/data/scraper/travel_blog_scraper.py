"""
Travel Blog Scraper - Extracts data from various travel blogs and guides
"""
import asyncio
import aiohttp
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse
import re
import time
from datetime import datetime

from .base_scraper import BaseScraper
from ..processor.text_processor import TextProcessor


class TravelBlogScraper(BaseScraper):
    """Scrapes various travel blogs and destination guides"""
    
    def __init__(self):
        super().__init__(delay=1.5)
        self.processor = TextProcessor()
        
        # Popular travel blog sources
        self.blog_sources = {
            'lonely_planet': {
                'base_url': 'https://www.lonelyplanet.com',
                'destinations_path': '/india/destinations',
                'search_path': '/search?q=india+travel'
            },
            'tripadvisor': {
                'base_url': 'https://www.tripadvisor.com',
                'destinations_path': '/Tourism',
                'search_path': '/Search?q=india+travel'
            },
            'travel_triangle': {
                'base_url': 'https://www.traveltriangle.com',
                'blog_path': '/blog',
                'search_path': '/blog/?s=india+travel'
            }
        }
    
    async def scrape_all_sources(self) -> List[Dict]:
        """Scrape all configured blog sources"""
        all_data = []
        
        for source_name, source_config in self.blog_sources.items():
            try:
                source_data = await self._scrape_source(source_name, source_config)
                all_data.extend(source_data)
                await asyncio.sleep(self.delay * 2)  # Extra delay between sources
            except Exception as e:
                print(f"Error scraping source {source_name}: {e}")
                
        return all_data
    
    async def _scrape_source(self, source_name: str, source_config: Dict) -> List[Dict]:
        """Scrape a specific blog source"""
        source_data = []
        base_url = source_config['base_url']
        
        # Scrape destinations
        if 'destinations_path' in source_config:
            destinations = await self._scrape_destinations_from_source(
                base_url, source_config['destinations_path'], source_name
            )
            source_data.extend(destinations)
        
        # Scrape blog posts
        if 'blog_path' in source_config:
            blog_posts = await self._scrape_blog_posts_from_source(
                base_url, source_config['blog_path'], source_name
            )
            source_data.extend(blog_posts)
        
        # Scrape search results
        if 'search_path' in source_config:
            search_results = await self._scrape_search_results_from_source(
                base_url, source_config['search_path'], source_name
            )
            source_data.extend(search_results)
            
        return source_data
    
    async def _scrape_destinations_from_source(self, base_url: str, path: str, source_name: str) -> List[Dict]:
        """Scrape destination information from a source"""
        destinations = []
        
        url = urljoin(base_url, path)
        soup = await self._get_page_soup(url)
        
        if not soup:
            return destinations
            
        # Extract destination links
        destination_links = self._extract_destination_links(soup, base_url)
        
        # Scrape each destination
        for link in destination_links[:15]:  # Limit per source
            try:
                dest_data = await self._scrape_destination_page(link, source_name)
                if dest_data:
                    destinations.append(dest_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping destination {link}: {e}")
                
        return destinations
    
    async def _scrape_blog_posts_from_source(self, base_url: str, path: str, source_name: str) -> List[Dict]:
        """Scrape blog posts from a source"""
        blog_posts = []
        
        url = urljoin(base_url, path)
        soup = await self._get_page_soup(url)
        
        if not soup:
            return blog_posts
            
        # Extract blog post links
        post_links = self._extract_blog_links(soup, base_url)
        
        # Scrape each blog post
        for link in post_links[:20]:  # Limit per source
            try:
                post_data = await self._scrape_blog_post(link, source_name)
                if post_data:
                    blog_posts.append(post_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping blog post {link}: {e}")
                
        return blog_posts
    
    async def _scrape_search_results_from_source(self, base_url: str, path: str, source_name: str) -> List[Dict]:
        """Scrape search results from a source"""
        search_results = []
        
        url = urljoin(base_url, path)
        soup = await self._get_page_soup(url)
        
        if not soup:
            return search_results
            
        # Extract search result links
        result_links = self._extract_search_result_links(soup, base_url)
        
        # Scrape each result
        for link in result_links[:10]:  # Limit per source
            try:
                result_data = await self._scrape_search_result(link, source_name)
                if result_data:
                    search_results.append(result_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping search result {link}: {e}")
                
        return search_results
    
    async def _get_page_soup(self, url: str) -> Optional[BeautifulSoup]:
        """Get BeautifulSoup object for a page"""
        try:
            async with aiohttp.ClientSession() as session:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        html = await response.text()
                        return BeautifulSoup(html, 'html.parser')
        except Exception as e:
            print(f"Error fetching page {url}: {e}")
        return None
    
    def _extract_destination_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract destination page links"""
        links = []
        
        # Common selectors for destination links
        selectors = [
            'a[href*="destination"]',
            'a[href*="place"]',
            'a[href*="city"]',
            'a[href*="state"]',
            '.destination-card a',
            '.place-card a',
            '.location-link a'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                href = element.get('href')
                if href:
                    full_url = urljoin(base_url, href)
                    if self._is_valid_url(full_url):
                        links.append(full_url)
                        
        return list(set(links))  # Remove duplicates
    
    def _extract_blog_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract blog post links"""
        links = []
        
        # Common selectors for blog links
        selectors = [
            'a[href*="blog"]',
            'a[href*="post"]',
            'a[href*="article"]',
            '.blog-post a',
            '.post-title a',
            '.article-title a'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                href = element.get('href')
                if href:
                    full_url = urljoin(base_url, href)
                    if self._is_valid_url(full_url):
                        links.append(full_url)
                        
        return list(set(links))
    
    def _extract_search_result_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract search result links"""
        links = []
        
        # Common selectors for search results
        selectors = [
            '.search-result a',
            '.result-title a',
            '.search-item a',
            '.listing a'
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                href = element.get('href')
                if href:
                    full_url = urljoin(base_url, href)
                    if self._is_valid_url(full_url):
                        links.append(full_url)
                        
        return list(set(links))
    
    async def _scrape_destination_page(self, url: str, source_name: str) -> Optional[Dict]:
        """Scrape a destination page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            # Extract destination information
            name = self._extract_title(soup)
            description = self._extract_description(soup)
            attractions = self._extract_attractions(soup)
            best_time = self._extract_best_time(soup)
            cost_info = self._extract_cost_info(soup)
            travel_tips = self._extract_travel_tips(soup)
            
            return {
                'name': name,
                'description': description,
                'attractions': attractions,
                'best_time_to_visit': best_time,
                'cost_information': cost_info,
                'travel_tips': travel_tips,
                'source': source_name,
                'source_url': url,
                'category': 'destination',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing destination {url}: {e}")
            return None
    
    async def _scrape_blog_post(self, url: str, source_name: str) -> Optional[Dict]:
        """Scrape a blog post"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            title = self._extract_title(soup)
            content = self._extract_blog_content(soup)
            author = self._extract_author(soup)
            publish_date = self._extract_publish_date(soup)
            tags = self._extract_tags(soup)
            
            return {
                'title': title,
                'content': content,
                'author': author,
                'publish_date': publish_date,
                'tags': tags,
                'source': source_name,
                'source_url': url,
                'category': 'blog_post',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing blog post {url}: {e}")
            return None
    
    async def _scrape_search_result(self, url: str, source_name: str) -> Optional[Dict]:
        """Scrape a search result page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            title = self._extract_title(soup)
            description = self._extract_description(soup)
            content_type = self._determine_content_type(soup, url)
            
            return {
                'title': title,
                'description': description,
                'content_type': content_type,
                'source': source_name,
                'source_url': url,
                'category': 'search_result',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing search result {url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_selectors = ['h1', '.title', '.page-title', 'title']
        
        for selector in title_selectors:
            element = soup.select_one(selector)
            if element:
                return self._clean_text(element.get_text())
                
        return ""
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract page description"""
        desc_selectors = [
            '.description',
            '.intro',
            '.summary',
            'meta[name="description"]',
            'p:first-of-type'
        ]
        
        for selector in desc_selectors:
            element = soup.select_one(selector)
            if element:
                if element.name == 'meta':
                    return element.get('content', '')
                else:
                    text = self._clean_text(element.get_text())
                    if len(text) > 50:  # Ensure it's meaningful
                        return text
                        
        return ""
    
    def _extract_attractions(self, soup: BeautifulSoup) -> List[str]:
        """Extract attractions list"""
        attractions = []
        
        # Look for attraction lists
        list_selectors = [
            '.attractions li',
            '.sights li',
            '.places-to-visit li',
            '.things-to-do li',
            'ul.bullet-points li'
        ]
        
        for selector in list_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = self._clean_text(element.get_text())
                if text and len(text) > 3:
                    attractions.append(text)
                    
        return attractions[:10]
    
    def _extract_best_time(self, soup: BeautifulSoup) -> str:
        """Extract best time to visit"""
        time_selectors = [
            '.best-time',
            '.season',
            '.weather',
            '[class*="time"]',
            '[class*="season"]'
        ]
        
        for selector in time_selectors:
            element = soup.select_one(selector)
            if element:
                text = self._clean_text(element.get_text())
                if any(word in text.lower() for word in ['month', 'season', 'time', 'weather']):
                    return text
                    
        return ""
    
    def _extract_cost_info(self, soup: BeautifulSoup) -> str:
        """Extract cost information"""
        cost_selectors = [
            '.cost',
            '.price',
            '.budget',
            '[class*="cost"]',
            '[class*="price"]'
        ]
        
        for selector in cost_selectors:
            element = soup.select_one(selector)
            if element:
                text = self._clean_text(element.get_text())
                if any(word in text.lower() for word in ['cost', 'price', 'budget', '₹', 'rs', 'rupee']):
                    return text
                    
        return ""
    
    def _extract_travel_tips(self, soup: BeautifulSoup) -> List[str]:
        """Extract travel tips"""
        tips = []
        
        tip_selectors = [
            '.tips li',
            '.advice li',
            '.recommendations li',
            '.travel-tips li'
        ]
        
        for selector in tip_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = self._clean_text(element.get_text())
                if text and len(text) > 5:
                    tips.append(text)
                    
        return tips[:5]
    
    def _extract_blog_content(self, soup: BeautifulSoup) -> str:
        """Extract blog post content"""
        content_selectors = [
            '.blog-content',
            '.post-content',
            '.article-content',
            '.entry-content',
            'main p'
        ]
        
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                content_parts = []
                for element in elements:
                    if element.name == 'p':
                        text = self._clean_text(element.get_text())
                        if text:
                            content_parts.append(text)
                            
                if content_parts:
                    return ' '.join(content_parts)
                    
        return ""
    
    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extract author information"""
        author_selectors = [
            '.author',
            '.byline',
            '.post-author',
            '[class*="author"]'
        ]
        
        for selector in author_selectors:
            element = soup.select_one(selector)
            if element:
                return self._clean_text(element.get_text())
                
        return ""
    
    def _extract_publish_date(self, soup: BeautifulSoup) -> str:
        """Extract publish date"""
        date_selectors = [
            '.date',
            '.publish-date',
            '.post-date',
            'time',
            '[datetime]'
        ]
        
        for selector in date_selectors:
            element = soup.select_one(selector)
            if element:
                if element.name == 'time':
                    return element.get('datetime', '') or self._clean_text(element.get_text())
                else:
                    return self._clean_text(element.get_text())
                    
        return ""
    
    def _extract_tags(self, soup: BeautifulSoup) -> List[str]:
        """Extract tags from blog post"""
        tags = []
        
        tag_selectors = [
            '.tags a',
            '.tag',
            '.category',
            '.label'
        ]
        
        for selector in tag_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = self._clean_text(element.get_text())
                if text and len(text) > 1:
                    tags.append(text)
                    
        return list(set(tags))[:10]  # Remove duplicates and limit
    
    def _determine_content_type(self, soup: BeautifulSoup, url: str) -> str:
        """Determine the type of content from search result"""
        url_lower = url.lower()
        
        if 'destination' in url_lower or 'place' in url_lower:
            return 'destination'
        elif 'blog' in url_lower or 'post' in url_lower:
            return 'blog_post'
        elif 'hotel' in url_lower or 'stay' in url_lower:
            return 'accommodation'
        elif 'restaurant' in url_lower or 'food' in url_lower:
            return 'food'
        else:
            return 'general'
    
    async def scrape(self) -> List[Dict]:
        """Main scraping method"""
        return await self.scrape_all_sources()
