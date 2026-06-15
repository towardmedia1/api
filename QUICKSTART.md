# 🚀 Quick Start Guide - TeraBox Video Player

Get your TeraBox video player running in 2 minutes!

## Installation & Setup

```bash
# 1. Install dependencies
npm install

# 2. Start server
npm start

# 3. Open browser
# Go to: http://localhost:3000
```

**Done!** ✅

---

## 🎯 How to Use

1. **Open** `http://localhost:3000` in your browser
2. **Paste** any TeraBox link:
   - `https://terabox.com/s/1abc123xyz`
   - `https://teraboxapp.com/s/1abc123xyz`
   - Any TeraBox share link
3. **Click** "▶️ Play Video" button
4. **Wait** 2-5 seconds for extraction
5. **Enjoy** instant video playback with autoplay!

---

## ✨ What You'll See

### Beautiful UI
- Purple gradient background
- Floating TeraBox logo animation
- Clean input field for links
- Large "Play Video" button

### Loading State
- Spinning loader animation
- "Processing TeraBox link..." message
- "Fetching direct stream URL" substep

### Video Player
- Full-screen HTML5 video player
- Automatic playback when ready
- All native controls (play, pause, seek, volume, fullscreen)
- "Load New Video" button for quick reloading

---

## 🎬 Test with Example

Try pasting a valid TeraBox video link to test the player. The backend will:
1. Extract the direct video URL
2. Return it to the frontend
3. Load it in the HTML5 player
4. Start playing automatically

---

## ❌ Troubleshooting

### "Backend Not Running" error?
→ Make sure you ran `npm start` and see the success message

### Video not playing?
→ Check if the TeraBox link is valid and not expired

### Port 3000 in use?
→ Change `PORT` in `server.js` to another port (e.g., 3001)

---

## 🎉 That's It!

You now have a working TeraBox video player!

**Features:**
- ✅ Direct URL extraction
- ✅ Multiple bypass APIs
- ✅ Beautiful responsive UI
- ✅ Automatic video playback
- ✅ Full video controls

**Enjoy seamless TeraBox streaming!** 📦🎬

