# engine/material_editor.py
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QColorDialog, QSlider, QGroupBox)
from PyQt5.QtGui import QColor

class MaterialEditor(QDialog):
    def __init__(self, material, parent=None):
        super().__init__(parent)
        self.material = material
        self.setup_ui()
        
    def setup_ui(self):
        self.setWindowTitle("Material Editor")
        self.setGeometry(100, 100, 400, 500)
        
        layout = QVBoxLayout()
        
        # Основные параметры
        base_group = QGroupBox("Base Properties")
        base_layout = QVBoxLayout()
        
        # Цвет альбедо
        self.albedo_color = self.create_color_control("Albedo Color", self.material.color)
        base_layout.addLayout(self.albedo_color)
        
        # Металличность
        self.metallic = self.create_slider_control("Metallic", 0.0, 1.0, self.material.metallic)
        base_layout.addLayout(self.metallic)
        
        # Шероховатость
        self.roughness = self.create_slider_control("Roughness", 0.0, 1.0, self.material.roughness)
        base_layout.addLayout(self.roughness)
        
        base_group.setLayout(base_layout)
        layout.addWidget(base_group)
        
        # Настройки отражения
        specular_group = QGroupBox("Specular")
        specular_layout = QVBoxLayout()
        
        self.specular_color = self.create_color_control("Specular Color", self.material.specular)
        specular_layout.addLayout(self.specular_color)
        
        self.shininess = self.create_slider_control("Shininess", 1.0, 256.0, self.material.shininess)
        specular_layout.addLayout(self.shininess)
        
        specular_group.setLayout(specular_layout)
        layout.addWidget(specular_group)
        
        self.setLayout(layout)
    
    def create_color_control(self, label, initial_color):
        layout = QHBoxLayout()
        layout.addWidget(QLabel(label))
        
        color_btn = QPushButton()
        color_btn.setStyleSheet(f"background-color: rgb({initial_color[0]*255}, {initial_color[1]*255}, {initial_color[2]*255})")
        color_btn.clicked.connect(lambda: self.pick_color(color_btn, label.lower()))
        
        layout.addWidget(color_btn)
        return layout
    
    def create_slider_control(self, label, min_val, max_val, initial_val):
        layout = QHBoxLayout()
        layout.addWidget(QLabel(label))
        
        slider = QSlider(Qt.Horizontal)
        slider.setRange(int(min_val * 100), int(max_val * 100))
        slider.setValue(int(initial_val * 100))
        slider.valueChanged.connect(lambda val: setattr(self.material, label.lower(), val/100))
        
        layout.addWidget(slider)
        return layout
    
    def pick_color(self, button, property_name):
        color = QColorDialog.getColor()
        if color.isValid():
            button.setStyleSheet(f"background-color: {color.name()}")
            rgb = [color.red()/255, color.green()/255, color.blue()/255]
            setattr(self.material, property_name, rgb)