# engine/physics_visualizer.py
import OpenGL.GL as gl
import numpy as np

class PhysicsVisualizer:
    def __init__(self, physics_engine):
        self.physics_engine = physics_engine
        self.show_colliders = True
        self.show_rigidbodies = True
        self.show_contacts = True
        
    def render(self):
        if not self.physics_engine:
            return
            
        gl.glDisable(gl.GL_LIGHTING)
        
        if self.show_colliders:
            self.render_colliders()
            
        if self.show_rigidbodies:
            self.render_rigidbodies()
            
        if self.show_contacts:
            self.render_contacts()
            
        gl.glEnable(gl.GL_LIGHTING)
    
    def render_colliders(self):
        for collider in self.physics_engine.colliders:
            if isinstance(collider, BoxCollider):
                self.render_box_collider(collider)
            elif isinstance(collider, SphereCollider):
                self.render_sphere_collider(collider)
    
    def render_box_collider(self, collider):
        gl.glColor3f(0.0, 1.0, 0.0)  # Зеленый для коллайдеров
        gl.glLineWidth(2.0)
        
        min_point = collider.center - collider.size / 2
        max_point = collider.center + collider.size / 2
        
        gl.glBegin(gl.GL_LINE_LOOP)
        # Рендерим bounding box
        gl.glVertex3f(min_point[0], min_point[1], min_point[2])
        gl.glVertex3f(max_point[0], min_point[1], min_point[2])
        gl.glVertex3f(max_point[0], max_point[1], min_point[2])
        gl.glVertex3f(min_point[0], max_point[1], min_point[2])
        gl.glEnd()
    
    def render_sphere_collider(self, collider):
        gl.glColor3f(0.0, 1.0, 0.0)
        gl.glLineWidth(2.0)
        
        # Рендерим сферу
        slices = 16
        stacks = 16
        
        for i in range(stacks):
            lat0 = np.pi * (-0.5 + float(i) / stacks)
            z0 = np.sin(lat0)
            zr0 = np.cos(lat0)

            lat1 = np.pi * (-0.5 + float(i + 1) / stacks)
            z1 = np.sin(lat1)
            zr1 = np.cos(lat1)

            gl.glBegin(gl.GL_LINE_LOOP)
            for j in range(slices + 1):
                lng = 2 * np.pi * float(j) / slices
                x = np.cos(lng)
                y = np.sin(lng)

                gl.glVertex3f(collider.center[0] + x * zr0 * collider.radius,
                             collider.center[1] + y * zr0 * collider.radius,
                             collider.center[2] + z0 * collider.radius)

                gl.glVertex3f(collider.center[0] + x * zr1 * collider.radius,
                             collider.center[1] + y * zr1 * collider.radius,
                             collider.center[2] + z1 * collider.radius)
            gl.glEnd()