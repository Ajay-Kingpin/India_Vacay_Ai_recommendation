"""
Main entry point for Phase 1: Foundation - Offline LLM + RAG
"""
import asyncio
import logging
import argparse
from pathlib import Path

from llm.llm_service import LLMServiceFactory
from vector_db.faiss_service import FAISSServiceFactory
from embeddings.embedding_service import EmbeddingServiceFactory
from rag.rag_pipeline import RAGPipelineFactory, RAGConfig
from utils.performance_monitor import PerformanceMonitor


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('wandering_wheels_phase1.log'),
            logging.StreamHandler()
        ]
    )


async def run_demo():
    """Run a demonstration of the RAG pipeline"""
    print("🚀 Wandering Wheels India - Phase 1 Demo")
    print("=" * 50)
    
    # Initialize performance monitor
    monitor = PerformanceMonitor()
    
    # Create services
    print("📦 Initializing services...")
    with monitor.measure("service_initialization"):
        llm_service = LLMServiceFactory.create_mock_service()
        vector_db = FAISSServiceFactory.create_mock_service()
        embedding_service = EmbeddingServiceFactory.create_mock_service()
        
        # Initialize services
        await llm_service.initialize()
        await vector_db.initialize()
        await embedding_service.initialize()
    
    print("✅ Services initialized successfully")
    
    # Add sample data to vector database
    print("📚 Adding sample travel data...")
    with monitor.measure("data_loading"):
        sample_data = [
            {
                "content": "Manali is a beautiful hill station in Himachal Pradesh, located at an altitude of 2,050 meters in the Beas River Valley. It is a popular destination for adventure sports, trekking, and nature photography.",
                "metadata": {
                    "name": "Manali",
                    "state": "Himachal Pradesh",
                    "category": "hill_station",
                    "best_time": "March to June, September to December",
                    "activities": ["paragliding", "trekking", "skiing", "photography"]
                }
            },
            {
                "content": "Goa is famous for its pristine beaches, Portuguese heritage, and vibrant nightlife. The best beaches include Palolem, Anjuna, and Baga. Goa is also known for its seafood and water sports.",
                "metadata": {
                    "name": "Goa",
                    "state": "Goa",
                    "category": "beach_destination",
                    "best_time": "November to February",
                    "activities": ["beach_hopping", "water_sports", "nightlife", "seafood"]
                }
            },
            {
                "content": "Jaipur, the Pink City, is the capital of Rajasthan and known for its magnificent forts, palaces, and rich cultural heritage. Major attractions include Amber Fort, City Palace, and Hawa Mahal.",
                "metadata": {
                    "name": "Jaipur",
                    "state": "Rajasthan",
                    "category": "heritage_city",
                    "best_time": "October to March",
                    "activities": ["fort_visiting", "palace_tours", "shopping", "cultural_experiences"]
                }
            },
            {
                "content": "Rishikesh is a spiritual city in Uttarakhand, known as the 'Yoga Capital of the World'. It offers meditation centers, yoga ashrams, and adventure sports like river rafting and bungee jumping.",
                "metadata": {
                    "name": "Rishikesh",
                    "state": "Uttarakhand",
                    "category": "spiritual_destination",
                    "best_time": "September to June",
                    "activities": ["yoga", "meditation", "rafting", "bungee_jumping"]
                }
            },
            {
                "content": "Varanasi, one of the oldest living cities in the world, is a major religious hub for Hindus. The city is famous for its ghats along the Ganges River, ancient temples, and spiritual significance.",
                "metadata": {
                    "name": "Varanasi",
                    "state": "Uttar Pradesh",
                    "category": "religious_destination",
                    "best_time": "October to March",
                    "activities": ["ghat_visiting", "temple_tours", "spiritual_ceremonies", "boat_rides"]
                }
            }
        ]
        
        # Generate embeddings and add to vector database
        import numpy as np
        embeddings = []
        for data in sample_data:
            embedding = await embedding_service.generate_embedding(data["content"])
            embeddings.append(embedding)
        
        embeddings_array = np.array(embeddings)
        metadata_list = [data["metadata"] for data in sample_data]
        
        # Add content to metadata for retrieval
        for i, data in enumerate(sample_data):
            metadata_list[i]["content"] = data["content"]
        
        await vector_db.add_vectors(embeddings_array, metadata_list)
    
    print("✅ Sample data loaded successfully")
    
    # Create RAG pipeline
    print("🔧 Creating RAG pipeline...")
    with monitor.measure("pipeline_creation"):
        config = RAGConfig(
            max_context_items=3,
            max_context_length=1500,
            similarity_threshold=0.3,
            max_tokens=256,
            temperature=0.7
        )
        
        pipeline = RAGPipelineFactory.create_pipeline(
            llm_service, vector_db, embedding_service, config
        )
        await pipeline.initialize()
    
    print("✅ RAG pipeline created successfully")
    
    # Demo queries
    demo_queries = [
        "Tell me about Manali",
        "What are the best beaches in Goa?",
        "What can I do in Jaipur?",
        "Is Rishikesh good for spiritual activities?",
        "What is Varanasi famous for?",
        "Which destination is best for adventure sports?",
        "Compare hill stations and beaches",
        "Plan a 3-day trip to North India"
    ]
    
    print("\n🤖 Processing demo queries...")
    print("-" * 50)
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\n{i}. Query: {query}")
        print("-" * 30)
        
        with monitor.measure(f"query_{i}"):
            result = await pipeline.process_query(query)
        
        print(f"Answer: {result.answer}")
        print(f"Confidence: {result.confidence:.2f}")
        print(f"Response Time: {result.response_time_ms:.1f}ms")
        print(f"Sources Used: {len(result.sources)}")
        
        if result.sources:
            print("Sources:")
            for j, source in enumerate(result.sources[:2], 1):
                name = source.get('name', 'Unknown')
                state = source.get('state', 'Unknown')
                print(f"  {j}. {name}, {state}")
    
    # Performance summary
    print("\n📊 Performance Summary")
    print("=" * 50)
    monitor.print_summary()
    
    # Pipeline statistics
    stats = pipeline.get_stats()
    print(f"\n🔍 Pipeline Statistics:")
    print(f"  Is Initialized: {stats['is_initialized']}")
    print(f"  Max Context Items: {stats['config']['max_context_items']}")
    print(f"  Similarity Threshold: {stats['config']['similarity_threshold']}")
    
    # Service statistics
    llm_stats = llm_service.get_model_info()
    print(f"\n🤖 LLM Service:")
    print(f"  Model Loaded: {llm_stats['is_loaded']}")
    print(f"  Available Memory: {llm_stats['available_memory_mb']:.0f}MB")
    
    vector_stats = vector_db.get_stats()
    print(f"\n📚 Vector Database:")
    print(f"  Total Vectors: {vector_stats['total_vectors']}")
    print(f"  Dimension: {vector_stats['dimension']}")
    
    embedding_stats = embedding_service.get_stats()
    print(f"\n🔢 Embedding Service:")
    print(f"  Cached Embeddings: {embedding_stats['cached_embeddings']}")
    print(f"  Model Name: {embedding_stats['model_name']}")
    
    print("\n✅ Demo completed successfully!")
    print("🎯 Phase 1 Foundation is working as expected!"


async def run_benchmark():
    """Run performance benchmarks"""
    print("🏃‍♂️ Running Performance Benchmarks")
    print("=" * 50)
    
    # Create services
    llm_service = LLMServiceFactory.create_mock_service()
    vector_db = FAISSServiceFactory.create_mock_service()
    embedding_service = EmbeddingServiceFactory.create_mock_service()
    
    await llm_service.initialize()
    await vector_db.initialize()
    await embedding_service.initialize()
    
    # Add sample data
    import numpy as np
    sample_data = [
        "Manali is a hill station in Himachal Pradesh",
        "Goa is famous for its beaches",
        "Jaipur is known as the Pink City",
        "Rishikesh is the Yoga Capital",
        "Varanasi is a spiritual city"
    ]
    
    embeddings = []
    for data in sample_data:
        embedding = await embedding_service.generate_embedding(data)
        embeddings.append(embedding)
    
    embeddings_array = np.array(embeddings)
    metadata_list = [{"content": data, "id": i} for i, data in enumerate(sample_data)]
    
    await vector_db.add_vectors(embeddings_array, metadata_list)
    
    # Create pipeline
    config = RAGConfig(max_context_items=3, max_tokens=128)
    pipeline = RAGPipelineFactory.create_pipeline(
        llm_service, vector_db, embedding_service, config
    )
    await pipeline.initialize()
    
    # Benchmark queries
    test_queries = [
        "Tell me about Manali",
        "What about Goa?",
        "Describe Jaipur",
        "Rishikesh activities",
        "Varanasi significance",
        "Best hill station",
        "Beach destinations",
        "Spiritual places"
    ] * 3  # Repeat for more samples
    
    print(f"📊 Benchmarking {len(test_queries)} queries...")
    
    # Run benchmark
    benchmark_results = await pipeline.benchmark_pipeline(test_queries)
    
    print("\n📈 Benchmark Results:")
    print("-" * 30)
    print(f"Total Queries: {benchmark_results['total_queries']}")
    print(f"Success Rate: {benchmark_results['success_rate']:.2%}")
    print(f"Avg Response Time: {benchmark_results['avg_response_time_ms']:.1f}ms")
    print(f"Min Response Time: {benchmark_results['min_response_time_ms']:.1f}ms")
    print(f"Max Response Time: {benchmark_results['max_response_time_ms']:.1f}ms")
    print(f"Avg Confidence: {benchmark_results['avg_confidence']:.2f}")
    
    # Performance targets
    print("\n🎯 Performance Targets:")
    print("-" * 30)
    targets = {
        "Response Time": "< 2000ms",
        "Success Rate": "> 95%",
        "Confidence": "> 0.7"
    }
    
    for metric, target in targets.items():
        if metric == "Response Time":
            actual = benchmark_results['avg_response_time_ms']
            passed = actual < 2000
        elif metric == "Success Rate":
            actual = benchmark_results['success_rate'] * 100
            passed = actual > 95
        elif metric == "Confidence":
            actual = benchmark_results['avg_confidence']
            passed = actual > 0.7
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{metric}: {target} - {status} (Actual: {actual:.2f})")
    
    print("\n🏁 Benchmark completed!")


async def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Wandering Wheels India - Phase 1")
    parser.add_argument("--mode", choices=["demo", "benchmark"], default="demo",
                       help="Run mode: demo or benchmark")
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       default="INFO", help="Logging level")
    
    args = parser.parse_args()
    
    setup_logging(args.log_level)
    
    try:
        if args.mode == "demo":
            await run_demo()
        elif args.mode == "benchmark":
            await run_benchmark()
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
