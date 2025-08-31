# engine/physics.py
import numpy as np
from typing import List, Dict, Optional

class Collider:
    """Базовый класс коллайдера"""
    
    def __init__(self, is_trigger: bool = False):
        self.is_trigger = is_trigger
        self.enabled = True
        
    def check_collision(self, other: 'Collider') -> bool:
        """Проверяет столкновение с другим коллайдером"""
        return False

class BoxCollider(Collider):
    """Коллайдер в форме box"""
    
    def __init__(self, size: list = [1, 1, 1], center: list = [0, 0, 0], is_trigger: bool = False):
        super().__init__(is_trigger)
        self.size = np.array(size, dtype=float)
        self.center = np.array(center, dtype=float)
        
    def check_collision(self, other: Collider) -> bool:
        if isinstance(other, BoxCollider):
            # AABB collision detection
            self_min = self.center - self.size / 2
            self_max = self.center + self.size / 2
            other_min = other.center - other.size / 2
            other_max = other.center + other.size / 2
            
            return (self_max[0] > other_min[0] and self_min[0] < other_max[0] and
                    self_max[1] > other_min[1] and self_min[1] < other_max[1] and
                    self_max[2] > other_min[2] and self_min[2] < other_max[2])
        return False

class SphereCollider(Collider):
    """Коллайдер в форме сферы"""
    
    def __init__(self, radius: float = 0.5, center: list = [0, 0, 0], is_trigger: bool = False):
        super().__init__(is_trigger)
        self.radius = radius
        self.center = np.array(center, dtype=float)
        
    def check_collision(self, other: Collider) -> bool:
        if isinstance(other, SphereCollider):
            distance = np.linalg.norm(self.center - other.center)
            return distance < (self.radius + other.radius)
        elif isinstance(other, BoxCollider):
            # Sphere-AABB collision
            closest_point = np.clip(self.center, other.center - other.size/2, other.center + other.size/2)
            distance = np.linalg.norm(self.center - closest_point)
            return distance < self.radius
        return False

class Rigidbody:
    """Компонент физического тела"""
    
    def __init__(self, mass: float = 1.0, use_gravity: bool = True):
        self.mass = mass
        self.use_gravity = use_gravity
        self.velocity = np.array([0.0, 0.0, 0.0], dtype=float)
        self.angular_velocity = np.array([0.0, 0.0, 0.0], dtype=float)
        self.drag = 0.1
        self.angular_drag = 0.05
        self.is_kinematic = False
        self.colliders: List[Collider] = []
        
    def add_force(self, force: list):
        """Добавляет силу к телу"""
        if not self.is_kinematic:
            self.velocity += np.array(force, dtype=float) / self.mass
            
    def add_torque(self, torque: list):
        """Добавляет вращающую силу"""
        if not self.is_kinematic:
            self.angular_velocity += np.array(torque, dtype=float) / self.mass

class PhysicsEngine:
    """Движок физики"""
    
    def __init__(self, gravity: float = -9.81):
        self.gravity = np.array([0.0, gravity, 0.0], dtype=float)
        self.rigidbodies: List[Rigidbody] = []
        self.colliders: List[Collider] = []
        self.collision_events = []
        
    def add_rigidbody(self, rigidbody: Rigidbody):
        """Добавляет физическое тело"""
        self.rigidbodies.append(rigidbody)
        
    def add_collider(self, collider: Collider):
        """Добавляет коллайдер"""
        self.colliders.append(collider)
        
    def update(self, delta_time: float):
        """Обновляет физику"""
        self.collision_events.clear()
        
        # Обновляем rigidbodies
        for rb in self.rigidbodies:
            if not rb.is_kinematic:
                # Применяем гравитацию
                if rb.use_gravity:
                    rb.velocity += self.gravity * delta_time
                    
                # Применяем сопротивление
                rb.velocity *= (1 - rb.drag * delta_time)
                rb.angular_velocity *= (1 - rb.angular_drag * delta_time)
                
        # Проверяем коллизии
        self.check_collisions()
        
    def check_collisions(self):
        """Проверяет столкновения между всеми коллайдерами"""
        for i, collider1 in enumerate(self.colliders):
            if not collider1.enabled:
                continue
                
            for j, collider2 in enumerate(self.colliders[i+1:], i+1):
                if not collider2.enabled:
                    continue
                    
                if collider1.check_collision(collider2):
                    self.collision_events.append({
                        'collider1': collider1,
                        'collider2': collider2,
                        'is_trigger': collider1.is_trigger or collider2.is_trigger
                    })
                    
    def raycast(self, origin: list, direction: list, max_distance: float = 100.0) -> Optional[dict]:
        """Бросает луч и возвращает информацию о пересечении"""
        direction = np.array(direction, dtype=float)
        direction = direction / np.linalg.norm(direction)  # Нормализуем
        
        closest_hit = None
        min_distance = max_distance
        
        for collider in self.colliders:
            if not collider.enabled:
                continue
                
            if isinstance(collider, SphereCollider):
                # Ray-sphere intersection
                oc = origin - collider.center
                a = np.dot(direction, direction)
                b = 2.0 * np.dot(oc, direction)
                c = np.dot(oc, oc) - collider.radius * collider.radius
                discriminant = b * b - 4 * a * c
                
                if discriminant >= 0:
                    t = (-b - np.sqrt(discriminant)) / (2.0 * a)
                    if 0 < t < min_distance:
                        min_distance = t
                        hit_point = origin + t * direction
                        closest_hit = {
                            'collider': collider,
                            'point': hit_point,
                            'distance': t,
                            'normal': (hit_point - collider.center) / collider.radius
                        }
                        
        return closest_hit