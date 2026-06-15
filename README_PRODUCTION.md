# 🎬 TeraBox Video Player - Production Edition

**Production-ready video streaming platform with cookie-based authentication for reliable TeraBox video extraction.**

Perfect for public deployment on Render, Vercel, Railway, or any Node.js hosting platform.

---

## ✨ Features

### Backend
- 🔐 **Cookie-Based Authentication** - Uses your TeraBox session for reliable extraction
- 🔄 **User-Agent Rotation** - Prevents blocking with 5 rotating user agents
- 🎯 **Dual Extraction Methods** - Authenticated API + page scraping fallback
- 📊 **Health Check System** - Monitor server and session status
- 🚀 **Production-Ready** - Designed for public internet deployment
- ⚡ **Fast Response** - Optimized for quick video URL extraction
- 📝 **Detailed Logging** - Console shows every step for debugging
- 🛡️ **Error Handling** - Graceful failures with user-friendly messages

### Frontend
- 🎨 **Modern UI** - Beautiful gradient design with smooth animations
- 📱 **Fully Responsive** - Works perfectly on mobile, tablet, desktop
- 💫 **Loading Overlay** - Beautiful loading states with progress updates
- 🎬 **HTML5 Player** - Native video player with full controls
- 📊 **Live Status** - Real-time server and authentication status
- ⚡ **Fast & Smooth** - Optimized performance with minimal JS
- 🔔 **Smart Alerts** - Color-coded notifications with auto-dismiss
- ♿ **Accessible** - Semantic HTML and ARIA labels

---

## 🏗️ Architecture

```
Frontend (public/index.html + public/js/app.js)
          ↓ POST /api/stream
Backend (server.js)
          ↓
[Cookie-Based Request with User-Agent Rotation]
          ↓
TeraBox.com (Authenticated)
          ↓
Extract Video URL (dlink)
          ↓
Return to Frontend
          ↓
HTML5 Video Player
```

---

## 🚀 Quick Start

### Local Development

1. **Clone & Install:**
   ```bash
   git clone <your-repo>
   cd terabox-video-player
   npm install
   ```

2. **Get TeraBox Cookies:**
   - Log into https://www.terabox.com
   - Open DevTools (F12) > Application > Cookies
   - Copy cookies (especially `ndus`, `TSID`, `browserid`)

3. **Configure Environment:**
   ```bash
   cp .env.example .env
   nano .env
   ```
   
   Add your cookies:
   ```env
   TERABOX_COOKIES="ndus=YOUR_TOKEN; TSID=YOUR_TSID; browserid=YOUR_ID; lang=en"
   ```

4. **Start Server:**
   ```bash
   npm start
   ```

5. **Open Browser:**
   ```
   http://localhost:3000
   ```

---

## 📦 Project Structure

```
terabox-video-player/
├── server.js              # Production backend with auth
├── package.json           # Dependencies
├── .env.example           # Environment template
├── .env                   # Your actual config (create this)
│
├── public/                # Frontend files
│   ├── index.html         # Main UI
│   └── js/
│       └── app.js         # Frontend logic
│
├── vercel.json            # Vercel deployment config
├── render.yaml            # Render deployment config
├── DEPLOYMENT.md          # Full deployment guide
└── README_PRODUCTION.md   # This file
```

---

## 🔐 Cookie Management

### Why Cookies Are Needed

TeraBox blocks anonymous requests and requires authentication to:
- Access file information
- Get direct download links (dlink)
- Bypass rate limiting
- Avoid IP blocks

### What Cookies to Get

**Essential cookies:**
```
ndus        - Session token (MOST IMPORTANT!)
TSID        - User session ID
browserid   - Browser identifier
lang        - Language preference
csrfToken   - CSRF protection token
```

### How to Get Cookies

See detailed guide in `DEPLOYMENT.md` or:

1. Log into https://www.terabox.com
2. Press F12 > Application > Cookies > www.terabox.com
3. Copy cookie values
4. Format as: `"name1=value1; name2=value2; ..."`

### Cookie Lifespan

- **Typical duration:** 30 days
- **When they expire:** Automatic logout or password change
- **Refresh frequency:** Every 25-30 days (recommended)
- **How to check:** Visit `/api/health` endpoint

---

## 🌐 Production Deployment

### Recommended Platforms

| Platform | Free Tier | Best For | Deploy Time |
|----------|-----------|----------|-------------|
| **Render** | ✅ 750hrs/mo | Reliability | 5 mins |
| **Vercel** | ✅ Unlimited | Speed | 2 mins |
| **Railway** | ✅ $5 credit | Easy setup | 3 mins |
| **VPS** | ❌ Paid | Full control | 10 mins |

### Quick Deploy

**Render (Recommended):**
1. Sign up at render.com
2. New Web Service > Connect repo
3. Add `TERABOX_COOKIES` environment variable
4. Deploy ✅

**Vercel:**
1. `npm install -g vercel`
2. `vercel`
3. Add cookies in dashboard
4. `vercel --prod` ✅

**Full guide:** See `DEPLOYMENT.md`

---

## 📡 API Endpoints

### POST `/api/stream`

Extract video URL from TeraBox link.

**Request:**
```json
{
  "url": "https://terabox.com/s/1abc123xyz"
}
```

**Success Response:**
```json
{
  "success": true,
  "videoUrl": "https://cdn.terabox.com/video.mp4?...",
  "filename": "movie.mp4",
  "filesize": 52428800,
  "thumbnail": "https://...",
  "method": "Authenticated API",
  "duration": 2341
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Session expired",
  "message": "Authentication cookies have expired",
  "code": "SESSION_EXPIRED"
}
```

### GET `/api/health`

Check server status and session validity.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "session": {
    "configured": true,
    "valid": true,
    "reason": "Session active"
  },
  "userAgents": 5
}
```

### GET `/api/proxy?url=<video_url>`

Proxy video stream (for CORS issues).

**Example:**
```
https://your-app.com/api/proxy?url=https://cdn.terabox.com/video.mp4
```

---

## 🔧 Configuration

### Environment Variables

```env
# Server port
PORT=3000

# TeraBox session cookies (REQUIRED)
TERABOX_COOKIES="ndus=token; TSID=id; browserid=id; lang=en"
```

### User-Agent Rotation

The backend automatically rotates between 5 user agents:
- Chrome 121 (Windows)
- Chrome 120 (Windows)
- Chrome 121 (macOS)
- Chrome 121 (Linux)
- Firefox 122 (Windows)

Edit `USER_AGENTS` array in `server.js` to customize.

---

## 🐛 Troubleshooting

### "Session Expired" Error

**Problem:** Cookies are invalid or expired

**Solution:**
1. Get fresh cookies from TeraBox
2. Update `TERABOX_COOKIES` environment variable
3. Restart/redeploy

### "Extraction Failed"

**Possible causes:**
- Video is not publicly shared
- Video requires special permissions
- Share link has expired
- Video is region-locked

**Solution:**
1. Verify link works in browser (logged out)
2. Generate new share link from TeraBox
3. Make sure video is set to "Public"

### Timeout Issues

**Problem:** Request takes too long or times out

**Solutions:**
- Use Render instead of Vercel (no 10s limit)
- Upgrade to paid plan for better performance
- Check if TeraBox is slow/down
- Verify cookies are still valid

### "No cookies configured"

**Problem:** `TERABOX_COOKIES` environment variable not set

**Solution:**
1. Add cookies to `.env` file (local)
2. Add cookies to platform environment variables (production)
3. Restart server

---

## 📊 Monitoring

### Health Checks

Monitor your deployment:

```bash
# Check if server is running
curl https://your-app.com/api/health

# Expected response:
{"status":"ok","session":{"configured":true,"valid":true}}
```

### Recommended Tools

- **UptimeRobot** - Free uptime monitoring
- **Pingdom** - Advanced monitoring
- **StatusCake** - Free status page

Set up alerts for:
- Server downtime
- Session expiration
- High error rates

---

## 🔒 Security

### Best Practices

1. **Never commit `.env` file:**
   ```gitignore
   .env
   .env.local
   .env.production
   ```

2. **Use environment variables only:**
   - Local: `.env` file
   - Production: Platform dashboard

3. **Rotate cookies regularly:**
   - Set calendar reminder for 25 days
   - Update before expiration

4. **Enable HTTPS:**
   - All recommended platforms provide free HTTPS
   - Never use HTTP in production

5. **Rate limiting** (optional):
   ```javascript
   // Add to server.js
   const rateLimit = require('express-rate-limit');
   
   const limiter = rateLimit({
     windowMs: 15 * 60 * 1000, // 15 minutes
     max: 100 // limit each IP to 100 requests per windowMs
   });
   
   app.use('/api/', limiter);
   ```

---

## 💰 Cost Analysis

### Free Tier

**Render Free:**
- ✅ 750 hours/month
- ⚠️ Spins down after 15 min idle
- ⚠️ Cold start delay (10-30s)
- **Best for:** Personal use

**Vercel Free:**
- ✅ Unlimited requests
- ✅ No cold starts
- ⚠️ 10s function timeout
- **Best for:** Fast websites

### Paid (Recommended)

**Render Starter ($7/mo):**
- ✅ No sleep/cold starts
- ✅ Better performance
- ✅ More resources
- **Best for:** Production apps

**Vercel Pro ($20/mo):**
- ✅ No timeout limits
- ✅ Priority support
- ✅ Advanced analytics
- **Best for:** High-traffic sites

---

## 📈 Performance

### Expected Metrics

| Metric | Value |
|--------|-------|
| Extraction Time | 2-10 seconds |
| Success Rate | 80-90% (with cookies) |
| Uptime | 99.9% (Render Starter) |
| Cold Start | 10-30s (free tier) |
| Response Time | <5s (cached) |

### Optimization Tips

1. **Use paid hosting** - Eliminates cold starts
2. **Fresh cookies** - Higher success rate
3. **Monitor health** - Catch issues early
4. **Cache results** - Add Redis (advanced)

---

## 🧪 Testing

### Manual Testing

1. **Test health check:**
   ```bash
   curl http://localhost:3000/api/health
   ```

2. **Test extraction:**
   ```bash
   curl -X POST http://localhost:3000/api/stream \
     -H "Content-Type: application/json" \
     -d '{"url":"https://terabox.com/s/1abc123"}'
   ```

3. **Test frontend:**
   - Open browser
   - Paste TeraBox link
   - Verify video plays

### Automated Testing (Optional)

```javascript
// test.js
const axios = require('axios');

async function test() {
  // Health check
  const health = await axios.get('http://localhost:3000/api/health');
  console.log('Health:', health.data);
  
  // Stream test
  const stream = await axios.post('http://localhost:3000/api/stream', {
    url: 'YOUR_TEST_URL'
  });
  console.log('Stream:', stream.data.success);
}

test();
```

---

## 📚 Additional Resources

- **Deployment Guide:** `DEPLOYMENT.md`
- **Cookie Guide:** `.env.example`
- **Render Docs:** https://render.com/docs
- **Vercel Docs:** https://vercel.com/docs
- **Express Docs:** https://expressjs.com

---

## 🤝 Support

### Common Issues

Check `DEPLOYMENT.md` > Troubleshooting section

### Platform-Specific Help

- **Render:** https://render.com/docs/troubleshooting
- **Vercel:** https://vercel.com/support
- **Railway:** https://docs.railway.app

---

## 📄 License

MIT License - Feel free to use in your projects!

---

## ⚠️ Disclaimer

This tool is for personal use only. Respect TeraBox's Terms of Service and copyright laws. Do not use for:
- Unauthorized distribution
- Bypassing paid features
- Violating content rights
- Commercial purposes without permission

---

## 🎉 Ready to Deploy!

Your production-ready TeraBox Video Player is complete with:
- ✅ Cookie-based authentication
- ✅ Production-grade error handling
- ✅ Beautiful responsive UI
- ✅ Health monitoring
- ✅ Deployment configs for all major platforms
- ✅ Comprehensive documentation

**Next steps:**
1. Get your TeraBox cookies
2. Choose deployment platform
3. Follow `DEPLOYMENT.md`
4. Go live! 🚀

---

Made with ❤️ for reliable video streaming
