"""
Hitchwiki Scraper - Extracts hitchhiking and safety information from hitchwiki.org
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


class HitchwikiScraper(BaseScraper):
    """Scrapes hitchhiking and safety information from hitchwiki.org"""
    
    def __init__(self):
        super().__init__(delay=1.5)
        self.base_url = "https://hitchwiki.org"
        self.processor = TextProcessor()
        
    async def scrape_india_safety_info(self) -> List[Dict]:
        """Scrape India-specific hitchhiking and safety information"""
        safety_data = []
        
        # India page
        india_url = f"{self.base_url}/en/India"
        soup = await self._get_page_soup(india_url)
        
        if not soup:
            return safety_data
            
        # Extract safety information
        safety_info = self._extract_safety_section(soup)
        if safety_info:
            safety_data.append(safety_info)
            
        # Extract regional information
        regional_data = await self._scrape_regional_pages()
        safety_data.extend(regional_data)
        
        return safety_data
    
    async def scrape_regional_pages(self) -> List[Dict]:
        """Scrape regional hitchhiking information"""
        regional_data = []
        
        # Common Indian regions for hitchhiking
        regions = [
            "Himachal_Pradesh",
            "Uttarakhand", 
            "Rajasthan",
            "Goa",
            "Kerala",
            "Karnataka",
            "Maharashtra",
            "Delhi"
        ]
        
        for region in regions:
            try:
                region_url = f"{self.base_url}/en/{region}"
                region_data = await self._scrape_region_page(region_url, region)
                if region_data:
                    regional_data.append(region_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping region {region}: {e}")
                
        return regional_data
    
    async def scrape_hitchhiking_rules(self) -> List[Dict]:
        """Scrape general hitchhiking rules and best practices"""
        rules_data = []
        
        # Rules and guidelines pages
        rule_pages = [
            "/en/Beginner's_guide",
            "/en/Tips",
            "/en/Safety",
            "/en/Etiquette"
        ]
        
        for page in rule_pages:
            try:
                page_url = f"{self.base_url}{page}"
                page_data = await self._scrape_rules_page(page_url)
                if page_data:
                    rules_data.append(page_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping rules page {page}: {e}")
                
        return rules_data
    
    async def scrape_transportation_info(self) -> List[Dict]:
        """Scrape transportation and road safety information"""
        transport_data = []
        
        # Transportation related pages
        transport_pages = [
            "/en/Transportation",
            "/en/Road_types",
            "/en/Border_crossings"
        ]
        
        for page in transport_pages:
            try:
                page_url = f"{self.base_url}{page}"
                page_data = await self._scrape_transport_page(page_url)
                if page_data.append(page_data):
                    transport_data.append(page_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping transport page {page}: {e}")
                
        return transport_data
    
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
    
    def _extract_safety_section(self, soup: BeautifulSoup) -> Optional[Dict]:
        """Extract safety information from India page"""
        try:
            # Look for safety-related sections
            safety_sections = []
            
            # Common safety section headers
            safety_headers = [
                'safety', 'warning', 'danger', 'risk', 'caution', 'be careful'
            ]
            
            # Find content sections
            content_div = soup.find('div', id='mw-content-text')
            if content_div:
                for header in content_div.find_all(['h2', 'h3', 'h4']):
                    header_text = header.get_text().lower()
                    
                    if any(safety_word in header_text for safety_word in safety_headers):
                        # Get content until next header
                        content = []
                        next_element = header.next_sibling
                        
                        while next_element and next_element.name not in ['h2', 'h3', 'h4']:
                            if next_element.name == 'p':
                                content.append(next_element.get_text().strip())
                            next_element = next_element.next_sibling
                        
                        if content:
                            safety_sections.append({
                                'title': header.get_text().strip(),
                                'content': ' '.join(content)
                            })
            
            # Extract general information
            general_info = self._extract_general_info(soup)
            
            return {
                'country': 'India',
                'safety_sections': safety_sections,
                'general_info': general_info,
                'category': 'safety',
                'source_url': f"{self.base_url}/en/India",
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error extracting safety section: {e}")
            return None
    
    def _extract_general_info(self, soup: BeautifulSoup) -> Dict:
        """Extract general hitchhiking information"""
        info = {
            'overview': '',
            'legal_status': '',
            'road_conditions': '',
            'tips': []
        }
        
        content_div = soup.find('div', id='mw-content-text')
        if content_div:
            # Get first paragraph as overview
            first_para = content_div.find('p')
            if first_para:
                info['overview'] = first_para.get_text().strip()
            
            # Look for specific information
            paragraphs = content_div.find_all('p')
            for para in paragraphs:
                text = para.get_text().lower()
                
                if 'legal' in text or 'law' in text:
                    info['legal_status'] = para.get_text().strip()
                elif 'road' in text or 'highway' in text:
                    info['road_conditions'] = para.get_text().strip()
                elif 'tip' in text or 'advice' in text:
                    info['tips'].append(para.get_text().strip())
        
        return info
    
    async def _scrape_region_page(self, url: str, region_name: str) -> Optional[Dict]:
        """Scrape a specific region page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            # Extract region-specific information
            general_info = self._extract_general_info(soup)
            safety_info = self._extract_safety_section(soup)
            
            # Extract specific regional data
            transport_info = self._extract_transport_info(soup)
            accommodation_info = self._extract_accommodation_info(soup)
            
            return {
                'region': region_name.replace('_', ' '),
                'general_info': general_info,
                'safety_info': safety_info,
                'transport_info': transport_info,
                'accommodation_info': accommodation_info,
                'category': 'regional_safety',
                'source_url': url,
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing region {region_name}: {e}")
            return None
    
    async def _scrape_rules_page(self, url: str) -> Optional[Dict]:
        """Scrape rules and guidelines page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            title = self._extract_page_title(soup)
            content = self._extract_page_content(soup)
            
            # Extract specific rules
            rules = self._extract_rules_list(soup)
            
            return {
                'title': title,
                'content': content,
                'rules': rules,
                'category': 'rules',
                'source_url': url,
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing rules page {url}: {e}")
            return None
    
    async def _scrape_transport_page(self, url: str) -> Optional[Dict]:
        """Scrape transportation information page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            title = self._extract_page_title(soup)
            content = self._extract_page_content(soup)
            
            # Extract transport types
            transport_types = self._extract_transport_types(soup)
            
            return {
                'title': title,
                'content': content,
                'transport_types': transport_types,
                'category': 'transportation',
                'source_url': url,
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing transport page {url}: {e}")
            return None
    
    def _extract_page_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('h1') or soup.find('title')
        return title_tag.get_text().strip() if title_tag else ""
    
    def _extract_page_content(self, soup: BeautifulSoup) -> str:
        """Extract main page content"""
        content_div = soup.find('div', id='mw-content-text')
        if content_div:
            paragraphs = content_div.find_all('p')
            return ' '.join([p.get_text().strip() for p in paragraphs])
        return ""
    
    def _extract_rules_list(self, soup: BeautifulSoup) -> List[str]:
        """Extract list of rules from page"""
        rules = []
        
        # Look for ordered and unordered lists
        lists = soup.find_all(['ol', 'ul'])
        
        for lst in lists:
            items = lst.find_all('li')
            for item in items:
                rule_text = item.get_text().strip()
                if rule_text and len(rule_text) > 10:
                    rules.append(rule_text)
                    
        return rules[:20]  # Limit to top 20 rules
    
    def _extract_transport_info(self, soup: BeautifulSoup) -> Dict:
        """Extract transportation information"""
        transport_info = {
            'main_roads': [],
            'public_transport': [],
            'border_crossings': []
        }
        
        content_div = soup.find('div', id='mw-content-text')
        if content_div:
            text = content_div.get_text().lower()
            
            # Extract road information
            if 'highway' in text or 'road' in text:
                transport_info['main_roads'] = self._extract_road_info(content_div)
            
            # Extract public transport info
            if 'bus' in text or 'train' in text:
                transport_info['public_transport'] = self._extract_public_transport_info(content_div)
                
        return transport_info
    
    def _extract_accommodation_info(self, soup: BeautifulSoup) -> Dict:
        """Extract accommodation and camping information"""
        accommodation = {
            'hotels': [],
            'hostels': [],
            'camping': [],
            'tips': []
        }
        
        content_div = soup.find('div', id='mw-content-text')
        if content_div:
            text = content_div.get_text().lower()
            
            if 'hotel' in text:
                accommodation['hotels'] = self._extract_accommodation_list(content_div, 'hotel')
            
            if 'hostel' in text:
                accommodation['hostels'] = self._extract_accommodation_list(content_div, 'hostel')
            
            if 'camp' in text:
                accommodation['camping'] = self._extract_accommodation_list(content_div, 'camp')
                
        return accommodation
    
    def _extract_road_info(self, content_div) -> List[str]:
        """Extract road and highway information"""
        roads = []
        
        # Look for road names and numbers
        road_patterns = [
            r'NH-\d+',
            r'National Highway \d+',
            r'SH-\d+',
            r'State Highway \d+'
        ]
        
        text = content_div.get_text()
        
        for pattern in road_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            roads.extend(matches)
            
        return list(set(roads))  # Remove duplicates
    
    def _extract_public_transport_info(self, content_div) -> List[str]:
        """Extract public transport information"""
        transport = []
        
        paragraphs = content_div.find_all('p')
        for para in paragraphs:
            text = para.get_text().lower()
            if any(word in text for word in ['bus', 'train', 'metro', 'auto']):
                transport.append(para.get_text().strip())
                
        return transport[:5]
    
    def _extract_accommodation_list(self, content_div, acc_type: str) -> List[str]:
        """Extract accommodation information by type"""
        accommodations = []
        
        paragraphs = content_div.find_all('p')
        for para in paragraphs:
            text = para.get_text().lower()
            if acc_type in text:
                accommodations.append(para.get_text().strip())
                
        return accommodations[:3]
    
    def _extract_transport_types(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract different types of transportation"""
        transport_types = []
        
        content_div = soup.find('div', id='mw-content-text')
        if content_div:
            # Look for transport-related sections
            headings = content_div.find_all(['h2', 'h3'])
            
            for heading in headings:
                heading_text = heading.get_text().lower()
                
                if any(word in heading_text for word in ['bus', 'train', 'car', 'bike', 'walk']):
                    # Get content for this section
                    content = []
                    next_element = heading.next_sibling
                    
                    while next_element and next_element.name not in ['h2', 'h3']:
                        if next_element.name == 'p':
                            content.append(next_element.get_text().strip())
                        next_element = next_element.next_sibling
                    
                    if content:
                        transport_types.append({
                            'type': heading.get_text().strip(),
                            'description': ' '.join(content)
                        })
        
        return transport_types
