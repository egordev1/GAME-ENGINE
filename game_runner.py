
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtOpenGL import QGLWidget
from OpenGL.GL import *
import OpenGL.GLU as glu
import json

def load_scene(path):
    with open(path, 'r') as f:
        return json.load(f)

class GameView(QGLWidget):
    def __init__(self):
        super().__init__()
        self.rotation_x = 0
        self.rotation_y = 0
        self.zoom = -5
        self.last_x = 0
        self.last_y = 0
        self.mouse_pressed = False
        self.scene_data = load_scene("temp_scene.scene")

    def initializeGL(self):
        glClearColor(0.1, 0.1, 0.1, 1.0)
        glEnable(GL_DEPTH_TEST)

    def resizeGL(self, w, h):
        if h == 0: h = 1
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glu.gluPerspective(45, w/h, 0.1, 100)
        glMatrixMode(GL_MODELVIEW)

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        glTranslatef(0, 0, self.zoom)
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)

        for obj in self.scene_data["objects"]:
            for comp in obj["components"]:
                if comp["type"] == "Transform":
                    pos = comp["data"]["position"]
                    glPushMatrix()
                    glTranslatef(*pos)
                    self.draw_cube()
                    glPopMatrix()

    def draw_cube(self):
        vertices = [
            [-0.5,-0.5,-0.5], [0.5,-0.5,-0.5], [0.5,0.5,-0.5], [-0.5,0.5,-0.5],
            [-0.5,-0.5,0.5], [0.5,-0.5,0.5], [0.5,0.5,0.5], [-0.5,0.5,0.5]
        ]
        indices = [0,1,2,3,4,5,6,7,0,1,5,4,2,3,7,6,0,3,7,4,1,2,6,5]
        colors = [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1)]

        glBegin(GL_QUADS)
        for i in range(0, len(indices), 4):
            glColor3f(*colors[i//4])
            for j in range(4):
                idx = indices[i+j]
                x,y,z = vertices[idx]
                glVertex3f(x, y, z)
        glEnd()

    def mousePressEvent(self, event):
        if event.button() == 1:
            self.mouse_pressed = True
            self.last_x = event.x()
            self.last_y = event.y()

    def mouseReleaseEvent(self, event):
        self.mouse_pressed = False

    def mouseMoveEvent(self, event):
        if self.mouse_pressed:
            dx = event.x() - self.last_x
            dy = event.y() - self.last_y
            self.rotation_y += dx * 0.5
            self.rotation_x += dy * 0.5
            self.last_x = event.x()
            self.last_y = event.y()
            self.update()

    def wheelEvent(self, event):
        self.zoom += event.angleDelta().y() * 0.05
        self.zoom = max(-50, min(5, self.zoom))
        self.update()

app = QApplication(sys.argv)
window = GameView()
window.resize(800, 600)
window.setWindowTitle("Игровой режим")
window.show()
sys.exit(app.exec_())
