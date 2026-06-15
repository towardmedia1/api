# 🚀 Production Deployment Guide

Complete guide for deploying TeraBox Video Player to production (Render, Vercel, or any Node.js host).

---

## 📋 Prerequisites

Before deploying, you need:

1. ✅ **TeraBox Account** (free or premium)
2. ✅ **Active session cookies** from your logged-in TeraBox account
3. ✅ **Hosting platform account** (Render, Vercel, Railway, etc.)

---

## 🔐 Step 1: Get TeraBox Cookies

### **Important:** Cookies are required for reliable extraction!

#### Method 1: Using Browser Developer Tools

1. **Log into TeraBox:**
   - Go to https://www.terabox.com
   - Sign in with your account
   - Make sure you're fully logged in

2. **Open Developer Tools:**
   - Press `F12` (Windows/Linux) or `Cmd+Option+I` (Mac)
   - Go to **Application** tab (Chrome) or **Storage** tab (Firefox)

3. **Find Cookies:**
   - Navigate to: **Cookies** > **https://www.terabox.com**
   - You'll see a list of cookies

4. **Copy Important Cookies:**
   
   Copy these cookies (most important first):
   ```
   ndus        (MOST IMPORTANT - session token)
   TSID
   browserid
   lang
   csrfToken
   ```

5. **Format as Environment Variable:**
   
   Format: `"name1=value1; name2=value2; name3=value3"`
   
   **Example:**
   ```
   TERABOX_COOKIES="ndus=4y7gGhJ8Kp2mN9qR; TSID=ab12cd34ef56; browserid=xyz789; lang=en; csrfToken=token123"
   ```

#### Method 2: Using Cookie Export Extension

1. Install **EditThisCookie** or **Cookie-Editor** extension
2. Log into TeraBox
3. Click extension icon
4. Export cookies
5. Format as shown above

---

## 🌐 Step 2: Deploy to Platform

Choose your hosting platform:

### **Option A: Deploy to Render (Recommended)**

#### Why Render?
- ✅ Free tier available
- ✅ Easy environment variables
- ✅ Automatic HTTPS
- ✅ No cold starts (always warm)
- ✅ Good for long-running requests

#### Steps:

1. **Sign up:** https://render.com

2. **Create New Web Service:**
   - Click "New +" > "Web Service"
   - Connect your GitHub repository OR:
   - Deploy from Docker/Git URL

3. **Configure Service:**
   ```
   Name: terabox-video-player
   Environment: Node
   Build Command: npm install
   Start Command: npm start
   Plan: Free (or paid for better performance)
   ```

4. **Add Environment Variables:**
   - Go to "Environment" tab
   - Add variable:
     ```
     Key: TERABOX_COOKIES
     Value: "ndus=your_token; TSID=your_tsid; ..." 
     ```
   - Click "Save Changes"

5. **Deploy:**
   - Click "Create Web Service"
   - Wait 2-5 minutes for deployment
   - Your app will be live at: `https://your-app.onrender.com`

---

### **Option B: Deploy to Vercel**

#### Why Vercel?
- ✅ Extremely fast CDN
- ✅ Free tier available
- ✅ Great for static + API
- ⚠️ 10-second function timeout limit

#### Steps:

1. **Sign up:** https://vercel.com

2. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

3. **Deploy:**
   ```bash
   vercel
   ```

4. **Add Environment Variables:**
   - Go to project settings
   - Navigate to "Environment Variables"
   - Add:
     ```
     Name: TERABOX_COOKIES
     Value: "ndus=your_token; TSID=your_tsid; ..."
     ```
   - Redeploy: `vercel --prod`

5. **Your app is live!**
   - URL: `https://your-project.vercel.app`

---

### **Option C: Deploy to Railway**

#### Steps:

1. **Sign up:** https://railway.app

2. **Create New Project:**
   - Click "New Project"
   - Select "Deploy from GitHub repo" or "Empty Project"

3. **Configure:**
   ```
   Build Command: npm install
   Start Command: npm start
   ```

4. **Add Environment Variables:**
   ```
   TERABOX_COOKIES="your_cookies_here"
   ```

5. **Deploy and get public URL**

---

### **Option D: Self-Host (VPS/Server)**

#### Requirements:
- Ubuntu/Debian server
- Node.js 16+ installed
- PM2 for process management

#### Steps:

1. **SSH into your server:**
   ```bash
   ssh user@your-server-ip
   ```

2. **Clone project:**
   ```bash
   git clone your-repo-url
   cd terabox-video-player
   ```

3. **Install dependencies:**
   ```bash
   npm install
   ```

4. **Create `.env` file:**
   ```bash
   nano .env
   ```
   
   Add:
   ```
   PORT=3000
   TERABOX_COOKIES="your_cookies_here"
   ```

5. **Install PM2:**
   ```bash
   npm install -g pm2
   ```

6. **Start with PM2:**
   ```bash
   pm2 start server.js --name terabox-player
   pm2 save
   pm2 startup
   ```

7. **Setup Nginx (optional):**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:3000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```

---

## 🧪 Step 3: Test Your Deployment

1. **Visit your deployed URL**

2. **Check server status:**
   - Look at the status section
   - Should show "Server Status: ✅ Online"
   - Should show "Authentication: ✅ Active Session"

3. **Test with a video:**
   - Paste a TeraBox link
   - Click "Stream Video"
   - Video should load within 10-30 seconds

4. **Check logs** (platform-specific):
   - **Render**: View logs in dashboard
   - **Vercel**: `vercel logs`
   - **Railway**: View logs in dashboard
   - **Self-hosted**: `pm2 logs terabox-player`

---

## 🔧 Troubleshooting

### "Session Expired" Error

**Cause:** Cookies are invalid or expired

**Solution:**
1. Log into TeraBox again
2. Get fresh cookies
3. Update `TERABOX_COOKIES` environment variable
4. Redeploy or restart service

**Prevention:** Cookies typically last 30 days. Set a reminder to refresh them.

---

### "Timeout" Errors

**Cause:** TeraBox is slow or blocking requests

**Solution:**
1. **Render/Railway:** Use paid plan for better performance
2. **Vercel:** May hit 10s timeout limit - switch to Render
3. **Self-hosted:** Increase timeout in server.js

---

### "Extraction Failed"

**Possible causes:**
- Video requires login (not publicly shared)
- Video is region-locked
- Share link has expired
- TeraBox is blocking your server's IP

**Solutions:**
1. Make sure video is publicly shared
2. Generate new share link
3. Try different TeraBox URL
4. Check if cookies are still valid

---

### Server Not Responding

**Check:**
1. Is service running? (Check platform dashboard)
2. Are environment variables set correctly?
3. Check logs for errors
4. Test health endpoint: `/api/health`

---

## 🔄 Updating Cookies

Cookies need to be refreshed periodically (every 30 days typically).

### Quick Update:

1. **Get new cookies** (see Step 1)

2. **Update environment variable:**
   - **Render:** Dashboard > Environment > Edit TERABOX_COOKIES > Save
   - **Vercel:** Dashboard > Settings > Environment Variables > Edit
   - **Railway:** Dashboard > Variables > Edit
   - **Self-hosted:** Edit `.env` file > Restart PM2

3. **Restart/Redeploy if needed**

---

## 📊 Monitoring

### Health Check Endpoint

Monitor your deployment:

```bash
curl https://your-app.com/api/health
```

Response:
```json
{
  "status": "ok",
  "session": {
    "configured": true,
    "valid": true,
    "reason": "Session active"
  },
  "userAgents": 5
}
```

### Set up monitoring:
- Use UptimeRobot or Pingdom
- Monitor `/api/health` endpoint
- Get alerts if server goes down

---

## 🔒 Security Best Practices

1. **Never commit cookies to Git:**
   - Add `.env` to `.gitignore`
   - Use environment variables only

2. **Use HTTPS:**
   - All platforms provide HTTPS by default
   - Never deploy over HTTP only

3. **Rotate cookies regularly:**
   - Update cookies every 30 days
   - Use calendar reminders

4. **Limit access** (optional):
   - Add basic authentication
   - Whitelist IPs
   - Rate limiting

---

## 💰 Cost Estimates

### Free Tiers:
- **Render Free:** 750 hours/month, cold starts after 15min idle
- **Vercel Free:** Unlimited requests, 10s timeout
- **Railway Free:** $5 credit/month

### Paid Plans (Recommended for production):
- **Render Starter:** $7/month - No cold starts, better performance
- **Vercel Pro:** $20/month - No timeout limits
- **Railway:** Pay as you go - ~$5-10/month

---

## ✅ Checklist

Before going live:

- [ ] TeraBox cookies obtained and tested
- [ ] Environment variables configured
- [ ] Deployed to hosting platform
- [ ] Health check endpoint returns OK
- [ ] Test video successfully streams
- [ ] HTTPS is working
- [ ] Domain configured (optional)
- [ ] Monitoring set up (optional)
- [ ] Cookie refresh reminder set

---

## 🎉 You're Live!

Your TeraBox Video Player is now deployed and ready to stream videos!

**Share your URL:** `https://your-app.com`

**Need help?** Check logs on your platform or review TROUBLESHOOTING section above.

---

## 📚 Additional Resources

- [Render Docs](https://render.com/docs)
- [Vercel Docs](https://vercel.com/docs)
- [Railway Docs](https://docs.railway.app)
- [PM2 Guide](https://pm2.keymetrics.io/docs/usage/quick-start/)
