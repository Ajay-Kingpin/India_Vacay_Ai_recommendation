"""
Compression Utilities - File compression and optimization
"""
import os
import shutil
import gzip
import lzma
from pathlib import Path
from typing import Optional, Union
import logging


class CompressionUtils:
    """Utilities for file compression and optimization"""
    
    @staticmethod
    def compress_file(input_path: Union[str, Path], output_path: Optional[Union[str, Path]] = None,
                     method: str = 'gzip', level: int = 6) -> bool:
        """Compress file using specified method"""
        try:
            input_path = Path(input_path)
            
            if not input_path.exists():
                return False
            
            if output_path is None:
                if method == 'gzip':
                    output_path = input_path.with_suffix(input_path.suffix + '.gz')
                elif method == 'lzma':
                    output_path = input_path.with_suffix(input_path.suffix + '.xz')
                else:
                    output_path = input_path.with_suffix('.compressed')
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Choose compression method
            if method == 'gzip':
                with open(input_path, 'rb') as f_in:
                    with gzip.open(output_path, 'wb', compresslevel=level) as f_out:
                        shutil.copyfileobj(f_in, f_out)
            
            elif method == 'lzma':
                with open(input_path, 'rb') as f_in:
                    with lzma.open(output_path, 'wb', preset=level) as f_out:
                        shutil.copyfileobj(f_in, f_out)
            
            else:
                # Simple copy for other methods
                shutil.copy2(input_path, output_path)
            
            return True
            
        except Exception as e:
            logging.error(f"Error compressing file {input_path}: {e}")
            return False
    
    @staticmethod
    def decompress_file(input_path: Union[str, Path], output_path: Optional[Union[str, Path]] = None) -> bool:
        """Decompress file"""
        try:
            input_path = Path(input_path)
            
            if not input_path.exists():
                return False
            
            # Determine compression method and output path
            if input_path.suffix == '.gz':
                method = 'gzip'
                if output_path is None:
                    output_path = input_path.with_suffix('')
            elif input_path.suffix == '.xz':
                method = 'lzma'
                if output_path is None:
                    output_path = input_path.with_suffix('')
            else:
                logging.error(f"Unknown compression format: {input_path.suffix}")
                return False
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Decompress
            if method == 'gzip':
                with gzip.open(input_path, 'rb') as f_in:
                    with open(output_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            
            elif method == 'lzma':
                with lzma.open(input_path, 'rb') as f_in:
                    with open(output_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            
            return True
            
        except Exception as e:
            logging.error(f"Error decompressing file {input_path}: {e}")
            return False
    
    @staticmethod
    def compress_to_target_size(input_path: Union[str, Path], target_size_mb: float,
                               output_path: Optional[Union[str, Path]] = None) -> bool:
        """Compress file to target size (approximate)"""
        try:
            input_path = Path(input_path)
            
            if not input_path.exists():
                return False
            
            current_size_mb = input_path.stat().st_size / 1024 / 1024
            
            if current_size_mb <= target_size_mb:
                # No compression needed
                if output_path:
                    shutil.copy2(input_path, output_path)
                return True
            
            # Calculate compression ratio needed
            compression_ratio = target_size_mb / current_size_mb
            
            # Choose compression method based on ratio
            if compression_ratio > 0.7:
                # Light compression
                method = 'gzip'
                level = 1
            elif compression_ratio > 0.4:
                # Medium compression
                method = 'gzip'
                level = 6
            else:
                # Heavy compression
                method = 'lzma'
                level = 6
            
            # Compress file
            success = CompressionUtils.compress_file(input_path, output_path, method, level)
            
            if success and output_path:
                # Check if we achieved target size
                compressed_size_mb = Path(output_path).stat().st_size / 1024 / 1024
                
                if compressed_size_mb > target_size_mb:
                    logging.warning(f"Compressed size {compressed_size_mb:.1f}MB still exceeds target {target_size_mb:.1f}MB")
            
            return success
            
        except Exception as e:
            logging.error(f"Error compressing to target size: {e}")
            return False
    
    @staticmethod
    def get_compression_info(file_path: Union[str, Path]) -> dict:
        """Get compression information for file"""
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                return {}
            
            size_mb = file_path.stat().st_size / 1024 / 1024
            
            info = {
                'path': str(file_path),
                'size_mb': size_mb,
                'compressed': False,
                'method': None,
                'original_size_mb': None,
                'compression_ratio': None
            }
            
            # Check if file is compressed
            if file_path.suffix == '.gz':
                info['compressed'] = True
                info['method'] = 'gzip'
                
                # Try to get original size
                try:
                    with gzip.open(file_path, 'rb') as f:
                        # Seek to end to get uncompressed size
                        f.seek(0, 2)
                        original_size = f.tell()
                        info['original_size_mb'] = original_size / 1024 / 1024
                        info['compression_ratio'] = info['original_size_mb'] / size_mb
                except:
                    pass
            
            elif file_path.suffix == '.xz':
                info['compressed'] = True
                info['method'] = 'lzma'
                
                # LZMA doesn't easily provide original size without full decompression
                info['original_size_mb'] = None
                info['compression_ratio'] = None
            
            return info
            
        except Exception as e:
            logging.error(f"Error getting compression info for {file_path}: {e}")
            return {}
    
    @staticmethod
    def optimize_model_file(model_path: Union[str, Path], target_size_mb: float,
                           output_path: Optional[Union[str, Path]] = None) -> bool:
        """Optimize model file for mobile deployment"""
        try:
            model_path = Path(model_path)
            
            if not model_path.exists():
                return False
            
            if output_path is None:
                output_path = model_path.with_name(model_path.stem + '_optimized' + model_path.suffix)
            
            # This is a placeholder for actual model optimization
            # In practice, you would use quantization, pruning, or other techniques
            
            # For now, just compress the file
            success = CompressionUtils.compress_to_target_size(
                model_path, target_size_mb, output_path
            )
            
            if success:
                logging.info(f"Model optimized: {model_path} -> {output_path}")
            
            return success
            
        except Exception as e:
            logging.error(f"Error optimizing model file: {e}")
            return False
