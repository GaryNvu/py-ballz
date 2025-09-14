"""
Hot Reload simplifié pour Windows
Version optimisée avec gestion d'erreurs améliorée
"""
import os
import sys
import time
import subprocess
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class SimpleReloadHandler(FileSystemEventHandler):
    """Gestionnaire simplifié pour le rechargement"""
    
    def __init__(self):
        self.script_path = Path(__file__).parent / "app_reload.py"
        self.python_path = r"D:/Dossiers/Jeux et programmes/Tiktok/.venv/Scripts/python.exe"
        self.process = None
        self.last_change = 0
        self.debounce_time = 2.0  # 2 secondes entre les rechargements
        
        print(f"📁 Script à surveiller: {self.script_path}")
        print(f"🐍 Python: {self.python_path}")
        
        # Démarrer l'application
        self.start_app()
    
    def on_modified(self, event):
        """Fichier modifié"""
        if event.is_directory or not event.src_path.endswith('.py'):
            return
            
        # Éviter les multiples rechargements rapides
        current_time = time.time()
        if current_time - self.last_change < self.debounce_time:
            return
            
        self.last_change = current_time
        file_name = os.path.basename(event.src_path)
        
        print(f"\n📝 Modification: {file_name}")
        self.restart_app()
    
    def start_app(self):
        """Démarre l'application"""
        try:
            print("🚀 Démarrage de l'application...")
            
            # Créer un nouveau processus
            self.process = subprocess.Popen(
                [self.python_path, str(self.script_path)],
                cwd=str(self.script_path.parent),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
            )
            
            print("✅ Application démarrée")
            
        except Exception as e:
            print(f"❌ Erreur démarrage: {e}")
    
    def stop_app(self):
        """Arrête l'application"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
                print("🛑 Application arrêtée")
            except:
                try:
                    self.process.kill()
                    print("🔪 Application forcée à s'arrêter")
                except:
                    pass
            finally:
                self.process = None
    
    def restart_app(self):
        """Redémarre l'application"""
        print("🔄 Redémarrage...")
        self.stop_app()
        time.sleep(1)
        self.start_app()


def main():
    """Fonction principale"""
    print("🎯 TikTok Ball Simulator - Hot Reload Simple")
    print("=" * 55)
    print("🔍 Surveillance des fichiers .py...")
    print("💡 Modifiez un fichier pour voir le rechargement!")
    print("⚠️  Ctrl+C pour arrêter")
    print("-" * 55)
    
    # Répertoire à surveiller
    watch_dir = Path(__file__).parent
    
    # Créer le gestionnaire et l'observateur
    handler = SimpleReloadHandler()
    observer = Observer()
    observer.schedule(handler, str(watch_dir), recursive=False)
    
    # Démarrer la surveillance
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt en cours...")
        observer.stop()
        handler.stop_app()
        print("✅ Arrêt terminé")
    
    observer.join()


if __name__ == "__main__":
    main()