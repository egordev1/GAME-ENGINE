# engine/opengl_renderer.py
from PyQt5.QtOpenGL import QGLWidget
from PyQt5.QtCore import Qt, pyqtSignal, QPoint, QTimer
from PyQt5.QtGui import QVector3D, QMouseEvent, QColor
import OpenGL.GL as gl
import OpenGL.GLU as glu
import numpy as np
import time
from .gizmos import Gizmo
from .components import Transform

class OpenGLRenderer(QGLWidget):
    # Сигналы
    objectSelected = pyqtSignal(object)
    transformChanged = pyqtSignal()
    fpsUpdated = pyqtSignal(int)
    gizmoModeChanged = pyqtSignal(str)
    snapChanged = pyqtSignal(bool)
    renderModeChanged = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 600)
        self.setFocusPolicy(Qt.StrongFocus)
        
        # Камера
        from .camera import Camera
        self.camera = Camera()
        self.camera_mode = "orbit"
        self.zoom = -8.0
        
        # Управление мышью
        self.last_mouse_pos = QPoint()
        self.mouse_pressed = False
        self.rotation_sensitivity = 0.5
        self.zoom_sensitivity = 0.01
        self.pan_sensitivity = 0.01
        
        # Сцена и объекты
        self.scene = None
        self.selected_object = None
        self.show_grid = True
        self.show_axes = True
        self.show_gizmo = True
        
        # Режимы рендеринга
        self.render_mode = "shaded"  # shaded, wireframe, solid, unlit
        self.wireframe_mode = False
        
        # Gizmo и трансформации
        self.gizmo = Gizmo()
        self.transform_mode = "translate"
        self.coordinate_space = "global"
        self.snap_to_grid = False
        self.snap_value = 0.5
        self.rotate_snap_value = 15.0
        self.scale_snap_value = 0.1
        
        # Освещение
        from .light import Light
        self.lights = [Light(position=(2.0, 5.0, 2.0))]
        self.lighting_enabled = True
        
        # Производительность
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps)
        self.fps_timer.start(1000)
        
        # Клавиши
        self.keys_pressed = set()
        
        # Настройки
        self.background_color = (0.15, 0.15, 0.15, 1.0)
        self.grid_size = 20
        self.grid_color = (0.3, 0.3, 0.3)
        
        # Статистика
        self.triangle_count = 0
        self.object_count = 0

    def set_scene(self, scene):
        """Устанавливает текущую сцену"""
        self.scene = scene
        self.update()

    def initializeGL(self):
        """Инициализация OpenGL"""
        try:
            gl.glClearColor(*self.background_color)
            gl.glEnable(gl.GL_DEPTH_TEST)
            gl.glEnable(gl.GL_CULL_FACE)
            gl.glCullFace(gl.GL_BACK)
            
            # Настройка освещения
            self.setup_lighting()
                
            print("✅ OpenGL initialized successfully")
            
        except Exception as e:
            print(f"❌ OpenGL initialization error: {e}")

    def setup_lighting(self):
        """Настройка освещения"""
        if self.lighting_enabled:
            gl.glEnable(gl.GL_LIGHTING)
            gl.glEnable(gl.GL_LIGHT0)
            gl.glEnable(gl.GL_COLOR_MATERIAL)
            gl.glColorMaterial(gl.GL_FRONT_AND_BACK, gl.GL_AMBIENT_AND_DIFFUSE)
            
            if self.lights:
                self.lights[0].apply(gl.GL_LIGHT0)
        else:
            gl.glDisable(gl.GL_LIGHTING)

    def resizeGL(self, width, height):
        """Обработка изменения размера окна"""
        if height == 0:
            height = 1
            
        gl.glViewport(0, 0, width, height)
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glLoadIdentity()
        
        aspect_ratio = width / height
        glu.gluPerspective(self.camera.fov, aspect_ratio, 
                          self.camera.near_plane, self.camera.far_plane)
        
        gl.glMatrixMode(gl.GL_MODELVIEW)

    def paintGL(self):
        """Основной цикл рендеринга"""
        try:
            self.frame_count += 1
            current_time = time.time()
            if current_time - self.last_fps_time >= 1.0:
                self.fps = self.frame_count
                self.frame_count = 0
                self.last_fps_time = current_time
                self.fpsUpdated.emit(self.fps)
            
            # Очистка буферов
            gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
            gl.glLoadIdentity()
            
            # Настройка режима рендеринга
            self.setup_render_mode()
            
            # Установка камеры
            self.setup_camera()
            
            # Применение освещения
            self.setup_lighting()
            
            # Рендеринг сетки и осей
            if self.show_grid:
                self.render_grid()
            if self.show_axes:
                self.render_axes()
            
            # Рендеринг сцены
            if self.scene:
                self.render_scene()
            
            # Рендеринг gizmo для выбранного объекта
            if self.selected_object and self.show_gizmo:
                transform = self.selected_object.get_component(Transform)
                if transform:
                    self.render_gizmo(transform.position)
                    
            # Рендеринг статистики
            self.render_stats()
                    
        except Exception as e:
            print(f"❌ Rendering error: {e}")

    def setup_render_mode(self):
        """Настройка режима рендеринга"""
        if self.render_mode == "wireframe":
            gl.glPolygonMode(gl.GL_FRONT_AND_BACK, gl.GL_LINE)
            gl.glDisable(gl.GL_LIGHTING)
        elif self.render_mode == "solid":
            gl.glPolygonMode(gl.GL_FRONT_AND_BACK, gl.GL_FILL)
            gl.glDisable(gl.GL_LIGHTING)
        elif self.render_mode == "unlit":
            gl.glPolygonMode(gl.GL_FRONT_AND_BACK, gl.GL_FILL)
            gl.glDisable(gl.GL_LIGHTING)
        else:  # shaded (default)
            gl.glPolygonMode(gl.GL_FRONT_AND_BACK, gl.GL_FILL)
            if self.lighting_enabled:
                gl.glEnable(gl.GL_LIGHTING)
            else:
                gl.glDisable(gl.GL_LIGHTING)

    def setup_camera(self):
        """Установка позиции и ориентации камеры"""
        if self.camera_mode == "orbit":
            gl.glTranslatef(0, 0, self.zoom)
            gl.glRotatef(self.camera.rotation_x, 1, 0, 0)
            gl.glRotatef(self.camera.rotation_y, 0, 1, 0)
        else:
            gl.glRotatef(self.camera.pitch, 1, 0, 0)
            gl.glRotatef(self.camera.yaw, 0, 1, 0)
            gl.glTranslatef(-self.camera.position.x(), 
                           -self.camera.position.y(), 
                           -self.camera.position.z())

    def render_scene(self):
        """Рендеринг сцены с подсчетом статистики"""
        self.triangle_count = 0
        self.object_count = len(self.scene.objects)
        
        for obj in self.scene.objects:
            if not obj.enabled:
                continue
                
            from .components import Transform, MeshRenderer
            transform = obj.get_component(Transform)
            if transform:
                gl.glPushMatrix()
                gl.glTranslatef(*transform.position)
                gl.glRotatef(transform.rotation[0], 1, 0, 0)
                gl.glRotatef(transform.rotation[1], 0, 1, 0)
                gl.glRotatef(transform.rotation[2], 0, 0, 1)
                gl.glScalef(*transform.scale)

                # Рендерим меш
                mesh_renderer = obj.get_component(MeshRenderer)
                if mesh_renderer and mesh_renderer.enabled:
                    # Подсчет треугольников (приблизительный)
                    if hasattr(mesh_renderer.mesh, '__class__'):
                        mesh_name = mesh_renderer.mesh.__class__.__name__
                        if mesh_name == 'CubeMesh':
                            self.triangle_count += 12  # 6 faces * 2 triangles
                        elif mesh_name == 'SphereMesh':
                            self.triangle_count += 32  # Примерно
                        elif mesh_name == 'PlaneMesh':
                            self.triangle_count += 2  # 1 quad = 2 triangles
                    
                    mesh_renderer.render()

                gl.glPopMatrix()

    def render_stats(self):
        """Рендеринг статистики"""
        if not hasattr(self, 'width') or not hasattr(self, 'height'):
            return
            
        # Сохраняем текущие матрицы
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        glu.gluOrtho2D(0, self.width(), self.height(), 0)
        
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_LIGHTING)
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        # Статистика в левом верхнем углу
        stats = [
            f"FPS: {self.fps}",
            f"Objects: {self.object_count}",
            f"Triangles: {self.triangle_count}",
            f"Mode: {self.render_mode}",
            f"Transform: {self.transform_mode}"
        ]
        
        gl.glColor3f(1.0, 1.0, 1.0)
        for i, text in enumerate(stats):
            self.render_text(10, 20 + i * 15, text)
        
        gl.glEnable(gl.GL_DEPTH_TEST)
        if self.lighting_enabled and self.render_mode == "shaded":
            gl.glEnable(gl.GL_LIGHTING)
        
        # Восстанавливаем матрицы
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPopMatrix()

    def render_text(self, x, y, text):
        """Упрощенный рендеринг текста"""
        # В реальной реализации используй QPainter или текстуры
        gl.glRasterPos2f(x, y)
        # Для каждой буквы в тексте: glutBitmapCharacter(...)

    def render_grid(self):
        """Рендеринг координатной сетки"""
        try:
            gl.glPushMatrix()
            gl.glColor3f(*self.grid_color)
            gl.glLineWidth(1.0)
            gl.glDisable(gl.GL_LIGHTING)
            
            gl.glBegin(gl.GL_LINES)
            for i in range(-self.grid_size, self.grid_size + 1):
                # Горизонтальные линии
                gl.glVertex3f(i, 0, -self.grid_size)
                gl.glVertex3f(i, 0, self.grid_size)
                # Вертикальные линии
                gl.glVertex3f(-self.grid_size, 0, i)
                gl.glVertex3f(self.grid_size, 0, i)
            gl.glEnd()
            
            gl.glEnable(gl.GL_LIGHTING)
            gl.glPopMatrix()
            
        except Exception as e:
            print(f"❌ Grid rendering error: {e}")

    def render_axes(self):
        """Рендеринг осей координат"""
        try:
            gl.glPushMatrix()
            gl.glDisable(gl.GL_LIGHTING)
            gl.glLineWidth(2.0)
            
            # Ось X (красная)
            gl.glColor3f(1.0, 0.0, 0.0)
            gl.glBegin(gl.GL_LINES)
            gl.glVertex3f(0, 0, 0)
            gl.glVertex3f(2, 0, 0)
            gl.glEnd()
            
            # Ось Y (зеленая)
            gl.glColor3f(0.0, 1.0, 0.0)
            gl.glBegin(gl.GL_LINES)
            gl.glVertex3f(0, 0, 0)
            gl.glVertex3f(0, 2, 0)
            gl.glEnd()
            
            # Ось Z (синяя)
            gl.glColor3f(0.0, 0.0, 1.0)
            gl.glBegin(gl.GL_LINES)
            gl.glVertex3f(0, 0, 0)
            gl.glVertex3f(0, 0, 2)
            gl.glEnd()
            
            gl.glEnable(gl.GL_LIGHTING)
            gl.glPopMatrix()
            
        except Exception as e:
            print(f"❌ Axes rendering error: {e}")

    def render_gizmo(self, position):
        """Рендеринг gizmo для трансформации"""
        try:
            gl.glDisable(gl.GL_LIGHTING)
            gl.glDisable(gl.GL_DEPTH_TEST)
            
            if self.transform_mode == "translate":
                self.gizmo.render_translate_gizmo(position)
            elif self.transform_mode == "rotate":
                self.gizmo.render_rotate_gizmo(position)
            elif self.transform_mode == "scale":
                self.gizmo.render_scale_gizmo(position)
                
            gl.glEnable(gl.GL_DEPTH_TEST)
            gl.glEnable(gl.GL_LIGHTING)
            
        except Exception as e:
            print(f"❌ Gizmo rendering error: {e}")

    def mousePressEvent(self, event: QMouseEvent):
        """Обработка нажатия кнопки мыши"""
        if event.button() == Qt.LeftButton:
            self.mouse_pressed = True
            self.last_mouse_pos = event.pos()
            
            # Проверяем клик по gizmo
            if self.selected_object and self.show_gizmo:
                from .components import Transform
                transform = self.selected_object.get_component(Transform)
                if transform:
                    viewport = gl.glGetIntegerv(gl.GL_VIEWPORT)
                    projection = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
                    modelview = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
                    
                    axis = self.gizmo.check_axis_selection(
                        event.x(), self.height() - event.y(),
                        viewport, projection, modelview, transform.position
                    )
                    
                    if axis:
                        self.gizmo.selected_axis = axis
                        self.gizmo.dragging = True
                        self.gizmo.start_point = (event.x(), event.y())
                        return
            
            # Выбор объекта
            self.select_object(event.x(), event.y())
            
        elif event.button() == Qt.RightButton:
            self.mouse_pressed = True
            self.last_mouse_pos = event.pos()
            
        elif event.button() == Qt.MiddleButton:
            self.mouse_pressed = True
            self.last_mouse_pos = event.pos()

    def mouseMoveEvent(self, event: QMouseEvent):
        """Обработка движения мыши"""
        if self.gizmo.dragging:
            self.transform_object(event.x(), event.y())
            return
            
        if not self.mouse_pressed:
            return
            
        dx = event.x() - self.last_mouse_pos.x()
        dy = event.y() - self.last_mouse_pos.y()
        
        buttons = event.buttons()
        
        if buttons & Qt.LeftButton:
            # Вращение камеры
            if self.camera_mode == "orbit":
                self.camera.rotation_y += dx * self.rotation_sensitivity
                self.camera.rotation_x += dy * self.rotation_sensitivity
                self.camera.rotation_x = max(-90, min(90, self.camera.rotation_x))
                
        elif buttons & Qt.RightButton:
            # Pan камеры
            pan_x = dx * self.pan_sensitivity
            pan_y = dy * self.pan_sensitivity
            # Реализация pan зависит от режима камеры
            
        elif buttons & Qt.MiddleButton:
            # Zoom
            self.zoom += dy * self.zoom_sensitivity
            self.zoom = max(-20.0, min(-1.0, self.zoom))
        
        self.last_mouse_pos = event.pos()
        self.update()

    def mouseReleaseEvent(self, event: QMouseEvent):
        """Обработка отпускания кнопки мыши"""
        if event.button() == Qt.LeftButton and self.gizmo.dragging:
            self.gizmo.dragging = False
            self.gizmo.selected_axis = None
            
        self.mouse_pressed = False

    def wheelEvent(self, event):
        """Обработка колесика мыши"""
        if self.camera_mode == "orbit":
            zoom_delta = event.angleDelta().y() * self.zoom_sensitivity * 0.1
            self.zoom += zoom_delta
            self.zoom = max(-20.0, min(-1.0, self.zoom))
        self.update()

    def keyPressEvent(self, event):
        """Обработка нажатия клавиш"""
        key = event.key()
        self.keys_pressed.add(key)
        
        # Горячие клавиши рендеринга
        if key == Qt.Key_1:
            self.set_render_mode("shaded")
        elif key == Qt.Key_2:
            self.set_render_mode("wireframe")
        elif key == Qt.Key_3:
            self.set_render_mode("solid")
        elif key == Qt.Key_4:
            self.set_render_mode("unlit")
        elif key == Qt.Key_Z:
            self.toggle_wireframe()
            
        # Горячие клавиши трансформации
        elif key == Qt.Key_W:
            self.set_transform_mode("translate")
        elif key == Qt.Key_E:
            self.set_transform_mode("rotate")
        elif key == Qt.Key_R:
            self.set_transform_mode("scale")
        elif key == Qt.Key_T:
            self.coordinate_space = "local" if self.coordinate_space == "global" else "global"
        elif key == Qt.Key_G:
            self.snap_to_grid = not self.snap_to_grid
            self.snapChanged.emit(self.snap_to_grid)
        elif key == Qt.Key_Q:
            self.show_gizmo = not self.show_gizmo
            
        # Другие горячие клавиши
        elif key == Qt.Key_X:
            self.toggle_grid()
        elif key == Qt.Key_C:
            self.toggle_axes()
        elif key == Qt.Key_L:
            self.toggle_lighting()
        elif key == Qt.Key_1:
            self.set_camera_mode("orbit")
        elif key == Qt.Key_2:
            self.set_camera_mode("fps")
        elif key == Qt.Key_F:
            self.focus_on_selected()
            
        super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        """Обработка отпускания клавиш"""
        key = event.key()
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)
        super().keyReleaseEvent(event)

    def set_transform_mode(self, mode):
        """Установка режима трансформации"""
        if mode in ["translate", "rotate", "scale"]:
            self.transform_mode = mode
            self.gizmoModeChanged.emit(mode)
            self.update()

    def set_render_mode(self, mode):
        """Установка режима рендеринга"""
        if mode in ["shaded", "wireframe", "solid", "unlit"]:
            self.render_mode = mode
            self.renderModeChanged.emit(mode)
            self.update()

    def set_camera_mode(self, mode):
        """Установка режима камеры"""
        if mode in ["orbit", "fps"]:
            self.camera_mode = mode
            self.update()

    def toggle_wireframe(self):
        """Переключение wireframe режима"""
        self.wireframe_mode = not self.wireframe_mode
        self.update()

    def toggle_grid(self):
        """Переключение сетки"""
        self.show_grid = not self.show_grid
        self.update()

    def toggle_axes(self):
        """Переключение осей"""
        self.show_axes = not self.show_axes
        self.update()

    def toggle_lighting(self):
        """Переключение освещения"""
        self.lighting_enabled = not self.lighting_enabled
        self.update()

    def focus_on_selected(self):
        """Фокусировка на выбранном объекте"""
        if self.selected_object and self.camera_mode == "orbit":
            from .components import Transform
            transform = self.selected_object.get_component(Transform)
            if transform:
                # Простая фокусировка
                self.zoom = -5.0
                self.update()

    def update_fps(self):
        """Обновление FPS"""
        self.fpsUpdated.emit(self.fps)

    def reset_camera(self):
        """Сброс камеры"""
        from .camera import Camera
        self.camera = Camera()
        self.zoom = -8.0
        self.update()

    def select_object(self, mouse_x, mouse_y):
        """Выбор объекта по клику мыши"""
        if not self.scene:
            return
            
        # Сбрасываем выделение у всех объектов
        for obj in self.scene.objects:
            obj.set_selected(False)
            
        # Простой raycast для выбора (упрощенный)
        viewport = gl.glGetIntegerv(gl.GL_VIEWPORT)
        projection = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
        modelview = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
        
        closest_obj = None
        min_distance = float('inf')
        
        for obj in self.scene.objects:
            from .components import Transform
            transform = obj.get_component(Transform)
            if transform:
                # Преобразуем мировые координаты в экранные
                screen_pos = self.gizmo.world_to_screen(
                    transform.position, viewport, projection, modelview
                )
                
                # Проверяем расстояние от курсора до объекта
                distance = np.sqrt((mouse_x - screen_pos[0])**2 + 
                                 ((self.height() - mouse_y) - screen_pos[1])**2)
                
                if distance < 50 and distance < min_distance:
                    min_distance = distance
                    closest_obj = obj
        
        if closest_obj:
            closest_obj.set_selected(True)
            self.selected_object = closest_obj
            self.objectSelected.emit(closest_obj)
            self.update()

    def transform_object(self, mouse_x, mouse_y):
        """Трансформация объекта с помощью gizmo"""
        if not self.gizmo.dragging or not self.selected_object:
            return
            
        from .components import Transform
        transform = self.selected_object.get_component(Transform)
        if not transform:
            return
            
        dx = mouse_x - self.gizmo.start_point[0]
        dy = self.gizmo.start_point[1] - mouse_y
        delta = (dx + dy) * 0.01
        
        # Применяем привязку к сетке
        if self.snap_to_grid:
            if self.transform_mode == "translate":
                delta = round(delta / self.snap_value) * self.snap_value
            elif self.transform_mode == "rotate":
                delta = round(delta * 10 / self.rotate_snap_value) * self.rotate_snap_value / 10
            elif self.transform_mode == "scale":
                delta = round(delta / self.scale_snap_value) * self.scale_snap_value
        
        # Применяем трансформацию
        if self.transform_mode == "translate":
            if self.gizmo.selected_axis == "x":
                transform.translate(delta, 0, 0)
            elif self.gizmo.selected_axis == "y":
                transform.translate(0, delta, 0)
            elif self.gizmo.selected_axis == "z":
                transform.translate(0, 0, delta)
                
        elif self.transform_mode == "rotate":
            rotation_delta = delta * 10
            if self.gizmo.selected_axis == "x":
                transform.rotate(rotation_delta, 0, 0)
            elif self.gizmo.selected_axis == "y":
                transform.rotate(0, rotation_delta, 0)
            elif self.gizmo.selected_axis == "z":
                transform.rotate(0, 0, rotation_delta)
                
        elif self.transform_mode == "scale":
            scale_factor = 1.0 + delta
            if self.gizmo.selected_axis == "x":
                transform.scale_object(scale_factor, 1, 1)
            elif self.gizmo.selected_axis == "y":
                transform.scale_object(1, scale_factor, 1)
            elif self.gizmo.selected_axis == "z":
                transform.scale_object(1, 1, scale_factor)
        
        self.gizmo.start_point = (mouse_x, mouse_y)
        self.transformChanged.emit()
        self.update()