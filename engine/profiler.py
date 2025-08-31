# engine/profiler.py
import time
from collections import deque

class Profiler:
    def __init__(self):
        self.sections = {}
        self.frame_times = deque(maxlen=60)
        self.start_time = time.time()
        
    def begin_section(self, name):
        self.sections[name] = time.time()
        
    def end_section(self, name):
        if name in self.sections:
            duration = time.time() - self.sections[name]
            # Логируем или сохраняем результат
            print(f"{name}: {duration:.4f}s")
            
    def begin_frame(self):
        self.frame_start = time.time()
        
    def end_frame(self):
        frame_time = time.time() - self.frame_start
        self.frame_times.append(frame_time)
        
    def get_fps(self):
        if not self.frame_times:
            return 0
        avg_frame_time = sum(self.frame_times) / len(self.frame_times)
        return 1.0 / avg_frame_time if avg_frame_time > 0 else 0
        
    def get_memory_usage(self):
        # Мониторинг использования памяти
        import psutil
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024  # MB