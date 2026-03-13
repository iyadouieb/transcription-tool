# Desktop Launcher Setup

This guide will help you add a desktop shortcut to quickly launch the transcription tool.

## Option 1: Using the Batch File (Recommended)

1. **Locate the launcher:**
   - Navigate to: `\workspace\transcription-tool\`
   - Find the file named: `Launch Transcription Tool.bat`

2. **Create desktop shortcut:**
   - Right-click on `Launch Transcription Tool.bat`
   - Select "Send to" → "Desktop (create shortcut)"
   - A shortcut will appear on your desktop

3. **Customize shortcut (optional):**
   - Right-click the desktop shortcut
   - Select "Properties"
   - Change "Start in" to: `C:\workspace\transcription-tool`
   - Click "Change Icon..." to add a custom icon
   - Click "Apply" → "OK"

4. **Double-click to launch:**
   - Double-click the desktop shortcut to open the transcription tool launcher

## Option 2: Using Python Launcher GUI

If you want a nicer GUI, you can create a shortcut to the Python launcher:

1. Right-click on your desktop
2. Select "New" → "Shortcut"
3. Enter the target:
   ```
   C:\Users\[YOUR_USERNAME]\AppData\Local\Programs\Python\Python312\pythonw.exe C:\workspace\transcription-tool\launcher.py
   ```
   (Replace `Python312` with your Python version if different)
4. Name it "Meeting Transcription"
5. Click "Finish"

## Option 3: Direct Python Script Shortcut

Create a shortcut to `transcribe.py` directly:

```
C:\Users\[YOUR_USERNAME]\AppData\Local\Programs\Python\Python312\python.exe C:\workspace\transcription-tool\transcribe.py
```

## What the Launcher Does

The launcher provides a GUI where you can:
- Choose model size (tiny, base, small, medium, large)
- Select language (auto-detect, English, French, Spanish, etc.)
- Enable/disable automatic summarization
- Start recording with one click

The window hides during recording and shows the status when done.

## Troubleshooting

**"python not found" or command not recognized:**
- Make sure Python is in your PATH
- Or use the full path to python.exe in the shortcut

**Launcher doesn't appear:**
- Try running the batch file directly from the tool folder
- Check that launcher.py exists in the transcription-tool directory

**Recording window shows errors:**
- Check that your microphone is working
- Make sure sounddevice is installed: `pip install sounddevice`
