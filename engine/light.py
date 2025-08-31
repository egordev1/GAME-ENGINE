# engine/light.py
import OpenGL.GL as gl

class Light:
    def __init__(self, position=(0, 5, 0), color=(1, 1, 1)):
        self.position = position
        self.color = color
        self.ambient = (0.2, 0.2, 0.2)
        self.diffuse = color
        self.specular = (1.0, 1.0, 1.0)
        self.enabled = True
        
    def apply(self, light_id=gl.GL_LIGHT0):
        if not self.enabled:
            gl.glDisable(light_id)
            return
            
        gl.glEnable(light_id)
        gl.glLightfv(light_id, gl.GL_POSITION, [*self.position, 1.0])
        gl.glLightfv(light_id, gl.GL_AMBIENT, self.ambient)
        gl.glLightfv(light_id, gl.GL_DIFFUSE, self.diffuse)
        gl.glLightfv(light_id, gl.GL_SPECULAR, self.specular)