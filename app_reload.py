"""
Script de lancement simple pour le hot reload
Version allégée de launch_modern.py optimisée pour le rechargement
"""

import sys
import os

# Ajouter le répertoire courant au path Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from modern_main import main
    
    # Lancement silencieux pour le hot reload
    main()
    
except ImportError as e:
    print(f"❌ Erreur d'importation : {e}")
    print("Assurez-vous que pygame est installé :")
    print("pip install pygame")
    
except Exception as e:
    print(f"❌ Erreur lors de l'exécution : {e}")
    # Ne pas faire de pause pour le hot reload