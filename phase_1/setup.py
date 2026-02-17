"""
Setup script for Phase 1: Foundation - Offline LLM + RAG
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="wandering-wheels-phase1",
    version="1.0.0",
    author="Wandering Wheels Team",
    author_email="team@wanderingwheels.in",
    description="Phase 1: Offline LLM + RAG Foundation for Wandering Wheels India",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/wandering-wheels/india-vacay-ai-recommendation",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.19.0",
            "pytest-cov>=3.0.0",
            "pytest-mock>=3.8.0",
            "pytest-benchmark>=3.4.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.961",
            "pre-commit>=2.20.0",
        ],
        "mobile": [
            # Flutter dependencies are handled separately via pubspec.yaml
        ],
    },
    entry_points={
        "console_scripts": [
            "wandering-wheels-phase1=src.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.json", "*.yaml", "*.yml", "*.txt", "*.md"],
    },
    zip_safe=False,
)
