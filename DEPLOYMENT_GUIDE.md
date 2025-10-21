# Backend Deployment Guide

## 🚀 Deploy Django Backend to Railway

Railway is the recommended platform for deploying the Django backend. Follow these steps:

### Prerequisites
- GitHub account (to connect your repository)
- Railway account (free tier available)
- Your `.env` file with API keys

---

## Option 1: Deploy via Railway Dashboard (Recommended)

### Step 1: Prepare Your Repository
1. **Initialize Git repository** (if not already done):
   ```bash
   cd c:\Users\mayur\OneDrive\Desktop\legal_assistant_ver2
   git init
   git add .
   git commit -m "Initial commit - Legal Assistant Backend"
   ```

2. **Create GitHub repository** and push:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/legal-assistant-backend.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Deploy on Railway

1. **Go to [Railway.app](https://railway.app/)** and sign in with GitHub

2. **Click "New Project"** → **"Deploy from GitHub repo"**

3. **Select your repository**: `legal-assistant-backend`

4. **Railway will automatically detect Django** and start deployment

5. **Add Environment Variables** in Railway dashboard:
   - Click on your service → **Variables** tab
   - Add the following:
     ```
     SECRET_KEY=<generate-new-secret-key>
     DEBUG=False
     ALLOWED_HOSTS=<your-railway-domain>.railway.app
     GEMINI_API_KEY=<your-key>
     GROQ_API_KEY=<your-key>
     MODEL_PROVIDER=groq
     GROQ_MODEL=llama-3.1-8b-instant
     ```

6. **Add PostgreSQL Database**:
   - Click **"+ New"** → **"Database"** → **"Add PostgreSQL"**
   - Railway automatically sets `DATABASE_URL` environment variable

7. **Generate Django Secret Key**:
   ```python
   # Run this in Python to generate a secure key:
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   ```

8. **Wait for deployment** (usually 2-3 minutes)

9. **Get your backend URL**: 
   - Click **Settings** → **Networking** → **Generate Domain**
   - Your URL will be like: `https://your-app.up.railway.app`

### Step 3: Update Frontend Configuration

1. **Update Netlify environment variable**:
   - Go to Netlify dashboard → Your site → **Site settings** → **Environment variables**
   - Set: `VITE_API_BASE_URL` = `https://your-app.up.railway.app`

2. **Update Backend CORS settings**:
   - In Railway dashboard, add environment variable:
   - `CORS_ALLOWED_ORIGINS` = `https://your-netlify-site.netlify.app`

3. **Redeploy frontend**:
   ```bash
   cd frontend
   npm run build
   netlify deploy --prod --dir=dist
   ```

---

## Option 2: Deploy via Railway CLI

### Step 1: Install Railway CLI
```bash
npm install -g @railway/cli
```

### Step 2: Login and Initialize
```bash
railway login
cd c:\Users\mayur\OneDrive\Desktop\legal_assistant_ver2
railway init
```

### Step 3: Deploy
```bash
railway up
```

### Step 4: Add PostgreSQL
```bash
railway add --database postgresql
```

### Step 5: Set Environment Variables
```bash
railway variables set SECRET_KEY="your-secret-key"
railway variables set DEBUG="False"
railway variables set GEMINI_API_KEY="your-key"
railway variables set GROQ_API_KEY="your-key"
railway variables set MODEL_PROVIDER="groq"
```

### Step 6: Get Your URL
```bash
railway domain
```

---

## Alternative Platforms

### Deploy to Render
1. Go to [render.com](https://render.com)
2. Create **New Web Service**
3. Connect GitHub repository
4. Settings:
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - **Start Command**: `gunicorn backend.wsgi:application`
   - Add environment variables (same as Railway)

### Deploy to Heroku
1. Install Heroku CLI
2. ```bash
   heroku login
   heroku create legal-assistant-backend
   heroku addons:create heroku-postgresql:mini
   git push heroku main
   heroku config:set SECRET_KEY="..." DEBUG=False ...
   ```

---

## ⚠️ Important Notes

### OCR Dependencies (Tesseract)
Your app uses `pytesseract` for OCR. Railway doesn't include Tesseract by default.

**Solution**: Create a `nixpacks.toml` file to install Tesseract:
```toml
[phases.setup]
aptPkgs = ['tesseract-ocr', 'tesseract-ocr-eng']

[start]
cmd = "gunicorn backend.wsgi --bind 0.0.0.0:$PORT"
```

### Database Migration
After first deployment, run migrations:
```bash
railway run python manage.py migrate
railway run python manage.py createsuperuser  # Optional: create admin user
```

### Static Files
WhiteNoise is configured to serve static files. Collect them:
```bash
railway run python manage.py collectstatic --noinput
```

---

## Testing Your Deployment

1. **Check API health**:
   ```bash
   curl https://your-app.railway.app/api/
   ```

2. **Test authentication**:
   ```bash
   curl -X POST https://your-app.railway.app/api/auth/register/ \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com","password":"testpass123","name":"Test User","date_of_birth":"1990-01-01"}'
   ```

3. **Test from frontend**:
   - Update `VITE_API_BASE_URL` in Netlify
   - Redeploy frontend
   - Try signing up and chatting

---

## Monitoring & Logs

### Railway Logs
```bash
railway logs
```

Or view in Railway dashboard → **Deployments** → Click deployment → **View Logs**

### Common Issues

**Issue**: `DisallowedHost` error
- **Fix**: Add Railway domain to `ALLOWED_HOSTS` environment variable

**Issue**: Database connection error
- **Fix**: Ensure PostgreSQL addon is added and `DATABASE_URL` is set

**Issue**: Static files not loading
- **Fix**: Run `python manage.py collectstatic` and ensure WhiteNoise is in MIDDLEWARE

**Issue**: CORS errors
- **Fix**: Add Netlify URL to `CORS_ALLOWED_ORIGINS`

---

## Cost Estimate

### Railway (Recommended)
- **Free Tier**: $5 credit/month (usually sufficient for small apps)
- **Pro Plan**: $20/month (better for production)

### Render
- **Free Tier**: Available (spins down after inactivity)
- **Starter**: $7/month

### Heroku
- **Eco Dyno**: $5/month
- **PostgreSQL**: Free tier available

---

## Next Steps

1. ✅ Deploy backend to Railway
2. ✅ Get backend URL
3. ✅ Update frontend environment variable
4. ✅ Redeploy frontend
5. ✅ Test full application
6. 📝 Monitor logs and performance
7. 🔒 Consider custom domain and SSL (Railway provides free SSL)

---

**Your application will be fully deployed and accessible to anyone on the internet!** 🎉
