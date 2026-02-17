"""
Data Pipeline - Orchestrates data collection, processing, and storage
"""
import asyncio
import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging

from ..scraper.incredible_india_scraper import IncredibleIndiaScraper
from ..scraper.hitchwiki_scraper import HitchwikiScraper
from ..scraper.travel_blog_scraper import TravelBlogScraper
from ..scraper.base_scraper import ScraperManager
from ..processor.text_processor import TextProcessor
from ..storage.data_storage import DataStorage


class DataPipeline:
    """Main data pipeline for collecting and processing travel data"""
    
    def __init__(self, output_dir: str = "data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.output_dir / "raw").mkdir(exist_ok=True)
        (self.output_dir / "processed").mkdir(exist_ok=True)
        (self.output_dir / "embeddings").mkdir(exist_ok=True)
        
        self.processor = TextProcessor()
        self.storage = DataStorage(str(self.output_dir))
        self.logger = logging.getLogger(__name__)
        
        # Initialize scrapers
        self.scrapers = {
            'incredible_india': IncredibleIndiaScraper(),
            'hitchwiki': HitchwikiScraper(),
            'travel_blogs': TravelBlogScraper()
        }
        
        # Data categories
        self.categories = {
            'destinations': [],
            'offbeat_locations': [],
            'events': [],
            'crafts_culture': [],
            'itineraries': [],
            'safety': [],
            'budget': [],
            'blog_posts': []
        }
    
    async def run_full_pipeline(self, limits: Dict[str, int] = None) -> Dict[str, Any]:
        """Run the complete data pipeline"""
        if limits is None:
            limits = {
                'incredible_india': 50,
                'hitchwiki': 30,
                'travel_blogs': 40
            }
            
        self.logger.info("Starting full data pipeline...")
        
        # Step 1: Scrape data from all sources
        raw_data = await self._scrape_all_sources(limits)
        
        # Step 2: Process and clean data
        processed_data = await self._process_all_data(raw_data)
        
        # Step 3: Categorize data
        categorized_data = self._categorize_data(processed_data)
        
        # Step 4: Store data
        storage_results = await self._store_all_data(categorized_data)
        
        # Step 5: Generate embeddings (placeholder for now)
        embedding_results = await self._generate_embeddings(categorized_data)
        
        # Step 6: Generate reports
        reports = self._generate_reports(categorized_data, storage_results)
        
        results = {
            'raw_data_count': sum(len(data) for data in raw_data.values()),
            'processed_data_count': sum(len(data) for data in processed_data.values()),
            'categorized_data': categorized_data,
            'storage_results': storage_results,
            'embedding_results': embedding_results,
            'reports': reports,
            'completed_at': datetime.now().isoformat()
        }
        
        self.logger.info(f"Pipeline completed. Processed {results['processed_data_count']} items.")
        
        return results
    
    async def _scrape_all_sources(self, limits: Dict[str, int]) -> Dict[str, List[Dict]]:
        """Scrape data from all configured sources"""
        self.logger.info("Starting data scraping...")
        
        raw_data = {}
        
        # Incredible India scraper
        try:
            self.logger.info("Scraping Incredible India...")
            incredible_scraper = self.scrapers['incredible_india']
            
            destinations = await incredible_scraper.scrape_destinations()
            offbeat = await incredible_scraper.scrape_offbeat_locations()
            events = await incredible_scraper.scrape_events()
            crafts = await incredible_scraper.scrape_crafts_culture()
            itineraries = await incredible_scraper.scrape_itineraries()
            
            raw_data['incredible_india'] = {
                'destinations': destinations[:limits.get('incredible_india', 50)],
                'offbeat_locations': offbeat[:limits.get('incredible_india', 50)],
                'events': events[:limits.get('incredible_india', 50)],
                'crafts_culture': crafts[:limits.get('incredible_india', 50)],
                'itineraries': itineraries[:limits.get('incredible_india', 50)]
            }
            
            self.logger.info(f"Incredible India scraped: {sum(len(v) for v in raw_data['incredible_india'].values())} items")
            
        except Exception as e:
            self.logger.error(f"Error scraping Incredible India: {e}")
            raw_data['incredible_india'] = {'destinations': [], 'offbeat_locations': [], 'events': [], 'crafts_culture': [], 'itineraries': []}
        
        # Hitchwiki scraper
        try:
            self.logger.info("Scraping Hitchwiki...")
            hitchwiki_scraper = self.scrapers['hitchwiki']
            
            safety_info = await hitchwiki_scraper.scrape_india_safety_info()
            rules = await hitchwiki_scraper.scrape_hitchhiking_rules()
            transport = await hitchwiki_scraper.scrape_transportation_info()
            
            raw_data['hitchwiki'] = {
                'safety': safety_info[:limits.get('hitchwiki', 30)],
                'rules': rules[:limits.get('hitchwiki', 30)],
                'transportation': transport[:limits.get('hitchwiki', 30)]
            }
            
            self.logger.info(f"Hitchwiki scraped: {sum(len(v) for v in raw_data['hitchwiki'].values())} items")
            
        except Exception as e:
            self.logger.error(f"Error scraping Hitchwiki: {e}")
            raw_data['hitchwiki'] = {'safety': [], 'rules': [], 'transportation': []}
        
        # Travel blog scraper
        try:
            self.logger.info("Scraping travel blogs...")
            blog_scraper = self.scrapers['travel_blogs']
            
            blog_posts = await blog_scraper.scrape_all_sources()
            
            raw_data['travel_blogs'] = {
                'blog_posts': blog_posts[:limits.get('travel_blogs', 40)]
            }
            
            self.logger.info(f"Travel blogs scraped: {len(raw_data['travel_blogs']['blog_posts'])} items")
            
        except Exception as e:
            self.logger.error(f"Error scraping travel blogs: {e}")
            raw_data['travel_blogs'] = {'blog_posts': []}
        
        # Save raw data
        await self._save_raw_data(raw_data)
        
        return raw_data
    
    async def _process_all_data(self, raw_data: Dict[str, List[Dict]]) -> Dict[str, List[Dict]]:
        """Process and clean all scraped data"""
        self.logger.info("Starting data processing...")
        
        processed_data = {}
        
        for source, data_dict in raw_data.items():
            processed_data[source] = {}
            
            for category, items in data_dict.items():
                processed_items = []
                
                for item in items:
                    try:
                        # Process based on category
                        if category in ['destinations', 'offbeat_locations']:
                            processed_item = self.processor.process_destination_data(item)
                        elif category in ['safety', 'rules', 'transportation']:
                            processed_item = self.processor.process_safety_data(item)
                        elif category in ['events', 'crafts_culture']:
                            processed_item = self.processor.process_destination_data(item)
                        elif category == 'itineraries':
                            processed_item = self.processor.process_itinerary_data(item)
                        elif category == 'blog_posts':
                            processed_item = self.processor.process_destination_data(item)
                        else:
                            processed_item = item
                            
                        # Add processing metadata
                        processed_item['processed_at'] = datetime.now().isoformat()
                        processed_item['source'] = source
                        processed_items.append(processed_item)
                        
                    except Exception as e:
                        self.logger.error(f"Error processing item: {e}")
                        continue
                
                processed_data[source][category] = processed_items
                self.logger.info(f"Processed {len(processed_items)} items for {source}.{category}")
        
        # Save processed data
        await self._save_processed_data(processed_data)
        
        return processed_data
    
    def _categorize_data(self, processed_data: Dict[str, List[Dict]]) -> Dict[str, List[Dict]]:
        """Categorize all data by type"""
        self.logger.info("Categorizing data...")
        
        categorized = {
            'destinations': [],
            'offbeat_locations': [],
            'events': [],
            'crafts_culture': [],
            'itineraries': [],
            'safety': [],
            'budget': [],
            'blog_posts': []
        }
        
        for source, data_dict in processed_data.items():
            for category, items in data_dict.items():
                if category in categorized:
                    categorized[category].extend(items)
                else:
                    # Try to determine category from item data
                    for item in items:
                        item_category = item.get('category', 'unknown')
                        if item_category in categorized:
                            categorized[item_category].append(item)
                        else:
                            categorized['blog_posts'].append(item)  # Default
        
        # Remove duplicates based on source_url or id
        for category in categorized:
            categorized[category] = self._remove_duplicates(categorized[category])
            
        self.logger.info(f"Categorized data: {sum(len(v) for v in categorized.values())} total items")
        
        return categorized
    
    def _remove_duplicates(self, items: List[Dict]) -> List[Dict]:
        """Remove duplicate items based on source_url or id"""
        seen = set()
        unique_items = []
        
        for item in items:
            key = item.get('source_url') or item.get('id') or str(hash(str(item)))
            if key not in seen:
                seen.add(key)
                unique_items.append(item)
                
        return unique_items
    
    async def _store_all_data(self, categorized_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Store all categorized data"""
        self.logger.info("Storing data...")
        
        storage_results = {}
        
        for category, items in categorized_data.items():
            try:
                # Store to database
                stored_count = await self.storage.store_data(category, items)
                
                # Store to JSON files as backup
                json_file = self.output_dir / "processed" / f"{category}.json"
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(items, f, indent=2, ensure_ascii=False)
                
                storage_results[category] = {
                    'stored_count': stored_count,
                    'json_file': str(json_file),
                    'items_count': len(items)
                }
                
                self.logger.info(f"Stored {len(items)} items for category: {category}")
                
            except Exception as e:
                self.logger.error(f"Error storing category {category}: {e}")
                storage_results[category] = {'error': str(e)}
        
        return storage_results
    
    async def _generate_embeddings(self, categorized_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Generate embeddings for all text data"""
        self.logger.info("Generating embeddings...")
        
        embedding_results = {}
        
        for category, items in categorized_data.items():
            try:
                # Extract text content for embedding
                texts = []
                
                for item in items:
                    # Combine relevant text fields
                    text_parts = []
                    
                    for field in ['description', 'content', 'overview', 'title']:
                        if field in item and item[field]:
                            text_parts.append(str(item[field]))
                    
                    if text_parts:
                        texts.append(' '.join(text_parts))
                
                # Generate embeddings (placeholder for actual embedding generation)
                embeddings_data = {
                    'category': category,
                    'texts_count': len(texts),
                    'embeddings_generated': False,  # Will be true when actual embedding is implemented
                    'embedding_model': 'sentence-transformers',
                    'generated_at': datetime.now().isoformat()
                }
                
                embedding_results[category] = embeddings_data
                
                # Save embedding metadata
                embedding_file = self.output_dir / "embeddings" / f"{category}_metadata.json"
                with open(embedding_file, 'w', encoding='utf-8') as f:
                    json.dump(embeddings_data, f, indent=2)
                
                self.logger.info(f"Prepared {len(texts)} texts for embedding in category: {category}")
                
            except Exception as e:
                self.logger.error(f"Error generating embeddings for {category}: {e}")
                embedding_results[category] = {'error': str(e)}
        
        return embedding_results
    
    def _generate_reports(self, categorized_data: Dict[str, List[Dict]], storage_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive reports"""
        self.logger.info("Generating reports...")
        
        reports = {
            'summary': self._generate_summary_report(categorized_data),
            'storage': storage_results,
            'quality': self._generate_quality_report(categorized_data),
            'statistics': self._generate_statistics_report(categorized_data)
        }
        
        # Save reports
        report_file = self.output_dir / "pipeline_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(reports, f, indent=2, ensure_ascii=False)
        
        return reports
    
    def _generate_summary_report(self, categorized_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Generate summary report"""
        summary = {
            'total_items': sum(len(items) for items in categorized_data.values()),
            'categories': {},
            'sources': set(),
            'date_range': {
                'earliest': None,
                'latest': None
            }
        }
        
        for category, items in categorized_data.items():
            category_info = {
                'count': len(items),
                'sources': set(),
                'avg_description_length': 0
            }
            
            total_length = 0
            valid_descriptions = 0
            
            for item in items:
                # Track sources
                source = item.get('source', 'unknown')
                summary['sources'].add(source)
                category_info['sources'].add(source)
                
                # Track description lengths
                description = item.get('description', '') or item.get('content', '')
                if description:
                    total_length += len(description)
                    valid_descriptions += 1
                
                # Track dates
                scraped_at = item.get('scraped_at')
                if scraped_at:
                    if not summary['date_range']['earliest'] or scraped_at < summary['date_range']['earliest']:
                        summary['date_range']['earliest'] = scraped_at
                    if not summary['date_range']['latest'] or scraped_at > summary['date_range']['latest']:
                        summary['date_range']['latest'] = scraped_at
            
            if valid_descriptions > 0:
                category_info['avg_description_length'] = total_length // valid_descriptions
            
            category_info['sources'] = list(category_info['sources'])
            summary['categories'][category] = category_info
        
        summary['sources'] = list(summary['sources'])
        
        return summary
    
    def _generate_quality_report(self, categorized_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Generate data quality report"""
        quality_report = {
            'categories': {}
        }
        
        for category, items in categorized_data.items():
            quality_metrics = {
                'items_with_description': 0,
                'items_with_locations': 0,
                'items_with_activities': 0,
                'items_with_sentiment': 0,
                'avg_sentiment_score': 0,
                'high_quality_items': 0
            }
            
            total_sentiment = 0
            sentiment_count = 0
            
            for item in items:
                # Check for description
                if item.get('description') or item.get('content'):
                    quality_metrics['items_with_description'] += 1
                
                # Check for extracted locations
                if item.get('extracted_locations'):
                    quality_metrics['items_with_locations'] += 1
                
                # Check for activities
                if item.get('activity_types'):
                    quality_metrics['items_with_activities'] += 1
                
                # Check sentiment
                sentiment = item.get('sentiment')
                if sentiment:
                    quality_metrics['items_with_sentiment'] += 1
                    total_sentiment += sentiment.get('score', 0)
                    sentiment_count += 1
                
                # High quality criteria
                if (item.get('description') and len(item['description']) > 100 and
                    item.get('extracted_locations') and item.get('activity_types')):
                    quality_metrics['high_quality_items'] += 1
            
            # Calculate averages
            if sentiment_count > 0:
                quality_metrics['avg_sentiment_score'] = total_sentiment / sentiment_count
            
            # Calculate percentages
            total_items = len(items)
            if total_items > 0:
                for key in ['items_with_description', 'items_with_locations', 'items_with_activities', 
                           'items_with_sentiment', 'high_quality_items']:
                    quality_metrics[f'{key}_percentage'] = (quality_metrics[key] / total_items) * 100
            
            quality_report['categories'][category] = quality_metrics
        
        return quality_report
    
    def _generate_statistics_report(self, categorized_data: Dict[str, List[Dict]]) -> Dict[str, Any]:
        """Generate statistics report"""
        stats = {
            'total_destinations': len(categorized_data.get('destinations', [])),
            'total_offbeat_locations': len(categorized_data.get('offbeat_locations', [])),
            'total_events': len(categorized_data.get('events', [])),
            'total_crafts_culture': len(categorized_data.get('crafts_culture', [])),
            'total_itineraries': len(categorized_data.get('itineraries', [])),
            'total_safety_info': len(categorized_data.get('safety', [])),
            'total_budget_info': len(categorized_data.get('budget', [])),
            'total_blog_posts': len(categorized_data.get('blog_posts', [])),
            'unique_sources': len(set(item.get('source', 'unknown') for items in categorized_data.values() for item in items)),
            'items_with_risk_info': sum(1 for item in categorized_data.get('safety', []) if item.get('risk_level', 0) > 0),
            'items_with_currency_info': sum(1 for items in categorized_data.values() for item in items if item.get('currency_info'))
        }
        
        return stats
    
    async def _save_raw_data(self, raw_data: Dict[str, List[Dict]]):
        """Save raw data to files"""
        raw_dir = self.output_dir / "raw"
        
        for source, data_dict in raw_data.items():
            source_dir = raw_dir / source
            source_dir.mkdir(exist_ok=True)
            
            for category, items in data_dict.items():
                file_path = source_dir / f"{category}.json"
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(items, f, indent=2, ensure_ascii=False)
    
    async def _save_processed_data(self, processed_data: Dict[str, List[Dict]]):
        """Save processed data to files"""
        processed_dir = self.output_dir / "processed"
        
        for source, data_dict in processed_data.items():
            source_dir = processed_dir / source
            source_dir.mkdir(exist_ok=True)
            
            for category, items in data_dict.items():
                file_path = source_dir / f"{category}.json"
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(items, f, indent=2, ensure_ascii=False)


# Main execution function
async def main():
    """Main function to run the data pipeline"""
    pipeline = DataPipeline()
    
    # Run pipeline with limits
    limits = {
        'incredible_india': 30,
        'hitchwiki': 20,
        'travel_blogs': 25
    }
    
    results = await pipeline.run_full_pipeline(limits)
    
    print(f"Pipeline completed successfully!")
    print(f"Total items processed: {results['processed_data_count']}")
    print(f"Categories processed: {list(results['categorized_data'].keys())}")
    
    return results


if __name__ == "__main__":
    asyncio.run(main())
