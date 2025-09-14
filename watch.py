"""
Hot Reload avec surveillance des fichiers
Relance automatiquement l'application quand un fichier .py change
"""
import os
import sys
import time
import subprocess
import threading
from pathlib import Path

# Ajouter le répertoire courant au PATH
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False
    print("⚠️ Watchdog non disponible, installation nécessaire:")
    print("pip install watchdog")


class FileChangeHandler(FileSystemEventHandler):
    """Gestionnaire des changements de fichiers"""
    
    def __init__(self):
        self.app_process = None
        self.last_restart = 0
        self.restart_delay = 1.5  # Délai entre les redémarrages
        self.python_exe = sys.executable
        self.app_script = os.path.join(current_dir, "launch_modern.py")
        
        print(f"🐍 Python: {self.python_exe}")
        print(f"📄 Script: {self.app_script}")
        
        # Démarrer l'app immédiatement
        self.start_app()
    
    def on_modified(self, event):
        """Fichier modifié"""
        if event.is_directory:
            return
            
        if not event.src_path.endswith('.py'):
            return
            
        # Anti-rebond
        now = time.time()
        if now - self.last_restart < self.restart_delay:
            return
            
        self.last_restart = now
        filename = os.path.basename(event.src_path)
        
        print(f"\n📝 Modification détectée: {filename}")
        self.restart_app()
    
    def start_app(self):
        """Démarre l'application"""
        try:
            print("🚀 Démarrage de l'application...")
            
            self.app_process = subprocess.Popen(
                [self.python_exe, self.app_script],
                cwd=current_dir
            )
            
            print("✅ Application démarrée")
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    def stop_app(self):
        """Arrête l'application"""
        if self.app_process:
            try:
                self.app_process.terminate()
                self.app_process.wait(timeout=3)
                print("🛑 Application arrêtée")
            except:
                self.app_process.kill()
                print("🔪 Application forcée à s'arrêter")
            finally:
                self.app_process = None
    
    def restart_app(self):
        """Redémarre l'application"""
        self.stop_app()
        time.sleep(0.5)
        self.start_app()


def main_with_watchdog():
    """Version avec watchdog"""
    print("🔍 Surveillance automatique activée")
    
    handler = FileChangeHandler()
    observer = Observer()
    observer.schedule(handler, current_dir, recursive=False)
    
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Arrêt en cours...")
        observer.stop()
        handler.stop_app()
    
    observer.join()


def main_without_watchdog():
    """Version sans watchdog - surveillance manuelle"""
    print("⚠️ Mode manuel (watchdog non disponible)")
    print("👋 Appuyez sur Entrée pour redémarrer l'app, Ctrl+C pour quitter")
    
    handler = FileChangeHandler()
    
    try:
        while True:
            input("🔄 Appuyez sur Entrée pour redémarrer...")
            handler.restart_app()
    except KeyboardInterrupt:
        print("\n🛑 Arrêt en cours...")
        handler.stop_app()


def main():
    """Fonction principale"""
    print("🎯 TikTok Ball Simulator - Hot Reload")
    print("=" * 50)
    print(f"📁 Répertoire: {current_dir}")
    
    if WATCHDOG_AVAILABLE:
        main_with_watchdog()
    else:
        main_without_watchdog()
    
    print("✅ Hot reload terminé")


if __name__ == "__main__":
    main()