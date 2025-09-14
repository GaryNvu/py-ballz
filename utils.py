"""
Utilitaires pour la gestion des fichiers audio
"""
from pathlib import Path


def load_sound_files():
    """Charge la liste des fichiers audio disponibles"""
    sound_dir = Path("sounds")
    if not sound_dir.exists():
        sound_dir.mkdir()
        return []
    
    sound_files = []
    for ext in ['.wav', '.mp3', '.ogg']:
        sound_files.extend(sound_dir.glob(f'*{ext}'))
    
    return [f.name for f in sound_files]


def get_next_item_in_list(current_item, item_list):
    """Retourne l'élément suivant dans une liste (cyclique)"""
    if not item_list:
        return None
    
    if current_item is None:
        return item_list[0]
    
    try:
        current_index = item_list.index(current_item)
        next_index = (current_index + 1) % len(item_list)
        return item_list[next_index]
    except ValueError:
        return item_list[0]
