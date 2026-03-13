# Meeting Transcription Tool

Real-time meeting transcription tool that captures audio from your system microphone and transcribes it locally using OpenAI's Whisper model.

## Features

- **Real-time transcription** - Processes audio as it's being recorded
- **Offline processing** - Runs entirely locally (no cloud API needed)
- **CPU-friendly** - Works on machines without GPU
- **Automatic file saving** - Transcripts saved with timestamps
- **Easy to use** - Simple command-line interface

## Installation

1. Install Python 3.8 or higher
2. Clone/download this project
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Start recording and transcription:
```bash
python transcribe.py
```

**Optional parameters:**
```bash
python transcribe.py [model_size] [language_code] [--summarize]
```

Examples:
```bash
python transcribe.py small fr          # French, small model
python transcribe.py large             # English, large model
python transcribe.py small fr --summarize  # With automatic summary
python transcribe.py base --summarize  # English with summary
```

Model options: `tiny`, `base` (default), `small`, `medium`, `large`
Language codes: `en`, `fr`, `es`, `de`, `it`, `ja`, `zh`, etc.

Press `Ctrl+C` to stop recording. Transcripts are saved in the `transcripts/` folder.

## Summarization

Add `--summarize` or `-s` flag to automatically generate a summary after recording:

```bash
python transcribe.py small fr --summarize
python transcribe.py -s  # Default model with summary
```

The summary will be appended to the transcript file automatically. This uses AI-powered extractive summarization.

**Note:** Summarization requires downloading an additional model on first use (~1.6GB). Subsequent runs use the cached model.

## Improving Accuracy

1. **Use a larger model** - Trades speed for accuracy:
   - `tiny` - Fastest, lowest accuracy (1GB)
   - `base` - Good balance (1.5GB) 
   - `small` - Better accuracy (2GB)
   - `medium` - High accuracy (5GB)
   - `large` - Highest accuracy (3GB, but slowest)

2. **Specify language explicitly** - Avoids language detection errors:
   ```bash
   python transcribe.py small fr    # For French
   python transcribe.py medium es   # For Spanish
   ```

3. **Speak clearly** - While Whisper is robust to background noise, clear speech helps

4. **Longer recording sessions** - Better context for the model

## System Requirements

- Python 3.8+
- Microphone/audio input device
- ~2GB disk space for model cache (Whisper)
- ~2GB additional for summarization model (BART)
- 4GB+ RAM recommended
- CPU with multi-core recommended for faster transcription

## Audio Settings

The tool uses:
- Sample rate: 16 kHz
- Mono audio (1 channel)
- Processes 30-second chunks for real-time feedback

## Output

Transcripts are saved as `.txt` files in the `transcripts/` folder with timestamps:
- Format: `transcript_YYYYMMDD_HHMMSS.txt`
- Each line includes timestamp: `[HH:MM:SS] transcribed text`

## Troubleshooting

**No audio input detected:**
- Check system volume levels
- Ensure correct audio input device is selected

**Slow transcription:**
- Use a smaller model (tiny, base)
- Close other CPU-intensive applications

**Memory issues:**
- Use a smaller model size
- Reduce chunk_duration in the script (default: 30 seconds)

## Model Information

Whisper models are trained on 680k hours of multilingual audio from the web. Available models:
- **tiny** (39M parameters) - Fastest
- **base** (74M parameters) - Default, good balance
- **small** (244M parameters)
- **medium** (769M parameters)
- **large** (1550M parameters) - Most accurate

Language support: 99 languages detected automatically

## License

Uses OpenAI's Whisper model (MIT License)
