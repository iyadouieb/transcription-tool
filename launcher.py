#!/usr/bin/env python3
"""
Desktop Launcher for Meeting Transcription Tool
Provides a simple GUI to configure and start recording.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import subprocess
import sounddevice as sd
import sys
import threading
import os
import signal
from pathlib import Path


def check_model_cached(model_size):
    """Check if model is already downloaded."""
    try:
        # Check multiple possible cache locations
        cache_locations = [
            # Hugging Face cache location
            Path.home() / ".cache" / "huggingface" / "hub" / f"models--openai--whisper-{model_size}",
            # Torch cache location
            Path.home() / ".cache" / "torch" / "hub" / f"openai_whisper-{model_size}.pt",
            # Direct model file in torch cache
            Path.home() / ".cache" / "torch" / "whisper" / f"{model_size}.pt",
            # Additional Whisper-specific cache
            Path.home() / ".cache" / "whisper" / f"{model_size}.pt",
        ]
        
        # Check if any cache location exists
        for cache_path in cache_locations:
            if cache_path.exists():
                # For directories, check if they have model files
                if cache_path.is_dir():
                    if list(cache_path.glob("**/pytorch_model.bin")) or list(cache_path.glob("**/model.safetensors")):
                        return True
                # For files, just check existence
                elif cache_path.is_file():
                    return True
        
        return False
    except Exception as e:
        return False


class TranscriptionLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Outil de Transcription de Réunion")
        self.root.geometry("700x850")
        self.root.resizable(True, True)
        
        # Recording state
        self.is_recording = False
        self.recording_process = None
        self.recording_thread = None
        self.close_button = None  # Track close button to prevent duplicates
        
        # Set icon (optional - Windows will show Python icon)
        try:
            self.root.iconbitmap("default")
        except:
            pass
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Main frame with scrollbar capability
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo
        try:
            logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                logo_img = logo_img.resize((120, 120), Image.Resampling.LANCZOS)
                logo_photo = ImageTk.PhotoImage(logo_img)
                logo_label = ttk.Label(main_frame, image=logo_photo)
                logo_label.image = logo_photo  # Keep a reference
                logo_label.pack(pady=(0, 15))
        except Exception as e:
            print(f"Could not load logo: {e}")
        
        # Title
        title = ttk.Label(main_frame, text="Outil de Transcription de Réunion", 
                         font=("Arial", 16, "bold"))
        title.pack(pady=(0, 20))
        
        # Configuration frame (hidden during recording)
        self.config_frame = ttk.LabelFrame(main_frame, text="Configuration", padding="10")
        self.config_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Model selection
        ttk.Label(self.config_frame, text="Taille du modèle:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        self.model_var = tk.StringVar(value="base")
        model_frame = ttk.Frame(self.config_frame)
        model_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Import check_model_cached from transcribe
        self.model_status_labels = {}
        models = ["tiny (tres rapide)", "base (equilibre)", "small (meilleur)", 
                  "medium (haute qualite)", "large (meilleure qualite)"]
        model_values = ["tiny", "base", "small", "medium", "large"]
        
        for i, (label, value) in enumerate(zip(models, model_values)):
            row_frame = ttk.Frame(model_frame)
            row_frame.pack(anchor=tk.W, fill=tk.X)
            ttk.Radiobutton(row_frame, text=label, variable=self.model_var, 
                          value=value, command=self.update_model_status).pack(side=tk.LEFT)
            self.model_status_labels[value] = ttk.Label(row_frame, text="", foreground="gray", font=("Arial", 9))
            self.model_status_labels[value].pack(side=tk.LEFT, padx=(10, 0))
        
        # Update model status display
        self.update_model_status()
        
        # Microphone selection
        ttk.Label(self.config_frame, text="Microphone:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(15, 0))
        
        # Get available microphones
        self.microphones = self.get_available_microphones()
        
        # Create display names with index and device name
        self.mic_display_names = [f"{i}: {name}" for i, (dev_id, name) in enumerate(self.microphones)]
        self.mic_display_to_index = {name: i for i, name in enumerate(self.mic_display_names)}
        
        # Default to first microphone
        default_display = self.mic_display_names[0] if self.mic_display_names else "No microphones"
        self.mic_var = tk.StringVar(value=default_display)
        
        mic_frame = ttk.Frame(self.config_frame)
        mic_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.mic_combo = ttk.Combobox(mic_frame, textvariable=self.mic_var, 
                                       values=self.mic_display_names, state="readonly", width=50)
        self.mic_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Language selection
        ttk.Label(self.config_frame, text="Langue:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 0))
        self.lang_var = tk.StringVar(value="auto")
        lang_frame = ttk.Frame(self.config_frame)
        lang_frame.pack(fill=tk.X, pady=(0, 15))
        
        languages = [
            ("Détection automatique", "auto"),
            ("Anglais", "en"),
            ("Français", "fr"),
            ("Espagnol", "es"),
            ("Allemand", "de"),
            ("Italien", "it"),
            ("Portugais", "pt"),
            ("Chinois", "zh"),
            ("Japonais", "ja"),
        ]
        
        for label, value in languages:
            ttk.Radiobutton(lang_frame, text=label, variable=self.lang_var, 
                          value=value).pack(anchor=tk.W)
        
        # Options
        ttk.Label(self.config_frame, text="Options:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 5))
        
        self.summarize_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(self.config_frame, text="Générer un résumé après l'enregistrement", 
                       variable=self.summarize_var).pack(anchor=tk.W)
        
        # Status frame (shown during and after recording)
        self.status_frame = ttk.LabelFrame(main_frame, text="Statut d'enregistrement", padding="15")
        self.status_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        self.status_frame.pack_forget()  # Hide initially
        
        self.status_label = ttk.Label(self.status_frame, text="", font=("Arial", 12, "bold"), foreground="blue")
        self.status_label.pack(pady=(0, 5))
        
        # Progress bar shown during model loading, hidden once mic is ready
        self.loading_progress = ttk.Progressbar(
            self.status_frame, mode="indeterminate", length=400
        )
        self.loading_progress.pack(pady=(0, 8))
        self.loading_progress.pack_forget()  # Hidden initially
        
        self.loading_label = ttk.Label(self.status_frame, text="", font=("Arial", 9), foreground="orange")
        self.loading_label.pack(pady=(0, 8))
        self.loading_label.pack_forget()  # Hidden initially
        
        self.details_text = tk.Text(self.status_frame, height=8, width=60, state=tk.DISABLED)
        self.details_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(30, 10))
        
        self.start_button = ttk.Button(button_frame, text="[>] Commencer l'enregistrement", 
                  command=self.start_recording)
        self.start_button.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        
        self.stop_button = ttk.Button(button_frame, text="[X] Arreter l'enregistrement", 
                  command=self.stop_recording)
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        self.stop_button.pack_forget()  # Hide initially
        
        self.quit_button = ttk.Button(button_frame, text="Quitter", 
                  command=self.root.quit)
        self.quit_button.pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def get_available_microphones(self):
        """Get list of available microphones."""
        try:
            devices = sd.query_devices()
            microphones = []
            
            for i, device in enumerate(devices):
                # Only include input devices
                if device['max_input_channels'] > 0:
                    name = device['name']
                    # Mark default input device
                    if i == sd.default.device[0]:
                        name += " [Default]"
                    microphones.append((i, name))
            
            if not microphones:
                # Fallback if no microphones found
                microphones = [(None, "Default Microphone")]
            
            return microphones
        except Exception as e:
            print(f"Warning: Could not detect microphones: {e}")
            return [(None, "Default Microphone")]
    
    def update_model_status(self):
        """Update model cached status display."""
        model_values = ["tiny", "base", "small", "medium", "large"]
        for model in model_values:
            if check_model_cached(model):
                self.model_status_labels[model].config(text="[Cached]", foreground="green")
            else:
                self.model_status_labels[model].config(text="[Will download]", foreground="orange")
    
    def start_recording(self):
        """Start the transcription tool with selected options."""
        if self.is_recording:
            return
        
        try:
            self.is_recording = True
            
            # Hide config, show status
            self.config_frame.pack_forget()
            self.status_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
            self.start_button.pack_forget()
            self.stop_button.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
            
            # Check model status
            model = self.model_var.get()
            
            if check_model_cached(model):
                # Model already cached, start recording immediately
                self.status_label.config(text="[OK] Modele charge (cache local)", foreground="green")
                self.update_details("[OK] Modele pret\n[*] Demarrage de l'enregistrement...\n\nParlez normalement dans votre microphone.\nAppuyez sur 'Arreter' quand vous avez termine.")
                self.root.after(1000, self.run_transcription)
            else:
                # Model needs to be downloaded
                self.status_label.config(text="[*] Telechargement du modele...", foreground="orange")
                self.update_details("[*] Telechargement en cours...\n\nVeuillez patienter...")
                # Start download in a thread
                download_thread = threading.Thread(target=self.download_model_and_record, args=(model,), daemon=True)
                download_thread.start()
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
            self.reset_ui()
    
    def download_model_and_record(self, model):
        """Download model and then start recording."""
        try:
            import whisper
            
            self.update_details("[*] Telechargement du modele en cours...\nCela peut prendre quelques minutes...")
            
            # Load model (will download if not cached)
            whisper.load_model(model)
            
            # Download complete
            self.status_label.config(text="[OK] Modele telecharge", foreground="green")
            self.update_details("[OK] Telechargement du modele termine\n[*] Demarrage de l'enregistrement...\n\nParlez normalement dans votre microphone.\nAppuyez sur 'Arreter' quand vous avez termine.")
            
            # Start recording after showing message
            self.root.after(1000, self.run_transcription)
            
        except Exception as e:
            self.status_label.config(text="[ERROR] Erreur telechargement", foreground="red")
            self.update_details(f"[ERROR] Impossible de telecharger le modele:\n{e}\n\nVerifiez votre connexion internet.")
            self.is_recording = False
            self.root.after(2000, self.reset_ui)
    
    def run_transcription(self):
        """Run the actual transcription process."""
        self.status_label.config(text="Chargement du modele...", foreground="orange")
        self.update_details("Chargement du modele en cours...\n\nNE PARLEZ PAS ENCORE.\nLe message 'Parlez maintenant' apparaitra quand le micro sera actif.")
        
        # Show and start progress bar animation
        self.loading_progress.pack(pady=(0, 8))
        self.loading_label.config(text="Initialisation - veuillez patienter...")
        self.loading_label.pack(pady=(0, 8))
        self.loading_progress.start(12)  # Step every 12ms
        
        # Disable Stop button until mic is actually open (can't stop what hasn't started)
        self.stop_button.config(state=tk.DISABLED)
        
        # Build command
        model = self.model_var.get()
        language = self.lang_var.get()
        summarize = self.summarize_var.get()
        microphone = self.mic_var.get()
        
        cmd = [sys.executable, "transcribe.py", model]
        
        # Add microphone device ID if specified
        mic_display = self.mic_var.get()
        mic_index = self.mic_display_to_index.get(mic_display, -1)
        if mic_index >= 0 and mic_index < len(self.microphones):
            mic_id = self.microphones[mic_index][0]
            if mic_id is not None:
                cmd.append("--mic")
                cmd.append(str(mic_id))
        
        if language != "auto":
            cmd.append(language)
        
        if summarize:
            cmd.append("--summarize")
        
        # Run in a thread
        def run():
            try:
                # Use CREATE_NEW_PROCESS_GROUP so CTRL_C_EVENT doesn't propagate to launcher
                print(f"Starting process with command: {' '.join(cmd)}")
                
                # PYTHONUNBUFFERED=1 ensures stdout lines arrive in real-time
                env = os.environ.copy()
                env['PYTHONUNBUFFERED'] = '1'
                
                self.recording_process = subprocess.Popen(
                    cmd,
                    cwd=os.path.dirname(os.path.abspath(__file__)),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE,
                    text=True,
                    env=env,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP  # Isolate from parent
                )
                
                print(f"Process started with PID: {self.recording_process.pid}")
                
                # Read stdout line-by-line so we can detect the [READY] signal
                # in real-time instead of waiting for the process to finish
                stdout_lines = []
                ready_signalled = False
                for raw_line in self.recording_process.stdout:
                    line = raw_line.rstrip('\n\r')
                    stdout_lines.append(line)
                    print(f"STDOUT: {line}")
                    
                    if not ready_signalled and '[READY]' in line:
                        ready_signalled = True
                        # Microphone is now open - tell the user to speak
                        self.root.after(0, self._on_recording_ready)
                
                # Read stderr after stdout closes (process has ended)
                stderr = self.recording_process.stderr.read()
                self.recording_process.wait()
                stdout = '\n'.join(stdout_lines)
                
                print(f"Process completed with return code: {self.recording_process.returncode}")
                if stderr:
                    print(f"STDERR: {stderr[:500]}")
                
                # Check result - only treat actual errors as failures
                # (stderr often contains progress bars from libraries, not real errors)
                # -1073741510 = 0xC000013A = STATUS_CONTROL_C_EXIT (graceful exit on Windows)
                graceful_exit_codes = {0, None, -1073741510, 3221225786}
                # Also treat as success if stderr only contains known non-error noise
                is_ctrl_break_noise = stderr and (
                    "control-BREAK" in stderr or
                    "control-C" in stderr or
                    "forrtl" in stderr
                )
                if self.recording_process.returncode in graceful_exit_codes or is_ctrl_break_noise:
                    self.on_recording_success()
                else:
                    # Only show stderr if return code indicates a real error
                    error_msg = stderr.strip() if stderr else "Enregistrement interrompu"
                    # Filter out progress bar lines and known noise
                    noise_patterns = ('%|', 'frames/s', 'forrtl', 'control-BREAK', 'control-C',
                                      'KERNELBASE', 'KERNEL32', 'ntdll', 'Unknown')
                    error_lines = [
                        line for line in error_msg.split('\n')
                        if not any(p in line for p in noise_patterns)
                    ]
                    clean_error = '\n'.join(error_lines).strip()
                    if clean_error:
                        self.on_recording_error(clean_error)
                    else:
                        self.on_recording_success()  # Only noise in stderr
                    
            except subprocess.TimeoutExpired:
                self.on_recording_error("Delai d'expiration depasse")
            except Exception as e:
                print(f"Exception in run thread: {e}")
                self.on_recording_error(str(e))
            finally:
                # Clean up stop flag file if it wasn't consumed by transcribe.py
                stop_flag = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.transcription_stop')
                if os.path.exists(stop_flag):
                    try:
                        os.remove(stop_flag)
                    except:
                        pass
                self.recording_process = None
                self.is_recording = False
        
        self.recording_thread = threading.Thread(target=run, daemon=True)
        self.recording_thread.start()
    
    def _on_recording_ready(self):
        """Called when transcribe.py signals the microphone is open."""
        # Stop and hide the loading progress bar
        self.loading_progress.stop()
        self.loading_progress.pack_forget()
        self.loading_label.pack_forget()
        
        # Enable Stop button now that recording is truly active
        self.stop_button.config(state=tk.NORMAL)
        
        self.status_label.config(text="[REC] Parlez maintenant!", foreground="red")
        self.update_details("\n[REC] Microphone actif - Parlez maintenant!\n\nAppuyez sur 'Arreter' quand vous avez termine.")
    
    def stop_recording(self):
        """Stop the current recording."""
        self.update_details("\nArret de l'enregistrement...")
        self.update_details("Traitement et sauvegarde de l'enregistrement en cours...")
        self.update_details("(Cela peut prendre quelques secondes...)")
        
        if self.recording_process:
            try:
                if self.recording_process.poll() is None:  # Still running
                    # Write a stop flag file - transcribe.py polls for this
                    # This avoids sending CTRL_BREAK which triggers Intel MKL errors
                    stop_flag = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.transcription_stop')
                    try:
                        with open(stop_flag, 'w') as f:
                            f.write('stop')
                        print("Stop flag file written")
                    except Exception as e:
                        print(f"Could not write stop flag: {e}")
                        # Fallback: terminate the process directly
                        try:
                            self.recording_process.terminate()
                        except Exception as e2:
                            print(f"Could not terminate: {e2}")
            except Exception as e:
                print(f"Error in stop_recording: {e}")
        
        self.is_recording = False
    
    def on_closing(self):
        """Handle window close event."""
        if self.is_recording:
            if messagebox.askyesno("Confirmation", "Un enregistrement est en cours. Voulez-vous l'arrêter et fermer?"):
                self.stop_recording()
                import time
                time.sleep(1)
                self.root.destroy()
        else:
            self.root.destroy()
    
    def update_details(self, message):
        """Update the details text area."""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.insert(tk.END, message + "\n")
        self.details_text.see(tk.END)
        self.details_text.config(state=tk.DISABLED)
        self.root.update()
    
    def on_recording_success(self):
        """Handle successful recording."""
        self.status_label.config(text="[OK] Enregistrement reussi!", foreground="green")
        self.update_details("\n[OK] Transcription completee avec succes!")
        
        # Try to determine where file was saved
        try:
            documents_path = os.path.expanduser("~/Documents/Transcriptions")
            if os.path.exists(documents_path):
                self.update_details(f"Fichier sauvegardé dans: Documents/Transcriptions/")
            else:
                self.update_details(f"Fichier sauvegardé dans le dossier local")
        except:
            self.update_details(f"Fichier sauvegardé dans le dossier local")
        
        self.reset_ui()
    
    def on_recording_error(self, error):
        """Handle recording error."""
        self.status_label.config(text="✗ Erreur d'enregistrement", foreground="orange")
        error_msg = error if error else "Erreur inconnue"
        self.update_details(f"\n⚠ Enregistrement terminé: {error_msg}")
        self.reset_ui()
    
    def reset_ui(self):
        """Reset UI to initial state."""
        # Stop and hide progress bar in case reset happens during loading
        self.loading_progress.stop()
        self.loading_progress.pack_forget()
        self.loading_label.pack_forget()
        
        self.stop_button.config(state=tk.NORMAL)  # Restore for next session
        self.stop_button.pack_forget()
        self.start_button.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        
        # Remove old close button if it exists
        if self.close_button is not None:
            self.close_button.pack_forget()
            self.close_button.destroy()
        
        # Create new close button
        self.close_button = ttk.Button(self.status_frame, text="Fermer", command=self.close_recording)
        self.close_button.pack(pady=(10, 0))
    
    def close_recording(self):
        """Close recording view and return to config."""
        self.config_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        self.status_frame.pack_forget()
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        self.details_text.config(state=tk.DISABLED)
    
    def show_loading_splash(self):
        """Show brief loading splash screen."""
        splash = tk.Toplevel(self.root)
        splash.title("Initialisation")
        splash.geometry("400x200")
        splash.resizable(False, False)
        
        # Center on parent window
        splash.transient(self.root)
        splash.grab_set()
        
        # Loading message
        msg_frame = ttk.Frame(splash, padding="20")
        msg_frame.pack(fill=tk.BOTH, expand=True)
        
        title = ttk.Label(msg_frame, text="Initialisation du modèle", font=("Arial", 14, "bold"))
        title.pack(pady=(20, 10))
        
        msg = ttk.Label(msg_frame, text="Chargement du modèle Whisper...\n\nCela peut prendre 30-60 secondes\nau premier démarrage.", justify=tk.CENTER)
        msg.pack(pady=20)
        
        # Spinner animation
        spinner_label = ttk.Label(msg_frame, text="[...]", font=("Arial", 30))
        spinner_label.pack(pady=10)
        
        splash.update()
        self.root.update()
        
        # Auto-close after 2 seconds or when recording starts
        splash.after(2000, lambda: splash.destroy() if splash.winfo_exists() else None)


def main():
    root = tk.Tk()
    app = TranscriptionLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
