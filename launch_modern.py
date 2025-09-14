"""
Script de lancement pour l'interface moderne
"""

import sys
import os

# Ajouter le répertoire courant au path Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from modern_main import main    
    main()
    
except ImportError as e:
    print(f"Erreur d'importation : {e}")
    print("Assurez-vous que pygame est installé :")
    print("pip install pygame")
    input("Appuyez sur Entrée pour continuer...")
    
except Exception as e:
    print(f"Erreur lors de l'exécution : {e}")
    input("Appuyez sur Entrée pour continuer...")