#!/usr/bin/env python3
"""
Web Scraper for Phase 5
Scrapes external websites for real-time travel data
"""

import asyncio
import aiohttp
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin, urlparse
import json

class WebScraper:
    """Web scraper for travel information"""
    
    def __init__(self):
        self.session = None
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        self.timeout = 10
        
        # Travel websites for scraping
        self.travel_sources = {
            "tripadvisor": {
                "base_url": "https://www.tripadvisor.in",
                "search_url": "https://www.tripadvisor.in/Search?q={query}"
            },
            "makemytrip": {
                "base_url": "https://www.makemytrip.com",
                "search_url": "https://www.makemytrip.com/search?q={query}"
            },
            "irctc": {
                "base_url": "https://www.irctc.co.in",
                "search_url": "https://www.irctc.co.in/nget/train-search"
            },
            "goa_tourism": {
                "base_url": "https://www.goatourism.gov.in",
                "search_url": "https://www.goatourism.gov.in/"
            },
            "india_tourism": {
                "base_url": "https://www.incredibleindia.org",
                "search_url": "https://www.incredibleindia.org/content/search?q={query}"
            }
        }
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout),
            headers={"User-Agent": self.user_agent}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_travel_info(self, query: str, location: str = None, budget: str = None, duration: str = None) -> Dict[str, Any]:
        """Search for travel information from multiple sources"""
        results = {
            "destinations": [],
            "transportation": [],
            "accommodation": [],
            "activities": [],
            "budget_info": [],
            "itinerary_suggestions": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Build search query
        search_query = self._build_search_query(query, location, budget, duration)
        
        # Scrape multiple sources
        tasks = []
        for source_name, source_config in self.travel_sources.items():
            task = self._scrape_source(source_name, source_config, search_query)
            tasks.append(task)
        
        # Execute all scraping tasks
        try:
            scraped_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for i, result in enumerate(scraped_results):
                source_name = list(self.travel_sources.keys())[i]
                if isinstance(result, Exception):
                    print(f"Error scraping {source_name}: {result}")
                elif isinstance(result, dict):
                    self._merge_results(results, result)
                else:
                    print(f"Unexpected result from {source_name}: {type(result)}")
                    
        except Exception as e:
            print(f"Error in travel search: {e}")
        
        return results
    
    def _build_search_query(self, query: str, location: str = None, budget: str = None, duration: str = None) -> str:
        """Build optimized search query"""
        query_parts = [query]
        
        if location:
            query_parts.append(location)
        if budget:
            query_parts.append(f"budget {budget}")
        if duration:
            query_parts.append(f"{duration} days")
        
        return " ".join(query_parts)
    
    async def _scrape_source(self, source_name: str, source_config: Dict[str, str], query: str) -> Dict[str, Any]:
        """Scrape a specific travel source"""
        try:
            search_url = source_config["search_url"].format(query=query.replace(" ", "+"))
            
            async with self.session.get(search_url) as response:
                if response.status == 200:
                    content = await response.text()
                    return self._parse_content(source_name, content, query)
                else:
                    print(f"HTTP {response.status} from {source_name}")
                    return {}
                    
        except Exception as e:
            print(f"Error scraping {source_name}: {e}")
            return {}
    
    def _parse_content(self, source_name: str, content: str, query: str) -> Dict[str, Any]:
        """Parse scraped content based on source"""
        if source_name == "tripadvisor":
            return self._parse_tripadvisor(content, query)
        elif source_name == "makemytrip":
            return self._parse_makemytrip(content, query)
        elif source_name == "goa_tourism":
            return self._parse_goa_tourism(content, query)
        elif source_name == "india_tourism":
            return self._parse_india_tourism(content, query)
        else:
            return self._parse_generic(content, query)
    
    def _parse_tripadvisor(self, content: str, query: str) -> Dict[str, Any]:
        """Parse TripAdvisor content"""
        results = {
            "destinations": [],
            "activities": [],
            "accommodation": []
        }
        
        # Extract destinations
        destination_pattern = r'<div[^>]*class="[^"]*listing[^"]*"[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>([^<]+)</a>'
        destinations = re.findall(destination_pattern, content, re.DOTALL | re.IGNORECASE)
        
        for url, name in destinations[:5]:  # Limit to top 5
            if len(name.strip()) > 3:  # Filter out short/invalid names
                results["destinations"].append({
                    "name": name.strip(),
                    "source": "tripadvisor",
                    "url": urljoin("https://www.tripadvisor.in", url) if url else None
                })
        
        # Extract activities
        activity_pattern = r'<div[^>]*class="[^"]*activity[^"]*"[^>]*>([^<]+)</div>'
        activities = re.findall(activity_pattern, content, re.DOTALL | re.IGNORECASE)
        
        for activity in activities[:5]:
            if len(activity.strip()) > 5:
                results["activities"].append({
                    "name": activity.strip(),
                    "source": "tripadvisor"
                })
        
        return results
    
    def _parse_makemytrip(self, content: str, query: str) -> Dict[str, Any]:
        """Parse MakeMyTrip content"""
        results = {
            "transportation": [],
            "accommodation": [],
            "budget_info": []
        }
        
        # Extract flight/train information
        transport_pattern = r'<div[^>]*class="[^"]*flight[^"]*"[^>]*>([^<]+)</div>'
        transports = re.findall(transport_pattern, content, re.DOTALL | re.IGNORECASE)
        
        for transport in transports[:3]:
            if len(transport.strip()) > 5:
                results["transportation"].append({
                    "name": transport.strip(),
                    "source": "makemytrip"
                })
        
        # Extract budget information
        price_pattern = r'₹\s*[\d,]+|\d+\s*rupees|\d+\s*INR'
        prices = re.findall(price_pattern, content)
        
        for price in prices[:5]:
            results["budget_info"].append({
                "price": price.strip(),
                "source": "makemytrip"
            })
        
        return results
    
    def _parse_goa_tourism(self, content: str, query: str) -> Dict[str, Any]:
        """Parse Goa Tourism official website"""
        results = {
            "destinations": [],
            "activities": [],
            "itinerary_suggestions": []
        }
        
        # Extract beaches and attractions
        beach_pattern = r'<h3[^>]*>([^<]*beach[^<]*)</h3>|<h2[^>]*>([^<]*beach[^<]*)</h2>'
        beaches = re.findall(beach_pattern, content, re.IGNORECASE)
        
        for beach_tuple in beaches:
            for beach in beach_tuple:
                if beach and len(beach.strip()) > 3:
                    results["destinations"].append({
                        "name": beach.strip(),
                        "type": "beach",
                        "source": "goa_tourism"
                    })
        
        # Extract activities
        activity_pattern = r'<li[^>]*>([^<]*water[^<]*sports[^<]*)</li>|<li[^>]*>([^<]*adventure[^<]*)</li>'
        activities = re.findall(activity_pattern, content, re.IGNORECASE)
        
        for activity_tuple in activities:
            for activity in activity_tuple:
                if activity and len(activity.strip()) > 3:
                    results["activities"].append({
                        "name": activity.strip(),
                        "source": "goa_tourism"
                    })
        
        return results
    
    def _parse_india_tourism(self, content: str, query: str) -> Dict[str, Any]:
        """Parse Incredible India content"""
        results = {
            "destinations": [],
            "itinerary_suggestions": []
        }
        
        # Extract destinations
        dest_pattern = r'<h2[^>]*>([^<]+)</h2>'
        destinations = re.findall(dest_pattern, content)
        
        for dest in destinations[:5]:
            if len(dest.strip()) > 3 and any(word in dest.lower() for word in ['goa', 'beach', 'tourist']):
                results["destinations"].append({
                    "name": dest.strip(),
                    "source": "india_tourism"
                })
        
        return results
    
    def _parse_generic(self, content: str, query: str) -> Dict[str, Any]:
        """Generic content parsing"""
        results = {
            "destinations": [],
            "activities": [],
            "budget_info": []
        }
        
        # Extract any mentions of places
        place_pattern = r'\b(Goa|Mumbai|Bangalore|Delhi|Kerala|Rajasthan|Agra|Jaipur|Varanasi)\b'
        places = re.findall(place_pattern, content, re.IGNORECASE)
        
        for place in set(places):  # Remove duplicates
            results["destinations"].append({
                "name": place,
                "source": "generic"
            })
        
        # Extract price information
        price_pattern = r'₹\s*[\d,]+|\d+\s*rupees|\d+\s*INR|\$\s*[\d,]+'
        prices = re.findall(price_pattern, content)
        
        for price in prices[:3]:
            results["budget_info"].append({
                "price": price.strip(),
                "source": "generic"
            })
        
        return results
    
    def _merge_results(self, main_results: Dict[str, Any], new_results: Dict[str, Any]):
        """Merge scraped results into main results"""
        for key, value in new_results.items():
            if key in main_results and isinstance(value, list):
                main_results[key].extend(value)
            elif key not in main_results:
                main_results[key] = value
    
    async def get_specific_destination_info(self, destination: str, from_location: str = None) -> Dict[str, Any]:
        """Get specific information about a destination"""
        query = f"{destination} travel guide"
        if from_location:
            query += f" from {from_location}"
        
        return await self.search_travel_info(query, destination)
    
    async def get_transportation_options(self, from_location: str, to_location: str, budget: str = None) -> Dict[str, Any]:
        """Get transportation options between two locations"""
        query = f"transport {from_location} to {to_location}"
        if budget:
            query += f" budget {budget}"
        
        return await self.search_travel_info(query, to_location, budget)
    
    async def get_budget_travel_info(self, destination: str, budget: str, duration: str = None) -> Dict[str, Any]:
        """Get budget-specific travel information"""
        query = f"budget travel {destination} {budget}"
        if duration:
            query += f" {duration} days"
        
        return await self.search_travel_info(query, destination, budget, duration)

# Singleton instance
web_scraper = None

def get_web_scraper():
    """Get singleton web scraper instance"""
    global web_scraper
    if web_scraper is None:
        web_scraper = WebScraper()
    return web_scraper
