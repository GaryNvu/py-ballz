"""
Système de cercles concentriques avec ouvertures rotatives pour le mode Poupées Russes
"""
import pygame
import math
from config import COLORS


class ConcentricCircle:
    def __init__(self, center_x, center_y, radius, color, opening_percentage=30, rotation_speed=1.0):
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.color = color
        self.opening_percentage = opening_percentage  # Pourcentage d'ouverture (0-100)
        self.rotation_speed = rotation_speed  # Vitesse de rotation en degrés par frame
        self.current_angle = 0  # Angle actuel de l'ouverture
        
    def update(self):
        """Met à jour la rotation de l'ouverture"""
        self.current_angle += self.rotation_speed
        if self.current_angle >= 360:
            self.current_angle -= 360
    
    def draw(self, screen):
        """Dessine le cercle avec son ouverture"""
        if self.opening_percentage >= 100:
            return  # Cercle complètement ouvert, ne pas dessiner
        
        # Calculer l'angle d'ouverture en radians
        opening_angle_rad = (self.opening_percentage / 100) * 2 * math.pi
        start_angle = math.radians(self.current_angle) - opening_angle_rad / 2
        end_angle = math.radians(self.current_angle) + opening_angle_rad / 2
        
        # Dessiner l'arc avec anti-aliasing si possible
        try:
            import pygame.gfxdraw
            # Dessiner plusieurs arcs fins pour créer l'épaisseur
            for thickness in range(3):
                self._draw_arc_gfx(screen, self.radius - thickness, start_angle, end_angle)
        except ImportError:
            # Fallback vers pygame standard
            self._draw_arc_standard(screen, start_angle, end_angle)
    
    def _draw_arc_gfx(self, screen, radius, start_angle, end_angle):
        """Dessine un arc avec gfxdraw"""
        import pygame.gfxdraw
        
        # Convertir en degrés pour gfxdraw
        start_deg = int(math.degrees(start_angle))
        end_deg = int(math.degrees(end_angle))
        
        # S'assurer que l'arc va dans le bon sens
        if end_deg < start_deg:
            end_deg += 360
        
        # Dessiner l'arc point par point pour un meilleur contrôle
        for angle_deg in range(start_deg, end_deg, 2):
            angle_rad = math.radians(angle_deg)
            x = int(self.center_x + radius * math.cos(angle_rad))
            y = int(self.center_y + radius * math.sin(angle_rad))
            
            if 0 <= x < screen.get_width() and 0 <= y < screen.get_height():
                pygame.gfxdraw.pixel(screen, x, y, self.color)
    
    def _draw_arc_standard(self, screen, start_angle, end_angle):
        """Dessine un arc avec pygame standard"""
        # Créer une surface temporaire pour dessiner l'arc
        temp_surface = pygame.Surface((self.radius * 2 + 10, self.radius * 2 + 10), pygame.SRCALPHA)
        center_temp = (self.radius + 5, self.radius + 5)
        
        # Dessiner un cercle complet puis masquer la partie ouverte
        pygame.draw.circle(temp_surface, self.color, center_temp, self.radius, 3)
        
        # Créer un masque pour l'ouverture
        mask_surface = pygame.Surface((self.radius * 2 + 10, self.radius * 2 + 10), pygame.SRCALPHA)
        
        # Dessiner le secteur à masquer
        opening_angle_deg = (self.opening_percentage / 100) * 360
        start_deg = self.current_angle - opening_angle_deg / 2
        end_deg = self.current_angle + opening_angle_deg / 2
        
        # Points pour le secteur
        points = [center_temp]
        for angle in range(int(start_deg), int(end_deg) + 1, 2):
            x = center_temp[0] + (self.radius + 5) * math.cos(math.radians(angle))
            y = center_temp[1] + (self.radius + 5) * math.sin(math.radians(angle))
            points.append((x, y))
        points.append(center_temp)
        
        if len(points) > 2:
            pygame.draw.polygon(mask_surface, (255, 255, 255, 255), points)
        
        # Appliquer le masque
        temp_surface.set_colorkey((255, 255, 255))
        temp_surface.blit(mask_surface, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        
        # Blitter sur l'écran principal
        screen.blit(temp_surface, (self.center_x - self.radius - 5, self.center_y - self.radius - 5))
    
    def check_collision(self, ball_x, ball_y, ball_radius):
        """Vérifie la collision avec la balle en tenant compte de l'ouverture"""
        # Distance du centre de la balle au centre du cercle
        dx = ball_x - self.center_x
        dy = ball_y - self.center_y
        distance = math.sqrt(dx**2 + dy**2)
        
        # Vérifier si la balle est à la bonne distance du cercle
        if not (self.radius - ball_radius <= distance <= self.radius + ball_radius):
            return False, None, None
        
        # Calculer l'angle de la balle par rapport au centre
        ball_angle = math.degrees(math.atan2(dy, dx))
        if ball_angle < 0:
            ball_angle += 360
        
        # Calculer les angles de l'ouverture
        opening_angle = self.opening_percentage / 100 * 360
        opening_start = (self.current_angle - opening_angle / 2) % 360
        opening_end = (self.current_angle + opening_angle / 2) % 360
        
        # Vérifier si la balle est dans l'ouverture
        in_opening = False
        if opening_start <= opening_end:
            in_opening = opening_start <= ball_angle <= opening_end
        else:  # L'ouverture traverse 0°
            in_opening = ball_angle >= opening_start or ball_angle <= opening_end
        
        if in_opening:
            return False, None, None  # Pas de collision, balle dans l'ouverture
        
        # Collision détectée, calculer la normale
        if distance > 0:
            normal_x = dx / distance
            normal_y = dy / distance
        else:
            normal_x, normal_y = 1, 0
        
        return True, normal_x, normal_y


class ConcentricCircleSystem:
    def __init__(self, center_x, center_y, max_radius, num_circles, opening_percentage, rotation_speed, color):
        self.center_x = center_x
        self.center_y = center_y
        self.circles = []
        
        # Créer les cercles concentriques
        for i in range(num_circles):
            radius = max_radius * (i + 1) / num_circles
            # Vitesse de rotation différente pour chaque cercle
            circle_rotation_speed = rotation_speed * (1 + i * 0.3)
            # Décalage initial pour créer un effet visuel
            circle = ConcentricCircle(center_x, center_y, radius, color, opening_percentage, circle_rotation_speed)
            circle.current_angle = i * (360 / num_circles)  # Décalage initial
            self.circles.append(circle)
    
    def update(self):
        """Met à jour tous les cercles"""
        for circle in self.circles:
            circle.update()
    
    def draw(self, screen):
        """Dessine tous les cercles"""
        # Dessiner du plus grand au plus petit pour l'effet visuel
        for circle in reversed(self.circles):
            circle.draw(screen)
    
    def check_collisions(self, ball_x, ball_y, ball_radius):
        """Vérifie les collisions avec tous les cercles"""
        collisions = []
        
        for circle in self.circles:
            collision, normal_x, normal_y = circle.check_collision(ball_x, ball_y, ball_radius)
            if collision:
                collisions.append((circle, normal_x, normal_y))
        
        return collisions
