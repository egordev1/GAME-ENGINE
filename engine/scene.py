# engine/scene.py
import OpenGL.GL as gl
import time

class Scene:
    def __init__(self):
        self.objects = []
        self.ambient_light = [0.2, 0.2, 0.2, 1.0]
        self.fog_enabled = False
        self.fog_color = [0.5, 0.5, 0.5, 1.0]
        self.fog_density = 0.01
        
    def add_object(self, obj):
        self.objects.append(obj)
        print(f"➕ Added object: {obj.name}")
        
    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)
            print(f"➖ Removed object: {obj.name}")
            
    def update(self, delta_time):
        for obj in self.objects:
            pass
            
    def render(self):
        if self.fog_enabled:
            gl.glEnable(gl.GL_FOG)
            gl.glFogfv(gl.GL_FOG_COLOR, self.fog_color)
            gl.glFogf(gl.GL_FOG_DENSITY, self.fog_density)
            gl.glFogi(gl.GL_FOG_MODE, gl.GL_EXP2)
        else:
            gl.glDisable(gl.GL_FOG)
            
        gl.glLightModelfv(gl.GL_LIGHT_MODEL_AMBIENT, self.ambient_light)
        
        for obj in self.objects:
            # Локальный импорт чтобы избежать циклических зависимостей
            from .components import Transform, MeshRenderer
            transform = obj.get_component(Transform)
            if transform:
                gl.glPushMatrix()
                gl.glTranslatef(*transform.position)
                gl.glRotatef(transform.rotation[0], 1, 0, 0)
                gl.glRotatef(transform.rotation[1], 0, 1, 0)
                gl.glRotatef(transform.rotation[2], 0, 0, 1)
                gl.glScalef(*transform.scale)

                mesh_renderer = obj.get_component(MeshRenderer)
                if mesh_renderer:
                    mesh_renderer.render()

                gl.glPopMatrix()
                
    def set_ambient_light(self, r, g, b, a=1.0):
        self.ambient_light = [r, g, b, a]
        
    def enable_fog(self, enabled):
        self.fog_enabled = enabled
        
    def set_fog(self, color, density):
        self.fog_color = color
        self.fog_density = density