# Setup Checklist for Video Generator Script

## ✅ Pre-Installation Requirements

### 1. **Python Installation**
- [ ] Python 3.7+ installed
- [ ] Verify: Run `python --version` in terminal
- [ ] Add Python to system PATH if not already

### 2. **FFmpeg Installation**
- [ ] Download FFmpeg from: https://www.gyan.dev/ffmpeg/builds/
- [ ] Extract to a permanent location (e.g., `C:\ffmpeg`)
- [ ] Add FFmpeg `bin` folder to system PATH
- [ ] Verify: Run `ffmpeg -version` in terminal
- [ ] **Alternative**: Place `ffmpeg.exe` in the script directory

---

## 📁 Required Files in Project Folder

Your_Project/
├── batch_video_generator.py
├── content.txt
├── NotoSansTamil-Regular.ttf
├── stock/              ← PUT STOCK VIDEOS HERE
│   ├── video1.mp4
│   ├── video2.mp4
│   └── video3.mp4
├── output/             ← GENERATED VIDEOS GO HERE
│   ├── output_1_timestamp.mp4
│   └── output_2_timestamp.mp4
└── video_generation_state.json
### 1. **Main Script**
- [ ] `batch_video_generator.py` (main script file)

### 2. **Content File**
- [ ] `content.txt` (UTF-8 encoded)
- [ ] Format: Numbered blocks (1., 2., 3., etc.)
- [ ] Example:
```
1.கண்ணீர் துடைக்கும் கை…
காயத்துக்கு கட்டு போடும் உள்ளம்…

2.அங்கே தான்…
உறவு நிறைகிறது…
```

### 3. **Tamil Font File**
- [ ] `NotoSansTamil-Regular.ttf` in project folder
- [ ] Download from: https://fonts.google.com/noto/specimen/Noto+Sans+Tamil
- [ ] **IMPORTANT**: File must be named exactly `NotoSansTamil-Regular.ttf`

### 4. **Stock Video Files**
- [ ] Add `.mp4` video files to project folder
- [ ] Videos should be vertical format (9:16 aspect ratio preferred)
- [ ] Any resolution works (script will scale to 720x1280)
- [ ] At least 1 video required (can add more as needed)

---

## 🔧 File Encoding Check

### content.txt Encoding
- [ ] Open `content.txt` in Notepad
- [ ] Save As → Encoding: **UTF-8** (not UTF-8 with BOM)
- [ ] Verify Tamil characters display correctly

---

## 🚀 First Run Checklist

### 1. **Navigate to Project Folder**
```powershell
cd "C:\Your\Project\Folder\Path"
```

### 2. **Verify Files Present**
```powershell
Get-ChildItem
```
Should see:
- `batch_video_generator.py`
- `content.txt`
- `NotoSansTamil-Regular.ttf`
- One or more `.mp4` files

### 3. **Test Python Script**
```powershell
python batch_video_generator.py
```
Should show usage instructions (not errors)

### 4. **Check FFmpeg Detection**
Script will auto-detect FFmpeg and show:
- ✅ `FFmpeg found: [path]`
- OR ❌ `FFmpeg not found!` (need to install/configure)

### 5. **Generate Test Video**
```powershell
python batch_video_generator.py batch 1 1
```
- [ ] Script runs without errors
- [ ] Creates `output_1_[timestamp].mp4`
- [ ] Video plays correctly
- [ ] Tamil text displays properly
- [ ] Text has white background box

---

## 🐛 Troubleshooting

### Issue: "FFmpeg not found"
**Solution Options:**
1. Install FFmpeg to PATH
2. Place `ffmpeg.exe` in script folder
3. Script will check common locations automatically

### Issue: Tamil text shows as boxes/gibberish
**Solutions:**
- [ ] Verify `NotoSansTamil-Regular.ttf` is in folder
- [ ] Check font file name is exact (case-sensitive)
- [ ] Re-download font if corrupted

### Issue: "Content file not found"
**Solutions:**
- [ ] Verify `content.txt` exists in same folder as script
- [ ] Check file name spelling (case-sensitive on some systems)

### Issue: "No stock videos found"
**Solutions:**
- [ ] Add `.mp4` files to the project folder
- [ ] Check videos are valid MP4 format
- [ ] At least one video file required

### Issue: Text encoding problems
**Solutions:**
- [ ] Save `content.txt` as UTF-8 (no BOM)
- [ ] Use Notepad++ or VS Code for proper UTF-8 encoding
- [ ] Avoid using Windows Notepad (can add BOM)

---

## 📝 Usage Commands

### Generate Single Video
```powershell
python batch_video_generator.py batch 1 1
```

### Generate Multiple Videos (e.g., 1-10)
```powershell
python batch_video_generator.py batch 1 10
```

### Check Status
```powershell
python batch_video_generator.py status
```

### Reset State (start fresh)
```powershell
python batch_video_generator.py reset
```
Type `yes` when prompted

---

## 🎨 Current Text Style Settings

- **Font**: Noto Sans Tamil
- **Size**: Auto-calculated (40-70px based on text length)
- **Color**: Black text on white background
- **Position**: Centered on screen
- **Margins**: 50px horizontal, 200px vertical
- **Background**: White box with 8px padding

---

## 📦 Folder Structure Example

```
Your_Project_Folder/
├── batch_video_generator.py
├── content.txt
├── NotoSansTamil-Regular.ttf
├── video1.mp4
├── video2.mp4
├── video3.mp4
├── output_1_[timestamp].mp4  (generated)
├── output_2_[timestamp].mp4  (generated)
└── video_generation_state.json  (auto-created)
```

---

## ✨ Quick Start (Copy-Paste Commands)

```powershell
# Navigate to your folder
cd "C:\Path\To\Your\Folder"

# Check files are present
Get-ChildItem

# Generate first test video
python batch_video_generator.py batch 1 1

# If successful, generate more
python batch_video_generator.py batch 2 5

# Check status
python batch_video_generator.py status
```

---

## 🔒 Important Notes

1. **Don't delete `video_generation_state.json`** - tracks which videos have been used
2. **Keep backups** of your `content.txt` file
3. **Video files won't be modified** - only read by the script
4. **Output files** have timestamps to avoid overwriting
5. **Script works offline** once FFmpeg and fonts are installed

---

## ✅ Final Checklist Before Running

- [ ] Python 3.7+ installed and working
- [ ] FFmpeg installed and accessible
- [ ] `batch_video_generator.py` in project folder
- [ ] `content.txt` with Tamil content (UTF-8 encoded)
- [ ] `NotoSansTamil-Regular.ttf` font file present
- [ ] At least one `.mp4` stock video file
- [ ] Navigated to project folder in terminal
- [ ] Tested with: `python batch_video_generator.py batch 1 1`

---

**Ready to generate videos! 🎬**
