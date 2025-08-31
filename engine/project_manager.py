# engine/project_manager.py
import os
import json
import shutil
from datetime import datetime
from pathlib import Path

class ProjectManager:
    def __init__(self):
        self.current_project = None
        self.projects_dir = "projects"
        self.ensure_directories()
        
    def ensure_directories(self):
        """Создает необходимые директории"""
        directories = [
            self.projects_dir,
            "assets",
            "assets/models",
            "assets/textures",
            "assets/materials",
            "assets/scenes",
            "assets/scripts",
            "config",
            "saves"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            
    def create_project(self, project_name, author="Unknown", description=""):
        """Создает новый проект"""
        project_path = os.path.join(self.projects_dir, project_name)
        
        if os.path.exists(project_path):
            return False, "Project already exists"
            
        try:
            # Создаем структуру папок проекта
            project_folders = [
                "Scenes",
                "Assets",
                "Assets/Models",
                "Assets/Textures",
                "Assets/Materials",
                "Assets/Scripts",
                "Assets/Prefabs",
                "Settings",
                "Build"
            ]
            
            for folder in project_folders:
                os.makedirs(os.path.join(project_path, folder), exist_ok=True)
            
            # Создаем файл проекта
            project_data = {
                "name": project_name,
                "author": author,
                "description": description,
                "created": datetime.now().isoformat(),
                "version": "1.0.0",
                "last_modified": datetime.now().isoformat(),
                "scenes": [],
                "settings": {
                    "render_quality": "High",
                    "physics_enabled": True,
                    "gravity": -9.81,
                    "default_scene": "MainScene"
                }
            }
            
            with open(os.path.join(project_path, "project.json"), "w", encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)
                
            # Создаем дефолтную сцену
            self.create_default_scene(project_path)
            
            self.current_project = project_path
            return True, f"Project '{project_name}' created successfully"
            
        except Exception as e:
            return False, f"Error creating project: {str(e)}"
            
    def create_default_scene(self, project_path):
        """Создает дефолтную сцену"""
        scene_data = {
            "name": "MainScene",
            "objects": [],
            "lights": [
                {
                    "type": "directional",
                    "position": [0, 5, 0],
                    "color": [1, 1, 1],
                    "intensity": 1.0
                }
            ],
            "camera": {
                "position": [0, 2, -8],
                "rotation": [-30, -45, 0]
            },
            "settings": {
                "ambient_light": [0.2, 0.2, 0.2],
                "fog_enabled": False,
                "fog_density": 0.01
            }
        }
        
        scene_path = os.path.join(project_path, "Scenes", "main_scene.json")
        with open(scene_path, "w", encoding='utf-8') as f:
            json.dump(scene_data, f, indent=2, ensure_ascii=False)
            
    def load_project(self, project_name):
        """Загружает проект"""
        project_path = os.path.join(self.projects_dir, project_name)
        
        if not os.path.exists(project_path):
            return False, "Project not found"
            
        try:
            project_file = os.path.join(project_path, "project.json")
            with open(project_file, "r", encoding='utf-8') as f:
                project_data = json.load(f)
                
            self.current_project = project_path
            return True, project_data
            
        except Exception as e:
            return False, f"Error loading project: {str(e)}"
            
    def save_scene(self, scene_name, scene_data):
        """Сохраняет сцену"""
        if not self.current_project:
            return False, "No project loaded"
            
        try:
            scene_path = os.path.join(self.current_project, "Scenes", f"{scene_name}.json")
            with open(scene_path, "w", encoding='utf-8') as f:
                json.dump(scene_data, f, indent=2, ensure_ascii=False)
                
            # Обновляем проект
            self.update_project_file({"last_modified": datetime.now().isoformat()})
                
            return True, f"Scene '{scene_name}' saved successfully"
            
        except Exception as e:
            return False, f"Error saving scene: {str(e)}"
            
    def load_scene(self, scene_name):
        """Загружает сцену"""
        if not self.current_project:
            return False, "No project loaded"
            
        try:
            scene_path = os.path.join(self.current_project, "Scenes", f"{scene_name}.json")
            with open(scene_path, "r", encoding='utf-8') as f:
                scene_data = json.load(f)
                
            return True, scene_data
            
        except Exception as e:
            return False, f"Error loading scene: {str(e)}"
            
    def get_project_list(self):
        """Возвращает список проектов"""
        projects = []
        if os.path.exists(self.projects_dir):
            for item in os.listdir(self.projects_dir):
                project_path = os.path.join(self.projects_dir, item)
                if os.path.isdir(project_path) and os.path.exists(os.path.join(project_path, "project.json")):
                    projects.append(item)
        return projects
        
    def import_asset(self, source_path, asset_type="model"):
        """Импортирует ассет в проект"""
        if not self.current_project:
            return False, "No project loaded"
            
        try:
            asset_name = os.path.basename(source_path)
            target_dir = os.path.join(self.current_project, "Assets", asset_type.capitalize() + "s")
            target_path = os.path.join(target_dir, asset_name)
            
            shutil.copy2(source_path, target_path)
            return True, f"Asset imported: {asset_name}"
            
        except Exception as e:
            return False, f"Error importing asset: {str(e)}"
            
    def export_project(self, export_path):
        """Экспортирует проект"""
        if not self.current_project:
            return False, "No project loaded"
            
        try:
            project_name = os.path.basename(self.current_project)
            export_file = os.path.join(export_path, f"{project_name}.repzip")
            
            shutil.make_archive(export_file.replace('.repzip', ''), 'zip', self.current_project)
            os.rename(export_file.replace('.repzip', '') + '.zip', export_file)
            
            return True, f"Project exported to: {export_file}"
            
        except Exception as e:
            return False, f"Error exporting project: {str(e)}"
            
    def update_project_file(self, updates):
        """Обновляет файл проекта"""
        if not self.current_project:
            return False
            
        try:
            project_file = os.path.join(self.current_project, "project.json")
            with open(project_file, "r", encoding='utf-8') as f:
                project_data = json.load(f)
                
            project_data.update(updates)
            
            with open(project_file, "w", encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)
                
            return True
            
        except Exception as e:
            print(f"Error updating project file: {e}")
            return False
            
    def get_project_info(self):
        """Возвращает информацию о текущем проекте"""
        if not self.current_project:
            return None
            
        try:
            project_file = os.path.join(self.current_project, "project.json")
            with open(project_file, "r", encoding='utf-8') as f:
                return json.load(f)
        except:
            return None
            
    def close_project(self):
        """Закрывает текущий проект"""
        self.current_project = None
        return True