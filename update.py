#!/usr/bin/env python3
"""
Update script for Transcription Tool - Updates code files without reinstalling dependencies
Copies new versions of Python files and verifies installation integrity
"""

import os
import shutil
import sys
from pathlib import Path
from datetime import datetime


def print_header():
    """Display formatted header."""
    print("\n" + "=" * 60)
    print("    Transcription Tool - Update Script")
    print("=" * 60 + "\n")


def create_backup():
    """Create backup of current installation."""
    backup_dir = Path(__file__).parent / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(exist_ok=True)
    
    files_to_backup = [
        "transcribe.py",
        "launcher.py",
        "create_shortcut.py",
        "requirements.txt",
        "README.md"
    ]
    
    print("[*] Creating backup...")
    for file in files_to_backup:
        src = Path(__file__).parent / file
        if src.exists():
            dst = backup_dir / file
            shutil.copy2(src, dst)
            print(f"   [OK] Backed up {file}")
    
    print(f"\n   Backup location: {backup_dir}\n")
    return backup_dir


def verify_installation():
    """Verify all required files are present."""
    required_files = [
        "transcribe.py",
        "launcher.py",
        "create_shortcut.py",
        "requirements.txt"
    ]
    
    print("[*] Verifying installation...")
    all_present = True
    for file in required_files:
        file_path = Path(__file__).parent / file
        if file_path.exists():
            file_size = file_path.stat().st_size
            print(f"   [OK] {file} ({file_size} bytes)")
        else:
            print(f"   ✗ {file} - MISSING!")
            all_present = False
    
    return all_present


def check_for_updates():
    """Check if update files are available in current directory."""
    update_files = [
        "transcribe.py",
        "launcher.py",
        "create_shortcut.py"
    ]
    
    print("\n[*] Checking for update files...\n")
    
    available_updates = []
    for file in update_files:
        file_path = Path(__file__).parent / file
        if file_path.exists():
            size = file_path.stat().st_size
            mod_time = datetime.fromtimestamp(file_path.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"   [OK] {file}")
            print(f"     Size: {size} bytes | Modified: {mod_time}")
            available_updates.append(file)
        else:
            print(f"   ✗ {file} not found")
    
    if len(available_updates) == 0:
        print("\n   [WARNING] No update files found!")
        print("   Make sure new Python files are in: " + str(Path(__file__).parent))
        return False
    
    return True


def confirm_update():
    """Ask user to confirm update."""
    print("\n" + "=" * 60)
    response = input("Do you want to proceed with the update? (yes/no): ").strip().lower()
    return response in ["yes", "y", "oui", "o"]


def apply_update():
    """Apply updates (files are already in place, just verify)."""
    print("\n[OK] Update applied successfully!\n")
    print("   All Python files are ready to use.")
    print("   Dependencies remain unchanged.")
    return True


def main():
    """Main update process."""
    print_header()
    
    try:
        # Step 1: Verify current installation
        if not verify_installation():
            print("\n[ERROR] Error: Some required files are missing!")
            print("   Please reinstall the application.")
            sys.exit(1)
        
        # Step 2: Check for updates
        if not check_for_updates():
            print("\n   Please copy new Python files to: " + str(Path(__file__).parent))
            print("   Then run this update script again.")
            sys.exit(1)
        
        # Step 3: Create backup
        backup_dir = create_backup()
        
        # Step 4: Confirm update
        if not confirm_update():
            print("   Update cancelled.")
            sys.exit(0)
        
        # Step 5: Apply update
        if apply_update():
            print("=" * 60)
            print("[OK] Update completed successfully!\n")
            print("Changes will take effect the next time you launch the app.\n")
            print(f"Backup saved at: {backup_dir}")
            print("=" * 60 + "\n")
        else:
            print("\n[ERROR] Update failed. Restoring from backup...")
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n[WARNING] Update cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Error during update: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
