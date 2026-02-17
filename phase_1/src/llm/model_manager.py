"""
Model Manager - Handles model loading, caching, and optimization
"""
import os
import hashlib
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging
import psutil
import shutil

from ..utils.file_utils import FileUtils
from ..utils.compression import CompressionUtils


class ModelManager:
    """Manages LLM models with caching and optimization"""
    
    def __init__(self, models_dir: Optional[str] = None):
        self.models_dir = Path(models_dir or "models")
        self.models_dir.mkdir(exist_ok=True)
        
        # Cache directory
        self.cache_dir = self.models_dir / "cache"
        self.cache_dir.mkdir(exist_ok=True)
        
        # Metadata file
        self.metadata_file = self.models_dir / "models.json"
        
        self.logger = logging.getLogger(__name__)
        
        # Load model metadata
        self.models_metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load model metadata from file"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading metadata: {e}")
        
        return {
            'models': {},
            'last_updated': None,
            'version': '1.0'
        }
    
    def _save_metadata(self):
        """Save model metadata to file"""
        try:
            self.models_metadata['last_updated'] = FileUtils.get_timestamp()
            with open(self.metadata_file, 'w') as f:
                json.dump(self.models_metadata, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving metadata: {e}")
    
    def register_model(self, model_name: str, model_path: str, 
                      metadata: Dict[str, Any]) -> bool:
        """Register a new model"""
        try:
            model_info = {
                'name': model_name,
                'path': str(model_path),
                'size_mb': self._get_file_size_mb(model_path),
                'hash': self._calculate_file_hash(model_path),
                'registered_at': FileUtils.get_timestamp(),
                **metadata
            }
            
            self.models_metadata['models'][model_name] = model_info
            self._save_metadata()
            
            self.logger.info(f"Model registered: {model_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error registering model {model_name}: {e}")
            return False
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get model information"""
        return self.models_metadata['models'].get(model_name)
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all registered models"""
        return list(self.models_metadata['models'].values())
    
    def verify_model(self, model_name: str) -> bool:
        """Verify model integrity"""
        model_info = self.get_model_info(model_name)
        if not model_info:
            return False
        
        try:
            # Check if file exists
            model_path = Path(model_info['path'])
            if not model_path.exists():
                self.logger.error(f"Model file not found: {model_path}")
                return False
            
            # Verify file hash
            current_hash = self._calculate_file_hash(str(model_path))
            if current_hash != model_info['hash']:
                self.logger.error(f"Model hash mismatch for {model_name}")
                return False
            
            # Verify file size
            current_size = self._get_file_size_mb(str(model_path))
            if abs(current_size - model_info['size_mb']) > 1.0:  # 1MB tolerance
                self.logger.error(f"Model size mismatch for {model_name}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error verifying model {model_name}: {e}")
            return False
    
    def optimize_model(self, model_name: str, target_size_mb: Optional[int] = None) -> bool:
        """Optimize model for mobile deployment"""
        model_info = self.get_model_info(model_name)
        if not model_info:
            return False
        
        try:
            model_path = Path(model_info['path'])
            
            # Check if already optimized
            if model_info.get('optimized', False):
                self.logger.info(f"Model {model_name} already optimized")
                return True
            
            # Create optimized version
            optimized_path = self._create_optimized_model(model_path, target_size_mb)
            
            if optimized_path:
                # Update metadata
                model_info['optimized_path'] = str(optimized_path)
                model_info['optimized'] = True
                model_info['optimized_size_mb'] = self._get_file_size_mb(str(optimized_path))
                model_info['optimized_at'] = FileUtils.get_timestamp()
                
                self.models_metadata['models'][model_name] = model_info
                self._save_metadata()
                
                self.logger.info(f"Model optimized: {model_name}")
                return True
            
        except Exception as e:
            self.logger.error(f"Error optimizing model {model_name}: {e}")
        
        return False
    
    def _create_optimized_model(self, model_path: Path, target_size_mb: Optional[int]) -> Optional[Path]:
        """Create optimized version of model"""
        try:
            # For now, just copy the model (actual quantization would be done offline)
            optimized_path = self.cache_dir / f"{model_path.stem}_optimized.ggml"
            
            # Copy with progress tracking
            shutil.copy2(model_path, optimized_path)
            
            # If target size specified, apply compression
            if target_size_mb:
                current_size = self._get_file_size_mb(str(optimized_path))
                if current_size > target_size_mb:
                    # Apply compression (placeholder for actual quantization)
                    CompressionUtils.compress_file(optimized_path, target_size_mb)
            
            return optimized_path
            
        except Exception as e:
            self.logger.error(f"Error creating optimized model: {e}")
            return None
    
    def cache_model(self, model_name: str) -> bool:
        """Cache model for faster loading"""
        model_info = self.get_model_info(model_name)
        if not model_info:
            return False
        
        try:
            model_path = Path(model_info['path'])
            cache_path = self.cache_dir / f"{model_name}_cache.ggml"
            
            # Copy to cache
            shutil.copy2(model_path, cache_path)
            
            # Update metadata
            model_info['cached'] = True
            model_info['cache_path'] = str(cache_path)
            model_info['cached_at'] = FileUtils.get_timestamp()
            
            self.models_metadata['models'][model_name] = model_info
            self._save_metadata()
            
            self.logger.info(f"Model cached: {model_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error caching model {model_name}: {e}")
            return False
    
    def get_cached_model_path(self, model_name: str) -> Optional[str]:
        """Get cached model path"""
        model_info = self.get_model_info(model_name)
        if model_info and model_info.get('cached'):
            return model_info.get('cache_path')
        return None
    
    def cleanup_cache(self) -> int:
        """Clean up model cache"""
        cleaned_count = 0
        
        try:
            for cache_file in self.cache_dir.glob("*_cache.ggml"):
                cache_file.unlink()
                cleaned_count += 1
            
            # Update metadata
            for model_name, model_info in self.models_metadata['models'].items():
                if model_info.get('cached'):
                    model_info['cached'] = False
                    model_info.pop('cache_path', None)
                    model_info.pop('cached_at', None)
            
            self._save_metadata()
            
            self.logger.info(f"Cleaned up {cleaned_count} cached models")
            
        except Exception as e:
            self.logger.error(f"Error cleaning up cache: {e}")
        
        return cleaned_count
    
    def get_memory_requirements(self, model_name: str) -> Dict[str, float]:
        """Estimate memory requirements for model"""
        model_info = self.get_model_info(model_name)
        if not model_info:
            return {}
        
        # Base memory estimation (rough calculation)
        model_size_mb = model_info.get('size_mb', 0)
        
        # Estimate additional memory for inference
        # Typically 2-3x model size for activations and intermediate states
        inference_memory_mb = model_size_mb * 2.5
        
        # Add buffer for system overhead
        buffer_mb = 100
        
        total_memory_mb = model_size_mb + inference_memory_mb + buffer_mb
        
        return {
            'model_size_mb': model_size_mb,
            'inference_memory_mb': inference_memory_mb,
            'buffer_mb': buffer_mb,
            'total_memory_mb': total_memory_mb,
            'recommended_ram_mb': total_memory_mb + 512  # Extra buffer
        }
    
    def check_system_compatibility(self, model_name: str) -> Dict[str, Any]:
        """Check if system can handle the model"""
        memory_requirements = self.get_memory_requirements(model_name)
        
        # Get system info
        available_memory_mb = psutil.virtual_memory().available / 1024 / 1024
        total_memory_mb = psutil.virtual_memory().total / 1024 / 1024
        
        compatibility = {
            'compatible': False,
            'available_memory_mb': available_memory_mb,
            'required_memory_mb': memory_requirements.get('total_memory_mb', 0),
            'memory_sufficient': available_memory_mb >= memory_requirements.get('total_memory_mb', 0),
            'recommendations': []
        }
        
        # Check memory
        if not compatibility['memory_sufficient']:
            compatibility['recommendations'].append(
                f"Insufficient memory. Need {memory_requirements.get('total_memory_mb', 0):.0f}MB, have {available_memory_mb:.0f}MB"
            )
        
        # Check storage space
        model_size_mb = memory_requirements.get('model_size_mb', 0)
        storage_info = shutil.disk_usage(self.models_dir)
        available_storage_mb = storage_info.free / 1024 / 1024
        
        if available_storage_mb < model_size_mb * 2:  # Need space for model + cache
            compatibility['recommendations'].append(
                f"Insufficient storage. Need {model_size_mb * 2:.0f}MB, have {available_storage_mb:.0f}MB"
            )
        
        compatibility['compatible'] = len(compatibility['recommendations']) == 0
        
        return compatibility
    
    def _get_file_size_mb(self, file_path: str) -> float:
        """Get file size in MB"""
        try:
            return os.path.getsize(file_path) / 1024 / 1024
        except:
            return 0.0
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of file"""
        try:
            hash_sha256 = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except:
            return ""
    
    def get_model_stats(self) -> Dict[str, Any]:
        """Get overall model statistics"""
        models = self.models_metadata['models']
        
        total_size_mb = sum(info.get('size_mb', 0) for info in models.values())
        optimized_size_mb = sum(info.get('optimized_size_mb', 0) for info in models.values() if info.get('optimized'))
        
        return {
            'total_models': len(models),
            'total_size_mb': total_size_mb,
            'optimized_models': sum(1 for info in models.values() if info.get('optimized')),
            'optimized_size_mb': optimized_size_mb,
            'cached_models': sum(1 for info in models.values() if info.get('cached')),
            'cache_size_mb': sum(self._get_file_size_mb(info['cache_path']) for info in models.values() if info.get('cached') and os.path.exists(info.get('cache_path', ''))),
            'last_updated': self.models_metadata.get('last_updated')
        }
