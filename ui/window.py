# ui/window.py
import sys
import traceback
from PyQt5.QtWidgets import (QMainWindow, QDockWidget, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QSlider, 
                             QDoubleSpinBox, QGroupBox, QCheckBox,
                             QLineEdit, QToolBar, QAction, QStatusBar, QMenuBar,
                             QFileDialog, QMessageBox, QSplitter,
                             QListWidget, QTreeWidget, QTreeWidgetItem, QTextEdit)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QFont

def global_except_hook(exctype, value, traceback_obj):
    traceback.print_exception(exctype, value, traceback_obj)
    error_msg = f"Error:\n{str(value)}"
    QMessageBox.critical(None, "Error", error_msg)

class MainWindow(QMainWindow):
    sceneLoaded = pyqtSignal()
    sceneSaved = pyqtSignal()
    
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.renderer = None
        self.setWindowTitle("3D Game Engine")
        self.setGeometry(100, 100, 1600, 900)
        
        self.setup_ui()
        self.setup_connections()
        
    def setup_ui(self):
        self.setup_menu()
        self.setup_toolbar()
        self.setup_central_widget()
        self.setup_dock_widgets()
        self.setup_status_bar()
        
    def setup_menu(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("&File")
        new_action = QAction("&New Project", self)
        file_menu.addAction(new_action)
        open_action = QAction("&Open Project", self)
        file_menu.addAction(open_action)
        save_action = QAction("&Save Scene", self)
        file_menu.addAction(save_action)
        file_menu.addSeparator()
        exit_action = QAction("&Exit", self)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu("&Edit")
        undo_action = QAction("&Undo", self)
        edit_menu.addAction(undo_action)
        redo_action = QAction("&Redo", self)
        edit_menu.addAction(redo_action)
        
        view_menu = menubar.addMenu("&View")
        self.wireframe_action = QAction("&Wireframe", self, checkable=True)
        view_menu.addAction(self.wireframe_action)
        self.grid_action = QAction("Show &Grid", self, checkable=True)
        self.grid_action.setChecked(True)
        view_menu.addAction(self.grid_action)
        self.axes_action = QAction("Show A&xes", self, checkable=True)
        self.axes_action.setChecked(True)
        view_menu.addAction(self.axes_action)
        
    def setup_toolbar(self):
        toolbar = QToolBar("Main Toolbar")
        self.addToolBar(Qt.TopToolBarArea, toolbar)
        
        self.translate_btn = QPushButton("Move (W)")
        self.translate_btn.setCheckable(True)
        self.translate_btn.setChecked(True)
        toolbar.addWidget(self.translate_btn)
        
        self.rotate_btn = QPushButton("Rotate (E)")
        self.rotate_btn.setCheckable(True)
        toolbar.addWidget(self.rotate_btn)
        
        self.scale_btn = QPushButton("Scale (R)")
        self.scale_btn.setCheckable(True)
        toolbar.addWidget(self.scale_btn)
        
        toolbar.addSeparator()
        
        self.shaded_btn = QPushButton("Shaded (1)")
        self.shaded_btn.setCheckable(True)
        self.shaded_btn.setChecked(True)
        toolbar.addWidget(self.shaded_btn)
        
        self.wireframe_btn = QPushButton("Wireframe (2)")
        self.wireframe_btn.setCheckable(True)
        toolbar.addWidget(self.wireframe_btn)
        
        self.solid_btn = QPushButton("Solid (3)")
        self.solid_btn.setCheckable(True)
        toolbar.addWidget(self.solid_btn)
        
        toolbar.addSeparator()
        
        self.cube_btn = QPushButton("Create Cube")
        toolbar.addWidget(self.cube_btn)
        
        self.sphere_btn = QPushButton("Create Sphere")
        toolbar.addWidget(self.sphere_btn)
        
        self.plane_btn = QPushButton("Create Plane")
        toolbar.addWidget(self.plane_btn)
        
        toolbar.addSeparator()
        self.chat_btn = QPushButton("💬 AI Chat")
        self.chat_btn.clicked.connect(self.open_chat)
        toolbar.addWidget(self.chat_btn)
        
    def setup_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        from engine.opengl_renderer import OpenGLRenderer
        self.renderer = OpenGLRenderer()
        layout.addWidget(self.renderer)
        
    def setup_dock_widgets(self):
        hierarchy_dock = QDockWidget("Hierarchy", self)
        hierarchy_widget = QWidget()
        layout = QVBoxLayout()
        self.objects_list = QListWidget()
        layout.addWidget(QLabel("Objects:"))
        layout.addWidget(self.objects_list)
        hierarchy_widget.setLayout(layout)
        hierarchy_dock.setWidget(hierarchy_widget)
        self.addDockWidget(Qt.LeftDockWidgetArea, hierarchy_dock)
        
        inspector_dock = QDockWidget("Inspector", self)
        inspector_widget = QWidget()
        layout = QVBoxLayout()
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Name:"))
        self.object_name = QLineEdit()
        name_layout.addWidget(self.object_name)
        layout.addLayout(name_layout)
        
        pos_group = QGroupBox("Position")
        pos_layout = QVBoxLayout()
        self.pos_x = self.create_vector_control("X:", -100, 100, 0.0)
        self.pos_y = self.create_vector_control("Y:", -100, 100, 0.0)
        self.pos_z = self.create_vector_control("Z:", -100, 100, 0.0)
        pos_layout.addLayout(self.pos_x)
        pos_layout.addLayout(self.pos_y)
        pos_layout.addLayout(self.pos_z)
        pos_group.setLayout(pos_layout)
        layout.addWidget(pos_group)
        
        inspector_widget.setLayout(layout)
        inspector_dock.setWidget(inspector_widget)
        self.addDockWidget(Qt.RightDockWidgetArea, inspector_dock)
        
    def create_vector_control(self, label, min_val, max_val, default_val):
        layout = QHBoxLayout()
        layout.addWidget(QLabel(label))
        spinbox = QDoubleSpinBox()
        spinbox.setRange(min_val, max_val)
        spinbox.setValue(default_val)
        spinbox.setSingleStep(0.1)
        spinbox.valueChanged.connect(self.on_transform_changed)
        layout.addWidget(spinbox)
        return layout
        
    def setup_status_bar(self):
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)
        self.fps_label = QLabel("FPS: 0")
        status_bar.addPermanentWidget(self.fps_label)
        self.mode_label = QLabel("Mode: Translate")
        status_bar.addPermanentWidget(self.mode_label)
        
    def setup_connections(self):
        self.translate_btn.clicked.connect(lambda: self.set_transform_mode("translate"))
        self.rotate_btn.clicked.connect(lambda: self.set_transform_mode("rotate"))
        self.scale_btn.clicked.connect(lambda: self.set_transform_mode("scale"))
        
        self.shaded_btn.clicked.connect(lambda: self.set_render_mode("shaded"))
        self.wireframe_btn.clicked.connect(lambda: self.set_render_mode("wireframe"))
        self.solid_btn.clicked.connect(lambda: self.set_render_mode("solid"))
        
        self.cube_btn.clicked.connect(self.create_cube)
        self.sphere_btn.clicked.connect(self.create_sphere)
        self.plane_btn.clicked.connect(self.create_plane)
        
        if self.renderer:
            self.renderer.fpsUpdated.connect(self.update_fps)
            self.renderer.gizmoModeChanged.connect(self.update_mode_label)
            self.renderer.objectSelected.connect(self.on_object_selected)
            
    def set_transform_mode(self, mode):
        if self.renderer:
            self.renderer.set_transform_mode(mode)
        self.translate_btn.setChecked(mode == "translate")
        self.rotate_btn.setChecked(mode == "rotate")
        self.scale_btn.setChecked(mode == "scale")
        
    def set_render_mode(self, mode):
        if self.renderer:
            self.renderer.set_render_mode(mode)
        self.shaded_btn.setChecked(mode == "shaded")
        self.wireframe_btn.setChecked(mode == "wireframe")
        self.solid_btn.setChecked(mode == "solid")
        
    def create_cube(self):
        from engine.components import GameObject, Transform, MeshRenderer, CubeMesh
        cube_count = sum(1 for obj in self.engine.scene.objects if obj.name.startswith("Cube"))
        cube_name = f"Cube_{cube_count + 1}"
        cube = GameObject(cube_name)
        cube.add_component(Transform())
        cube.add_component(MeshRenderer(CubeMesh()))
        self.engine.scene.add_object(cube)
        self.renderer.selected_object = cube
        self.update_hierarchy_list()
        print(f"Created {cube_name}")
        self.renderer.update()

    def create_sphere(self):
        from engine.components import GameObject, Transform, MeshRenderer, SphereMesh
        sphere_count = sum(1 for obj in self.engine.scene.objects if obj.name.startswith("Sphere"))
        sphere_name = f"Sphere_{sphere_count + 1}"
        sphere = GameObject(sphere_name)
        sphere.add_component(Transform())
        sphere.add_component(MeshRenderer(SphereMesh()))
        self.engine.scene.add_object(sphere)
        self.renderer.selected_object = sphere
        self.update_hierarchy_list()
        print(f"Created {sphere_name}")
        self.renderer.update()

    def create_plane(self):
        from engine.components import GameObject, Transform, MeshRenderer, PlaneMesh
        plane_count = sum(1 for obj in self.engine.scene.objects if obj.name.startswith("Plane"))
        plane_name = f"Plane_{plane_count + 1}"
        plane = GameObject(plane_name)
        plane.add_component(Transform())
        plane.add_component(MeshRenderer(PlaneMesh()))
        self.engine.scene.add_object(plane)
        self.renderer.selected_object = plane
        self.update_hierarchy_list()
        print(f"Created {plane_name}")
        self.renderer.update()
        
    def update_hierarchy_list(self):
        self.objects_list.clear()
        if self.engine and hasattr(self.engine, 'scene'):
            for obj in self.engine.scene.objects:
                self.objects_list.addItem(obj.name)
                
    def on_object_selected(self, obj):
        if obj:
            from engine.components import Transform
            transform = obj.get_component(Transform)
            if transform:
                self.object_name.setText(obj.name)
                
    def on_transform_changed(self):
        pass
        
    def update_fps(self, fps):
        self.fps_label.setText(f"FPS: {fps}")
        
    def update_mode_label(self, mode):
        self.mode_label.setText(f"Mode: {mode.capitalize()}")
        
    def open_chat(self):
        from ui.chat_window import ChatWindow
        self.chat_window = ChatWindow(self)
        self.chat_window.message_received.connect(self.handle_chat_command)
        self.chat_window.show()
        
    def handle_chat_command(self, command):
        if command == "create_cube":
            self.create_cube()
        elif command == "create_sphere":
            self.create_sphere()
        elif command == "create_plane":
            self.create_plane()
        elif command == "set_move":
            self.set_transform_mode("translate")
        elif command == "set_rotate":
            self.set_transform_mode("rotate")
        elif command == "set_scale":
            self.set_transform_mode("scale")