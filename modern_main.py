"""
Application principale avec interface moderne
Point d'entrée de l'application avec GUI interactive
"""
import pygame
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS
from modern_menu import ModernMenu
from simulator import Simulator


class ModernApp:
    def __init__(self):
        # Initialisation de pygame
        pygame.init()
        pygame.mixer.init()
        
        # Configuration de l'écran
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("TikTok Ball Simulator")
        self.clock = pygame.time.Clock()
        
        # Composants de l'application
        self.menu = ModernMenu()
        self.simulator = None
        
        # État de l'application
        self.in_menu = True
        self.running = True
    
    def run(self):
        """Boucle principale de l'application"""
        while self.running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)
        
        pygame.quit()
    
    def _handle_events(self):
        """Gère tous les événements"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif self.in_menu:
                start_requested, quit_requested = self.menu.handle_event(event)
                
                if start_requested:
                    self._start_simulation()
                elif quit_requested:
                    self.running = False
            
            else:
                # Dans la simulation
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.in_menu = True
                    self.simulator = None
    
    def _start_simulation(self):
        """Lance la simulation avec les paramètres du menu"""
        self.simulator = Simulator(
            self.menu.selected_circle_color,
            self.menu.selected_ball_color,
            self.menu.selected_sound,
            self.menu.ball_speed,
            self.menu.selected_mode,
            self.menu.size_gain,
            self.menu.speed_gain,
            self.menu.num_circles,
            self.menu.opening_percentage,
            self.menu.rotation_speed,
            self.menu.ball_size  # Ajouter la taille de la balle
        )
        self.in_menu = False
    
    def _update(self):
        """Met à jour l'état de l'application"""
        if self.in_menu:
            self.menu.update_preview()
        else:
            self.simulator.update()
    
    def _draw(self):
        """Dessine l'interface"""
        if self.in_menu:
            self.menu.draw(self.screen)
        else:
            self.simulator.draw(self.screen)
        
        pygame.display.flip()


def main():
    """Point d'entrée principal pour l'interface moderne"""
    app = ModernApp()
    app.run()


if __name__ == "__main__":
    main()