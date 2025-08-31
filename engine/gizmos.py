# engine/gizmos.py
import OpenGL.GL as gl
import numpy as np
from PyQt5.QtGui import QVector3D

class Gizmo:
    def __init__(self):
        self.selected_axis = None
        self.dragging = False
        self.start_point = None
        self.current_object = None
        self.operation = "translate"  # translate, rotate, scale
        
    def render_translate_gizmo(self, position):
        """Рендерит gizmo для перемещения"""
        gl.glDisable(gl.GL_LIGHTING)
        gl.glLineWidth(3.0)
        
        # Ось X (красная)
        gl.glColor3f(1.0, 0.0, 0.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0] + 1.0, position[1], position[2])
        gl.glEnd()
        
        # Ось Y (зеленая)
        gl.glColor3f(0.0, 1.0, 0.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0], position[1] + 1.0, position[2])
        gl.glEnd()
        
        # Ось Z (синяя)
        gl.glColor3f(0.0, 0.0, 1.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0], position[1], position[2] + 1.0)
        gl.glEnd()
        
        gl.glEnable(gl.GL_LIGHTING)
        
    def render_rotate_gizmo(self, position):
        """Рендерит gizmo для вращения"""
        gl.glDisable(gl.GL_LIGHTING)
        gl.glLineWidth(2.0)
        
        # Кольцо X
        gl.glColor3f(1.0, 0.0, 0.0)
        self.render_circle(position, 1.0, 'x')
        
        # Кольцо Y
        gl.glColor3f(0.0, 1.0, 0.0)
        self.render_circle(position, 1.0, 'y')
        
        # Кольцо Z
        gl.glColor3f(0.0, 0.0, 1.0)
        self.render_circle(position, 1.0, 'z')
        
        gl.glEnable(gl.GL_LIGHTING)
        
    def render_scale_gizmo(self, position):
        """Рендерит gizmo для масштабирования"""
        gl.glDisable(gl.GL_LIGHTING)
        gl.glLineWidth(3.0)
        
        # Ось X
        gl.glColor3f(1.0, 0.0, 0.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0] + 0.8, position[1], position[2])
        gl.glEnd()
        
        # Ось Y
        gl.glColor3f(0.0, 1.0, 0.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0], position[1] + 0.8, position[2])
        gl.glEnd()
        
        # Ось Z
        gl.glColor3f(0.0, 0.0, 1.0)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(*position)
        gl.glVertex3f(position[0], position[1], position[2] + 0.8)
        gl.glEnd()
        
        gl.glEnable(gl.GL_LIGHTING)
        
    def render_circle(self, center, radius, axis):
        """Рендерит круг для вращения"""
        segments = 32
        gl.glBegin(gl.GL_LINE_LOOP)
        
        for i in range(segments):
            angle = 2.0 * np.pi * i / segments
            if axis == 'x':
                y = center[1] + radius * np.cos(angle)
                z = center[2] + radius * np.sin(angle)
                gl.glVertex3f(center[0], y, z)
            elif axis == 'y':
                x = center[0] + radius * np.cos(angle)
                z = center[2] + radius * np.sin(angle)
                gl.glVertex3f(x, center[1], z)
            elif axis == 'z':
                x = center[0] + radius * np.cos(angle)
                y = center[1] + radius * np.sin(angle)
                gl.glVertex3f(x, y, center[2])
                
        gl.glEnd()
        
    def check_axis_selection(self, mouse_x, mouse_y, viewport, projection, modelview, position):
        """Проверяет, какая ось выбрана"""
        # Преобразуем мировые координаты осей в экранные
        axes = [
            (position, [position[0] + 1.0, position[1], position[2]], 'x'),
            (position, [position[0], position[1] + 1.0, position[2]], 'y'),
            (position, [position[0], position[1], position[2] + 1.0], 'z')
        ]
        
        for start, end, axis in axes:
            # Преобразуем в экранные координаты
            start_screen = self.world_to_screen(start, viewport, projection, modelview)
            end_screen = self.world_to_screen(end, viewport, projection, modelview)
            
            # Проверяем расстояние от мыши до линии
            if self.distance_to_line(mouse_x, mouse_y, start_screen, end_screen) < 10:
                return axis
                
        return None
        
    def world_to_screen(self, world_pos, viewport, projection, modelview):
        """Преобразует мировые координаты в экранные"""
        # Преобразуем в однородные координаты
        pos = np.array([world_pos[0], world_pos[1], world_pos[2], 1.0])
        
        # Применяем матрицы
        modelview_mat = np.array(modelview).reshape(4, 4)
        projection_mat = np.array(projection).reshape(4, 4)
        
        # Преобразуем в координаты обрезки
        clip_pos = projection_mat @ modelview_mat @ pos
        
        # Нормализуем
        if clip_pos[3] != 0:
            clip_pos /= clip_pos[3]
            
        # Преобразуем в экранные координаты
        screen_x = viewport[0] + (clip_pos[0] + 1) * viewport[2] / 2
        screen_y = viewport[1] + (clip_pos[1] + 1) * viewport[3] / 2
        
        return (screen_x, screen_y)
        
    def distance_to_line(self, point_x, point_y, line_start, line_end):
        """Вычисляет расстояние от точки до линии"""
        x1, y1 = line_start
        x2, y2 = line_end
        
        # Вектор линии
        line_vec = (x2 - x1, y2 - y1)
        line_length = np.sqrt(line_vec[0]**2 + line_vec[1]**2)
        
        if line_length == 0:
            return np.sqrt((point_x - x1)**2 + (point_y - y1)**2)
            
        # Нормализуем вектор линии
        line_vec = (line_vec[0] / line_length, line_vec[1] / line_length)
        
        # Вектор от начала линии до точки
        point_vec = (point_x - x1, point_y - y1)
        
        # Проекция на линию
        projection = point_vec[0] * line_vec[0] + point_vec[1] * line_vec[1]
        
        if projection < 0:
            return np.sqrt((point_x - x1)**2 + (point_y - y1)**2)
        elif projection > line_length:
            return np.sqrt((point_x - x2)**2 + (point_y - y2)**2)
        else:
            # Перпендикулярное расстояние
            perpendicular = (point_vec[0] * line_vec[1] - point_vec[1] * line_vec[0])
            return abs(perpendicular)