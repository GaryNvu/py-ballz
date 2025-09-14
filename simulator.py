"""
Simulateur principal pour l'exécution de la simulation
"""
import pygame
import pygame.gfxdraw
import math
import os
from config import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from ball import Ball
from concentric_circles import ConcentricCircleSystem


class Simulator:
    def __init__(self, circle_color, ball_color, sound_file, ball_speed, mode, 
                 size_gain=0.5, speed_gain=0.1, num_circles=3, opening_percentage=30, rotation_speed=1.0, ball_size=10):
        self.circle_center_x = WINDOW_WIDTH // 2
        self.circle_center_y = WINDOW_HEIGHT // 2
        self.circle_radius = 200
        self.circle_color = COLORS[circle_color]
        self.mode = mode
        self.size_gain = size_gain
        self.speed_gain = speed_gain
        
        # Système de cercles concentriques pour le mode Poupées Russes
        self.concentric_system = None
        if mode == "Poupées Russes":
            self.concentric_system = ConcentricCircleSystem(
                self.circle_center_x, 
                self.circle_center_y, 
                self.circle_radius,
                num_circles,
                opening_percentage,
                rotation_speed,
                self.circle_color
            )
        
        # Créer la balle au centre
        self.ball = Ball(
            self.circle_center_x, 
            self.circle_center_y - 50,
            ball_size,  # Utiliser la taille configurée
            COLORS[ball_color], 
            ball_speed,
            mode
        )
        
        # Charger le son
        self.sound = None
        if sound_file and os.path.exists(f"sounds/{sound_file}"):
            try:
                self.sound = pygame.mixer.Sound(f"sounds/{sound_file}")
            except:
                print(f"Impossible de charger le son: {sound_file}")
        
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 18)
        
    def update(self):
        # Mettre à jour le système de cercles concentriques si nécessaire
        if self.concentric_system:
            self.concentric_system.update()
        
        collision = self.ball.update(
            self.circle_center_x, 
            self.circle_center_y, 
            self.circle_radius,
            self.size_gain,
            self.speed_gain,
            self.concentric_system
        )
        if collision and self.sound:
            self.sound.play()
    
    def draw(self, screen):
        screen.fill((40, 40, 40))
        
        # Dessiner selon le mode
        if self.mode == "Poupées Russes" and self.concentric_system:
            # Dessiner le système de cercles concentriques
            self.concentric_system.draw(screen)
        else:
            # Dessiner le cercle classique
            pygame.draw.circle(screen, self.circle_color, 
                             (self.circle_center_x, self.circle_center_y), 
                             self.circle_radius, 10)
        
        # Dessiner la balle
        self.ball.draw(screen)
        
        # Instructions et infos
        text = self.font.render("ESC: Retour au menu", True, (255, 255, 255))
        screen.blit(text, (10, 10))
        
        # Afficher les infos du mode
        mode_text = self.small_font.render(f"Mode: {self.mode}", True, (255, 255, 100))
        screen.blit(mode_text, (10, 40))
        
        if self.mode == "Croissance":
            size_text = self.small_font.render(f"Taille actuelle: {self.ball.radius:.1f}px", True, (100, 255, 100))
            screen.blit(size_text, (10, 60))
        elif self.mode == "Vitesse":
            speed = math.sqrt(self.ball.vx**2 + self.ball.vy**2)
            speed_text = self.small_font.render(f"Vitesse actuelle: {speed:.1f}", True, (100, 255, 100))
            screen.blit(speed_text, (10, 60))
        elif self.mode == "Poupées Russes":
            info_text = self.small_font.render(f"Cercles: {len(self.concentric_system.circles) if self.concentric_system else 0}", True, (255, 100, 255))
            screen.blit(info_text, (10, 60))
