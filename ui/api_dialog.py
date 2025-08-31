# ui/api_dialog.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QCheckBox)
from PyQt5.QtCore import Qt
from config.api_config import api_config

class APISetupDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("API Setup")
        self.setModal(True)
        self.setFixedSize(400, 200)
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Заголовок
        title_label = QLabel("Enter your Game Engine API Key")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # Поле для API key
        layout.addWidget(QLabel("API Key:"))
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Paste your API key here...")
        self.api_key_input.setText(api_config.get_api_key() or "")
        layout.addWidget(self.api_key_input)
        
        # Чекбокс для запоминания
        self.save_checkbox = QCheckBox("Remember API key")
        self.save_checkbox.setChecked(True)
        layout.addWidget(self.save_checkbox)
        
        # Кнопки
        button_layout = QHBoxLayout()
        
        self.test_btn = QPushButton("Test Connection")
        self.test_btn.clicked.connect(self.test_connection)
        button_layout.addWidget(self.test_btn)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.save_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
        
    def test_connection(self):
        """Тестирование подключения к API"""
        from api.api_client import GameEngineAPI
        
        api_key = self.api_key_input.text().strip()
        if not api_key:
            QMessageBox.warning(self, "Error", "Please enter an API key")
            return
            
        # Создаем временный клиент для теста
        temp_client = GameEngineAPI(api_key=api_key)
        if temp_client.validate_api_key():
            QMessageBox.information(self, "Success", "✅ API connection successful!")
        else:
            QMessageBox.warning(self, "Error", "❌ API connection failed. Check your key.")
            
    def get_api_key(self):
        """Возвращает введенный API key"""
        return self.api_key_input.text().strip()
    
    def should_save(self):
        """Нужно ли сохранять API key"""
        return self.save_checkbox.isChecked()