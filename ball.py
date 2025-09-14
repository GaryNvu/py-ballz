"""
Classe Ball pour la gestion de la balle et de sa physique
"""
import pygame
import pygame.gfxdraw
import math
import random
from config import GRAVITY, BOUNCE_DAMPING


class Ball:
    def __init__(self, x, y, radius, color, speed_multiplier=1.0, mode="Classique"):
        self.x = x
        self.y = y
        self.initial_radius = radius
        self.radius = radius
        self.color = color
        # Direction aléatoire
        angle = random.uniform(0, 2 * math.pi)
        base_speed = 3 * speed_multiplier
        self.vx = base_speed * math.cos(angle)
        self.vy = base_speed * math.sin(angle)
        self.speed_multiplier = speed_multiplier
        self.mode = mode
        self.size_gain = 0  # Pour le mode croissance
        self.speed_gain = 0  # Pour le mode vitesse
        
    def reset(self, x, y):
        """Remet la balle à sa position et état initial"""
        self.x = x
        self.y = y
        self.radius = self.initial_radius
        # Nouvelle direction aléatoire
        angle = random.uniform(0, 2 * math.pi)
        base_speed = 3 * self.speed_multiplier
        self.vx = base_speed * math.cos(angle)
        self.vy = base_speed * math.sin(angle)
        self.size_gain = 0
        self.speed_gain = 0
        
    def update(self, circle_center_x, circle_center_y, circle_radius, size_gain_param=0.5, speed_gain_param=0.1, concentric_system=None):
        # Appliquer la gravité
        self.vy += GRAVITY
        
        # Mettre à jour la position
        self.x += self.vx
        self.y += self.vy
        
        collision_detected = False
        
        # Gestion des collisions selon le mode
        if concentric_system is not None:
            # Mode Poupées Russes - collision avec système concentrique
            collisions = concentric_system.check_collisions(self.x, self.y, self.radius)
            
            for circle, normal_x, normal_y in collisions:
                # Repositionner la balle
                overlap = self.radius + 3  # Marge de sécurité
                self.x -= normal_x * overlap
                self.y -= normal_y * overlap
                
                # Calculer la réflexion
                dot_product = self.vx * normal_x + self.vy * normal_y
                self.vx = (self.vx - 2 * dot_product * normal_x) * BOUNCE_DAMPING
                self.vy = (self.vy - 2 * dot_product * normal_y) * BOUNCE_DAMPING
                
                collision_detected = True
                break  # Une seule collision à la fois
        
        else:
            # Modes classiques - collision avec cercle simple
            dx = self.x - circle_center_x
            dy = self.y - circle_center_y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance + self.radius >= circle_radius:
                # Collision détectée
                # Normaliser le vecteur de distance
                if distance > 0:
                    dx /= distance
                    dy /= distance
                
                # Repositionner la balle à l'intérieur du cercle
                self.x = circle_center_x + dx * (circle_radius - self.radius)
                self.y = circle_center_y + dy * (circle_radius - self.radius)
                
                # Calculer la réflexion
                dot_product = self.vx * dx + self.vy * dy
                self.vx = (self.vx - 2 * dot_product * dx) * BOUNCE_DAMPING
                self.vy = (self.vy - 2 * dot_product * dy) * BOUNCE_DAMPING
                
                # Appliquer les effets selon le mode
                if self.mode == "Croissance":
                    self.size_gain += size_gain_param
                    self.radius = min(self.initial_radius + self.size_gain, circle_radius * 1)  # Limite à 100% du cercle
                elif self.mode == "Vitesse":
                    self.speed_gain += speed_gain_param
                    speed_boost = 1 + self.speed_gain
                    current_speed = math.sqrt(self.vx**2 + self.vy**2)
                    if current_speed > 0:
                        self.vx = (self.vx / current_speed) * (current_speed * (1 + speed_gain_param))
                        self.vy = (self.vy / current_speed) * (current_speed * (1 + speed_gain_param))
                
                collision_detected = True
        
        return collision_detected
    
    def draw(self, screen):
        # Anti-aliasing simple pour la balle
        x, y = int(self.x), int(self.y)
        radius = int(self.radius)
        
        # Dessiner le cercle rempli
        pygame.gfxdraw.filled_circle(screen, x, y, radius, self.color)
        
        # Ajouter le contour anti-aliasé
        pygame.gfxdraw.aacircle(screen, x, y, radius, self.color)
