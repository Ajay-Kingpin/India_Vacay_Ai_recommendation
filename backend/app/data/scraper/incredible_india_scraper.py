"""
Incredible India Scraper - Extracts official travel data from incredibleindia.gov.in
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


class IncredibleIndiaScraper(BaseScraper):
    """Scrapes official Indian tourism data from incredibleindia.gov.in"""
    
    def __init__(self):
        super().__init__(delay=2.0)  # Respectful scraping
        self.base_url = "https://www.incredibleindia.gov.in"
        self.processor = TextProcessor()
        
    async def scrape_destinations(self) -> List[Dict]:
        """Scrape destination information"""
        destinations = []
        
        # Main destinations page
        destinations_url = f"{self.base_url}/en/destinations"
        soup = await self._get_page_soup(destinations_url)
        
        if not soup:
            return destinations
            
        # Extract destination links
        destination_links = self._extract_destination_links(soup)
        
        # Scrape each destination
        for link in destination_links[:20]:  # Limit for demo
            try:
                destination_data = await self._scrape_single_destination(link)
                if destination_data:
                    destinations.append(destination_data)
                await asyncio.sleep(self.delay)
            except Exception as e:
                print(f"Error scraping destination {link}: {e}")
                
        return destinations
    
    async def scrape_offbeat_locations(self) -> List[Dict]:
        """Scrape offbeat and hidden gems"""
        offbeat_locations = []
        
        # Search for offbeat locations
        search_url = f"{self.base_url}/en/search?search=offbeat+hidden+gems"
        soup = await self._get_page_soup(search_url)
        
        if soup:
            location_links = self._extract_search_results(soup)
            
            for link in location_links[:15]:
                try:
                    location_data = await self._scrape_single_destination(link)
                    if location_data:
                        location_data['category'] = 'offbeat'
                        offbeat_locations.append(location_data)
                    await asyncio.sleep(self.delay)
                except Exception as e:
                    print(f"Error scraping offbeat location {link}: {e}")
                    
        return offbeat_locations
    
    async def scrape_events(self) -> List[Dict]:
        """Scrape cultural events and festivals"""
        events = []
        
        events_url = f"{self.base_url}/en/events"
        soup = await self._get_page_soup(events_url)
        
        if not soup:
            return events
            
        # Extract event information
        event_cards = soup.find_all('div', class_='event-card') or soup.find_all('div', class_='card')
        
        for card in event_cards[:25]:
            try:
                event_data = self._extract_event_data(card)
                if event_data:
                    events.append(event_data)
            except Exception as e:
                print(f"Error extracting event data: {e}")
                
        return events
    
    async def scrape_crafts_culture(self) -> List[Dict]:
        """Scrape crafts and cultural information"""
        crafts_culture = []
        
        # Culture page
        culture_url = f"{self.base_url}/en/culture"
        soup = await self._get_page_soup(culture_url)
        
        if not soup:
            return crafts_culture
            
        # Extract cultural information
        culture_sections = soup.find_all('div', class_='culture-section') or soup.find_all('section')
        
        for section in culture_sections[:20]:
            try:
                culture_data = self._extract_culture_data(section)
                if culture_data:
                    crafts_culture.append(culture_data)
            except Exception as e:
                print(f"Error extracting culture data: {e}")
                
        return crafts_culture
    
    async def scrape_itineraries(self) -> List[Dict]:
        """Scrape sample itineraries"""
        itineraries = []
        
        # Search for itineraries
        search_url = f"{self.base_url}/en/search?search=itinerary+travel+plan"
        soup = await self._get_page_soup(search_url)
        
        if soup:
            itinerary_links = self._extract_search_results(soup)
            
            for link in itinerary_links[:10]:
                try:
                    itinerary_data = await self._scrape_itinerary_page(link)
                    if itinerary_data:
                        itineraries.append(itinerary_data)
                    await asyncio.sleep(self.delay)
                except Exception as e:
                    print(f"Error scraping itinerary {link}: {e}")
                    
        return itineraries
    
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
    
    def _extract_destination_links(self, soup: BeautifulSoup) -> List[str]:
        """Extract destination page links"""
        links = []
        
        # Look for destination links
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href and ('destination' in href or 'place' in href or 'city' in href):
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
                
        return links
    
    def _extract_search_results(self, soup: BeautifulSoup) -> List[str]:
        """Extract search result links"""
        links = []
        
        # Look for search result links
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href and href.startswith('/'):
                full_url = urljoin(self.base_url, href)
                links.append(full_url)
                
        return links
    
    async def _scrape_single_destination(self, url: str) -> Optional[Dict]:
        """Scrape a single destination page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            # Extract destination information
            name = self._extract_title(soup)
            description = self._extract_description(soup)
            attractions = self._extract_attractions(soup)
            best_time = self._extract_best_time(soup)
            how_to_reach = self._extract_how_to_reach(soup)
            things_to_do = self._extract_things_to_do(soup)
            
            return {
                'name': name,
                'description': description,
                'attractions': attractions,
                'best_time_to_visit': best_time,
                'how_to_reach': how_to_reach,
                'things_to_do': things_to_do,
                'source_url': url,
                'scraped_at': datetime.now().isoformat(),
                'category': 'destination'
            }
        except Exception as e:
            print(f"Error processing destination {url}: {e}")
            return None
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('h1') or soup.find('title')
        return title_tag.get_text().strip() if title_tag else ""
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract destination description"""
        # Look for description in common containers
        desc_selectors = [
            '.description',
            '.destination-desc',
            '.intro-text',
            'p:first-of-type',
            '.content p:first-of-type'
        ]
        
        for selector in desc_selectors:
            desc = soup.select_one(selector)
            if desc:
                text = desc.get_text().strip()
                if len(text) > 50:  # Ensure it's a meaningful description
                    return text
                    
        return ""
    
    def _extract_attractions(self, soup: BeautifulSoup) -> List[str]:
        """Extract list of attractions"""
        attractions = []
        
        # Look for attraction lists
        attraction_selectors = [
            '.attractions li',
            '.places-to-visit li',
            '.sights li',
            'ul.bullet-points li'
        ]
        
        for selector in attraction_selectors:
            items = soup.select(selector)
            for item in items:
                text = item.get_text().strip()
                if text and len(text) > 3:
                    attractions.append(text)
                    
        return attractions[:10]  # Limit to top 10
    
    def _extract_best_time(self, soup: BeautifulSoup) -> str:
        """Extract best time to visit information"""
        # Look for best time information
        time_selectors = [
            '.best-time',
            '.season',
            '[class*="time"]',
            '[class*="season"]'
        ]
        
        for selector in time_selectors:
            element = soup.select_one(selector)
            if element:
                text = element.get_text().strip()
                if 'month' in text.lower() or 'season' in text.lower():
                    return text
                    
        return ""
    
    def _extract_how_to_reach(self, soup: BeautifulSoup) -> str:
        """Extract how to reach information"""
        reach_selectors = [
            '.how-to-reach',
            '.reach',
            '.transportation',
            '[class*="reach"]'
        ]
        
        for selector in reach_selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text().strip()
                
        return ""
    
    def _extract_things_to_do(self, soup: BeautifulSoup) -> List[str]:
        """Extract things to do activities"""
        activities = []
        
        activity_selectors = [
            '.activities li',
            '.things-to-do li',
            '.experiences li'
        ]
        
        for selector in activity_selectors:
            items = soup.select(selector)
            for item in items:
                text = item.get_text().strip()
                if text and len(text) > 3:
                    activities.append(text)
                    
        return activities[:8]
    
    def _extract_event_data(self, card) -> Optional[Dict]:
        """Extract event information from card element"""
        try:
            title = card.find('h3') or card.find('h4')
            if not title:
                return None
                
            title_text = title.get_text().strip()
            
            # Look for date and location
            date_elem = card.find(class_='date') or card.find(class_='time')
            location_elem = card.find(class_='location') or card.find(class_='venue')
            
            description = card.find('p') or card.find('div', class_='description')
            
            return {
                'name': title_text,
                'date': date_elem.get_text().strip() if date_elem else "",
                'location': location_elem.get_text().strip() if location_elem else "",
                'description': description.get_text().strip() if description else "",
                'category': 'event',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception:
            return None
    
    def _extract_culture_data(self, section) -> Optional[Dict]:
        """Extract cultural information from section"""
        try:
            title = section.find('h2') or section.find('h3')
            if not title:
                return None
                
            title_text = title.get_text().strip()
            
            # Extract content
            content = section.find('div', class_='content') or section.find('p')
            content_text = content.get_text().strip() if content else ""
            
            # Determine if it's crafts or culture
            category = 'crafts' if 'craft' in title_text.lower() else 'culture'
            
            return {
                'title': title_text,
                'description': content_text,
                'category': category,
                'scraped_at': datetime.now().isoformat()
            }
        except Exception:
            return None
    
    async def _scrape_itinerary_page(self, url: str) -> Optional[Dict]:
        """Scrape itinerary information from a page"""
        soup = await self._get_page_soup(url)
        
        if not soup:
            return None
            
        try:
            title = self._extract_title(soup)
            description = self._extract_description(soup)
            
            # Extract itinerary details
            duration = self._extract_duration(soup)
            destinations = self._extract_itinerary_destinations(soup)
            activities = self._extract_itinerary_activities(soup)
            
            return {
                'title': title,
                'description': description,
                'duration': duration,
                'destinations': destinations,
                'activities': activities,
                'source_url': url,
                'category': 'itinerary',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error processing itinerary {url}: {e}")
            return None
    
    def _extract_duration(self, soup: BeautifulSoup) -> str:
        """Extract itinerary duration"""
        duration_patterns = [
            r'(\d+)\s*days?',
            r'(\d+)\s*nights?',
            r'(\d+)\s*day\s*trip'
        ]
        
        page_text = soup.get_text().lower()
        
        for pattern in duration_patterns:
            match = re.search(pattern, page_text)
            if match:
                return match.group(0)
                
        return ""
    
    def _extract_itinerary_destinations(self, soup: BeautifulSoup) -> List[str]:
        """Extract destinations from itinerary"""
        destinations = []
        
        # Look for place names in itinerary
        place_selectors = [
            '.destination',
            '.place',
            '.location',
            'li:contains("Visit")',
            'li:contains("Explore")'
        ]
        
        for selector in place_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text().strip()
                if text and len(text) > 2:
                    destinations.append(text)
                    
        return destinations[:5]
    
    def _extract_itinerary_activities(self, soup: BeautifulSoup) -> List[str]:
        """Extract activities from itinerary"""
        activities = []
        
        activity_selectors = [
            '.activity',
            '.experience',
            'li:contains("do")',
            'li:contains("activity")'
        ]
        
        for selector in activity_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text().strip()
                if text and len(text) > 3:
                    activities.append(text)
                    
        return activities[:8]
