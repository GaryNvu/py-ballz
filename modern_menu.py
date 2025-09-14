"""
Interface de menu moderne avec widgets GUI interactifs
"""
import pygame
import pygame.gfxdraw
import math
from pathlib import Path
from config import WINDOW_HEIGHT, WINDOW_WIDTH, COLORS, MODES
from ball import Ball
from utils import load_sound_files
from concentric_circles import ConcentricCircleSystem
from gui_widgets import Button, Slider, DropDown, InputField, ColorPicker, ArrowSelector


class ModernMenu:
    def __init__(self):
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.tiny_font = pygame.font.Font(None, 18)
        
        # Paramètres de configuration
        self.selected_circle_color = "Blanc"
        self.selected_ball_color = "Rouge"
        self.selected_sound = None
        self.ball_speed = 1.0
        self.ball_size = 10  # Nouvelle propriété pour la taille de la balle
        self.sound_files = load_sound_files()
        self.selected_mode = "Classique"
        self.size_gain = 0.5
        self.speed_gain = 0.1
        self.num_circles = 3
        self.opening_percentage = 30
        self.rotation_speed = 1.0
        
        # Prévisualisation format TikTok (9:16) - Plus grande
        self.preview_ball = None
        self.preview_width = 306  # Largeur augmentée
        self.preview_height = 544  # Hauteur pour ratio 9:16 (280 * 16/9 ≈ 497)
        self.preview_x = 865  # Position X ajustée
        self.preview_y = 30   # Position Y ajustée
        self.preview_circle_x = self.preview_x + self.preview_width // 2
        self.preview_circle_y = self.preview_y + self.preview_height // 2
        self.preview_circle_radius = 110  # Rayon adapté à la nouvelle taille
        self.preview_concentric_system = None
        
        # Widgets GUI
        self.widgets = []
        self.create_widgets()
        self.reset_preview()
        
    def create_widgets(self):
        """Crée tous les widgets de l'interface"""
        self.widgets.clear()
        
        # Colonnes pour organiser l'espace
        col1_x = 50    # Colonne de gauche
        col2_x = 350   # Colonne du milieu
        start_y = 80
        
        # === SECTION 1: MODE ET PARAMÈTRES PRINCIPAUX ===
        
        # Sélecteur de mode avec flèches
        mode_options = list(MODES.keys())
        self.mode_selector = ArrowSelector(
            col1_x, start_y, 280, 40, mode_options, 
            mode_options.index(self.selected_mode),
            self.small_font, self.on_mode_change
        )
        self.widgets.append(self.mode_selector)
        
        # Input pour la taille de la balle (à côté du mode)
        self.ball_size_input = InputField(
            col1_x, start_y + 100, 80, 30, str(self.ball_size),
            self.small_font, self.on_ball_size_change, "int"
        )
        self.widgets.append(self.ball_size_input)
        
        # Curseur de vitesse (sous le mode)
        self.speed_slider = Slider(
            col1_x + 125, start_y + 100, 155, 25, 0.1, 3.0, self.ball_speed,
            self.on_speed_change
        )
        self.widgets.append(self.speed_slider)
        start_y += 200
        
        # === SECTION 2: COULEURS ===
        
        # Sélecteur de couleur du cercle - Plus compact
        self.circle_color_picker = ColorPicker(
            col1_x, start_y, 280, 80, COLORS,
            list(COLORS.keys()).index(self.selected_circle_color),
            self.on_circle_color_change
        )
        self.widgets.append(self.circle_color_picker)
        
        # Sélecteur de couleur de la balle - Plus compact
        self.ball_color_picker = ColorPicker(
            col1_x, start_y + 125, 280, 80, COLORS,
            list(COLORS.keys()).index(self.selected_ball_color),
            self.on_ball_color_change
        )
        self.widgets.append(self.ball_color_picker)
        start_y += 200
        
        # === SECTION 3: PARAMÈTRES SPÉCIFIQUES AU MODE ===
        
        # Paramètres spécifiques au mode
        self.create_mode_specific_widgets(start_y)
        start_y += 120
        
        # === SECTION 4: AUDIO ===
        
        # Sélecteur de son
        if self.sound_files:
            sound_options = ["Aucun"] + self.sound_files
            selected_sound_index = 0
            if self.selected_sound:
                try:
                    selected_sound_index = sound_options.index(self.selected_sound)
                except ValueError:
                    selected_sound_index = 0
            
            self.sound_dropdown = DropDown(
                col1_x, start_y, 250, 35, sound_options,
                selected_sound_index, self.small_font, self.on_sound_change
            )
            self.widgets.append(self.sound_dropdown)
        
        # === SECTION 5: BOUTONS D'ACTION ===
        
        # Boutons en bas, bien espacés
        button_y = WINDOW_HEIGHT - 70
        self.start_button = Button(
            col1_x, button_y, 180, 50, "DÉMARRER",
            self.small_font, self.on_start_simulation
        )
        self.widgets.append(self.start_button)
        
        self.quit_button = Button(
            col1_x + 200, button_y, 120, 50, "QUITTER",
            self.small_font, self.on_quit
        )
        self.widgets.append(self.quit_button)
    
    def create_mode_specific_widgets(self, start_y):
        """Crée les widgets spécifiques au mode sélectionné"""
        # Supprimer les anciens widgets spécifiques au mode
        self.mode_specific_widgets = []
        col1_x = 50
        col2_x = 200
        
        if self.selected_mode == "Croissance":
            self.size_gain_slider = Slider(
                col1_x, start_y, 250, 25, 0.1, 2.0, self.size_gain,
                self.on_size_gain_change
            )
            self.widgets.append(self.size_gain_slider)
            self.mode_specific_widgets.append(self.size_gain_slider)
            
        elif self.selected_mode == "Vitesse":
            self.speed_gain_slider = Slider(
                col1_x, start_y, 250, 25, 0.01, 0.5, self.speed_gain,
                self.on_speed_gain_change
            )
            self.widgets.append(self.speed_gain_slider)
            self.mode_specific_widgets.append(self.speed_gain_slider)
            
        elif self.selected_mode == "Poupées Russes":
            # Nombre de cercles
            self.num_circles_input = InputField(
                col1_x, start_y, 80, 30, str(self.num_circles),
                self.small_font, self.on_num_circles_change, "int"
            )
            self.widgets.append(self.num_circles_input)
            self.mode_specific_widgets.append(self.num_circles_input)
            
            # Pourcentage d'ouverture
            self.opening_slider = Slider(
                col1_x, start_y + 40, 250, 25, 10, 80, self.opening_percentage,
                self.on_opening_change
            )
            self.widgets.append(self.opening_slider)
            self.mode_specific_widgets.append(self.opening_slider)
            
            # Vitesse de rotation
            self.rotation_slider = Slider(
                col1_x, start_y + 75, 250, 25, 0.1, 5.0, self.rotation_speed,
                self.on_rotation_speed_change
            )
            self.widgets.append(self.rotation_slider)
            self.mode_specific_widgets.append(self.rotation_slider)
    
    # Callbacks pour les widgets
    def on_mode_change(self, index, mode):
        self.selected_mode = mode
        # Recréer les widgets spécifiques au mode
        # Supprimer les anciens widgets spécifiques
        for widget in getattr(self, 'mode_specific_widgets', []):
            if widget in self.widgets:
                self.widgets.remove(widget)
        
        self.create_mode_specific_widgets(420)
        self.reset_preview()
    
    def on_circle_color_change(self, index, color_name):
        self.selected_circle_color = color_name
        if hasattr(self, 'preview_concentric_system') and self.preview_concentric_system:
            # Mettre à jour la couleur des cercles concentriques
            for circle in self.preview_concentric_system.circles:
                circle.color = COLORS[color_name]
    
    def on_ball_color_change(self, index, color_name):
        self.selected_ball_color = color_name
        self.reset_preview()
    
    def on_ball_size_change(self, size):
        """Callback pour le changement de taille de la balle"""
        self.ball_size = max(5, min(50, size))  # Limiter entre 5 et 50 pixels
        self.ball_size_input.set_value(self.ball_size)
        self.reset_preview()
    
    def on_speed_change(self, speed):
        self.ball_speed = speed
        self.reset_preview()
    
    def on_size_gain_change(self, gain):
        self.size_gain = gain
    
    def on_speed_gain_change(self, gain):
        self.speed_gain = gain
    
    def on_num_circles_change(self, num):
        self.num_circles = max(2, min(8, num))
        self.num_circles_input.set_value(self.num_circles)
        self.reset_preview()
    
    def on_opening_change(self, percentage):
        self.opening_percentage = percentage
        self.reset_preview()
    
    def on_rotation_speed_change(self, speed):
        self.rotation_speed = speed
        self.reset_preview()
    
    def on_sound_change(self, index, sound):
        self.selected_sound = None if sound == "Aucun" else sound
    
    def on_start_simulation(self):
        """Callback pour démarrer la simulation"""
        self.start_simulation_requested = True
    
    def on_quit(self):
        """Callback pour quitter"""
        self.quit_requested = True
    
    def reset_preview(self):
        """Remet la prévisualisation à zéro"""
        self.preview_ball = Ball(
            self.preview_circle_x, 
            self.preview_circle_y - 30,
            self.ball_size,  # Utiliser la taille de balle configurée
            COLORS[self.selected_ball_color], 
            self.ball_speed * 0.8,
            self.selected_mode
        )
        
        if self.selected_mode == "Poupées Russes":
            self.preview_concentric_system = ConcentricCircleSystem(
                self.preview_circle_x,
                self.preview_circle_y,
                self.preview_circle_radius,
                self.num_circles,
                self.opening_percentage,
                self.rotation_speed * 0.5,
                COLORS[self.selected_circle_color]
            )
        else:
            self.preview_concentric_system = None
    
    def handle_event(self, event):
        """Gère les événements pour tous les widgets"""
        self.start_simulation_requested = False
        self.quit_requested = False
        
        for widget in self.widgets:
            if widget.handle_event(event):
                break
        
        return self.start_simulation_requested, self.quit_requested
    
    def update_preview(self):
        """Met à jour la prévisualisation"""
        if self.preview_ball:
            self.preview_ball.color = COLORS[self.selected_ball_color]
            self.preview_ball.mode = self.selected_mode
            
            if self.preview_concentric_system:
                self.preview_concentric_system.update()
            
            self.preview_ball.update(
                self.preview_circle_x, 
                self.preview_circle_y, 
                self.preview_circle_radius,
                self.size_gain,
                self.speed_gain,
                self.preview_concentric_system
            )
    
    def draw(self, screen):
        """Dessine l'interface complète"""
        screen.fill((40, 40, 40))
        
        # Ligne de séparation ajustée pour la nouvelle largeur
        pygame.draw.line(screen, (100, 100, 100), (750, 0), (750, WINDOW_HEIGHT), 2)
        
        # Labels pour les sections
        self.draw_labels(screen)
        
        # Dessiner tous les widgets
        for widget in self.widgets:
            widget.draw(screen)
        
        # Prévisualisation
        self.draw_preview(screen)
    
    def draw_labels(self, screen):
        """Dessine les labels des sections avec une organisation claire"""
        
        # === SECTION 1: MODE ET VITESSE ===
        section1_y = 50
        section_title = self.small_font.render("MODE DE JEU", True, (150, 255, 150))
        screen.blit(section_title, (50, section1_y))
        
        ball_size_label = self.small_font.render(f"TAILLE", True, (150, 255, 150))
        screen.blit(ball_size_label, (50, section1_y + 100))

        speed_label = self.small_font.render(f"Vitesse: {self.ball_speed:.1f}x", True, (150, 255, 150))
        screen.blit(speed_label, (175, section1_y + 100))
        
        # === SECTION 2: COULEURS ===
        section2_y = 235
        
        circle_label = self.small_font.render("CERCLE:", True, (150, 255, 150))
        screen.blit(circle_label, (50, section2_y + 15))
        
        section2_y += 25
        
        ball_label = self.small_font.render("BALLE:", True, (150, 255, 150))
        screen.blit(ball_label, (50, section2_y + 115))
        
        # === SECTION 3: PARAMÈTRES SPÉCIFIQUES ===
        section3_y = 420
        if self.selected_mode != "Classique":
            section_title = self.small_font.render(f"● PARAMÈTRES {self.selected_mode.upper()}", True, (255, 150, 255))
            screen.blit(section_title, (50, section3_y - 5))
            
            if self.selected_mode == "Croissance":
                gain_label = self.tiny_font.render(f"Gain de taille: +{self.size_gain:.1f}px par collision", True, (100, 255, 100))
                screen.blit(gain_label, (50, section3_y + 15))
            elif self.selected_mode == "Vitesse":
                gain_label = self.tiny_font.render(f"Accélération: +{self.speed_gain:.2f} par collision", True, (100, 255, 100))
                screen.blit(gain_label, (50, section3_y + 15))
            elif self.selected_mode == "Poupées Russes":
                circles_label = self.tiny_font.render(f"Cercles:", True, (255, 100, 255))
                screen.blit(circles_label, (50, section3_y + 15))
                
                opening_label = self.tiny_font.render(f"Ouverture: {self.opening_percentage:.0f}%", True, (255, 100, 255))
                screen.blit(opening_label, (50, section3_y + 50))
                
                rotation_label = self.tiny_font.render(f"Rotation: {self.rotation_speed:.1f}x", True, (255, 100, 255))
                screen.blit(rotation_label, (50, section3_y + 85))
        
        # === SECTION 4: AUDIO ===
        if hasattr(self, 'sound_dropdown'):
            section4_y = section3_y + 120
            section_title = self.small_font.render("● AUDIO", True, (150, 255, 150))
            screen.blit(section_title, (50, section4_y - 5))
            
            sound_label = self.tiny_font.render("Son de collision:", True, (200, 200, 200))
            screen.blit(sound_label, (50, section4_y + 15))
    
    def draw_preview(self, screen):
        """Dessine la zone de prévisualisation format TikTok"""        
        # Fond noir style TikTok
        preview_rect = pygame.Rect(self.preview_x, self.preview_y, self.preview_width, self.preview_height)
        pygame.draw.rect(screen, (0, 0, 0), preview_rect)
        
        # Bordure blanche style smartphone avec coins légèrement arrondis
        pygame.draw.rect(screen, (255, 255, 255), preview_rect, 4)
        
        # Créer une surface de clipping pour la prévisualisation
        preview_surface = pygame.Surface((self.preview_width, self.preview_height))
        preview_surface.fill((0, 0, 0))
        
        # Calculer les offsets pour centrer le contenu
        offset_x = self.preview_width // 2 - self.preview_circle_x + self.preview_x
        offset_y = self.preview_height // 2 - self.preview_circle_y + self.preview_y
        
        # Dessiner selon le mode sur la surface de prévisualisation
        if self.selected_mode == "Poupées Russes" and self.preview_concentric_system:
            # Temporairement ajuster les positions pour la prévisualisation
            for circle in self.preview_concentric_system.circles:
                original_x, original_y = circle.center_x, circle.center_y
                circle.center_x = self.preview_width // 2
                circle.center_y = self.preview_height // 2
                circle.draw(preview_surface)
                circle.center_x, circle.center_y = original_x, original_y
        else:
            # Cercle classique centré dans la prévisualisation
            pygame.gfxdraw.aacircle(preview_surface, self.preview_width // 2, self.preview_height // 2, 
                                  self.preview_circle_radius, COLORS[self.selected_circle_color])
            for thickness in range(3):
                radius = self.preview_circle_radius - thickness
                if radius > 0:
                    pygame.gfxdraw.aacircle(preview_surface, self.preview_width // 2, self.preview_height // 2, 
                                          radius, COLORS[self.selected_circle_color])
        
        # Balle de prévisualisation
        if self.preview_ball:
            # Calculer la position relative dans la prévisualisation
            rel_x = int((self.preview_ball.x - self.preview_circle_x) + self.preview_width // 2)
            rel_y = int((self.preview_ball.y - self.preview_circle_y) + self.preview_height // 2)
            
            if 0 <= rel_x < self.preview_width and 0 <= rel_y < self.preview_height:
                pygame.gfxdraw.filled_circle(preview_surface, rel_x, rel_y, 
                                           int(self.preview_ball.radius), COLORS[self.selected_ball_color])
                pygame.gfxdraw.aacircle(preview_surface, rel_x, rel_y, 
                                      int(self.preview_ball.radius), COLORS[self.selected_ball_color])
        
        # Blitter la surface de prévisualisation
        screen.blit(preview_surface, (self.preview_x, self.preview_y))
        
        # Informations du mode
        if self.selected_mode != "Classique":
            mode_info = self.small_font.render(f"Mode: {self.selected_mode}", True, (150, 255, 150))
            screen.blit(mode_info, (self.preview_x, self.preview_y - 20))
            
            if self.selected_mode == "Poupées Russes":
                circles_info = self.small_font.render(f"Cercles: {self.num_circles}", True, (255, 150, 255))
                screen.blit(circles_info, (self.preview_x + 120, self.preview_y - 20))