# 📥 Installation Instructions

Complete step-by-step guide for both Node.js and Python backends.

---

## 🟢 Option 1: Node.js Backend (Recommended)

### Prerequisites
- **Node.js 16+** and **npm** installed
- Check by running: `node --version` and `npm --version`
- Download from: https://nodejs.org/

### Installation Steps

#### Windows
```cmd
# 1. Navigate to project folder
cd path\to\video-player-tool

# 2. Install dependencies
npm install

# 3. Start server
npm start

# Alternative: Use quick start script
start.bat
```

#### Mac/Linux
```bash
# 1. Navigate to project folder
cd path/to/video-player-tool

# 2. Install dependencies
npm install

# 3. Start server
npm start

# Alternative: Use quick start script
chmod +x start.sh
./start.sh
```

### What Gets Installed
- `express` - Web server framework
- `axios` - HTTP client for fetching pages
- `cheerio` - HTML parsing library
- `cors` - Cross-origin resource sharing

### Verify Installation
1. Open terminal
2. Run `npm start`
3. You should see:
   ```
   🎬 Video URL Extractor Server Started
   🌐 Server running at: http://localhost:3000
   ```
4. Open browser to `http://localhost:3000`

---

## 🔵 Option 2: Python Backend

### Prerequisites
- **Python 3.8+** and **pip** installed
- Check by running: `python --version` and `pip --version`
- Download from: https://www.python.org/

### Installation Steps

#### Windows
```cmd
# 1. Navigate to project folder
cd path\to\video-player-tool

# 2. (Optional) Create virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start server
python server.py

# Alternative: Use quick start script
start.bat
```

#### Mac/Linux
```bash
# 1. Navigate to project folder
cd path/to/video-player-tool

# 2. (Optional) Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip3 install -r requirements.txt

# 4. Start server
python3 server.py

# Alternative: Use quick start script
chmod +x start.sh
./start.sh
```

### What Gets Installed
- `Flask` - Web server framework
- `flask-cors` - CORS support
- `requests` - HTTP library
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser

### Verify Installation
1. Open terminal
2. Run `python server.py` (or `python3 server.py` on Mac/Linux)
3. You should see:
   ```
   🎬 Video URL Extractor Server Started
   🌐 Server running at: http://localhost:3000
   ```
4. Open browser to `http://localhost:3000`

---

## 🚨 Common Issues & Solutions

### Issue: "node: command not found"
**Solution**: Install Node.js from https://nodejs.org/

### Issue: "python: command not found" (Mac/Linux)
**Solution**: Use `python3` instead of `python`

### Issue: "npm install" fails
**Solution**: 
- Delete `node_modules` folder and `package-lock.json`
- Run `npm install` again
- Make sure you have internet connection

### Issue: "pip install" fails
**Solution**:
- Try: `pip3 install -r requirements.txt`
- Update pip: `pip install --upgrade pip`
- Use virtual environment (recommended)

### Issue: Port 3000 already in use
**Solution**: 
- Find and stop the process using port 3000
- Or change port in `server.js` or `server.py`

**Windows - Find process on port 3000:**
```cmd
netstat -ano | findstr :3000
taskkill /PID <process_id> /F
```

**Mac/Linux - Find process on port 3000:**
```bash
lsof -i :3000
kill -9 <process_id>
```

### Issue: Permission denied on start.sh
**Solution**:
```bash
chmod +x start.sh
./start.sh
```

### Issue: Module not found errors
**Node.js Solution**:
```bash
rm -rf node_modules package-lock.json
npm install
```

**Python Solution**:
```bash
pip install -r requirements.txt --force-reinstall
```

---

## 🔧 Development Setup

### Node.js with Auto-Reload
```bash
# Install nodemon globally (optional)
npm install -g nodemon

# Run in dev mode
npm run dev
```

### Python with Debug Mode
```bash
# Set environment variable
export FLASK_ENV=development  # Mac/Linux
set FLASK_ENV=development     # Windows

# Run server
python server.py
```

---

## ✅ Verify Everything Works

### Test 1: Health Check
Open: `http://localhost:3000/api/health`

Should return:
```json
{
  "status": "ok",
  "message": "Video URL Extractor Server is running"
}
```

### Test 2: Frontend
Open: `http://localhost:3000`

Should see the video player interface.

### Test 3: Video Extraction
1. Paste this test URL: `https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4`
2. Click "Play Video"
3. Video should play immediately

---

## 📦 Dependency Versions

### Node.js (package.json)
```json
{
  "express": "^4.18.2",
  "axios": "^1.6.2",
  "cheerio": "^1.0.0-rc.12",
  "cors": "^2.8.5"
}
```

### Python (requirements.txt)
```
Flask==3.0.0
flask-cors==4.0.0
requests==2.31.0
beautifulsoup4==4.12.2
lxml==4.9.3
```

---

## 🎉 Next Steps

After installation:
1. Read `QUICKSTART.md` for usage guide
2. Check `README.md` for full documentation
3. Start extracting video URLs!

---

## 💡 Tips

- **Virtual environments** (Python): Keep dependencies isolated
- **Global nodemon** (Node.js): Auto-restart on code changes
- **Check logs**: Server console shows detailed extraction process
- **Browser DevTools**: F12 to see network requests and errors

---

## 🆘 Still Having Issues?

1. Check Node.js/Python versions match requirements
2. Ensure internet connection for dependency installation
3. Try running with administrator/sudo privileges
4. Check antivirus isn't blocking npm/pip
5. Read error messages carefully - they usually tell you what's wrong

---

Happy coding! 🚀
