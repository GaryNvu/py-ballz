"""
Gestionnaire des événements et contrôles du jeu
"""
import pygame
from config import COLORS, MODES
from utils import get_next_item_in_list


class InputHandler:
    def __init__(self):
        self.key_to_ball_color = {
            pygame.K_q: 0, pygame.K_w: 1, pygame.K_e: 2, pygame.K_r: 3, pygame.K_t: 4,
            pygame.K_y: 5, pygame.K_u: 6, pygame.K_i: 7, pygame.K_o: 8, pygame.K_p: 9
        }
    
    def handle_menu_input(self, event, menu):
        """Gère les entrées clavier dans le menu"""
        if event.type != pygame.KEYDOWN:
            return None
        
        # Quitter
        if event.key == pygame.K_ESCAPE:
            return "quit"
        
        # Lancer simulation
        elif event.key == pygame.K_SPACE:
            return "start_simulation"
        
        # Changer de mode
        elif event.key == pygame.K_m:
            self._change_mode(menu)
        
        # Changer couleur du cercle (touches 1-9)
        elif pygame.K_1 <= event.key <= pygame.K_9:
            self._change_circle_color(event.key, menu)
        
        # Changer couleur de la balle (touches Q-P)
        elif event.key in self.key_to_ball_color:
            self._change_ball_color(event.key, menu)
        
        # Ajuster vitesse
        elif event.key == pygame.K_UP:
            self._adjust_speed(menu, 0.1)
        elif event.key == pygame.K_DOWN:
            self._adjust_speed(menu, -0.1)
        
        # Ajuster paramètres spécifiques au mode
        elif event.key == pygame.K_LEFT:
            self._adjust_mode_param(menu, -1)
        elif event.key == pygame.K_RIGHT:
            self._adjust_mode_param(menu, 1)
        
        # Changer son
        elif event.key == pygame.K_s:
            self._change_sound(menu)
        
        # Contrôles spécifiques au mode Poupées Russes
        elif event.key == pygame.K_a and menu.selected_mode == "Poupées Russes":
            self._adjust_opening_percentage(menu, -5)
        elif event.key == pygame.K_z and menu.selected_mode == "Poupées Russes":
            self._adjust_opening_percentage(menu, 5)
        elif event.key == pygame.K_e and menu.selected_mode == "Poupées Russes":
            self._adjust_rotation_speed(menu, -0.2)
        elif event.key == pygame.K_r and menu.selected_mode == "Poupées Russes":
            self._adjust_rotation_speed(menu, 0.2)
        
        return None
    
    def handle_simulation_input(self, event):
        """Gère les entrées clavier dans la simulation"""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "back_to_menu"
        return None
    
    def _change_mode(self, menu):
        """Change le mode de jeu"""
        modes_list = list(MODES.keys())
        current_index = modes_list.index(menu.selected_mode)
        next_index = (current_index + 1) % len(modes_list)
        menu.selected_mode = modes_list[next_index]
        menu.reset_preview()
    
    def _change_circle_color(self, key, menu):
        """Change la couleur du cercle"""
        color_index = key - pygame.K_1
        color_list = list(COLORS.keys())
        if color_index < len(color_list):
            menu.selected_circle_color = color_list[color_index]
    
    def _change_ball_color(self, key, menu):
        """Change la couleur de la balle"""
        color_index = self.key_to_ball_color[key]
        color_list = list(COLORS.keys())
        if color_index < len(color_list):
            menu.selected_ball_color = color_list[color_index]
            menu.reset_preview()
    
    def _adjust_speed(self, menu, delta):
        """Ajuste la vitesse de la balle"""
        menu.ball_speed = max(0.1, min(3.0, menu.ball_speed + delta))
        menu.reset_preview()
    
    def _adjust_mode_param(self, menu, direction):
        """Ajuste les paramètres spécifiques au mode"""
        if menu.selected_mode == "Croissance":
            delta = 0.1 * direction
            menu.size_gain = max(0.1, min(2.0, menu.size_gain + delta))
        elif menu.selected_mode == "Vitesse":
            delta = 0.01 * direction
            menu.speed_gain = max(0.01, min(0.5, menu.speed_gain + delta))
        elif menu.selected_mode == "Poupées Russes":
            # ←/→ contrôle le nombre de cercles
            menu.num_circles = max(2, min(8, menu.num_circles + direction))
    
    def _adjust_opening_percentage(self, menu, delta):
        """Ajuste le pourcentage d'ouverture pour le mode Poupées Russes"""
        menu.opening_percentage = max(10, min(80, menu.opening_percentage + delta))
    
    def _adjust_rotation_speed(self, menu, delta):
        """Ajuste la vitesse de rotation pour le mode Poupées Russes"""
        menu.rotation_speed = max(0.1, min(5.0, menu.rotation_speed + delta))
    
    def _change_sound(self, menu):
        """Change le son sélectionné"""
        menu.selected_sound = get_next_item_in_list(menu.selected_sound, menu.sound_files)
