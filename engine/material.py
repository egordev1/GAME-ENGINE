# engine/material.py
import OpenGL.GL as gl

class Material:
    def __init__(self, color=(1.0, 1.0, 1.0)):
        self.color = color
        self.shininess = 32.0
        self.specular = (1.0, 1.0, 1.0)
        self.diffuse = color
        self.ambient = (0.2, 0.2, 0.2)
        
    def apply(self):
        gl.glMaterialfv(gl.GL_FRONT, gl.GL_AMBIENT, self.ambient)
        gl.glMaterialfv(gl.GL_FRONT, gl.GL_DIFFUSE, self.diffuse)
        gl.glMaterialfv(gl.GL_FRONT, gl.GL_SPECULAR, self.specular)
        gl.glMaterialf(gl.GL_FRONT, gl.GL_SHININESS, self.shininess)
        gl.glColor3f(*self.color)

class StandardMaterials:
    @staticmethod
    def red_plastic():
        return Material((1.0, 0.0, 0.0))
    
    @staticmethod
    def blue_metal():
        mat = Material((0.0, 0.0, 1.0))
        mat.specular = (0.5, 0.5, 1.0)
        mat.shininess = 64.0
        return mat
        
    @staticmethod
    def gold():
        mat = Material((1.0, 0.84, 0.0))
        mat.specular = (0.628, 0.555, 0.366)
        mat.shininess = 128.0
        return mat
        
    @staticmethod
    def emerald():
        mat = Material((0.075, 0.614, 0.075))
        mat.specular = (0.633, 0.727, 0.633)
        mat.shininess = 256.0
        return mat
        
    @staticmethod
    def default():
        return Material((0.8, 0.8, 0.8))