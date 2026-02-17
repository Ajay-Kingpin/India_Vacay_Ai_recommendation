"""
Pytest Configuration for Phase 1 Tests
"""
import pytest
import asyncio
import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment"""
    # Set environment variables for testing
    os.environ["TESTING"] = "true"
    os.environ["LOG_LEVEL"] = "DEBUG"
    
    yield
    
    # Cleanup
    os.environ.pop("TESTING", None)
    os.environ.pop("LOG_LEVEL", None)


@pytest.fixture
def temp_data_dir(tmp_path):
    """Create temporary data directory for tests"""
    data_dir = tmp_path / "test_data"
    data_dir.mkdir(exist_ok=True)
    return data_dir


@pytest.fixture
def mock_model_file(tmp_path):
    """Create a mock model file for testing"""
    model_file = tmp_path / "test_model.ggml"
    model_file.write_text("mock model content for testing")
    return model_file


@pytest.fixture
def mock_index_file(tmp_path):
    """Create a mock FAISS index file for testing"""
    index_file = tmp_path / "test_index.bin"
    index_file.write_bytes(b"mock faiss index content")
    return index_file


# Custom markers for different test categories
def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "unit: Mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: Mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: Mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "llm: Test requires LLM functionality"
    )
    config.addinivalue_line(
        "markers", "vector_db: Test requires vector database"
    )
    config.addinivalue_line(
        "markers", "embeddings: Test requires embedding service"
    )
    config.addinivalue_line(
        "markers", "rag: Test requires RAG pipeline"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on test location"""
    for item in items:
        # Add markers based on file location
        if "unit/" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        elif "integration/" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        
        # Add markers based on test content
        if "llm" in item.name.lower() or "llm_service" in str(item.fspath).lower():
            item.add_marker(pytest.mark.llm)
        
        if "faiss" in item.name.lower() or "vector" in str(item.fspath).lower():
            item.add_marker(pytest.mark.vector_db)
        
        if "embedding" in item.name.lower():
            item.add_marker(pytest.mark.embeddings)
        
        if "rag" in item.name.lower() or "pipeline" in str(item.fspath).lower():
            item.add_marker(pytest.mark.rag)
