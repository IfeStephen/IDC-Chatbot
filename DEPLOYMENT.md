# 🚀 Flask Backend Deployment Guide

## Option 1: Railway (Recommended - Free Tier Available)

### Steps:
1. **Sign up at [Railway.app](https://railway.app)**
2. **Create New Project** → "Deploy from GitHub repo"
3. **Connect your repository**
4. **Add Environment Variables** in Railway dashboard:
   ```
   TOKEN=your_token_here
   PORT=5000
   ```
5. **Deploy** - Railway will auto-detect Python and use `requirements.txt`
6. **Copy the public URL** (e.g., `https://your-app.railway.app`)

### Update Tempo Environment:
Once deployed, add this environment variable in Tempo:
```
NEXT_PUBLIC_API_URL=https://your-app.railway.app
```

---

## Option 2: Render (Also Free Tier)

### Steps:
1. **Sign up at [Render.com](https://render.com)**
2. **New Web Service** → Connect repository
3. **Configure:**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python3 api_server.py`
4. **Add Environment Variables:**
   ```
   TOKEN=your_token_here
   ```
5. **Deploy** and copy the URL

---

## Option 3: Run Locally & Use ngrok

### Quick Setup:
```bash
# Install ngrok
brew install ngrok  # macOS
# or download from https://ngrok.com

# Start Flask locally
python3 api_server.py

# In another terminal, expose it
ngrok http 5000
```

Copy the ngrok URL (e.g., `https://abc123.ngrok.io`) and set in Tempo:
```
NEXT_PUBLIC_API_URL=https://abc123.ngrok.io
```

---

## Testing After Deployment

1. Test the API endpoint:
   ```bash
   curl https://your-deployed-url.com/api/conversation
   ```

2. Update Tempo environment variable with your deployed URL

3. Restart the Tempo dev server

4. Test the chat and image upload features

---

## Troubleshooting

- **CORS errors**: Already configured in `api_server.py`
- **Module not found**: Check `requirements.txt` is complete
- **Port issues**: Railway/Render auto-assign ports
- **Environment variables**: Make sure `TOKEN` is set in deployment platform

---

## Current Configuration

✅ Flask server configured with CORS for all origins
✅ Next.js frontend uses `NEXT_PUBLIC_API_URL` environment variable
✅ Deployment files created (`railway.json`, `Procfile`)
✅ Default fallback to `localhost:5000` for local development
