# Gym Tracker - Complete Deployment Guide

This guide covers deploying both the backend API and frontend application for the Gym Tracker system.

## Quick Start

**New to deployment?** Follow this path:

1. **Setup Supabase**: See [SUPABASE_SETUP.md](SUPABASE_SETUP.md) for detailed database setup
2. **Deploy Backend**: Use Railway (easiest) - see [Backend Deployment](#backend-deployment)
3. **Deploy Frontend**: Use Vercel (easiest) - see [Frontend Deployment](#frontend-deployment)
4. **Verify**: Run through [Post-Deployment Verification](#post-deployment-verification)
5. **Go Live**: Use [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md) before launching

**Estimated Time**: 30-45 minutes for first deployment

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Backend Deployment](#backend-deployment)
3. [Frontend Deployment](#frontend-deployment)
4. [Environment Configuration](#environment-configuration)
5. [Post-Deployment Verification](#post-deployment-verification)
6. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required Services

1. **Supabase Account**
   - Create a project at [supabase.com](https://supabase.com)
   - Run database migrations (see `backend/migrations/`)
   - Enable Row Level Security (RLS)
   - Note your project URL and API keys

2. **Deployment Platforms** (choose one for each):
   - Backend: Railway, Heroku, DigitalOcean, AWS, or Docker
   - Frontend: Vercel, Netlify, or any static hosting

### Local Testing

Before deploying, test locally:

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Backend Deployment

### Option 1: Railway (Recommended)

Railway provides automatic HTTPS, easy environment variable management, and simple deployment.

1. **Install Railway CLI**
   ```bash
   npm install -g @railway/cli
   ```

2. **Login and Initialize**
   ```bash
   railway login
   cd backend
   railway init
   ```

3. **Set Environment Variables**
   ```bash
   railway variables set SUPABASE_URL=https://your-project.supabase.co
   railway variables set SUPABASE_KEY=your_anon_key
   railway variables set SUPABASE_SERVICE_KEY=your_service_key
   railway variables set ENVIRONMENT=production
   railway variables set RELOAD=false
   ```

4. **Deploy**
   ```bash
   railway up
   ```

5. **Get Your URL**
   ```bash
   railway domain
   ```
   Note this URL - you'll need it for frontend configuration.

6. **Add Frontend Domain to CORS**
   ```bash
   railway variables set CORS_ORIGINS=https://your-frontend-domain.com
   ```

### Option 2: Heroku

1. **Install Heroku CLI and Login**
   ```bash
   heroku login
   ```

2. **Create App**
   ```bash
   cd backend
   heroku create your-gym-tracker-api
   ```

3. **Set Environment Variables**
   ```bash
   heroku config:set SUPABASE_URL=https://your-project.supabase.co
   heroku config:set SUPABASE_KEY=your_anon_key
   heroku config:set SUPABASE_SERVICE_KEY=your_service_key
   heroku config:set ENVIRONMENT=production
   heroku config:set RELOAD=false
   ```

4. **Deploy**
   ```bash
   git push heroku main
   ```

5. **Add Frontend Domain to CORS**
   ```bash
   heroku config:set CORS_ORIGINS=https://your-frontend-domain.com
   ```

### Option 3: Docker

1. **Build Image**
   ```bash
   cd backend
   docker build -t gym-tracker-api .
   ```

2. **Run Container**
   ```bash
   docker run -d \
     -p 8000:8000 \
     -e SUPABASE_URL=https://your-project.supabase.co \
     -e SUPABASE_KEY=your_anon_key \
     -e SUPABASE_SERVICE_KEY=your_service_key \
     -e CORS_ORIGINS=https://your-frontend-domain.com \
     -e ENVIRONMENT=production \
     -e RELOAD=false \
     --name gym-tracker-api \
     gym-tracker-api
   ```

3. **Or Use Docker Compose**
   ```bash
   # Edit docker-compose.yml with your environment variables
   docker-compose up -d
   ```

### Verify Backend Deployment

Test the health check endpoint:

```bash
curl https://your-backend-url.com/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-12-05T10:30:00.000000",
  "environment": "production",
  "version": "1.0.0",
  "database": "connected",
  "response_time_ms": 45.23
}
```

## Frontend Deployment

### Option 1: Vercel (Recommended)

Vercel provides automatic deployments from Git with excellent performance.

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Login**
   ```bash
   vercel login
   ```

3. **Deploy**
   ```bash
   cd frontend
   vercel
   ```

4. **Set Environment Variables**
   
   In Vercel dashboard or via CLI:
   ```bash
   vercel env add VITE_API_URL production
   # Enter: https://your-backend-url.com
   
   vercel env add VITE_SUPABASE_URL production
   # Enter: https://your-project.supabase.co
   
   vercel env add VITE_SUPABASE_ANON_KEY production
   # Enter: your_anon_key
   ```

5. **Redeploy with Environment Variables**
   ```bash
   vercel --prod
   ```

6. **Update Backend CORS**
   
   Add your Vercel domain to backend CORS_ORIGINS:
   ```bash
   # On Railway
   railway variables set CORS_ORIGINS=https://your-frontend.vercel.app
   
   # On Heroku
   heroku config:set CORS_ORIGINS=https://your-frontend.vercel.app
   ```

### Option 2: Netlify

1. **Install Netlify CLI**
   ```bash
   npm install -g netlify-cli
   ```

2. **Login**
   ```bash
   netlify login
   ```

3. **Deploy**
   ```bash
   cd frontend
   netlify deploy --prod
   ```

4. **Set Environment Variables**
   
   In Netlify dashboard:
   - Go to Site settings > Environment variables
   - Add:
     - `VITE_API_URL`: https://your-backend-url.com
     - `VITE_SUPABASE_URL`: https://your-project.supabase.co
     - `VITE_SUPABASE_ANON_KEY`: your_anon_key

5. **Redeploy**
   ```bash
   netlify deploy --prod
   ```

6. **Update Backend CORS**
   ```bash
   # Add your Netlify domain to backend CORS_ORIGINS
   railway variables set CORS_ORIGINS=https://your-site.netlify.app
   ```

### Option 3: Static Hosting (S3, GitHub Pages, etc.)

1. **Build the Frontend**
   ```bash
   cd frontend
   npm run build
   ```

2. **Create Production Environment File**
   ```bash
   # Create .env.production
   VITE_API_URL=https://your-backend-url.com
   VITE_SUPABASE_URL=https://your-project.supabase.co
   VITE_SUPABASE_ANON_KEY=your_anon_key
   ```

3. **Rebuild with Production Config**
   ```bash
   npm run build
   ```

4. **Upload `dist/` folder to your hosting provider**

## Environment Configuration

### Backend Environment Variables

Required for production:

```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_production_anon_key
SUPABASE_SERVICE_KEY=your_production_service_key

# CORS - IMPORTANT: Set to your actual frontend domain
CORS_ORIGINS=https://your-frontend-domain.com

# Environment
ENVIRONMENT=production

# Server
HOST=0.0.0.0
PORT=8000
RELOAD=false

# API
API_PREFIX=/api
API_VERSION=1.0.0

# Security
ALLOWED_HOSTS=your-backend-domain.com
```

### Frontend Environment Variables

Required for production:

```bash
VITE_API_URL=https://your-backend-url.com
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your_production_anon_key
```

## Post-Deployment Verification

### 1. Backend Health Check

```bash
curl https://your-backend-url.com/health
```

Should return status "healthy" with database "connected".

### 2. Frontend Access

Visit your frontend URL and verify:
- [ ] Login page loads
- [ ] Can register a new account
- [ ] Can log in
- [ ] Can create exercises
- [ ] Can create templates
- [ ] Can start a workout session

### 3. CORS Verification

Open browser console on frontend and check for CORS errors. If you see CORS errors:
- Verify backend `CORS_ORIGINS` includes your frontend domain
- Ensure protocol matches (http vs https)
- Check for trailing slashes

### 4. Database Connectivity

- Verify RLS policies are enabled in Supabase
- Test creating and retrieving data
- Check Supabase logs for any errors

## Troubleshooting

### Backend Issues

**503 Service Unavailable**
- Check health endpoint: `/health`
- Verify Supabase credentials
- Check database connectivity
- Review backend logs

**CORS Errors**
- Verify `CORS_ORIGINS` environment variable
- Ensure frontend domain is included
- Check protocol (http/https)
- Restart backend after changing CORS settings

**Authentication Errors**
- Verify Supabase keys are correct
- Check RLS policies in Supabase
- Ensure service key is set for backend

### Frontend Issues

**API Connection Failed**
- Verify `VITE_API_URL` is correct
- Check backend is running (health check)
- Verify CORS is configured
- Check browser console for errors

**Supabase Connection Failed**
- Verify `VITE_SUPABASE_URL` is correct
- Check `VITE_SUPABASE_ANON_KEY` is valid
- Verify Supabase project is active

**Build Errors**
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Clear build cache: `rm -rf dist`
- Check for environment variable typos

### Database Issues

**RLS Policy Errors**
- Verify RLS policies are enabled
- Check policies allow authenticated users
- Test with Supabase SQL editor

**Migration Errors**
- Verify migrations ran successfully
- Check Supabase dashboard for schema
- Re-run migrations if needed

## Security Checklist

Before going live:

- [ ] HTTPS enabled on both frontend and backend
- [ ] Environment variables set correctly
- [ ] CORS restricted to frontend domain only
- [ ] API documentation disabled in production
- [ ] Supabase RLS policies enabled
- [ ] Service keys kept secure (not in frontend)
- [ ] Regular backups configured
- [ ] Monitoring set up (health checks)

## Monitoring

### Health Check Monitoring

Set up uptime monitoring with services like:
- UptimeRobot
- Pingdom
- StatusCake

Monitor: `https://your-backend-url.com/health`

### Error Tracking

Consider adding:
- Sentry for error tracking
- LogRocket for session replay
- CloudWatch/Papertrail for logs

## Updating Deployments

### Backend Updates

```bash
# Railway
git push origin main  # Auto-deploys

# Heroku
git push heroku main

# Docker
docker build -t gym-tracker-api .
docker-compose up -d
```

### Frontend Updates

```bash
# Vercel
git push origin main  # Auto-deploys

# Netlify
netlify deploy --prod

# Manual
npm run build
# Upload dist/ folder
```

## Rollback

If deployment fails:

```bash
# Railway
railway rollback

# Heroku
heroku rollback

# Vercel
vercel rollback

# Docker
docker-compose down
docker-compose up -d
```

## Support

For deployment issues:
1. Check logs first
2. Verify environment variables
3. Test health endpoint
4. Review this guide
5. Check Supabase dashboard

## Cost Estimates

**Free Tier Options:**
- Supabase: Free tier (500MB database, 50,000 monthly active users)
- Railway: $5/month credit (enough for small apps)
- Vercel: Free for personal projects
- Netlify: Free for personal projects

**Estimated Monthly Cost:** $0-10 for hobby projects

## Next Steps

After successful deployment:
1. Set up monitoring
2. Configure backups
3. Add custom domain
4. Set up SSL certificates (usually automatic)
5. Configure error tracking
6. Set up CI/CD pipeline (optional)
