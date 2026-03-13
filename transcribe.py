#!/usr/bin/env python3
"""
Real-time Meeting Transcription Tool
Captures audio from system microphone and transcribes using Whisper.
Includes optional summarization of the full transcript.
"""

import os
import sys
import threading
import queue
from datetime import datetime
from pathlib import Path
import sounddevice as sd
import numpy as np
import whisper
from transformers import pipeline


def check_model_cached(model_size):
    """Check if model is already downloaded."""
    try:
        # Whisper caches models in .cache/huggingface/hub/
        cache_dir = Path.home() / ".cache" / "huggingface" / "hub"
        model_dir = cache_dir / f"models--openai--whisper-{model_size}"
        
        if model_dir.exists() and list(model_dir.glob("**/pytorch_model.bin")):
            return True
        
        # Also check in torch cache
        torch_cache = Path.home() / ".cache" / "torch" / "whisper"
        if torch_cache.exists():
            model_file = torch_cache / f"{model_size}.pt"
            if model_file.exists():
                return True
        
        return False
    except:
        return False


class DownloadProgressHook:
    """Hook to track model download progress."""
    def __init__(self):
        self.last_update = 0
        self.pbar = None
    
    def __call__(self, bytes_so_far, total_size):
        """Called during download to report progress."""
        if total_size <= 0:
            return
        
        percent = (bytes_so_far / total_size) * 100
        
        # Update every 2%
        if percent - self.last_update >= 2:
            mb_so_far = bytes_so_far / (1024 * 1024)
            mb_total = total_size / (1024 * 1024)
            bar_length = 30
            filled = int(bar_length * bytes_so_far / total_size)
            bar = "[" + "=" * filled + "-" * (bar_length - filled) + "]"
            print(f"\r   Downloading... {bar} {percent:.1f}% ({mb_so_far:.1f}/{mb_total:.1f} MB)", end="", flush=True)
            self.last_update = percent
        
        if bytes_so_far >= total_size:
            print()  # New line when done


class TranscriptionTool:
    def __init__(self, model_size="base", language="en", device=None):
        """
        Initialize the transcription tool.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
            language: Language code (e.g., 'en' for English)
            device: Microphone device ID (None for default)
        """
        self.sample_rate = 16000
        self.channels = 1
        self.device = device  # Microphone device ID
        self.min_chunk_duration = 1  # Minimum 1 second before transcribing (reduced from 2)
        self.max_chunk_duration = 30  # Maximum 30 seconds to process
        self.min_chunk_size = self.sample_rate * self.min_chunk_duration
        self.max_chunk_size = self.sample_rate * self.max_chunk_duration
        self.silence_threshold = 0.01  # Threshold for silence detection
        self.silence_duration = 1  # Seconds of silence to trigger transcription
        
        self.model_size = model_size
        self.language = language if language != "en" else None  # None = auto-detect language
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.transcript_file = None
        self.should_summarize = False
        
        # Load Whisper model with error handling
        model_sizes = {
            "tiny": "~39 MB (fastest)",
            "base": "~140 MB (recommended)",
            "small": "~461 MB (better quality)",
            "medium": "~1.5 GB",
            "large": "~2.9 GB (best but slowest)"
        }
        
        print(f"\n{'='*60}")
        print(f"Loading Whisper {model_size} model {model_sizes.get(model_size, '')}")
        
        # Check if model is cached
        if check_model_cached(model_size):
            print("[OK] Model is cached locally")
        else:
            print("[*] Model not found - will download on first load")
        
        print(f"{'='*60}\n")
        
        try:
            self.model = whisper.load_model(model_size)
            print("\n[OK] Model loaded successfully!")
        except KeyboardInterrupt:
            print("\n\n[WARNING] Model loading interrupted by user")
            print("   The model takes time to initialize on first load.")
            print("   Please be patient and don't interrupt the process.")
            print(f"\n   Tip: Use 'tiny' model for faster loading:")
            print("        Select model 'tiny' in the launcher window")
            sys.exit(1)
        except Exception as e:
            if "getaddrinfo failed" in str(e) or "URLError" in str(e) or "connection" in str(e).lower():
                print("\n[WARNING] Network Error: Cannot download Whisper model")
                print("   - Check your internet connection")
                print("   - If this is first run, model needs to download (~500MB-2GB)")
                print("   - Try again with internet connection")
                print(f"\nOriginal error: {e}")
                sys.exit(1)
            else:
                print(f"\n[ERROR] Error loading model: {e}")
                sys.exit(1)
        
    def setup_output_file(self):
        """Create output file with timestamp in Documents folder."""
        try:
            # Get Documents folder path
            from pathlib import Path
            documents_path = Path.home() / "Documents"
            
            # Ensure Documents folder exists
            documents_path.mkdir(parents=True, exist_ok=True)
            
            # Create Transcriptions subfolder
            transcripts_dir = documents_path / "Transcriptions"
            transcripts_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            transcript_file = transcripts_dir / f"transcript_{timestamp}.txt"
            
            # Convert to string path
            self.transcript_file = str(transcript_file)
            
            # Create file with header
            with open(self.transcript_file, "w", encoding="utf-8") as f:
                f.write(f"Meeting Transcript - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
            
            print(f"Output file: {self.transcript_file}")
            print(f"Location: Documents/Transcriptions/")
            
        except Exception as e:
            print(f"Error: Could not save to Documents: {e}")
            print("Falling back to local folder...")
            
            # Fallback to local transcripts folder
            try:
                from pathlib import Path
                transcripts_dir = Path(__file__).parent / "transcripts"
                transcripts_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                self.transcript_file = str(transcripts_dir / f"transcript_{timestamp}.txt")
                
                with open(self.transcript_file, "w", encoding="utf-8") as f:
                    f.write(f"Meeting Transcript - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("=" * 60 + "\n\n")
                
                print(f"Output file (local): {self.transcript_file}")
                
            except Exception as e2:
                print(f"Error: Could not create transcript file: {e2}")
                raise
        
    def audio_callback(self, indata, frames, time_info, status):
        """Callback for audio stream."""
        if status:
            print(f"Audio warning: {status}")
        
        # Queue the audio data
        self.audio_queue.put(indata.copy())
    
    def save_transcript(self, text):
        """Append transcribed text to file."""
        if text.strip():
            timestamp = datetime.now().strftime("%H:%M:%S")
            with open(self.transcript_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] {text}\n")
            print(f"[{timestamp}] {text}")
    
    def get_transcript_content(self):
        """Read the full transcript content (without header)."""
        if not os.path.exists(self.transcript_file):
            return ""
        
        with open(self.transcript_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Skip header (first 3 lines: title, separator, blank line)
        transcript_lines = lines[3:]
        
        # Extract just the text without timestamps
        text_only = []
        for line in transcript_lines:
            if line.strip():
                # Remove timestamp prefix like "[12:09:00] "
                if "] " in line:
                    text = line.split("] ", 1)[1].strip()
                    text_only.append(text)
        
        return " ".join(text_only)
    
    def summarize_transcript(self):
        """Summarize the transcript and append to file."""
        print("\nGenerating summary...")
        
        try:
            transcript_text = self.get_transcript_content()
            
            if not transcript_text or len(transcript_text.split()) < 50:
                print("Transcript too short to summarize (need at least 50 words)")
                return
            
            # Suppress transformers logging
            import logging
            logging.getLogger("transformers").setLevel(logging.ERROR)
            logging.getLogger("torch").setLevel(logging.ERROR)
            
            # Load summarization model (lightweight)
            print("Loading summarization model...")
            summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)  # CPU only
            
            # Summarize in chunks if text is too long
            max_length = 1024
            words = transcript_text.split()
            
            if len(words) > max_length:
                # Split into chunks and summarize separately
                chunks = [" ".join(words[i:i+max_length]) for i in range(0, len(words), max_length)]
                summaries = []
                
                for i, chunk in enumerate(chunks):
                    print(f"  Summarizing chunk {i+1}/{len(chunks)}...")
                    try:
                        summary = summarizer(chunk, max_length=150, min_length=50, do_sample=False)
                        summaries.append(summary[0]["summary_text"])
                    except Exception as chunk_err:
                        print(f"  Warning: Could not summarize chunk {i+1}")
                        continue
                
                if not summaries:
                    print("Could not summarize any chunks")
                    return
                
                # Combine summaries
                combined = " ".join(summaries)
                # Re-summarize the combined summaries
                print("  Finalizing summary...")
                final_summary = summarizer(combined, max_length=200, min_length=80, do_sample=False)
                summary_text = final_summary[0]["summary_text"]
            else:
                summary = summarizer(transcript_text, max_length=200, min_length=80, do_sample=False)
                summary_text = summary[0]["summary_text"]
            
            # Append summary to file
            with open(self.transcript_file, "a", encoding="utf-8") as f:
                f.write("\n" + "=" * 60 + "\n")
                f.write("SUMMARY\n")
                f.write("=" * 60 + "\n\n")
                f.write(summary_text + "\n")
            
            print(f"\nSummary:\n{summary_text}\n")
            
        except Exception as e:
            print(f"Warning: Could not generate summary: {e}")
    
    def transcription_thread(self):
        """Process audio chunks and transcribe."""
        audio_buffer = np.array([])
        last_transcribe_time = datetime.now()
        chunks_received = 0
        
        print("Transcription thread started, waiting for audio...")
        
        while self.is_recording:
            try:
                chunk = self.audio_queue.get(timeout=1.0)
                chunks_received += 1
                audio_buffer = np.concatenate([audio_buffer, chunk.flatten()])
                
                # Transcribe every 15 seconds or when max size is reached
                elapsed = (datetime.now() - last_transcribe_time).total_seconds()
                
                if elapsed >= 15 or len(audio_buffer) >= self.max_chunk_size:
                    if len(audio_buffer) >= self.min_chunk_size:
                        # Audio from sounddevice is already float32 in range [-1, 1]
                        audio_data = audio_buffer.astype(np.float32)
                        
                        # Transcribe - CPU optimized settings
                        result = self.model.transcribe(
                            audio_data,
                            language=self.language,
                            fp16=False,           # CPU only - no GPU
                            verbose=False,
                            beam_size=1,          # Faster on CPU (greedy)
                            best_of=1,            # Faster on CPU
                            temperature=0,        # Deterministic, more accurate
                            condition_on_previous_text=False  # Prevents hallucinations
                        )
                        
                        # Save transcript
                        text = result.get("text", "").strip()
                        if text:
                            self.save_transcript(text)
                        
                        # Reset
                        audio_buffer = np.array([])
                        last_transcribe_time = datetime.now()
                    
            except queue.Empty:
                # Timeout - check if we should transcribe anyway
                if len(audio_buffer) > 0:
                    elapsed = (datetime.now() - last_transcribe_time).total_seconds()
                    if elapsed >= 10:  # Lower threshold for timeout-based transcription
                        audio_data = audio_buffer.astype(np.float32)
                        result = self.model.transcribe(
                            audio_data,
                            language=self.language,
                            fp16=False,
                            beam_size=1,
                            best_of=1,
                            temperature=0,
                            condition_on_previous_text=False,
                            verbose=False
                        )
                        text = result.get("text", "").strip()
                        if text:
                            self.save_transcript(text)
                        audio_buffer = np.array([])
                        last_transcribe_time = datetime.now()
                continue
        
        # Process remaining audio on exit - wait for queue to empty
        print(f"\nRecording stopped. Received {chunks_received} audio chunks")
        print(f"Final buffer size: {len(audio_buffer)} samples")
        import time
        time.sleep(0.5)  # Brief pause for any in-flight audio
        
        while True:
            try:
                chunk = self.audio_queue.get(timeout=0.5)
                audio_buffer = np.concatenate([audio_buffer, chunk.flatten()])
                chunks_received += 1
            except queue.Empty:
                break
        
        print(f"After queue drain: {len(audio_buffer)} samples from {chunks_received} total chunks")
        # Transcribe any remaining audio
        try:
            if len(audio_buffer) > self.min_chunk_size // 2:  # Process even small remaining chunks
                audio_data = audio_buffer.astype(np.float32)
                result = self.model.transcribe(
                    audio_data,
                    language=self.language,
                    fp16=False,
                    beam_size=1,
                    best_of=1,
                    temperature=0,
                    condition_on_previous_text=False,
                    verbose=False
                )
                text = result.get("text", "").strip()
                if text:
                    self.save_transcript(text)
        except Exception as e:
            print(f"Error processing final audio: {e}")
    
    def start(self):
        """Start recording and transcription."""
        self.is_recording = True
        self.setup_output_file()
        
        # Stop flag file path - launcher writes this file to request a stop
        stop_flag = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.transcription_stop')
        
        # Clean up any leftover stop flag from a previous session
        if os.path.exists(stop_flag):
            try:
                os.remove(stop_flag)
            except:
                pass
        
        # Start transcription thread as non-daemon (don't use daemon=True)
        # Daemon threads cause issues with piped streams in subprocess mode
        trans_thread = threading.Thread(target=self.transcription_thread)
        trans_thread.daemon = False  # Non-daemon thread
        
        try:
            trans_thread.start()
        except Exception as e:
            print(f"Warning: Could not start transcription thread: {e}")
        
        print("\nStarting recording... Speak now. Press Ctrl+C to stop.\n")
        
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                device=self.device,  # Use specified microphone device
                callback=self.audio_callback,
                blocksize=self.sample_rate // 2  # 500ms chunks
            ):
                # Signal to launcher that the microphone is open and recording has started
                print("[READY]", flush=True)
                while self.is_recording:
                    sd.sleep(100)
                    # Check for stop flag file written by launcher
                    if os.path.exists(stop_flag):
                        try:
                            os.remove(stop_flag)
                        except:
                            pass
                        print("\nStop flag detected - stopping recording...")
                        break
                    
        except (KeyboardInterrupt, SystemExit):
            print("\n\nStopping recording...")
        finally:
            self.is_recording = False
            
            # Clean up stop flag if it still exists
            if os.path.exists(stop_flag):
                try:
                    os.remove(stop_flag)
                except:
                    pass
            
            # Wait for the transcription thread to finish processing remaining audio
            print("Waiting for final transcription to complete...")
            trans_thread.join(timeout=60)  # Up to 60s for CPU transcription
            
            print(f"Transcription saved to: {self.transcript_file}")
            
            # Summarize if requested
            if self.should_summarize:
                self.summarize_transcript()


def main():
    """Main entry point."""
    # Default to 'base' model for good balance of speed and accuracy
    model_size = "base"
    language = "en"
    summarize = False
    device = None  # Microphone device ID
    
    # Check available arguments
    # Usage: python transcribe.py [model_size] [language_code] [--summarize] [--mic device_id]
    # Examples: python transcribe.py small fr --summarize --mic 1
    #          python transcribe.py large --summarize
    if len(sys.argv) > 1:
        if sys.argv[1] in ["tiny", "base", "small", "medium", "large"]:
            model_size = sys.argv[1]
            print(f"Model size: {model_size}")
    
    if len(sys.argv) > 2:
        if sys.argv[2] in ["--summarize", "-s", "--mic"]:
            if sys.argv[2] in ["--summarize", "-s"]:
                summarize = True
            elif sys.argv[2] == "--mic" and len(sys.argv) > 3:
                try:
                    device = int(sys.argv[3])
                    print(f"Microphone device: {device}")
                except:
                    pass
        else:
            language = sys.argv[2]
            print(f"Language: {language}")
    
    # Parse remaining arguments
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] in ["--summarize", "-s"]:
            summarize = True
        elif sys.argv[i] == "--mic" and i + 1 < len(sys.argv):
            try:
                device = int(sys.argv[i + 1])
                print(f"Microphone device: {device}")
                i += 1
            except:
                pass
        i += 1
    
    if summarize:
        print("Summarization enabled")
    
    tool = TranscriptionTool(model_size=model_size, language=language, device=device)
    tool.should_summarize = summarize
    tool.start()


if __name__ == "__main__":
    main()
