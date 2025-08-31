# engine/engine.py
import time
import os
import numpy as np

class Engine:
    def __init__(self):
        from .scene import Scene
        from .project_manager import ProjectManager
        from .scripting import ScriptEngine, ScriptComponent
        from .physics import PhysicsEngine
        from .particle_system import ParticleSystem
        
        # Основные системы
        self.scene = Scene()
        self.renderer = None
        self.is_running = False
        self.start_time = time.time()
        self.frame_count = 0
        self.fps = 0
        self.last_update_time = time.time()
        
        # Менеджер проектов
        self.project_manager = ProjectManager()
        
        # Игровые системы
        self.script_engine = ScriptEngine()
        self.physics_engine = PhysicsEngine()
        self.particle_system = ParticleSystem()
        
        # Новые системы (добавляем импорты здесь)
        from .selection_system import SelectionSystem
        from .physics_visualizer import PhysicsVisualizer
        from .camera_system import CameraSystem
        from .input_system import InputSystem
        from .profiler import Profiler
        from .undo_system import UndoSystem
        from .material_editor import MaterialEditor
        
        self.selection_system = SelectionSystem()
        self.physics_visualizer = PhysicsVisualizer(self.physics_engine)
        self.camera_system = CameraSystem()
        self.input_system = InputSystem()
        self.profiler = Profiler()
        self.undo_system = UndoSystem()
        self.material_editor = None
        
        self.current_scene_name = "MainScene"
        
        # Регистрируем стандартные скрипты
        self.register_default_scripts()
        
    def register_default_scripts(self):
        """Регистрирует стандартные скрипты"""
        from .scripting import rotate_script, bounce_script, move_forward_script
        self.script_engine.register_script("rotate", rotate_script)
        self.script_engine.register_script("bounce", bounce_script)
        self.script_engine.register_script("move_forward", move_forward_script)
        
    def initialize(self, gl_widget):
        """Инициализация движка"""
        self.renderer = gl_widget
        if hasattr(gl_widget, 'set_scene'):
            gl_widget.set_scene(self.scene)
        
        # Инициализируем системы
        self.camera_system.add_camera(self.renderer.camera, True)
        
        self.is_running = True
        print("✅ Engine initialized successfully")
        
    def update(self):
        """Основной цикл обновления"""
        current_time = time.time()
        delta_time = current_time - self.last_update_time
        self.last_update_time = current_time
        
        # Начинаем профилирование кадра
        self.profiler.begin_frame()
        
        # Обновляем физику
        self.profiler.begin_section("physics")
        self.physics_engine.update(delta_time)
        self.profiler.end_section("physics")
        
        # Обновляем партиклы
        self.profiler.begin_section("particles")
        self.particle_system.update(delta_time)
        self.profiler.end_section("particles")
        
        # Обновляем скрипты
        self.profiler.begin_section("scripts")
        self.update_scripts(delta_time)
        self.profiler.end_section("scripts")
        
        # Обновляем систему камер
        self.profiler.begin_section("camera")
        self.camera_system.update(delta_time)
        self.profiler.end_section("camera")
        
        # Обновляем систему ввода
        self.profiler.begin_section("input")
        self.input_system.update()
        self.profiler.end_section("input")
        
        # Завершаем профилирование кадра
        self.profiler.end_frame()
        
        # Обновляем FPS
        self.frame_count += 1
        if current_time - self.start_time >= 1.0:
            self.fps = self.frame_count
            self.frame_count = 0
            self.start_time = current_time
            
        # Обновляем рендерер
        if self.renderer:
            self.renderer.update()
            
        return delta_time
        
    def update_scripts(self, delta_time: float):
        """Обновляет все скрипты"""
        for obj in self.scene.objects:
            from .scripting import ScriptComponent
            script_component = obj.get_component(ScriptComponent)
            if script_component:
                script_component.update(obj, delta_time)
                
    def render_debug(self):
        """Рендеринг отладочной информации"""
        if self.renderer and hasattr(self.renderer, 'render_debug'):
            self.physics_visualizer.render()
            # Можно добавить рендеринг другой отладочной информации
            
    # Методы управления проектами
    def create_project(self, project_name, author="Unknown", description=""):
        return self.project_manager.create_project(project_name, author, description)
        
    def load_project(self, project_name):
        success, result = self.project_manager.load_project(project_name)
        if success:
            self.load_scene("main_scene")
        return success, result
        
    def save_scene(self, scene_name=None):
        if not scene_name:
            scene_name = self.current_scene_name
            
        scene_data = self.serialize_scene()
        return self.project_manager.save_scene(scene_name, scene_data)
        
    def load_scene(self, scene_name):
        success, result = self.project_manager.load_scene(scene_name)
        if success:
            self.deserialize_scene(result)
            self.current_scene_name = scene_name
            return True, f"Scene '{scene_name}' loaded successfully"
        return False, result
        
    def serialize_scene(self):
        """Сериализует текущую сцену в JSON"""
        from .components import Transform, MeshRenderer, CubeMesh, SphereMesh
        from .scripting import ScriptComponent
        
        scene_data = {
            "name": self.current_scene_name,
            "objects": [],
            "lights": [],
            "camera": {
                "position": [0, 2, -8],
                "rotation": [-30, -45, 0]
            },
            "settings": {
                "ambient_light": self.scene.ambient_light[:3],
                "fog_enabled": self.scene.fog_enabled,
                "fog_density": self.scene.fog_density
            },
            "physics_settings": {
                "gravity": self.physics_engine.gravity[1],
                "enabled": True
            }
        }
        
        # Сериализуем объекты
        for obj in self.scene.objects:
            transform = obj.get_component(Transform)
            mesh_renderer = obj.get_component(MeshRenderer)
            script_component = obj.get_component(ScriptComponent)
            
            if transform:
                obj_data = {
                    "name": obj.name,
                    "type": "Cube" if isinstance(mesh_renderer.mesh, CubeMesh) else "Sphere" if mesh_renderer else "Empty",
                    "position": transform.position,
                    "rotation": transform.rotation,
                    "scale": transform.scale,
                    "enabled": obj.enabled,
                    "tag": obj.tag
                }
                
                # Добавляем информацию о скриптах
                if script_component and script_component.scripts:
                    obj_data["scripts"] = list(script_component.scripts.keys())
                
                # Добавляем информацию о физике
                rigidbody = obj.get_component(Rigidbody)
                if rigidbody:
                    obj_data["physics"] = {
                        "mass": rigidbody.mass,
                        "use_gravity": rigidbody.use_gravity
                    }
                
                scene_data["objects"].append(obj_data)
                
        return scene_data
        
    def deserialize_scene(self, scene_data):
        """Десериализует сцену из JSON"""
        self.scene.objects.clear()
        
        # Применяем настройки сцены
        if "settings" in scene_data:
            settings = scene_data["settings"]
            self.scene.set_ambient_light(*settings.get("ambient_light", [0.2, 0.2, 0.2]), 1.0)
            self.scene.enable_fog(settings.get("fog_enabled", False))
            self.scene.set_fog([0.5, 0.5, 0.5, 1.0], settings.get("fog_density", 0.01))
        
        # Применяем настройки физики
        if "physics_settings" in scene_data:
            physics_settings = scene_data["physics_settings"]
            self.physics_engine.gravity[1] = physics_settings.get("gravity", -9.81)
        
        # Создаем объекты
        if "objects" in scene_data:
            for obj_data in scene_data["objects"]:
                self.create_object_from_data(obj_data)
                
        print(f"✅ Scene '{scene_data.get('name', 'Unknown')}' loaded with {len(self.scene.objects)} objects")
        
    def create_object_from_data(self, obj_data):
        """Создает объект из данных"""
        from .components import GameObject, Transform, MeshRenderer, CubeMesh, SphereMesh
        from .scripting import ScriptComponent
        from .physics import Rigidbody
        
        obj = GameObject(obj_data["name"])
        obj.enabled = obj_data.get("enabled", True)
        obj.tag = obj_data.get("tag", "Untagged")
        
        transform = Transform()
        transform.position = obj_data.get("position", [0, 0, 0])
        transform.rotation = obj_data.get("rotation", [0, 0, 0])
        transform.scale = obj_data.get("scale", [1, 1, 1])
        obj.add_component(transform)
        
        obj_type = obj_data.get("type", "Empty")
        if obj_type == "Cube":
            obj.add_component(MeshRenderer(CubeMesh()))
        elif obj_type == "Sphere":
            obj.add_component(MeshRenderer(SphereMesh()))
            
        # Добавляем скрипты если есть
        if "scripts" in obj_data:
            script_component = ScriptComponent()
            for script_name in obj_data["scripts"]:
                if script_name in self.script_engine.scripts:
                    script_component.add_script(script_name, self.script_engine.scripts[script_name])
            obj.add_component(script_component)
            
        # Добавляем физику если есть
        if "physics" in obj_data:
            physics_data = obj_data["physics"]
            rigidbody = Rigidbody(
                mass=physics_data.get("mass", 1.0),
                use_gravity=physics_data.get("use_gravity", True)
            )
            obj.add_component(rigidbody)
            
        self.scene.add_object(obj)
        return obj
        
    # Методы управления объектами
    def add_game_object(self, game_object):
        self.scene.add_object(game_object)
        
    def remove_game_object(self, game_object):
        self.scene.objects = [obj for obj in self.scene.objects if obj != game_object]
        
    def get_scene_objects(self):
        return self.scene.objects.copy()
    
    def find_object_by_name(self, name):
        for obj in self.scene.objects:
            if obj.name == name:
                return obj
        return None
    
    def clear_scene(self):
        self.scene.objects.clear()
        print("🗑️ Scene cleared")
        
    # Методы работы с проектами
    def get_project_list(self):
        return self.project_manager.get_project_list()
        
    def get_project_info(self):
        return self.project_manager.get_project_info()
        
    def close_project(self):
        self.clear_scene()
        return self.project_manager.close_project()
        
    def import_asset(self, source_path, asset_type="model"):
        return self.project_manager.import_asset(source_path, asset_type)
        
    def export_project(self, export_path):
        return self.project_manager.export_project(export_path)
        
    # Методы физики
    def add_rigidbody(self, rigidbody):
        """Добавляет физическое тело"""
        self.physics_engine.add_rigidbody(rigidbody)
        
    def add_collider(self, collider):
        """Добавляет коллайдер"""
        self.physics_engine.add_collider(collider)
        
    def create_particle_explosion(self, position: list, count: int = 50, power: float = 5.0):
        """Создает взрыв частиц"""
        self.particle_system.explode(position, count, power)
        
    # Методы новых систем
    def get_script_engine(self):
        """Возвращает движок скриптов"""
        return self.script_engine
        
    def get_physics_engine(self):
        """Возвращает физический движок"""
        return self.physics_engine
        
    def get_particle_system(self):
        """Возвращает систему частиц"""
        return self.particle_system
        
    def get_selection_system(self):
        """Возвращает систему выделения"""
        return self.selection_system
        
    def get_camera_system(self):
        """Возвращает систему камер"""
        return self.camera_system
        
    def get_input_system(self):
        """Возвращает систему ввода"""
        return self.input_system
        
    def get_profiler(self):
        """Возвращает профайлер"""
        return self.profiler
        
    def get_undo_system(self):
        """Возвращает систему undo/redo"""
        return self.undo_system
        
    def open_material_editor(self, material):
        """Открывает редактор материалов"""
        from PyQt5.QtWidgets import QApplication
        self.material_editor = MaterialEditor(material)
        self.material_editor.show()
        
    def set_cinematic_camera(self, target_object, duration=3.0):
        """Устанавливает cinematic camera"""
        self.camera_system.set_cinematic_mode(target_object, duration)
        
    def follow_object(self, target_object, offset=None):
        """Камера следует за объектом"""
        if offset is None:
            from PyQt5.QtGui import QVector3D
            offset = QVector3D(0, 2, -5)
        self.camera_system.follow_object(target_object, offset)
        
    def undo(self):
        """Отмена последнего действия"""
        self.undo_system.undo()
        
    def redo(self):
        """Повтор последнего действия"""
        self.undo_system.redo()
        
    def execute_command(self, command):
        """Выполнение команды с поддержкой undo/redo"""
        self.undo_system.execute_command(command)
        
    def get_performance_stats(self):
        """Возвращает статистику производительности"""
        return {
            "fps": self.fps,
            "frame_time": self.profiler.get_frame_time(),
            "memory_usage": self.profiler.get_memory_usage(),
            "object_count": len(self.scene.objects),
            "physics_bodies": len(self.physics_engine.rigidbodies)
        }
        
    def toggle_physics_debug(self, enabled):
        """Включает/выключает отладочную визуализацию физики"""
        self.physics_visualizer.show_colliders = enabled
        self.physics_visualizer.show_rigidbodies = enabled
        self.physics_visualizer.show_contacts = enabled
        
    def raycast_select(self, mouse_x, mouse_y):
        """Выбор объекта через raycast"""
        if self.renderer and self.scene:
            viewport = self.renderer.get_viewport()
            camera = self.camera_system.active_camera
            return self.selection_system.raycast_select(
                mouse_x, mouse_y, camera, viewport, self.scene.objects
            )
        return None
        
    def save_transform_command(self, obj, old_transform, new_transform):
        """Сохраняет команду трансформации для undo/redo"""
        from .undo_system import TransformCommand
        command = TransformCommand(obj, old_transform, new_transform)
        self.execute_command(command)