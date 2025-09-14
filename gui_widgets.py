"""
Widgets d'interface utilisateur pour le menu interactif
"""
import pygame
import math


class Widget:
    """Classe de base pour tous les widgets"""
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.active = False
        self.hovered = False
        
    def handle_event(self, event):
        """Gère les événements pour ce widget"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
                return True
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def update(self):
        """Met à jour le widget"""
        pass
    
    def draw(self, screen):
        """Dessine le widget"""
        pass


class Button(Widget):
    """Bouton cliquable"""
    def __init__(self, x, y, width, height, text, font, callback=None):
        super().__init__(x, y, width, height)
        self.text = text
        self.font = font
        self.callback = callback
        self.color = (100, 100, 100)
        self.hover_color = (120, 120, 120)
        self.active_color = (80, 80, 80)
        
    def handle_event(self, event):
        if super().handle_event(event):
            if self.callback:
                self.callback()
            return True
        return False
    
    def draw(self, screen):
        color = self.color
        if self.active:
            color = self.active_color
        elif self.hovered:
            color = self.hover_color
            
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2)
        
        text_surface = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class Slider(Widget):
    """Curseur pour ajuster des valeurs"""
    def __init__(self, x, y, width, height, min_val, max_val, initial_val, callback=None):
        super().__init__(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.callback = callback
        self.dragging = False
        self.handle_radius = 10
        
    def get_handle_pos(self):
        """Calcule la position du curseur"""
        ratio = (self.val - self.min_val) / (self.max_val - self.min_val)
        return self.rect.x + ratio * self.rect.width
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self.update_value(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.update_value(event.pos[0])
            return True
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def update_value(self, mouse_x):
        """Met à jour la valeur basée sur la position de la souris"""
        relative_x = max(0, min(self.rect.width, mouse_x - self.rect.x))
        ratio = relative_x / self.rect.width
        self.val = self.min_val + ratio * (self.max_val - self.min_val)
        
        if self.callback:
            self.callback(self.val)
    
    def draw(self, screen):
        # Dessiner la barre
        bar_color = (150, 150, 150) if self.hovered else (100, 100, 100)
        pygame.draw.rect(screen, bar_color, self.rect)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2)
        
        # Dessiner le curseur
        handle_x = self.get_handle_pos()
        handle_y = self.rect.centery
        handle_color = (255, 255, 255) if self.dragging else (220, 220, 220)
        pygame.draw.circle(screen, handle_color, (int(handle_x), int(handle_y)), self.handle_radius)
        pygame.draw.circle(screen, (100, 100, 100), (int(handle_x), int(handle_y)), self.handle_radius, 2)


class DropDown(Widget):
    """Menu déroulant"""
    def __init__(self, x, y, width, height, options, initial_index=0, font=None, callback=None):
        super().__init__(x, y, width, height)
        self.options = options
        self.selected_index = initial_index
        self.font = font or pygame.font.Font(None, 24)
        self.callback = callback
        self.expanded = False
        self.option_height = 30
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                if not self.expanded:
                    self.expanded = True
                else:
                    # Vérifier si on clique sur une option
                    option_y = self.rect.y + self.rect.height
                    for i, option in enumerate(self.options):
                        option_rect = pygame.Rect(self.rect.x, option_y + i * self.option_height, 
                                                self.rect.width, self.option_height)
                        if option_rect.collidepoint(event.pos):
                            self.selected_index = i
                            if self.callback:
                                self.callback(self.selected_index, option)
                            break
                    self.expanded = False
                return True
            else:
                self.expanded = False
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def get_selected_option(self):
        """Retourne l'option sélectionnée"""
        return self.options[self.selected_index] if self.options else ""
    
    def draw(self, screen):
        # Dessiner la boîte principale
        color = (120, 120, 120) if self.hovered else (100, 100, 100)
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2)
        
        # Dessiner le texte sélectionné
        if self.options:
            text_surface = self.font.render(self.get_selected_option(), True, (255, 255, 255))
            text_rect = text_surface.get_rect()
            text_rect.centery = self.rect.centery
            text_rect.x = self.rect.x + 10
            screen.blit(text_surface, text_rect)
        
        # Dessiner la flèche
        arrow_x = self.rect.right - 20
        arrow_y = self.rect.centery
        arrow_points = [
            (arrow_x, arrow_y - 5),
            (arrow_x + 10, arrow_y - 5),
            (arrow_x + 5, arrow_y + 5)
        ]
        pygame.draw.polygon(screen, (255, 255, 255), arrow_points)
        
        # Dessiner les options si étendu
        if self.expanded:
            option_y = self.rect.y + self.rect.height
            for i, option in enumerate(self.options):
                option_rect = pygame.Rect(self.rect.x, option_y + i * self.option_height, 
                                        self.rect.width, self.option_height)
                
                # Couleur de fond
                bg_color = (80, 80, 80) if i == self.selected_index else (60, 60, 60)
                pygame.draw.rect(screen, bg_color, option_rect)
                pygame.draw.rect(screen, (200, 200, 200), option_rect, 1)
                
                # Texte de l'option
                text_surface = self.font.render(option, True, (255, 255, 255))
                text_rect = text_surface.get_rect()
                text_rect.centery = option_rect.centery
                text_rect.x = option_rect.x + 10
                screen.blit(text_surface, text_rect)


class InputField(Widget):
    """Champ de saisie de texte"""
    def __init__(self, x, y, width, height, initial_text="", font=None, callback=None, input_type="text"):
        super().__init__(x, y, width, height)
        self.text = str(initial_text)
        self.font = font or pygame.font.Font(None, 24)
        self.callback = callback
        self.input_type = input_type  # "text", "int", "float"
        self.cursor_pos = len(self.text)
        self.focused = False
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.focused = self.rect.collidepoint(event.pos)
            if self.focused:
                # Calculer la position du curseur basée sur le clic
                rel_x = event.pos[0] - self.rect.x - 5
                char_width = self.font.size("A")[0]
                self.cursor_pos = min(len(self.text), max(0, rel_x // char_width))
            return self.focused
        elif event.type == pygame.KEYDOWN and self.focused:
            if event.key == pygame.K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.text = self.text[:self.cursor_pos-1] + self.text[self.cursor_pos:]
                    self.cursor_pos -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_pos < len(self.text):
                    self.text = self.text[:self.cursor_pos] + self.text[self.cursor_pos+1:]
            elif event.key == pygame.K_LEFT:
                self.cursor_pos = max(0, self.cursor_pos - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
            elif event.key == pygame.K_HOME:
                self.cursor_pos = 0
            elif event.key == pygame.K_END:
                self.cursor_pos = len(self.text)
            elif event.key == pygame.K_RETURN:
                self.focused = False
                if self.callback:
                    self.callback(self.get_value())
            elif event.unicode and event.unicode.isprintable():
                # Validation selon le type
                if self.input_type == "int" and not (event.unicode.isdigit() or event.unicode == "-"):
                    return True
                elif self.input_type == "float" and not (event.unicode.isdigit() or event.unicode in ".-"):
                    return True
                
                self.text = self.text[:self.cursor_pos] + event.unicode + self.text[self.cursor_pos:]
                self.cursor_pos += 1
            return True
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def get_value(self):
        """Retourne la valeur convertie selon le type"""
        try:
            if self.input_type == "int":
                return int(self.text) if self.text else 0
            elif self.input_type == "float":
                return float(self.text) if self.text else 0.0
            else:
                return self.text
        except ValueError:
            return 0 if self.input_type in ["int", "float"] else ""
    
    def set_value(self, value):
        """Définit la valeur"""
        self.text = str(value)
        self.cursor_pos = len(self.text)
    
    def draw(self, screen):
        # Couleur de fond
        bg_color = (80, 80, 80) if self.focused else (60, 60, 60)
        if self.hovered and not self.focused:
            bg_color = (70, 70, 70)
            
        pygame.draw.rect(screen, bg_color, self.rect)
        border_color = (100, 150, 255) if self.focused else (200, 200, 200)
        pygame.draw.rect(screen, border_color, self.rect, 2)
        
        # Texte
        if self.text:
            text_surface = self.font.render(self.text, True, (255, 255, 255))
            text_rect = text_surface.get_rect()
            text_rect.centery = self.rect.centery
            text_rect.x = self.rect.x + 5
            screen.blit(text_surface, text_rect)
        
        # Curseur clignotant
        if self.focused:
            cursor_x = self.rect.x + 5 + self.font.size(self.text[:self.cursor_pos])[0]
            cursor_y1 = self.rect.y + 5
            cursor_y2 = self.rect.bottom - 5
            
            # Faire clignoter le curseur
            if pygame.time.get_ticks() % 1000 < 500:
                pygame.draw.line(screen, (255, 255, 255), (cursor_x, cursor_y1), (cursor_x, cursor_y2), 2)


class ColorPicker(Widget):
    """Sélecteur de couleur"""
    def __init__(self, x, y, width, height, colors, initial_color=0, callback=None):
        super().__init__(x, y, width, height)
        self.colors = colors
        self.selected_index = initial_color
        self.callback = callback
        self.color_size = 30
        self.cols = width // (self.color_size + 5)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                rel_x = event.pos[0] - self.rect.x
                rel_y = event.pos[1] - self.rect.y
                
                col = rel_x // (self.color_size + 5)
                row = rel_y // (self.color_size + 5)
                index = row * self.cols + col
                
                if 0 <= index < len(self.colors):
                    self.selected_index = index
                    if self.callback:
                        self.callback(index, list(self.colors.keys())[index])
                return True
        elif event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def get_selected_color_name(self):
        """Retourne le nom de la couleur sélectionnée"""
        return list(self.colors.keys())[self.selected_index]
    
    def draw(self, screen):
        color_names = list(self.colors.keys())
        color_values = list(self.colors.values())
        
        for i, (name, color) in enumerate(zip(color_names, color_values)):
            col = i % self.cols
            row = i // self.cols
            
            x = self.rect.x + col * (self.color_size + 5)
            y = self.rect.y + row * (self.color_size + 5)
            
            color_rect = pygame.Rect(x, y, self.color_size, self.color_size)
            
            # Dessiner la couleur
            pygame.draw.rect(screen, color, color_rect)
            
            # Bordure
            border_color = (255, 255, 255) if i == self.selected_index else (100, 100, 100)
            border_width = 3 if i == self.selected_index else 1
            pygame.draw.rect(screen, border_color, color_rect, border_width)


class ArrowSelector(Widget):
    """Sélecteur avec flèches gauche/droite pour naviguer entre les options"""
    def __init__(self, x, y, width, height, options, initial_index=0, font=None, callback=None):
        super().__init__(x, y, width, height)
        self.options = options
        self.selected_index = initial_index
        self.font = font or pygame.font.Font(None, 24)
        self.callback = callback
        self.left_arrow_rect = pygame.Rect(x, y, 40, height)
        self.right_arrow_rect = pygame.Rect(x + width - 40, y, 40, height)
        self.text_rect = pygame.Rect(x + 40, y, width - 80, height)
        self.left_hovered = False
        self.right_hovered = False
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.left_arrow_rect.collidepoint(event.pos):
                self.previous_option()
                return True
            elif self.right_arrow_rect.collidepoint(event.pos):
                self.next_option()
                return True
        elif event.type == pygame.MOUSEMOTION:
            self.left_hovered = self.left_arrow_rect.collidepoint(event.pos)
            self.right_hovered = self.right_arrow_rect.collidepoint(event.pos)
            self.hovered = self.rect.collidepoint(event.pos)
        return False
    
    def previous_option(self):
        """Passe à l'option précédente"""
        if self.options:
            self.selected_index = (self.selected_index - 1) % len(self.options)
            if self.callback:
                self.callback(self.selected_index, self.get_selected_option())
    
    def next_option(self):
        """Passe à l'option suivante"""
        if self.options:
            self.selected_index = (self.selected_index + 1) % len(self.options)
            if self.callback:
                self.callback(self.selected_index, self.get_selected_option())
    
    def get_selected_option(self):
        """Retourne l'option sélectionnée"""
        return self.options[self.selected_index] if self.options else ""
    
    def set_selected_index(self, index):
        """Définit l'index sélectionné"""
        if 0 <= index < len(self.options):
            self.selected_index = index
    
    def draw(self, screen):
        # Fond principal
        main_color = (80, 80, 80) if self.hovered else (60, 60, 60)
        pygame.draw.rect(screen, main_color, self.text_rect)
        pygame.draw.rect(screen, (200, 200, 200), self.text_rect, 2)
        
        # Flèche gauche
        left_color = (100, 100, 100) if self.left_hovered else (80, 80, 80)
        pygame.draw.rect(screen, left_color, self.left_arrow_rect)
        pygame.draw.rect(screen, (200, 200, 200), self.left_arrow_rect, 2)
        
        # Dessiner triangle gauche
        left_center_x = self.left_arrow_rect.centerx
        left_center_y = self.left_arrow_rect.centery
        left_points = [
            (left_center_x + 8, left_center_y - 8),
            (left_center_x - 8, left_center_y),
            (left_center_x + 8, left_center_y + 8)
        ]
        pygame.draw.polygon(screen, (255, 255, 255), left_points)
        
        # Flèche droite
        right_color = (100, 100, 100) if self.right_hovered else (80, 80, 80)
        pygame.draw.rect(screen, right_color, self.right_arrow_rect)
        pygame.draw.rect(screen, (200, 200, 200), self.right_arrow_rect, 2)
        
        # Dessiner triangle droit
        right_center_x = self.right_arrow_rect.centerx
        right_center_y = self.right_arrow_rect.centery
        right_points = [
            (right_center_x - 8, right_center_y - 8),
            (right_center_x + 8, right_center_y),
            (right_center_x - 8, right_center_y + 8)
        ]
        pygame.draw.polygon(screen, (255, 255, 255), right_points)
        
        # Texte central
        if self.options:
            text_surface = self.font.render(self.get_selected_option(), True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=self.text_rect.center)
            screen.blit(text_surface, text_rect)