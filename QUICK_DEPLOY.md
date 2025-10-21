# 🚀 Quick Deployment Steps

## Your Backend is Ready to Deploy! 

I've prepared all necessary files for deployment. Follow these simple steps:

---

## Step 1: Initialize Git & Push to GitHub

```bash
# Navigate to project directory
cd c:\Users\mayur\OneDrive\Desktop\legal_assistant_ver2

# Initialize Git
git init

# Add all files
git add .

# Commit
git commit -m "Ready for deployment"

# Create a new repository on GitHub (go to github.com/new)
# Then link it:
git remote add origin https://github.com/YOUR_USERNAME/legal-assistant-backend.git
git branch -M main
git push -u origin main
```

---

## Step 2: Deploy to Railway (5 minutes)

### 2.1 Sign Up & Create Project
1. Go to **https://railway.app/**
2. Click **"Login"** → Sign in with GitHub
3. Click **"New Project"**
4. Select **"Deploy from GitHub repo"**
5. Choose your **`legal-assistant-backend`** repository

### 2.2 Add PostgreSQL Database
1. Click **"+ New"** button
2. Select **"Database"** → **"Add PostgreSQL"**
3. Railway automatically connects it (sets `DATABASE_URL`)

### 2.3 Configure Environment Variables
1. Click on your **web service**
2. Go to **"Variables"** tab
3. Click **"+ New Variable"** and add these:

```
SECRET_KEY=django-insecure-CHANGE-THIS-TO-RANDOM-STRING-IN-PRODUCTION
DEBUG=False
ALLOWED_HOSTS=*.railway.app
GEMINI_API_KEY=<paste-your-key>
GROQ_API_KEY=<paste-your-key>
MODEL_PROVIDER=groq
GROQ_MODEL=llama-3.1-8b-instant
```

**To generate a secure SECRET_KEY**, open Python and run:
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

### 2.4 Generate Public Domain
1. Click **"Settings"** tab
2. Under **"Networking"** → Click **"Generate Domain"**
3. Copy your URL (e.g., `https://legal-assistant-production.up.railway.app`)

### 2.5 Update CORS Settings
Add one more environment variable:
```
CORS_ALLOWED_ORIGINS=https://your-netlify-site.netlify.app
```
(Replace with your actual Netlify URL)

---

## Step 3: Update Frontend to Use New Backend

### 3.1 Update Netlify Environment Variable
1. Go to **Netlify Dashboard** → Your site
2. Click **"Site settings"** → **"Environment variables"**
3. Add/Update:
   ```
   VITE_API_BASE_URL=https://your-railway-app.up.railway.app
   ```
   (Use the Railway URL from Step 2.4)

### 3.2 Redeploy Frontend
```bash
cd frontend
npm run build
netlify deploy --prod --dir=dist
```

Or trigger a redeploy in Netlify dashboard.

---

## Step 4: Test Your Application

1. **Open your Netlify frontend URL**
2. **Sign up** for a new account
3. **Try the chat** feature
4. **Upload a PDF** or photo

Everything should work! 🎉

---

## Troubleshooting

### Backend Issues

**Check Railway Logs:**
- Railway Dashboard → Your service → **"Deployments"** → Latest deployment → **"View Logs"**

**Common Errors:**

1. **"DisallowedHost"**
   - Fix: Update `ALLOWED_HOSTS` to include your Railway domain

2. **"No DATABASE_URL"**
   - Fix: Ensure PostgreSQL addon is added to your Railway project

3. **"CORS error"**
   - Fix: Add your Netlify URL to `CORS_ALLOWED_ORIGINS`

4. **"Tesseract not found"**
   - Already fixed: `nixpacks.toml` installs Tesseract automatically

### Frontend Issues

**CORS errors in browser console:**
- Ensure Railway backend has your Netlify URL in `CORS_ALLOWED_ORIGINS`
- Ensure Netlify has correct `VITE_API_BASE_URL`

**API calls fail:**
- Check that `VITE_API_BASE_URL` is set in Netlify
- Verify Railway backend is running (check logs)

---

## What I've Configured For You

✅ **Production-ready Django settings** (environment variables, database, CORS)  
✅ **Gunicorn** (production server)  
✅ **WhiteNoise** (static file serving)  
✅ **PostgreSQL** support (via dj-database-url)  
✅ **Railway configuration** (Procfile, nixpacks.toml, railway.json)  
✅ **OCR support** (Tesseract installation in nixpacks.toml)  
✅ **Environment variable** templates (.env.production.example)  
✅ **.gitignore** (excludes sensitive files)  

---

## Files Created/Modified

### New Files:
- `Procfile` - Railway deployment commands
- `railway.json` - Railway configuration
- `nixpacks.toml` - System dependencies (Tesseract)
- `runtime.txt` - Python version
- `.gitignore` - Git exclusions
- `.env.production.example` - Environment variable template
- `DEPLOYMENT_GUIDE.md` - Detailed deployment guide
- `QUICK_DEPLOY.md` - This file

### Modified Files:
- `backend/settings.py` - Production settings, environment variables
- `requirements.txt` - Added production dependencies
- `frontend/src/context/AuthContext.jsx` - Environment variable support
- `frontend/src/pages/ChatPage.jsx` - Environment variable support
- `frontend/src/pages/DocumentsPage.jsx` - Environment variable support
- `frontend/src/pages/PhotosPage.jsx` - Environment variable support
- `frontend/.env` - API base URL configuration
- `frontend/netlify.toml` - Netlify configuration

---

## Cost Summary

**Railway:** Free tier ($5/month credit) - usually sufficient for testing  
**Netlify:** Free tier - perfect for frontend  
**Total:** $0/month for hobby projects ✨

---

## Next Steps After Deployment

1. 🔒 **Get a custom domain** (optional)
2. 📧 **Set up email verification** (future enhancement)
3. 📊 **Monitor usage** in Railway/Netlify dashboards
4. 🔐 **Keep API keys secure** (never commit to Git)

---

**Need help?** Check `DEPLOYMENT_GUIDE.md` for detailed instructions and troubleshooting.
