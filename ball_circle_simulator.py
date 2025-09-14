import pygame
import math
import os
import json
import random
from pathlib import Path

# Initialisation de pygame
pygame.init()
pygame.mixer.init()

# Constantes
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 600
FPS = 120
GRAVITY = 1.5
BOUNCE_DAMPING = 1  # Très peu de perte d'énergie pour maintenir le mouvement

# Modes de jeu
MODES = {
    "Classique": "Mode normal sans effets spéciaux",
    "Croissance": "La balle grossit à chaque collision",
    "Vitesse": "La balle accélère à chaque collision"
}

# Couleurs prédéfinies
COLORS = {
    "Rouge": (255, 0, 0),
    "Bleu": (0, 0, 255),
    "Vert": (0, 255, 0),
    "Jaune": (255, 255, 0),
    "Violet": (128, 0, 128),
    "Orange": (255, 165, 0),
    "Rose": (255, 192, 203),
    "Cyan": (0, 255, 255),
    "Blanc": (255, 255, 255),
    "Noir": (0, 0, 0)
}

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
        
    def update(self, circle_center_x, circle_center_y, circle_radius, size_gain_param=0.5, speed_gain_param=0.1):
        # Appliquer la gravité
        self.vy += GRAVITY
        
        # Mettre à jour la position
        self.x += self.vx
        self.y += self.vy
        
        # Vérifier les collisions avec le cercle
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
            
            return True  # Collision détectée
        
        return False  # Pas de collision
    
    def draw(self, screen):
        # Utiliser gfxdraw pour un rendu anti-aliasé plus lisse
        try:
            import pygame.gfxdraw
            pygame.gfxdraw.filled_circle(screen, int(self.x), int(self.y), self.radius, self.color)
            pygame.gfxdraw.aacircle(screen, int(self.x), int(self.y), self.radius, self.color)
        except ImportError:
            # Fallback vers le rendu standard si gfxdraw n'est pas disponible
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

class Menu:
    def __init__(self):
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.tiny_font = pygame.font.Font(None, 18)
        self.selected_circle_color = "Blanc"
        self.selected_ball_color = "Rouge"
        self.selected_sound = None
        self.ball_speed = 1.0
        self.sound_files = self.load_sound_files()
        self.selected_mode = "Classique"
        self.size_gain = 0.5  # Pour le mode croissance
        self.speed_gain = 0.1  # Pour le mode vitesse
        
        # Prévisualisation
        self.preview_ball = None
        self.preview_circle_x = 900
        self.preview_circle_y = 300
        self.preview_circle_radius = 120
        self.reset_preview()
        
    def reset_preview(self):
        """Remet la prévisualisation à zéro"""
        self.preview_ball = Ball(
            self.preview_circle_x, 
            self.preview_circle_y - 30,
            8, 
            COLORS[self.selected_ball_color], 
            self.ball_speed * 0.8,  # Un peu plus lent pour la preview
            self.selected_mode
        )
        
    def load_sound_files(self):
        """Charge la liste des fichiers audio disponibles"""
        sound_dir = Path("sounds")
        if not sound_dir.exists():
            sound_dir.mkdir()
            return []
        
        sound_files = []
        for ext in ['.wav', '.mp3', '.ogg']:
            sound_files.extend(sound_dir.glob(f'*{ext}'))
        
        return [f.name for f in sound_files]
    
    def update_preview(self):
        """Met à jour la prévisualisation"""
        if self.preview_ball:
            self.preview_ball.color = COLORS[self.selected_ball_color]
            self.preview_ball.mode = self.selected_mode
            collision = self.preview_ball.update(
                self.preview_circle_x, 
                self.preview_circle_y, 
                self.preview_circle_radius,
                self.size_gain,
                self.speed_gain
            )
    
    def draw(self, screen):
        screen.fill((50, 50, 50))
        
        # Ligne de séparation
        pygame.draw.line(screen, (100, 100, 100), (600, 0), (600, WINDOW_HEIGHT), 2)
        
        # Titre
        title = self.font.render("Configuration TikTok Ball Simulator", True, (255, 255, 255))
        screen.blit(title, (50, 30))
        
        y_offset = 80
        
        # Mode sélectionné
        text = self.small_font.render(f"Mode: {self.selected_mode}", True, (255, 255, 0))
        screen.blit(text, (50, y_offset))
        mode_desc = self.tiny_font.render(MODES[self.selected_mode], True, (150, 150, 150))
        screen.blit(mode_desc, (50, y_offset + 25))
        y_offset += 60
        
        # Couleur du cercle
        text = self.small_font.render(f"Couleur du cercle: {self.selected_circle_color}", True, (255, 255, 255))
        screen.blit(text, (50, y_offset))
        # Utiliser anti-aliasing pour l'aperçu
        try:
            import pygame.gfxdraw
            pygame.gfxdraw.filled_circle(screen, 350, y_offset + 10, 10, COLORS[self.selected_circle_color])
            pygame.gfxdraw.aacircle(screen, 350, y_offset + 10, 10, COLORS[self.selected_circle_color])
        except ImportError:
            pygame.draw.circle(screen, COLORS[self.selected_circle_color], (350, y_offset + 10), 10)
        y_offset += 40
        
        # Couleur de la balle
        text = self.small_font.render(f"Couleur de la balle: {self.selected_ball_color}", True, (255, 255, 255))
        screen.blit(text, (50, y_offset))
        # Utiliser anti-aliasing pour l'aperçu
        try:
            import pygame.gfxdraw
            pygame.gfxdraw.filled_circle(screen, 350, y_offset + 10, 10, COLORS[self.selected_ball_color])
            pygame.gfxdraw.aacircle(screen, 350, y_offset + 10, 10, COLORS[self.selected_ball_color])
        except ImportError:
            pygame.draw.circle(screen, COLORS[self.selected_ball_color], (350, y_offset + 10), 10)
        y_offset += 40
        
        # Vitesse de la balle
        text = self.small_font.render(f"Vitesse de la balle: {self.ball_speed:.1f}x", True, (255, 255, 255))
        screen.blit(text, (50, y_offset))
        y_offset += 40
        
        # Paramètres spécifiques au mode
        if self.selected_mode == "Croissance":
            text = self.small_font.render(f"Gain de taille: {self.size_gain:.1f}px", True, (100, 255, 100))
            screen.blit(text, (50, y_offset))
            y_offset += 40
        elif self.selected_mode == "Vitesse":
            text = self.small_font.render(f"Gain de vitesse: {self.speed_gain:.2f}", True, (100, 255, 100))
            screen.blit(text, (50, y_offset))
            y_offset += 40
        
        # Son sélectionné
        sound_text = self.selected_sound if self.selected_sound else "Aucun"
        text = self.small_font.render(f"Son: {sound_text}", True, (255, 255, 255))
        screen.blit(text, (50, y_offset))
        y_offset += 60
        
        # Instructions
        instructions = [
            "CONTRÔLES:",
            "M: Changer mode",
            "1-9: Couleur cercle",
            "Q-P: Couleur balle",
            "↑/↓: Vitesse",
            "S: Changer son",
            "ESPACE: Simulation",
            "ESC: Quitter"
        ]
        
        if self.selected_mode == "Croissance":
            instructions.insert(5, "←/→: Gain taille")
        elif self.selected_mode == "Vitesse":
            instructions.insert(5, "←/→: Gain vitesse")
        
        for instruction in instructions:
            color = (255, 255, 100) if instruction == "CONTRÔLES:" else (200, 200, 200)
            text = self.tiny_font.render(instruction, True, color)
            screen.blit(text, (50, y_offset))
            y_offset += 20
        
        # PRÉVISUALISATION
        preview_title = self.small_font.render("PRÉVISUALISATION", True, (255, 255, 100))
        screen.blit(preview_title, (700, 50))
        
        # Fond de la prévisualisation
        pygame.draw.rect(screen, (30, 30, 30), (620, 80, 560, 500))
        pygame.draw.rect(screen, (100, 100, 100), (620, 80, 560, 500), 2)
        
        # Cercle de prévisualisation
        try:
            import pygame.gfxdraw
            pygame.gfxdraw.aacircle(screen, self.preview_circle_x, self.preview_circle_y, self.preview_circle_radius, COLORS[self.selected_circle_color])
            # Dessiner le contour avec une épaisseur
            for i in range(3):
                pygame.gfxdraw.aacircle(screen, self.preview_circle_x, self.preview_circle_y, self.preview_circle_radius - i, COLORS[self.selected_circle_color])
        except ImportError:
            pygame.draw.circle(screen, COLORS[self.selected_circle_color], 
                             (self.preview_circle_x, self.preview_circle_y), 
                             self.preview_circle_radius, 3)
        
        # Balle de prévisualisation
        if self.preview_ball:
            self.preview_ball.draw(screen)
        
        # Info mode dans la préview
        if self.selected_mode != "Classique":
            mode_info = self.tiny_font.render(f"Mode: {self.selected_mode}", True, (150, 255, 150))
            screen.blit(mode_info, (630, 90))
            
            if self.selected_mode == "Croissance" and self.preview_ball:
                size_info = self.tiny_font.render(f"Taille: {self.preview_ball.radius:.1f}px", True, (150, 255, 150))
                screen.blit(size_info, (630, 110))
            elif self.selected_mode == "Vitesse" and self.preview_ball:
                speed = math.sqrt(self.preview_ball.vx**2 + self.preview_ball.vy**2)
                speed_info = self.tiny_font.render(f"Vitesse: {speed:.1f}", True, (150, 255, 150))
                screen.blit(speed_info, (630, 110))

class Simulator:
    def __init__(self, circle_color, ball_color, sound_file, ball_speed, mode, size_gain=0.5, speed_gain=0.1):
        self.circle_center_x = WINDOW_WIDTH // 2
        self.circle_center_y = WINDOW_HEIGHT // 2
        self.circle_radius = 200
        self.circle_color = COLORS[circle_color]
        self.mode = mode
        self.size_gain = size_gain
        self.speed_gain = speed_gain
        
        # Créer la balle au centre
        self.ball = Ball(
            self.circle_center_x, 
            self.circle_center_y - 50,
            10, 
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
        collision = self.ball.update(
            self.circle_center_x, 
            self.circle_center_y, 
            self.circle_radius,
            self.size_gain,
            self.speed_gain
        )
        if collision and self.sound:
            self.sound.play()
    
    def draw(self, screen):
        screen.fill((0, 0, 0))
        
        # Dessiner le cercle
        try:
            import pygame.gfxdraw
            pygame.gfxdraw.aacircle(screen, self.circle_center_x, self.circle_center_y, self.circle_radius, self.circle_color)
            # Dessiner le contour avec une épaisseur
            for i in range(3):
                pygame.gfxdraw.aacircle(screen, self.circle_center_x, self.circle_center_y, self.circle_radius - i, self.circle_color)
        except ImportError:
            pygame.draw.circle(screen, self.circle_color, 
                             (self.circle_center_x, self.circle_center_y), 
                             self.circle_radius, 3)
        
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

def main():
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("TikTok Ball Simulator")
    clock = pygame.time.Clock()
    
    menu = Menu()
    simulator = None
    in_menu = True
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if in_menu:
                    # Gestion du menu
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    
                    elif event.key == pygame.K_SPACE:
                        # Lancer la simulation
                        simulator = Simulator(
                            menu.selected_circle_color,
                            menu.selected_ball_color,
                            menu.selected_sound,
                            menu.ball_speed,
                            menu.selected_mode,
                            menu.size_gain,
                            menu.speed_gain
                        )
                        in_menu = False
                    
                    # Changer de mode
                    elif event.key == pygame.K_m:
                        modes_list = list(MODES.keys())
                        current_index = modes_list.index(menu.selected_mode)
                        next_index = (current_index + 1) % len(modes_list)
                        menu.selected_mode = modes_list[next_index]
                        menu.reset_preview()  # Reset preview avec nouveau mode
                    
                    # Changer couleur du cercle (touches 1-9)
                    elif pygame.K_1 <= event.key <= pygame.K_9:
                        color_index = event.key - pygame.K_1
                        color_list = list(COLORS.keys())
                        if color_index < len(color_list):
                            menu.selected_circle_color = color_list[color_index]
                    
                    # Changer couleur de la balle (touches Q-P)
                    elif event.key in [pygame.K_q, pygame.K_w, pygame.K_e, pygame.K_r, pygame.K_t, 
                                     pygame.K_y, pygame.K_u, pygame.K_i, pygame.K_o, pygame.K_p]:
                        key_map = {
                            pygame.K_q: 0, pygame.K_w: 1, pygame.K_e: 2, pygame.K_r: 3, pygame.K_t: 4,
                            pygame.K_y: 5, pygame.K_u: 6, pygame.K_i: 7, pygame.K_o: 8, pygame.K_p: 9
                        }
                        color_index = key_map[event.key]
                        color_list = list(COLORS.keys())
                        if color_index < len(color_list):
                            menu.selected_ball_color = color_list[color_index]
                            menu.reset_preview()  # Reset preview avec nouvelle couleur
                    
                    # Ajuster vitesse
                    elif event.key == pygame.K_UP:
                        menu.ball_speed = min(3.0, menu.ball_speed + 0.1)
                        menu.reset_preview()  # Reset preview avec nouvelle vitesse
                    elif event.key == pygame.K_DOWN:
                        menu.ball_speed = max(0.1, menu.ball_speed - 0.1)
                        menu.reset_preview()  # Reset preview avec nouvelle vitesse
                    
                    # Ajuster paramètres spécifiques au mode
                    elif event.key == pygame.K_LEFT:
                        if menu.selected_mode == "Croissance":
                            menu.size_gain = max(0.1, menu.size_gain - 0.1)
                        elif menu.selected_mode == "Vitesse":
                            menu.speed_gain = max(0.01, menu.speed_gain - 0.01)
                    elif event.key == pygame.K_RIGHT:
                        if menu.selected_mode == "Croissance":
                            menu.size_gain = min(2.0, menu.size_gain + 0.1)
                        elif menu.selected_mode == "Vitesse":
                            menu.speed_gain = min(0.5, menu.speed_gain + 0.01)
                    
                    # Changer son
                    elif event.key == pygame.K_s:
                        if menu.sound_files:
                            if menu.selected_sound is None:
                                menu.selected_sound = menu.sound_files[0]
                            else:
                                current_index = menu.sound_files.index(menu.selected_sound)
                                next_index = (current_index + 1) % len(menu.sound_files)
                                menu.selected_sound = menu.sound_files[next_index]
                        else:
                            menu.selected_sound = None
                
                else:
                    # Gestion de la simulation
                    if event.key == pygame.K_ESCAPE:
                        in_menu = True
                        simulator = None
        
        # Mise à jour et affichage
        if in_menu:
            menu.update_preview()  # Mettre à jour la prévisualisation
            menu.draw(screen)
        else:
            simulator.update()
            simulator.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()

if __name__ == "__main__":
    main()
