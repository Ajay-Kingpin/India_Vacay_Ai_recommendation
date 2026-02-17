"""
Main script to run the data pipeline for Wandering Wheels India
"""
import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.data.pipeline.data_pipeline import DataPipeline
import logging


def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('data_pipeline.log'),
            logging.StreamHandler()
        ]
    )


async def run_pipeline(limits=None):
    """Run the data pipeline with specified limits"""
    if limits is None:
        limits = {
            'incredible_india': 30,  # Number of items to scrape from each category
            'hitchwiki': 20,
            'travel_blogs': 25
        }
    
    # Initialize pipeline
    pipeline = DataPipeline()
    
    print("🚀 Starting Wandering Wheels India Data Pipeline...")
    print(f"📊 Limits: {limits}")
    print("=" * 60)
    
    try:
        # Run the complete pipeline
        results = await pipeline.run_full_pipeline(limits)
        
        # Print results
        print("\n✅ Pipeline completed successfully!")
        print("=" * 60)
        
        print(f"📈 Summary:")
        print(f"   Raw items scraped: {results['raw_data_count']}")
        print(f"   Items processed: {results['processed_data_count']}")
        print(f"   Categories: {list(results['categorized_data'].keys())}")
        
        print(f"\n📊 Category Breakdown:")
        for category, items in results['categorized_data'].items():
            print(f"   {category}: {len(items)} items")
        
        print(f"\n💾 Storage Results:")
        for category, storage_info in results['storage_results'].items():
            if 'error' not in storage_info:
                print(f"   {category}: {storage_info['stored_count']} stored")
            else:
                print(f"   {category}: ❌ {storage_info['error']}")
        
        print(f"\n📋 Quality Report:")
        quality = results['reports']['quality']
        for category, metrics in quality.get('categories', {}).items():
            high_quality_pct = metrics.get('high_quality_items_percentage', 0)
            print(f"   {category}: {high_quality_pct:.1f}% high quality")
        
        print(f"\n📈 Statistics:")
        stats = results['reports']['statistics']
        print(f"   Total destinations: {stats.get('total_destinations', 0)}")
        print(f"   Offbeat locations: {stats.get('total_offbeat_locations', 0)}")
        print(f"   Safety info items: {stats.get('total_safety_info', 0)}")
        print(f"   Budget info items: {stats.get('total_budget_info', 0)}")
        print(f"   Events: {stats.get('total_events', 0)}")
        print(f"   Itineraries: {stats.get('total_itineraries', 0)}")
        
        print(f"\n🎯 Key Metrics:")
        summary = results['reports']['summary']
        print(f"   Unique sources: {len(summary.get('sources', []))}")
        print(f"   Avg description length: {summary.get('categories', {}).get('destinations', {}).get('avg_description_length', 0)} chars")
        
        print(f"\n📁 Output Files:")
        print(f"   Raw data: ./data/raw/")
        print(f"   Processed data: ./data/processed/")
        print(f"   Embeddings: ./data/embeddings/")
        print(f"   Database: ./data/wandering_wheels.db")
        print(f"   Report: ./data/pipeline_report.json")
        
        return results
        
    except Exception as e:
        print(f"❌ Pipeline failed: {e}")
        logging.error(f"Pipeline failed: {e}", exc_info=True)
        raise


async def run_specific_scraper(scraper_name, limit=50):
    """Run a specific scraper"""
    print(f"🔍 Running {scraper_name} scraper...")
    
    if scraper_name == 'incredible_india':
        from app.data.scraper.incredible_india_scraper import IncredibleIndiaScraper
        scraper = IncredibleIndiaScraper()
        
        destinations = await scraper.scrape_destinations()
        offbeat = await scraper.scrape_offbeat_locations()
        events = await scraper.scrape_events()
        crafts = await scraper.scrape_crafts_culture()
        itineraries = await scraper.scrape_itineraries()
        
        print(f"✅ Incredible India Results:")
        print(f"   Destinations: {len(destinations)}")
        print(f"   Offbeat locations: {len(offbeat)}")
        print(f"   Events: {len(events)}")
        print(f"   Crafts & Culture: {len(crafts)}")
        print(f"   Itineraries: {len(itineraries)}")
        
    elif scraper_name == 'hitchwiki':
        from app.data.scraper.hitchwiki_scraper import HitchwikiScraper
        scraper = HitchwikiScraper()
        
        safety = await scraper.scrape_india_safety_info()
        rules = await scraper.scrape_hitchhiking_rules()
        transport = await scraper.scrape_transportation_info()
        
        print(f"✅ Hitchwiki Results:")
        print(f"   Safety info: {len(safety)}")
        print(f"   Rules: {len(rules)}")
        print(f"   Transport info: {len(transport)}")
        
    elif scraper_name == 'travel_blogs':
        from app.data.scraper.travel_blog_scraper import TravelBlogScraper
        scraper = TravelBlogScraper()
        
        blogs = await scraper.scrape_all_sources()
        
        print(f"✅ Travel Blogs Results:")
        print(f"   Blog posts: {len(blogs)}")
        
    else:
        print(f"❌ Unknown scraper: {scraper_name}")
        print(f"Available scrapers: incredible_india, hitchwiki, travel_blogs")


def print_help():
    """Print help information"""
    print("Wandering Wheels India Data Pipeline")
    print("=" * 40)
    print()
    print("Usage:")
    print("  python run_data_pipeline.py                    # Run full pipeline")
    print("  python run_data_pipeline.py --scraper <name>  # Run specific scraper")
    print("  python run_data_pipeline.py --help              # Show this help")
    print()
    print("Available scrapers:")
    print("  incredible_india  - Scrape incredibleindia.gov.in")
    print("  hitchwiki        - Scrape hitchwiki.org")
    print("  travel_blogs     - Scrape various travel blogs")
    print()
    print("Examples:")
    print("  python run_data_pipeline.py")
    print("  python run_data_pipeline.py --scraper incredible_india")
    print("  python run_data_pipeline.py --scraper hitchwiki")


async def main():
    """Main function"""
    setup_logging()
    
    # Parse command line arguments
    args = sys.argv[1:]
    
    if not args:
        # Run full pipeline
        await run_pipeline()
    elif args[0] == '--help':
        print_help()
    elif args[0] == '--scraper' and len(args) > 1:
        scraper_name = args[1]
        await run_specific_scraper(scraper_name)
    else:
        print("❌ Invalid arguments. Use --help for usage information.")
        print_help()


if __name__ == "__main__":
    asyncio.run(main())
