#!/usr/bin/env python3
"""
Complete installer for Meeting Transcription Tool
Installs all dependencies and creates desktop shortcut
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def check_python():
    """Check Python version"""
    print_header("Vérification de Python")
    
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("ERROR: Python 3.8+ is required")
        return False
    
    print("[OK] Python version OK")
    return True


def install_dependencies():
    """Install all required packages"""
    print_header("Installation des dépendances")
    
    script_dir = Path(__file__).parent
    requirements_file = script_dir / "requirements.txt"
    
    if not requirements_file.exists():
        print(f"ERROR: requirements.txt not found at {requirements_file}")
        return False
    
    print("Installation en cours... (cela peut prendre plusieurs minutes)")
    print("Les modèles AI seront téléchargés à la première utilisation.\n")
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            cwd=str(script_dir),
            capture_output=False
        )
        
        if result.returncode == 0:
            print("\n[OK] Dependencies installes avec succes")
            return True
        else:
            print("\nERROR: Installation des dépendances échouée")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False


def convert_icon():
    """Convert icon.png to icon.ico"""
    print_header("Préparation des fichiers")
    
    script_dir = Path(__file__).parent
    icon_png_path = script_dir / "icon.png"
    icon_ico_path = script_dir / "icon.ico"
    logo_path = script_dir / "logo.png"
    
    # Skip if already exists
    if icon_ico_path.exists():
        print(f"[OK] Icon trouve: {icon_ico_path}")
        return True
    
    # Convert icon.png
    if icon_png_path.exists():
        print(f"Conversion de icon.png en icon.ico...")
        try:
            from PIL import Image
            img = Image.open(icon_png_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(str(icon_ico_path), 'ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f"[OK] Icon cree: {icon_ico_path}")
            return True
        except Exception as e:
            print(f"Warning: Impossible de convertir icon.png: {e}")
            return False
    
    # Fallback to logo.png
    if logo_path.exists():
        print(f"Conversion de logo.png en icon.ico...")
        try:
            from PIL import Image
            img = Image.open(logo_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(str(icon_ico_path), 'ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f"[OK] Icon cree: {icon_ico_path}")
            return True
        except Exception as e:
            print(f"Warning: Impossible de convertir logo.png: {e}")
            return False
    
    print("Warning: Aucun fichier icon.png ou logo.png trouvé")
    return False


def create_desktop_shortcut():
    """Create desktop shortcut"""
    print_header("Création du raccourci de bureau")
    
    script_dir = Path(__file__).parent
    launcher_path = script_dir / "launcher.py"
    desktop_path = Path.home() / "Desktop"
    shortcut_path = desktop_path / "Outil de Transcription.lnk"
    icon_ico_path = script_dir / "icon.ico"
    
    if not launcher_path.exists():
        print(f"ERROR: launcher.py not found")
        return False
    
    # Determine icon location
    icon_location = str(icon_ico_path) if icon_ico_path.exists() else ""
    
    # Create VBS script
    vbs_script = f"""
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{shortcut_path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "{sys.executable}"
oLink.Arguments = "{launcher_path}"
oLink.WorkingDirectory = "{script_dir}"
oLink.Description = "Outil de Transcription de Reunion"
oLink.WindowStyle = 1
"""
    
    if icon_location:
        vbs_script += f'oLink.IconLocation = "{icon_location}"\n'
    
    vbs_script += "oLink.Save\n"
    
    # Write and execute VBS script
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.vbs', delete=False, encoding='utf-8') as f:
            f.write(vbs_script)
            vbs_path = f.name
        
        result = subprocess.run(['cscript.exe', vbs_path], capture_output=True, text=True)
        
        # Clean up
        try:
            os.unlink(vbs_path)
        except:
            pass
        
        if result.returncode == 0:
            print(f"[OK] Raccourci cree: {shortcut_path}")
            return True
        else:
            print(f"Warning: Impossible de créer le raccourci")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"Warning: {e}")
        return False


def main():
    """Run complete installation"""
    print("\n")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║   INSTALLATION - Outil de Transcription de Réunion      ║")
    print("╚══════════════════════════════════════════════════════════╝")
    
    steps = [
        ("Vérification de Python", check_python),
        ("Installation des dépendances", install_dependencies),
        ("Préparation des fichiers", convert_icon),
        ("Création du raccourci de bureau", create_desktop_shortcut),
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        try:
            if not step_func():
                failed_steps.append(step_name)
        except Exception as e:
            print(f"ERROR in {step_name}: {e}")
            failed_steps.append(step_name)
    
    # Summary
    print_header("RÉSUMÉ DE L'INSTALLATION")
    
    if not failed_steps:
        print("[OK] Installation reussie!")
        print("\nVous pouvez maintenant:")
        print("  1. Double-cliquer sur 'Outil de Transcription' sur votre bureau")
        print("  2. Ou lancer 'Launch Transcription Tool.bat' depuis le dossier")
        print("\nBonne transcription!")
        return 0
    else:
        print("⚠ Installation avec avertissements:")
        for step in failed_steps:
            print(f"  - {step}")
        print("\nL'application peut quand même fonctionner.")
        print("Si vous rencontrez des problèmes, vérifiez les messages ci-dessus.")
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
    except Exception as e:
        print(f"\nERROR: {e}")
        exit_code = 1
    
    input("\nAppuyez sur Entrée pour fermer cette fenêtre...")
    sys.exit(exit_code)
