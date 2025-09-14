"""
Script de surveillance automatique avec rechargement à chaud (hot reload)
Surveille les modifications de fichiers Python et relance automatiquement l'application
"""
import os
import sys
import time
import subprocess
import signal
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class HotReloadHandler(FileSystemEventHandler):
    """Gestionnaire des événements de modification de fichiers"""
    
    def __init__(self, script_to_run, python_path):
        self.script_to_run = script_to_run
        self.python_path = python_path
        self.process = None
        self.last_restart = 0
        self.restart_delay = 1.0  # Délai minimum entre les redémarrages (en secondes)
        
        # Démarrer l'application immédiatement
        self.start_application()
    
    def on_modified(self, event):
        """Appelé quand un fichier est modifié"""
        if event.is_directory:
            return
            
        # Ne surveiller que les fichiers Python
        if not event.src_path.endswith('.py'):
            return
            
        # Éviter les redémarrages trop fréquents
        current_time = time.time()
        if current_time - self.last_restart < self.restart_delay:
            return
            
        print(f"\n📝 Modification détectée: {os.path.basename(event.src_path)}")
        self.restart_application()
        self.last_restart = current_time
    
    def start_application(self):
        """Démarre l'application"""
        try:
            print(f"🚀 Démarrage de l'application: {self.script_to_run}")
            print("=" * 60)
            
            # Utiliser CREATE_NEW_PROCESS_GROUP sur Windows pour pouvoir tuer proprement
            if os.name == 'nt':  # Windows
                self.process = subprocess.Popen(
                    [self.python_path, self.script_to_run],
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )
            else:  # Linux/Mac
                self.process = subprocess.Popen(
                    [self.python_path, self.script_to_run],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )
                
        except Exception as e:
            print(f"❌ Erreur lors du démarrage: {e}")
    
    def stop_application(self):
        """Arrête l'application"""
        if self.process:
            try:
                if os.name == 'nt':  # Windows
                    # Utiliser CTRL_BREAK_EVENT pour Windows
                    self.process.send_signal(signal.CTRL_BREAK_EVENT)
                else:  # Linux/Mac
                    self.process.terminate()
                
                # Attendre un peu pour l'arrêt propre
                try:
                    self.process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    # Force kill si nécessaire
                    self.process.kill()
                    self.process.wait()
                    
                print("🛑 Application arrêtée")
            except Exception as e:
                print(f"⚠️ Erreur lors de l'arrêt: {e}")
            finally:
                self.process = None
    
    def restart_application(self):
        """Redémarre l'application"""
        print("\n🔄 Redémarrage de l'application...")
        self.stop_application()
        time.sleep(0.5)  # Petit délai pour s'assurer que l'arrêt est complet
        self.start_application()


def main():
    """Fonction principale du surveillant"""
    print("🎯 TikTok Ball Simulator - Hot Reload")
    print("=" * 50)
    
    # Configuration
    current_dir = Path(__file__).parent
    script_to_run = current_dir / "launch_modern.py"
    python_path = sys.executable
    
    # Vérifier que le script existe
    if not script_to_run.exists():
        print(f"❌ Erreur: Le fichier {script_to_run} n'existe pas!")
        return
    
    print(f"📁 Répertoire surveillé: {current_dir}")
    print(f"🐍 Python: {python_path}")
    print(f"📄 Script: {script_to_run}")
    print("\n🔍 Surveillance active... (Ctrl+C pour arrêter)")
    print("💡 Modifiez un fichier .py pour voir le rechargement automatique!")
    print("-" * 50)
    
    # Créer le gestionnaire d'événements
    event_handler = HotReloadHandler(str(script_to_run), python_path)
    
    # Créer l'observateur
    observer = Observer()
    observer.schedule(event_handler, str(current_dir), recursive=True)
    
    # Démarrer la surveillance
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt demandé par l'utilisateur...")
        observer.stop()
        event_handler.stop_application()
        print("✅ Surveillance arrêtée")
    
    observer.join()


if __name__ == "__main__":
    main()