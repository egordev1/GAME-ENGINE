# engine/scripting.py
import inspect
import time
from types import FunctionType
from typing import Dict, Any, List

class ScriptComponent:
    """Компонент для добавления логики к объектам"""
    
    def __init__(self):
        self.scripts: Dict[str, FunctionType] = {}
        self.variables: Dict[str, Any] = {}
        self.enabled = True
        
    def add_script(self, name: str, script_func: FunctionType):
        """Добавляет скрипт"""
        self.scripts[name] = script_func
        
    def remove_script(self, name: str):
        """Удаляет скрипт"""
        if name in self.scripts:
            del self.scripts[name]
            
    def set_variable(self, name: str, value: Any):
        """Устанавливает переменную"""
        self.variables[name] = value
        
    def get_variable(self, name: str, default=None):
        """Получает переменную"""
        return self.variables.get(name, default)
        
    def update(self, game_object, delta_time: float):
        """Обновляет все скрипты"""
        if not self.enabled:
            return
            
        for script_name, script_func in self.scripts.items():
            try:
                # Проверяем количество аргументов функции
                sig = inspect.signature(script_func)
                if len(sig.parameters) == 2:
                    script_func(game_object, delta_time)
                else:
                    script_func()
            except Exception as e:
                print(f"Script error in '{script_name}': {e}")

class ScriptEngine:
    """Движок скриптов"""
    
    def __init__(self):
        self.scripts: Dict[str, FunctionType] = {}
        self.global_variables: Dict[str, Any] = {}
        
    def register_script(self, name: str, script_func: FunctionType):
        """Регистрирует глобальный скрипт"""
        self.scripts[name] = script_func
        
    def create_script_component(self) -> ScriptComponent:
        """Создает компонент скриптов"""
        return ScriptComponent()
        
    def set_global_variable(self, name: str, value: Any):
        """Устанавливает глобальную переменную"""
        self.global_variables[name] = value
        
    def get_global_variable(self, name: str, default=None):
        """Получает глобальную переменную"""
        return self.global_variables.get(name, default)

# Стандартные скрипты
def rotate_script(game_object, delta_time):
    """Скрипт вращения объекта"""
    transform = game_object.get_component(Transform)
    if transform:
        transform.rotation[1] += 45 * delta_time  # 45 градусов в секунду

def bounce_script(game_object, delta_time):
    """Скрипт подпрыгивания"""
    transform = game_object.get_component(Transform)
    if transform:
        transform.position[1] = abs(np.sin(time.time() * 2)) * 2

def move_forward_script(game_object, delta_time):
    """Скрипт движения вперед"""
    transform = game_object.get_component(Transform)
    if transform:
        transform.position[2] += 2 * delta_time