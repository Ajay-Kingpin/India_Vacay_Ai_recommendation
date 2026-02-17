"""
Performance Monitor - Monitor and log performance metrics
"""
import time
import psutil
import threading
from contextlib import contextmanager
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import logging
from collections import defaultdict, deque


@dataclass
class PerformanceMetrics:
    """Performance metrics for a measurement"""
    operation: str
    duration_ms: float
    memory_usage_mb: float
    cpu_usage_percent: float
    timestamp: float


@dataclass
class AggregatedMetrics:
    """Aggregated performance metrics"""
    operation: str
    count: int = 0
    avg_duration_ms: float = 0.0
    min_duration_ms: float = float('inf')
    max_duration_ms: float = 0.0
    total_duration_ms: float = 0.0
    avg_memory_mb: float = 0.0
    avg_cpu_percent: float = 0.0
    last_updated: float = field(default_factory=time.time)


class PerformanceMonitor:
    """Monitor performance of operations"""
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.metrics_history: deque = deque(maxlen=max_history)
        self.aggregated_metrics: Dict[str, AggregatedMetrics] = {}
        self.lock = threading.Lock()
        self.logger = logging.getLogger(__name__)
        
        # System monitoring
        self.process = psutil.Process()
        self.start_time = time.time()
    
    @contextmanager
    def measure(self, operation: str):
        """Context manager to measure operation performance"""
        start_time = time.time()
        start_memory = self._get_memory_usage()
        start_cpu = self._get_cpu_usage()
        
        try:
            yield
        finally:
            end_time = time.time()
            end_memory = self._get_memory_usage()
            end_cpu = self._get_cpu_usage()
            
            duration_ms = (end_time - start_time) * 1000
            memory_delta = end_memory - start_memory
            
            metrics = PerformanceMetrics(
                operation=operation,
                duration_ms=duration_ms,
                memory_usage_mb=end_memory,
                cpu_usage_percent=end_cpu,
                timestamp=end_time
            )
            
            self._record_metrics(metrics)
    
    def _record_metrics(self, metrics: PerformanceMetrics):
        """Record performance metrics"""
        with self.lock:
            # Add to history
            self.metrics_history.append(metrics)
            
            # Update aggregated metrics
            if metrics.operation not in self.aggregated_metrics:
                self.aggregated_metrics[metrics.operation] = AggregatedMetrics(
                    operation=metrics.operation
                )
            
            agg = self.aggregated_metrics[metrics.operation]
            agg.count += 1
            agg.total_duration_ms += metrics.duration_ms
            agg.avg_duration_ms = agg.total_duration_ms / agg.count
            agg.min_duration_ms = min(agg.min_duration_ms, metrics.duration_ms)
            agg.max_duration_ms = max(agg.max_duration_ms, metrics.duration_ms)
            agg.avg_memory_mb = (agg.avg_memory_mb * (agg.count - 1) + metrics.memory_usage_mb) / agg.count
            agg.avg_cpu_percent = (agg.avg_cpu_percent * (agg.count - 1) + metrics.cpu_usage_percent) / agg.count
            agg.last_updated = metrics.timestamp
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        try:
            return self.process.memory_info().rss / 1024 / 1024
        except:
            return 0.0
    
    def _get_cpu_usage(self) -> float:
        """Get current CPU usage percentage"""
        try:
            return self.process.cpu_percent()
        except:
            return 0.0
    
    def get_metrics(self, operation: Optional[str] = None) -> Dict[str, Any]:
        """Get performance metrics"""
        with self.lock:
            if operation:
                if operation in self.aggregated_metrics:
                    agg = self.aggregated_metrics[operation]
                    return {
                        'operation': agg.operation,
                        'count': agg.count,
                        'avg_duration_ms': round(agg.avg_duration_ms, 2),
                        'min_duration_ms': round(agg.min_duration_ms, 2),
                        'max_duration_ms': round(agg.max_duration_ms, 2),
                        'avg_memory_mb': round(agg.avg_memory_mb, 2),
                        'avg_cpu_percent': round(agg.avg_cpu_percent, 2),
                        'last_updated': agg.last_updated
                    }
                else:
                    return {}
            else:
                # Return all metrics
                return {
                    op: {
                        'count': agg.count,
                        'avg_duration_ms': round(agg.avg_duration_ms, 2),
                        'min_duration_ms': round(agg.min_duration_ms, 2),
                        'max_duration_ms': round(agg.max_duration_ms, 2),
                        'avg_memory_mb': round(agg.avg_memory_mb, 2),
                        'avg_cpu_percent': round(agg.avg_cpu_percent, 2),
                        'last_updated': agg.last_updated
                    }
                    for op, agg in self.aggregated_metrics.items()
                }
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get system performance statistics"""
        try:
            memory = psutil.virtual_memory()
            cpu = psutil.cpu_percent(interval=1)
            
            return {
                'process_memory_mb': self._get_memory_usage(),
                'process_cpu_percent': self._get_cpu_usage(),
                'system_memory_total_mb': memory.total / 1024 / 1024,
                'system_memory_available_mb': memory.available / 1024 / 1024,
                'system_memory_percent': memory.percent,
                'system_cpu_percent': cpu,
                'uptime_seconds': time.time() - self.start_time
            }
        except Exception as e:
            self.logger.error(f"Error getting system stats: {e}")
            return {}
    
    def get_recent_metrics(self, count: int = 100) -> List[Dict[str, Any]]:
        """Get recent performance metrics"""
        with self.lock:
            recent = list(self.metrics_history)[-count:]
            return [
                {
                    'operation': m.operation,
                    'duration_ms': round(m.duration_ms, 2),
                    'memory_usage_mb': round(m.memory_usage_mb, 2),
                    'cpu_usage_percent': round(m.cpu_usage_percent, 2),
                    'timestamp': m.timestamp
                }
                for m in recent
            ]
    
    def reset_metrics(self):
        """Reset all performance metrics"""
        with self.lock:
            self.metrics_history.clear()
            self.aggregated_metrics.clear()
            self.start_time = time.time()
        
        self.logger.info("Performance metrics reset")
    
    def export_metrics(self, filepath: str):
        """Export metrics to file"""
        import json
        
        data = {
            'timestamp': time.time(),
            'system_stats': self.get_system_stats(),
            'aggregated_metrics': self.get_metrics(),
            'recent_metrics': self.get_recent_metrics()
        }
        
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            self.logger.info(f"Metrics exported to {filepath}")
        except Exception as e:
            self.logger.error(f"Error exporting metrics: {e}")
    
    def print_summary(self):
        """Print performance summary"""
        print("\n" + "="*60)
        print("PERFORMANCE SUMMARY")
        print("="*60)
        
        system_stats = self.get_system_stats()
        print(f"Process Memory: {system_stats.get('process_memory_mb', 0):.1f} MB")
        print(f"Process CPU: {system_stats.get('process_cpu_percent', 0):.1f}%")
        print(f"System Memory: {system_stats.get('system_memory_percent', 0):.1f}%")
        print(f"System CPU: {system_stats.get('system_cpu_percent', 0):.1f}%")
        print(f"Uptime: {system_stats.get('uptime_seconds', 0):.1f}s")
        
        print("\nOperation Metrics:")
        for operation, metrics in self.get_metrics().items():
            print(f"  {operation}:")
            print(f"    Count: {metrics['count']}")
            print(f"    Avg Duration: {metrics['avg_duration_ms']:.2f}ms")
            print(f"    Min/Max: {metrics['min_duration_ms']:.2f}ms / {metrics['max_duration_ms']:.2f}ms")
            print(f"    Avg Memory: {metrics['avg_memory_mb']:.1f}MB")
            print(f"    Avg CPU: {metrics['avg_cpu_percent']:.1f}%")
        
        print("="*60)


class BenchmarkSuite:
    """Suite for benchmarking components"""
    
    def __init__(self, monitor: PerformanceMonitor):
        self.monitor = monitor
        self.logger = logging.getLogger(__name__)
    
    async def benchmark_function(self, func, *args, iterations: int = 10, **kwargs):
        """Benchmark a function"""
        results = []
        
        for i in range(iterations):
            with self.monitor.measure(f"{func.__name__}_iteration_{i}"):
                result = await func(*args, **kwargs)
                results.append(result)
        
        # Calculate statistics
        operation_name = func.__name__
        metrics = self.monitor.get_metrics(operation_name)
        
        return {
            'function': func.__name__,
            'iterations': iterations,
            'results': results,
            'metrics': metrics
        }
    
    def benchmark_sync_function(self, func, *args, iterations: int = 10, **kwargs):
        """Benchmark a synchronous function"""
        results = []
        
        for i in range(iterations):
            with self.monitor.measure(f"{func.__name__}_iteration_{i}"):
                result = func(*args, **kwargs)
                results.append(result)
        
        # Calculate statistics
        operation_name = func.__name__
        metrics = self.monitor.get_metrics(operation_name)
        
        return {
            'function': func.__name__,
            'iterations': iterations,
            'results': results,
            'metrics': metrics
        }
