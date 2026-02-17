"""
File Utilities - Common file operations
"""
import os
import json
import shutil
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import logging
import time


class FileUtils:
    """Utility functions for file operations"""
    
    @staticmethod
    def ensure_dir(path: Union[str, Path]) -> Path:
        """Ensure directory exists"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def safe_write_json(filepath: Union[str, Path], data: Dict[str, Any], indent: int = 2) -> bool:
        """Safely write JSON to file"""
        try:
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            # Write to temporary file first
            temp_path = filepath.with_suffix('.tmp')
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=False)
            
            # Move temporary file to final location
            temp_path.replace(filepath)
            
            return True
        except Exception as e:
            logging.error(f"Error writing JSON to {filepath}: {e}")
            return False
    
    @staticmethod
    def safe_read_json(filepath: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """Safely read JSON from file"""
        try:
            filepath = Path(filepath)
            if not filepath.exists():
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Error reading JSON from {filepath}: {e}")
            return None
    
    @staticmethod
    def get_file_hash(filepath: Union[str, Path], algorithm: str = 'md5') -> str:
        """Calculate file hash"""
        hash_func = hashlib.new(algorithm)
        
        try:
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_func.update(chunk)
            return hash_func.hexdigest()
        except Exception as e:
            logging.error(f"Error calculating hash for {filepath}: {e}")
            return ""
    
    @staticmethod
    def get_file_size_mb(filepath: Union[str, Path]) -> float:
        """Get file size in MB"""
        try:
            return os.path.getsize(filepath) / 1024 / 1024
        except:
            return 0.0
    
    @staticmethod
    def get_directory_size_mb(directory: Union[str, Path]) -> float:
        """Get directory size in MB"""
        total_size = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
        except Exception as e:
            logging.error(f"Error calculating directory size for {directory}: {e}")
        
        return total_size / 1024 / 1024
    
    @staticmethod
    def copy_file_with_progress(src: Union[str, Path], dst: Union[str, Path], 
                               chunk_size: int = 1024 * 1024) -> bool:
        """Copy file with progress tracking"""
        try:
            src = Path(src)
            dst = Path(dst)
            
            if not src.exists():
                return False
            
            dst.parent.mkdir(parents=True, exist_ok=True)
            
            with open(src, 'rb') as fsrc, open(dst, 'wb') as fdst:
                while True:
                    chunk = fsrc.read(chunk_size)
                    if not chunk:
                        break
                    fdst.write(chunk)
            
            return True
        except Exception as e:
            logging.error(f"Error copying file from {src} to {dst}: {e}")
            return False
    
    @staticmethod
    def backup_file(filepath: Union[str, Path], backup_suffix: str = '.backup') -> bool:
        """Create backup of file"""
        try:
            filepath = Path(filepath)
            if not filepath.exists():
                return False
            
            backup_path = filepath.with_suffix(filepath.suffix + backup_suffix)
            shutil.copy2(filepath, backup_path)
            
            return True
        except Exception as e:
            logging.error(f"Error creating backup of {filepath}: {e}")
            return False
    
    @staticmethod
    def restore_file(backup_path: Union[str, Path], target_path: Union[str, Path]) -> bool:
        """Restore file from backup"""
        try:
            backup_path = Path(backup_path)
            target_path = Path(target_path)
            
            if not backup_path.exists():
                return False
            
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup_path, target_path)
            
            return True
        except Exception as e:
            logging.error(f"Error restoring file from {backup_path} to {target_path}: {e}")
            return False
    
    @staticmethod
    def cleanup_old_files(directory: Union[str, Path], pattern: str = "*", 
                         max_age_days: int = 30, keep_count: int = 10) -> int:
        """Clean up old files in directory"""
        cleaned_count = 0
        current_time = time.time()
        
        try:
            directory = Path(directory)
            if not directory.exists():
                return 0
            
            # Get all matching files
            files = list(directory.glob(pattern))
            
            # Sort by modification time (oldest first)
            files.sort(key=lambda f: f.stat().st_mtime)
            
            # Remove old files
            for file in files:
                file_age_days = (current_time - file.stat().st_mtime) / (24 * 3600)
                
                if file_age_days > max_age_days and len(files) - cleaned_count > keep_count:
                    file.unlink()
                    cleaned_count += 1
            
        except Exception as e:
            logging.error(f"Error cleaning up files in {directory}: {e}")
        
        return cleaned_count
    
    @staticmethod
    def get_timestamp() -> str:
        """Get current timestamp as string"""
        return time.strftime("%Y-%m-%d %H:%M:%S")
    
    @staticmethod
    def get_timestamp_filename() -> str:
        """Get timestamp suitable for filename"""
        return time.strftime("%Y%m%d_%H%M%S")
    
    @staticmethod
    def list_files_by_extension(directory: Union[str, Path], 
                               extensions: List[str]) -> List[Path]:
        """List files by extension"""
        try:
            directory = Path(directory)
            files = []
            
            for ext in extensions:
                if not ext.startswith('.'):
                    ext = '.' + ext
                files.extend(directory.glob(f"*{ext}"))
            
            return files
        except Exception as e:
            logging.error(f"Error listing files in {directory}: {e}")
            return []
    
    @staticmethod
    def find_files_by_name(directory: Union[str, Path], name_pattern: str) -> List[Path]:
        """Find files by name pattern"""
        try:
            directory = Path(directory)
            return list(directory.rglob(name_pattern))
        except Exception as e:
            logging.error(f"Error finding files in {directory}: {e}")
            return []
    
    @staticmethod
    def compress_directory(directory: Union[str, Path], output_path: Union[str, Path]) -> bool:
        """Compress directory to zip file"""
        try:
            import zipfile
            
            directory = Path(directory)
            output_path = Path(output_path)
            
            if not directory.exists():
                return False
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in directory.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(directory)
                        zipf.write(file_path, arcname)
            
            return True
        except Exception as e:
            logging.error(f"Error compressing directory {directory}: {e}")
            return False
    
    @staticmethod
    def extract_archive(archive_path: Union[str, Path], extract_to: Union[str, Path]) -> bool:
        """Extract archive file"""
        try:
            import zipfile
            
            archive_path = Path(archive_path)
            extract_to = Path(extract_to)
            
            if not archive_path.exists():
                return False
            
            extract_to.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(archive_path, 'r') as zipf:
                zipf.extractall(extract_to)
            
            return True
        except Exception as e:
            logging.error(f"Error extracting archive {archive_path}: {e}")
            return False
