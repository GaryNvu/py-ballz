"""
Configuration et constantes du simulateur TikTok Ball Circle
"""

# Constantes de l'application
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 600
FPS = 60
GRAVITY = 0.05
BOUNCE_DAMPING = 1  # Très peu de perte d'énergie pour maintenir le mouvement

# Modes de jeu
MODES = {
    "Classique": "Mode normal sans effets spéciaux",
    "Croissance": "La balle grossit à chaque collision",
    "Vitesse": "La balle accélère à chaque collision",
    "Poupées Russes": "Cercles concentriques avec ouvertures rotatives"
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

# Configuration des contrôles
CONTROLS = {
    "quit": "ESC",
    "start_simulation": "SPACE",
    "change_mode": "M",
    "circle_colors": "1-9",
    "ball_colors": "Q-P",
    "speed_up": "UP",
    "speed_down": "DOWN",
    "param_left": "LEFT",
    "param_right": "RIGHT",
    "change_sound": "S"
}
