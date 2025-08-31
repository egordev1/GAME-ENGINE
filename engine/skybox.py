# engine/skybox.py
import OpenGL.GL as gl
import numpy as np
from PIL import Image
import os


class Skybox:
    def __init__(self, panorama_path="textures/skybox/sky.jpg"):
        self.texture = None
        self.vao = None
        self.vbo = None
        self.ibo = None
        self.panorama_path = panorama_path
        self.setup()

    def setup(self):
        try:
            if not os.path.exists(self.panorama_path):
                raise FileNotFoundError(f"Панорама не найдена: {self.panorama_path}")

            # Загружаем панораму
            img = Image.open(self.panorama_path).convert("RGB")
            img = img.transpose(Image.FLIP_TOP_BOTTOM)  # Инвертируем Y
            width, height = img.size
            data = np.array(img, dtype=np.uint8)

            # Создаём кубическую текстуру
            self.texture = gl.glGenTextures(1)
            gl.glBindTexture(gl.GL_TEXTURE_CUBE_MAP, self.texture)

            # Генерируем 6 граней из панорамы
            face_size = 512
            for i, (u, v) in enumerate([
                (0.5, 0.5),  # right  (+X)
                (0.0, 0.5),  # left   (-X)
                (0.5, 0.0),  # top    (+Y)
                (0.5, 1.0),  # bottom (-Y)
                (0.25, 0.5), # front  (+Z)
                (0.75, 0.5)  # back   (-Z)
            ]):
                # Это упрощённо — в реальности нужно проецировать
                # Но для демо просто возьмём центральные участки
                face = np.zeros((face_size, face_size, 3), dtype=np.uint8)
                # Заполняем заглушкой (в реальном движке — raycast сферы)
                color = [(255, 0, 0), (0, 255, 0), (0, 0, 255),
                         (255, 255, 0), (255, 0, 255), (0, 255, 255)][i]
                face[:, :] = color
                gl.glTexImage2D(
                    gl.GL_TEXTURE_CUBE_MAP_POSITIVE_X + i,
                    0,
                    gl.GL_RGB,
                    face_size,
                    face_size,
                    0,
                    gl.GL_RGB,
                    gl.GL_UNSIGNED_BYTE,
                    face
                )

            # Настройки текстуры
            gl.glTexParameteri(gl.GL_TEXTURE_CUBE_MAP, gl.GL_TEXTURE_MIN_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_CUBE_MAP, gl.GL_TEXTURE_MAG_FILTER, gl.GL_LINEAR)
            gl.glTexParameteri(gl.GL_TEXTURE_CUBE_MAP, gl.GL_TEXTURE_WRAP_S, gl.GL_CLAMP_TO_EDGE)
            gl.glTexParameteri(gl.GL_TEXTURE_CUBE_MAP, gl.GL_TEXTURE_WRAP_T, gl.GL_CLAMP_TO_EDGE)
            gl.glTexParameteri(gl.GL_TEXTURE_CUBE_MAP, gl.GL_TEXTURE_WRAP_R, gl.GL_CLAMP_TO_EDGE)

            # Вершины куба (большой)
            vertices = [
                -100.0, -100.0, -100.0,
                 100.0, -100.0, -100.0,
                 100.0,  100.0, -100.0,
                -100.0,  100.0, -100.0,
                -100.0, -100.0,  100.0,
                 100.0, -100.0,  100.0,
                 100.0,  100.0,  100.0,
                -100.0,  100.0,  100.0
            ]

            indices = [
                0, 1, 2, 2, 3, 0,
                4, 5, 6, 6, 7, 4,
                0, 3, 7, 7, 4, 0,
                1, 2, 6, 6, 5, 1,
                2, 3, 7, 7, 6, 2,
                0, 4, 5, 5, 1, 0
            ]

            self.vbo = gl.glGenBuffers(1)
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.vbo)
            gl.glBufferData(gl.GL_ARRAY_BUFFER, len(vertices) * 4, (gl.GLfloat * len(vertices))(*vertices), gl.GL_STATIC_DRAW)

            self.ibo = gl.glGenBuffers(1)
            gl.glBindBuffer(gl.GL_ELEMENT_ARRAY_BUFFER, self.ibo)
            gl.glBufferData(gl.GL_ELEMENT_ARRAY_BUFFER, len(indices) * 4, (gl.GLuint * len(indices))(*indices), gl.GL_STATIC_DRAW)

            self.vao = gl.glGenVertexArrays(1)
            gl.glBindVertexArray(self.vao)
            gl.glBindBuffer(gl.GL_ARRAY_BUFFER, self.vbo)
            gl.glVertexAttribPointer(0, 3, gl.GL_FLOAT, gl.GL_FALSE, 0, None)
            gl.glEnableVertexAttribArray(0)
            gl.glBindBuffer(gl.GL_ELEMENT_ARRAY_BUFFER, self.ibo)

        except Exception as e:
            print("❌ Ошибка в Skybox.setup:", e)

    def render(self):
        try:
            if not self.vao or not self.ibo:
                return

            gl.glDisable(gl.GL_CULL_FACE)
            gl.glDepthFunc(gl.GL_LEQUAL)
            gl.glBindVertexArray(self.vao)
            gl.glBindTexture(gl.GL_TEXTURE_CUBE_MAP, self.texture)
            gl.glDrawElements(gl.GL_TRIANGLES, 36, gl.GL_UNSIGNED_INT, None)
            gl.glEnable(gl.GL_CULL_FACE)
            gl.glDepthFunc(gl.GL_LESS)
        except Exception as e:
            print("❌ Ошибка в Skybox.render:", e)