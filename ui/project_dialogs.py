# ui/project_dialogs.py
import os
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QListWidget, QTextEdit, QFileDialog, QMessageBox,
    QComboBox, QGroupBox, QFormLayout, QDialogButtonBox
)
from PyQt5.QtCore import Qt

class NewProjectDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Project")
        self.setFixedSize(500, 400)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Project info
        info_group = QGroupBox("Project Information")
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("MyAwesomeGame")
        form_layout.addRow("Project Name:", self.name_edit)
        
        self.author_edit = QLineEdit()
        self.author_edit.setPlaceholderText("Your Name")
        form_layout.addRow("Author:", self.author_edit)
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(80)
        self.desc_edit.setPlaceholderText("Project description...")
        form_layout.addRow("Description:", self.desc_edit)
        
        info_group.setLayout(form_layout)
        layout.addWidget(info_group)
        
        # Template selection
        template_group = QGroupBox("Template")
        template_layout = QVBoxLayout()
        
        self.template_combo = QComboBox()
        self.template_combo.addItems(["Empty Project", "3D Platformer", "FPS Template", "Racing Game"])
        template_layout.addWidget(self.template_combo)
        
        template_group.setLayout(template_layout)
        layout.addWidget(template_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.create_btn = QPushButton("Create Project")
        self.create_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.create_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)
        
    def get_project_data(self):
        return {
            "name": self.name_edit.text(),
            "author": self.author_edit.text(),
            "description": self.desc_edit.toPlainText(),
            "template": self.template_combo.currentText()
        }

class OpenProjectDialog(QDialog):
    def __init__(self, project_list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Open Project")
        self.setFixedSize(600, 500)
        self.project_list = project_list
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Project list
        layout.addWidget(QLabel("Select Project:"))
        
        self.project_list_widget = QListWidget()
        for project in self.project_list:
            self.project_list_widget.addItem(project)
        layout.addWidget(self.project_list_widget)
        
        # Project info
        self.info_label = QLabel("Select a project to view details")
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("background: #f0f0f0; padding: 10px; border-radius: 5px;")
        layout.addWidget(self.info_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.open_btn = QPushButton("Open Project")
        self.open_btn.clicked.connect(self.accept)
        self.open_btn.setEnabled(False)
        
        self.delete_btn = QPushButton("Delete Project")
        self.delete_btn.clicked.connect(self.delete_project)
        self.delete_btn.setEnabled(False)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.open_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)
        
        # Connections
        self.project_list_widget.itemSelectionChanged.connect(self.on_selection_changed)
        
    def on_selection_changed(self):
        selected = self.project_list_widget.currentItem()
        if selected:
            self.open_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
            self.info_label.setText(f"Selected: {selected.text()}\nDouble-click to open")
        else:
            self.open_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            
    def delete_project(self):
        selected = self.project_list_widget.currentItem()
        if selected:
            reply = QMessageBox.warning(self, "Confirm Delete", 
                                      f"Are you sure you want to delete project '{selected.text()}'?",
                                      QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.project_list_widget.takeItem(self.project_list_widget.row(selected))
                return selected.text()
        return None
        
    def get_selected_project(self):
        selected = self.project_list_widget.currentItem()
        return selected.text() if selected else None

class ProjectBrowserDialog(QDialog):
    def __init__(self, engine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("Project Browser")
        self.setFixedSize(800, 600)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header
        header_layout = QHBoxLayout()
        self.new_btn = QPushButton("🆕 New Project")
        self.new_btn.clicked.connect(self.create_new_project)
        
        self.open_btn = QPushButton("📂 Open Project")
        self.open_btn.clicked.connect(self.open_project)
        
        self.import_btn = QPushButton("📥 Import Asset")
        self.import_btn.clicked.connect(self.import_asset)
        
        self.export_btn = QPushButton("📤 Export Project")
        self.export_btn.clicked.connect(self.export_project)
        
        header_layout.addWidget(self.new_btn)
        header_layout.addWidget(self.open_btn)
        header_layout.addWidget(self.import_btn)
        header_layout.addWidget(self.export_btn)
        layout.addLayout(header_layout)
        
        # Project info
        self.info_group = QGroupBox("Project Information")
        info_layout = QVBoxLayout()
        
        self.info_text = QLabel("No project loaded")
        self.info_text.setWordWrap(True)
        self.info_text.setStyleSheet("padding: 10px; background: #f8f8f8; border-radius: 5px;")
        info_layout.addWidget(self.info_text)
        
        self.info_group.setLayout(info_layout)
        layout.addWidget(self.info_group)
        
        # Scene management
        scene_group = QGroupBox("Scene Management")
        scene_layout = QVBoxLayout()
        
        self.save_btn = QPushButton("💾 Save Scene")
        self.save_btn.clicked.connect(self.save_scene)
        self.save_btn.setEnabled(False)
        
        self.load_btn = QPushButton("📁 Load Scene")
        self.load_btn.clicked.connect(self.load_scene)
        self.load_btn.setEnabled(False)
        
        scene_layout.addWidget(self.save_btn)
        scene_layout.addWidget(self.load_btn)
        scene_group.setLayout(scene_layout)
        layout.addWidget(scene_group)
        
        # Close button
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        layout.addWidget(self.close_btn)
        
        self.update_project_info()
        
    def update_project_info(self):
        project_info = self.engine.get_project_info()
        if project_info:
            info_text = f"""
            <b>Project:</b> {project_info.get('name', 'Unknown')}<br>
            <b>Author:</b> {project_info.get('author', 'Unknown')}<br>
            <b>Created:</b> {project_info.get('created', '')}<br>
            <b>Version:</b> {project_info.get('version', '1.0.0')}<br>
            <b>Description:</b> {project_info.get('description', '')}
            """
            self.info_text.setText(info_text)
            self.save_btn.setEnabled(True)
            self.load_btn.setEnabled(True)
        else:
            self.info_text.setText("No project loaded")
            self.save_btn.setEnabled(False)
            self.load_btn.setEnabled(False)
            
    def create_new_project(self):
        dialog = NewProjectDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_project_data()
            success, message = self.engine.create_project(data["name"], data["author"], data["description"])
            QMessageBox.information(self, "Project Creation", message)
            self.update_project_info()
            
    def open_project(self):
        projects = self.engine.get_project_list()
        dialog = OpenProjectDialog(projects, self)
        if dialog.exec_() == QDialog.Accepted:
            project_name = dialog.get_selected_project()
            if project_name:
                success, message = self.engine.load_project(project_name)
                QMessageBox.information(self, "Project Load", message)
                self.update_project_info()
                
    def save_scene(self):
        success, message = self.engine.save_scene()
        QMessageBox.information(self, "Save Scene", message)
        
    def load_scene(self):
        # Здесь можно добавить диалог выбора сцены
        success, message = self.engine.load_scene("main_scene")
        QMessageBox.information(self, "Load Scene", message)
        
    def import_asset(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Asset", "", 
            "3D Models (*.obj *.fbx *.blend);;Textures (*.png *.jpg *.bmp);;All Files (*)"
        )
        if file_path:
            success, message = self.engine.import_asset(file_path)
            QMessageBox.information(self, "Import Asset", message)
            
    def export_project(self):
        export_path = QFileDialog.getExistingDirectory(self, "Select Export Location")
        if export_path:
            success, message = self.engine.export_project(export_path)
            QMessageBox.information(self, "Export Project", message)