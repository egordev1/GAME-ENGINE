# engine/particle_system.py
import numpy as np
import random
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class Particle:
    position: np.ndarray
    velocity: np.ndarray
    color: list
    lifetime: float
    max_lifetime: float
    size: float
    rotation: float

class ParticleSystem:
    """Система частиц"""
    
    def __init__(self, max_particles: int = 1000):
        self.max_particles = max_particles
        self.particles: List[Particle] = []
        self.emitters: List[Dict] = []
        self.gravity = np.array([0.0, -9.81, 0.0])
        
    def create_emitter(self, position: list, 
                      emit_rate: float = 10.0,
                      particle_lifetime: float = 2.0,
                      start_color: list = [1.0, 1.0, 1.0],
                      end_color: list = [1.0, 0.0, 0.0],
                      start_size: float = 0.1,
                      end_size: float = 0.0,
                      velocity_range: list = [[-1, -1, -1], [1, 1, 1]]):
        """Создает эмиттер частиц"""
        emitter = {
            'position': np.array(position, dtype=float),
            'emit_rate': emit_rate,
            'particle_lifetime': particle_lifetime,
            'start_color': start_color,
            'end_color': end_color,
            'start_size': start_size,
            'end_size': end_size,
            'velocity_range': velocity_range,
            'accumulator': 0.0
        }
        self.emitters.append(emitter)
        return emitter
        
    def update(self, delta_time: float):
        """Обновляет систему частиц"""
        # Обновляем эмиттеры
        for emitter in self.emitters:
            emitter['accumulator'] += emitter['emit_rate'] * delta_time
            
            while emitter['accumulator'] >= 1.0 and len(self.particles) < self.max_particles:
                self.emit_particle(emitter)
                emitter['accumulator'] -= 1.0
                
        # Обновляем частицы
        for particle in self.particles[:]:
            particle.lifetime -= delta_time
            if particle.lifetime <= 0:
                self.particles.remove(particle)
                continue
                
            # Обновляем физику
            particle.velocity += self.gravity * delta_time
            particle.position += particle.velocity * delta_time
            
            # Обновляем rotation
            particle.rotation += np.linalg.norm(particle.velocity) * delta_time
            
    def emit_particle(self, emitter: Dict):
        """Создает новую частицу"""
        # Генерируем случайную velocity
        vel_min = np.array(emitter['velocity_range'][0])
        vel_max = np.array(emitter['velocity_range'][1])
        velocity = np.array([random.uniform(vel_min[i], vel_max[i]) for i in range(3)])
        
        particle = Particle(
            position=emitter['position'].copy(),
            velocity=velocity,
            color=emitter['start_color'][:],
            lifetime=emitter['particle_lifetime'],
            max_lifetime=emitter['particle_lifetime'],
            size=emitter['start_size'],
            rotation=random.uniform(0, 360)
        )
        self.particles.append(particle)
        
    def render(self):
        """Рендерит частицы"""
        for particle in self.particles:
            # Вычисляем интерполяцию
            t = 1.0 - (particle.lifetime / particle.max_lifetime)
            
            # Интерполируем цвет
            color = [
                particle.color[0] * (1-t) + self.emitters[0]['end_color'][0] * t,
                particle.color[1] * (1-t) + self.emitters[0]['end_color'][1] * t,
                particle.color[2] * (1-t) + self.emitters[0]['end_color'][2] * t
            ]
            
            # Интерполируем размер
            size = particle.size * (1-t) + self.emitters[0]['end_size'] * t
            
            # Рендерим частицу
            gl.glPushMatrix()
            gl.glTranslatef(*particle.position)
            gl.glRotatef(particle.rotation, 0, 1, 0)
            gl.glColor3f(*color)
            
            # Простой квадрат для частицы
            gl.glBegin(gl.GL_QUADS)
            gl.glVertex3f(-size, -size, 0)
            gl.glVertex3f(size, -size, 0)
            gl.glVertex3f(size, size, 0)
            gl.glVertex3f(-size, size, 0)
            gl.glEnd()
            
            gl.glPopMatrix()
            
    def clear(self):
        """Очищает все частицы"""
        self.particles.clear()
        
    def explode(self, position: list, count: int = 50, power: float = 5.0):
        """Создает взрыв частиц"""
        for _ in range(count):
            velocity = np.array([
                random.uniform(-1, 1),
                random.uniform(-1, 1),
                random.uniform(-1, 1)
            ])
            velocity = velocity / np.linalg.norm(velocity) * power
            
            particle = Particle(
                position=np.array(position, dtype=float),
                velocity=velocity,
                color=[1.0, 0.5, 0.0],
                lifetime=random.uniform(1.0, 3.0),
                max_lifetime=3.0,
                size=random.uniform(0.05, 0.2),
                rotation=random.uniform(0, 360)
            )
            self.particles.append(particle)