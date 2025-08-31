# ui/chat_window.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTextEdit, 
                             QLineEdit, QPushButton, QLabel)
from PyQt5.QtCore import Qt, pyqtSignal

class ChatWindow(QDialog):
    message_received = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Помощник")
        self.setGeometry(100, 100, 500, 400)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        title = QLabel("AI Помощник - Game Engine")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 14px; font-weight: bold; margin: 5px;")
        layout.addWidget(title)
        
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setPlaceholderText("Чат с AI помощником...")
        layout.addWidget(self.chat_history)
        
        input_layout = QHBoxLayout()
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Введите сообщение...")
        self.message_input.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.message_input)
        
        self.send_btn = QPushButton("Отправить")
        self.send_btn.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_btn)
        
        layout.addLayout(input_layout)
        
        help_btn = QPushButton("Помощь")
        help_btn.clicked.connect(self.show_help)
        layout.addWidget(help_btn)
        
        self.setLayout(layout)
        
        self.add_message("AI", "👋 Привет! Я твой помощник по игровому движку. Чем могу помочь?")
        
    def add_message(self, sender, message):
        if sender == "AI":
            formatted = f'<div style="color: #2563eb; margin: 5px; padding: 5px; border-radius: 5px; background-color: #f0f9ff;"><b>{sender}:</b> {message}</div>'
        else:
            formatted = f'<div style="color: #059669; margin: 5px; padding: 5px; border-radius: 5px; background-color: #f0fdf4;"><b>{sender}:</b> {message}</div>'
        
        self.chat_history.append(formatted)
        self.chat_history.verticalScrollBar().setValue(
            self.chat_history.verticalScrollBar().maximum()
        )
        
    def send_message(self):
        message = self.message_input.text().strip()
        if not message:
            return
            
        self.add_message("Вы", message)
        self.message_input.clear()
        self.process_message(message.lower())
        
    def process_message(self, message):
        if any(word in message for word in ["привет", "хай", "здравствуй", "hello", "hi"]):
            self.add_message("AI", "Привет! Рад тебя видеть! 😊")
            
        elif any(word in message for word in ["создай", "добавь", "create", "make"]):
            if any(word in message for word in ["куб", "cube"]):
                self.add_message("AI", "Создаю куб! 🧊")
                self.message_received.emit("create_cube")
            elif any(word in message for word in ["сфер", "шар", "sphere"]):
                self.add_message("AI", "Создаю сферу! 🔵")
                self.message_received.emit("create_sphere")
            elif any(word in message for word in ["плоск", "plane"]):
                self.add_message("AI", "Создаю плоскость! 📏")
                self.message_received.emit("create_plane")
            else:
                self.add_message("AI", "Что именно создать? Куб, сферу или плоскость?")
                
        elif any(word in message for word in ["двига", "перемещ", "move"]):
            self.add_message("AI", "Переключаю в режим перемещения! 🛠️")
            self.message_received.emit("set_move")
            
        elif any(word in message for word in ["вращен", "rotate", "поворот"]):
            self.add_message("AI", "Переключаю в режим вращения! 🔄")
            self.message_received.emit("set_rotate")
            
        elif any(word in message for word in ["масштаб", "scale", "размер"]):
            self.add_message("AI", "Переключаю в режим масштабирования! ⚖️")
            self.message_received.emit("set_scale")
            
        elif any(word in message for word in ["режим", "mode", "инструмент"]):
            self.add_message("AI", "Доступные режимы: перемещение, вращение, масштабирование")
            
        elif any(word in message for word in ["помощ", "help", "команды"]):
            self.show_help()
            
        elif any(word in message for word in ["спасибо", "благодар", "thanks"]):
            self.add_message("AI", "Всегда пожалуйста! 😊")
            
        elif any(word in message for word in ["как дела", "how are you"]):
            self.add_message("AI", "Отлично! Готов помочь с твоим движком! 💪")
            
        else:
            self.add_message("AI", "Я могу помочь с созданием объектов и управлением ими! Просто скажи что нужно сделать 😊")
            self.show_help()
            
    def show_help(self):
        help_text = """
<b>📋 Доступные команды:</b>

<u>Создание объектов:</u>
• \"создай куб\" - Добавить кубик в сцену
• \"создай сферу\" - Добавить сферу  
• \"создай плоскость\" - Добавить плоскость

<u>Режимы работы:</u>
• \"режим перемещения\" - Включить移动工具
• \"режим вращения\" - Включить вращение
• \"режим масштаба\" - Включить缩放工具

<u>Прочее:</u>
• \"помощь\" - Показать эту справку
• \"очистить чат\" - Очистить историю
        """
        self.add_message("AI", help_text)