# engine/components.py
import OpenGL.GL as gl
import numpy as np
from engine.material import Material

class Transform:
    def __init__(self):
        self.position = [0.0, 0.0, 0.0]
        self.rotation = [0.0, 0.0, 0.0]  # Эйлеровы углы в градусах
        self.scale = [1.0, 1.0, 1.0]
        self.local_matrix = np.identity(4, dtype=float)
        self.world_matrix = np.identity(4, dtype=float)
        self.dirty = True
        
    def update_matrix(self):
        """Обновляет матрицу трансформации"""
        if not self.dirty:
            return
            
        # Создаем матрицу перемещения
        translation = np.identity(4)
        translation[0, 3] = self.position[0]
        translation[1, 3] = self.position[1]
        translation[2, 3] = self.position[2]
        
        # Создаем матрицу вращения (в радианах)
        rx = np.radians(self.rotation[0])
        ry = np.radians(self.rotation[1])
        rz = np.radians(self.rotation[2])
        
        # Матрицы вращения вокруг осей
        rot_x = np.identity(4)
        rot_x[1, 1] = np.cos(rx)
        rot_x[1, 2] = -np.sin(rx)
        rot_x[2, 1] = np.sin(rx)
        rot_x[2, 2] = np.cos(rx)
        
        rot_y = np.identity(4)
        rot_y[0, 0] = np.cos(ry)
        rot_y[0, 2] = np.sin(ry)
        rot_y[2, 0] = -np.sin(ry)
        rot_y[2, 2] = np.cos(ry)
        
        rot_z = np.identity(4)
        rot_z[0, 0] = np.cos(rz)
        rot_z[0, 1] = -np.sin(rz)
        rot_z[1, 0] = np.sin(rz)
        rot_z[1, 1] = np.cos(rz)
        
        rotation = rot_z @ rot_y @ rot_x
        
        # Создаем матрицу масштабирования
        scale = np.identity(4)
        scale[0, 0] = self.scale[0]
        scale[1, 1] = self.scale[1]
        scale[2, 2] = self.scale[2]
        
        # Комбинируем матрицы: перемещение * вращение * масштаб
        self.local_matrix = translation @ rotation @ scale
        self.dirty = False
        
    def translate(self, x, y, z):
        """Перемещает объект"""
        self.position[0] += x
        self.position[1] += y
        self.position[2] += z
        self.dirty = True
        
    def rotate(self, x, y, z):
        """Вращает объект"""
        self.rotation[0] += x
        self.rotation[1] += y
        self.rotation[2] += z
        self.dirty = True
        
    def scale_object(self, x, y, z):
        """Масштабирует объект"""
        self.scale[0] *= x
        self.scale[1] *= y
        self.scale[2] *= z
        self.dirty = True
        
    def set_position(self, x, y, z):
        """Устанавливает позицию"""
        self.position = [x, y, z]
        self.dirty = True
        
    def set_rotation(self, x, y, z):
        """Устанавливает вращение"""
        self.rotation = [x, y, z]
        self.dirty = True
        
    def set_scale(self, x, y, z):
        """Устанавливает масштаб"""
        self.scale = [x, y, z]
        self.dirty = True
        
    def get_forward_vector(self):
        """Возвращает вектор вперед"""
        self.update_matrix()
        return self.local_matrix[0:3, 2]
        
    def get_right_vector(self):
        """Возвращает вектор вправо"""
        self.update_matrix()
        return self.local_matrix[0:3, 0]
        
    def get_up_vector(self):
        """Возвращает вектор вверх"""
        self.update_matrix()
        return self.local_matrix[0:3, 1]

class GameObject:
    def __init__(self, name):
        self.name = name
        self.components = []
        self.enabled = True
        self.tag = "Untagged"
        self.selected = False
        
    def add_component(self, component):
        self.components.append(component)
        
    def get_component(self, comp_type):
        for c in self.components:
            if isinstance(c, comp_type):
                return c
        return None
        
    def get_components(self, comp_type):
        return [c for c in self.components if isinstance(c, comp_type)]
        
    def remove_component(self, component):
        if component in self.components:
            self.components.remove(component)
            
    def set_active(self, active):
        self.enabled = active
        
    def set_selected(self, selected):
        self.selected = selected

class CubeMesh:
    def __init__(self):
        self.material = Material()
        self.size = 1.0
        
    def render(self):
        if self.material:
            self.material.apply()
            
        half_size = self.size / 2.0
        
        gl.glBegin(gl.GL_QUADS)
        
        # Передняя грань
        gl.glColor3f(1.0, 0.3, 0.3)
        gl.glVertex3f(-half_size, -half_size, half_size)
        gl.glVertex3f(half_size, -half_size, half_size)
        gl.glVertex3f(half_size, half_size, half_size)
        gl.glVertex3f(-half_size, half_size, half_size)
        
        # Задняя грань
        gl.glColor3f(0.3, 1.0, 0.3)
        gl.glVertex3f(-half_size, -half_size, -half_size)
        gl.glVertex3f(-half_size, half_size, -half_size)
        gl.glVertex3f(half_size, half_size, -half_size)
        gl.glVertex3f(half_size, -half_size, -half_size)
        
        # Верхняя грань
        gl.glColor3f(0.3, 0.3, 1.0)
        gl.glVertex3f(-half_size, half_size, -half_size)
        gl.glVertex3f(-half_size, half_size, half_size)
        gl.glVertex3f(half_size, half_size, half_size)
        gl.glVertex3f(half_size, half_size, -half_size)
        
        # Нижняя грань
        gl.glColor3f(1.0, 1.0, 0.3)
        gl.glVertex3f(-half_size, -half_size, -half_size)
        gl.glVertex3f(half_size, -half_size, -half_size)
        gl.glVertex3f(half_size, -half_size, half_size)
        gl.glVertex3f(-half_size, -half_size, half_size)
        
        # Правая грань
        gl.glColor3f(1.0, 0.5, 0.0)
        gl.glVertex3f(half_size, -half_size, -half_size)
        gl.glVertex3f(half_size, half_size, -half_size)
        gl.glVertex3f(half_size, half_size, half_size)
        gl.glVertex3f(half_size, -half_size, half_size)
        
        # Левая грань
        gl.glColor3f(0.5, 0.5, 1.0)
        gl.glVertex3f(-half_size, -half_size, -half_size)
        gl.glVertex3f(-half_size, -half_size, half_size)
        gl.glVertex3f(-half_size, half_size, half_size)
        gl.glVertex3f(-half_size, half_size, -half_size)
        
        gl.glEnd()

class SphereMesh:
    def __init__(self, radius=0.5, slices=16, stacks=16):
        self.radius = radius
        self.slices = slices
        self.stacks = stacks
        self.material = Material()
        
    def render(self):
        if self.material:
            self.material.apply()
            
        for i in range(self.stacks):
            lat0 = np.pi * (-0.5 + float(i) / self.stacks)
            z0 = np.sin(lat0)
            zr0 = np.cos(lat0)

            lat1 = np.pi * (-0.5 + float(i + 1) / self.stacks)
            z1 = np.sin(lat1)
            zr1 = np.cos(lat1)

            gl.glBegin(gl.GL_QUAD_STRIP)
            for j in range(self.slices + 1):
                lng = 2 * np.pi * float(j) / self.slices
                x = np.cos(lng)
                y = np.sin(lng)

                gl.glNormal3f(x * zr0, y * zr0, z0)
                gl.glVertex3f(x * zr0 * self.radius, y * zr0 * self.radius, z0 * self.radius)

                gl.glNormal3f(x * zr1, y * zr1, z1)
                gl.glVertex3f(x * zr1 * self.radius, y * zr1 * self.radius, z1 * self.radius)
            gl.glEnd()

class PlaneMesh:
    def __init__(self, size=5.0):
        self.material = Material()
        self.size = size
        
    def render(self):
        if self.material:
            self.material.apply()
            
        half_size = self.size / 2.0
        
        gl.glBegin(gl.GL_QUADS)
        gl.glColor3f(0.7, 0.7, 0.7)  # Серый цвет для плоскости
        
        gl.glNormal3f(0.0, 1.0, 0.0)  # Нормаль вверх
        
        gl.glVertex3f(-half_size, 0.0, -half_size)
        gl.glVertex3f(half_size, 0.0, -half_size)
        gl.glVertex3f(half_size, 0.0, half_size)
        gl.glVertex3f(-half_size, 0.0, half_size)
        
        gl.glEnd()

class MeshRenderer:
    def __init__(self, mesh):
        self.mesh = mesh
        self.enabled = True
        
    def render(self):
        if self.enabled:
            self.mesh.render()
            
    def set_enabled(self, enabled):
        self.enabled = enabled