#!/usr/bin/env python3
"""
Create desktop shortcut for Meeting Transcription Tool
Uses VBS script for maximum compatibility (no external packages needed)
"""

import os
import sys
import tempfile
import subprocess
from pathlib import Path

def create_shortcut():
    """Create desktop shortcut using VBS script"""
    
    # Get paths
    script_dir = Path(__file__).parent
    launcher_path = script_dir / "launcher.py"
    desktop_path = Path.home() / "Desktop"
    shortcut_path = desktop_path / "Outil de Transcription.lnk"
    icon_png_path = script_dir / "icon.png"
    icon_ico_path = script_dir / "icon.ico"
    logo_path = script_dir / "logo.png"
    
    print(f"Script directory: {script_dir}")
    print(f"Desktop path: {desktop_path}")
    
    # Check if launcher exists
    if not launcher_path.exists():
        print(f"ERROR: launcher.py not found at {launcher_path}")
        return False
    
    # Convert icon.png to icon.ico if needed
    if icon_png_path.exists() and not icon_ico_path.exists():
        print("Converting icon.png to icon.ico...")
        try:
            from PIL import Image
            img = Image.open(icon_png_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(str(icon_ico_path), 'ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f"Icon created: {icon_ico_path}")
        except Exception as e:
            print(f"Warning: Could not create icon from icon.png: {e}")
    
    # Fallback: convert logo.png if icon.png doesn't exist
    elif logo_path.exists() and not icon_ico_path.exists():
        print("Converting logo.png to icon.ico...")
        try:
            from PIL import Image
            img = Image.open(logo_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(str(icon_ico_path), 'ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f"Icon created: {icon_ico_path}")
        except Exception as e:
            print(f"Warning: Could not create icon: {e}")
    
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
    vbs_script += 'WScript.Echo "Shortcut created successfully"\n'
    
    # Write VBS to temp file and execute
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.vbs', delete=False, encoding='utf-8') as f:
            f.write(vbs_script)
            vbs_path = f.name
        
        # Run the VBS script
        result = subprocess.run(['cscript.exe', vbs_path], capture_output=True, text=True)
        
        # Clean up temp file
        try:
            os.unlink(vbs_path)
        except:
            pass
        
        if result.returncode == 0:
            print("\n" + "="*50)
            print("[OK] Raccourci cree avec succes!")
            print("="*50)
            print(f"Localisation: {shortcut_path}")
            print("\nVous pouvez maintenant double-cliquer sur")
            print("'Outil de Transcription' sur votre bureau")
            print("pour lancer l'application.")
            return True
        else:
            print(f"ERROR: Failed to create shortcut")
            print(f"Error output: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"ERROR: Failed to create shortcut: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_shortcut()
    input("\nAppuyez sur Entrée pour fermer cette fenêtre...")
    sys.exit(0 if success else 1)

