# engine/input_system.py
from PyQt5.QtCore import QObject, pyqtSignal

class InputSystem(QObject):
    """
    Система обработки ввода с поддержкой mapping клавиш
    """
    keyPressed = pyqtSignal(str)      # Сигнал с именем действия
    keyReleased = pyqtSignal(str)     # Сигнал с именем действия
    mouseMoved = pyqtSignal(int, int) # x, y
    mouseClicked = pyqtSignal(int, int, int) # x, y, button
    mouseWheel = pyqtSignal(int)      # delta
    
    def __init__(self):
        super().__init__()
        self.key_states = {}
        self.mouse_position = (0, 0)
        self.input_mapping = self.create_default_mapping()
        
    def create_default_mapping(self):
        """
        Создает стандартную карту клавиш
        Используем строковые имена вместо Qt констант для избежания зависимостей
        """
        return {
            "move_forward": "W",
            "move_backward": "S", 
            "move_left": "A",
            "move_right": "D",
            "jump": "Space",
            "sprint": "Shift",
            "interact": "E",
            "menu": "Escape",
            "rotate_tool": "E",
            "scale_tool": "R",
            "translate_tool": "W"
        }
    
    def get_key(self, action_name):
        """Проверяет, нажата ли клавиша для действия"""
        key_name = self.input_mapping.get(action_name)
        return self.key_states.get(key_name, False)
    
    def set_key_state(self, key_name, pressed):
        """Устанавливает состояние клавиши"""
        self.key_states[key_name] = pressed
        
        # Отправляем сигналы
        for action, key in self.input_mapping.items():
            if key == key_name:
                if pressed:
                    self.keyPressed.emit(action)
                else:
                    self.keyReleased.emit(action)
    
    def set_mouse_position(self, x, y):
        """Устанавливает позицию мыши"""
        old_x, old_y = self.mouse_position
        self.mouse_position = (x, y)
        
        # Отправляем сигнал если позиция изменилась
        if old_x != x or old_y != y:
            self.mouseMoved.emit(x, y)
    
    def get_mouse_delta(self):
        """Возвращает изменение позиции мыши"""
        return self.mouse_position
    
    def set_mapping(self, action_name, key_name):
        """Устанавливает mapping для действия"""
        self.input_mapping[action_name] = key_name
    
    def save_mapping(self, filename):
        """Сохраняет mapping в файл JSON"""
        import json
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.input_mapping, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving input mapping: {e}")
            return False
    
    def load_mapping(self, filename):
        """Загружает mapping из файла JSON"""
        import json
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.input_mapping = json.load(f)
            return True
        except Exception as e:
            print(f"Error loading input mapping: {e}")
            return False
    
    def update(self):
        """Обновление состояния системы ввода"""
        # Можно добавить логику обработки состояний
        pass
    
    def clear_states(self):
        """Очищает все состояния клавиш"""
        self.key_states.clear()