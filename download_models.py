#!/usr/bin/env python3
"""
Download and cache Whisper models for offline use.
Run this with internet connection to avoid download errors later.
"""

import sys
import whisper
from pathlib import Path


def print_header():
    """Display formatted header."""
    print("\n" + "=" * 60)
    print("    Whisper Model Download Tool")
    print("=" * 60 + "\n")


def download_model(model_name):
    """Download a specific model."""
    try:
        print(f"[*] Downloading {model_name} model...")
        model = whisper.load_model(model_name)
        print(f"   [OK] {model_name} model downloaded successfully!\n")
        return True
    except Exception as e:
        if "getaddrinfo failed" in str(e) or "URLError" in str(e):
            print(f"\n[ERROR] Network error: Cannot download {model_name} model")
            print(f"   Please check your internet connection and try again.\n")
            return False
        else:
            print(f"\n[ERROR] Error downloading {model_name}: {e}\n")
            return False


def main():
    """Main function."""
    print_header()
    
    models_to_download = ["base", "small"]
    
    print("This tool will download Whisper models for offline use.")
    print("Models will be cached and reused automatically.\n")
    print("Available models:")
    print("  - tiny    (~39 MB)")
    print("  - base    (~140 MB)")
    print("  - small   (~461 MB)")
    print("  - medium  (~1.5 GB)")
    print("  - large   (~2.9 GB)\n")
    
    response = input("Download 'base' and 'small' models? (yes/no): ").strip().lower()
    
    if response not in ["yes", "y", "oui", "o"]:
        print("Download cancelled.")
        sys.exit(0)
    
    print("\nNote: This will take 10-30 minutes depending on your connection.\n")
    
    all_success = True
    for model_name in models_to_download:
        if not download_model(model_name):
            all_success = False
    
    if all_success:
        print("=" * 60)
        print("[OK] All models downloaded successfully!")
        print("\nYou can now use the app offline.")
        print("=" * 60 + "\n")
    else:
        print("=" * 60)
        print("[WARNING] Some models failed to download.")
        print("Check your internet connection and try again.")
        print("=" * 60 + "\n")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDownload cancelled by user.")
        sys.exit(0)
