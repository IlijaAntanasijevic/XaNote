# Gym Tracker API - Backend Deployment Guide

This guide covers deploying the Gym Tracker FastAPI backend to various platforms.

> **📚 Related Documentation:**
> - [Complete Deployment Guide](../DEPLOYMENT_GUIDE.md) - Full stack deployment
> - [Supabase Setup](../SUPABASE_SETUP.md) - Database configuration
> - [Production Checklist](../PRODUCTION_CHECKLIST.md) - Pre-deployment verification
> - [Local Development](../LOCAL_DEVELOPMENT.md) - Development setup

## Prerequisites

- Supabase project set up with database schema (see [SUPABASE_SETUP.md](../SUPABASE_SETUP.md))
- Environment variables configured
- Python 3.11+ installed locally for testing
- Backend tested locally and all tests passing

## Environment Variables

Required environment variables for production:

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_production_anon_key
SUPABASE_SERVICE_KEY=your_production_service_key
CORS_ORIGINS=https://your-frontend-domain.com
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000
RELOAD=false
API_PREFIX=/api
API_VERSION=1.0.0
ALLOWED_HOSTS=your-backend-domain.com
```

## Deployment Options

### Option 1: Railway

Railway is recommended for quick deployment with automatic HTTPS.

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```

2. Login to Railway:
   ```bash
   railway login
   ```

3. Initialize project:
   ```bash
   railway init
   ```

4. Add environment variables:
   ```bash
   railway variables set SUPABASE_URL=your_url
   railway variables set SUPABASE_KEY=your_key
   railway variables set SUPABASE_SERVICE_KEY=your_service_key
   railway variables set CORS_ORIGINS=https://your-frontend.com
   railway variables set ENVIRONMENT=production
   railway variables set RELOAD=false
   ```

5. Deploy:
   ```bash
   railway up
   ```

6. Get your deployment URL:
   ```bash
   railway domain
   ```

### Option 2: Heroku

1. Install Heroku CLI and login:
   ```bash
   heroku login
   ```

2. Create a new Heroku app:
   ```bash
   heroku create your-app-name
   ```

3. Set environment variables:
   ```bash
   heroku config:set SUPABASE_URL=your_url
   heroku config:set SUPABASE_KEY=your_key
   heroku config:set SUPABASE_SERVICE_KEY=your_service_key
   heroku config:set CORS_ORIGINS=https://your-frontend.com
   heroku config:set ENVIRONMENT=production
   heroku config:set RELOAD=false
   ```

4. Deploy:
   ```bash
   git push heroku main
   ```

5. Check logs:
   ```bash
   heroku logs --tail
   ```

### Option 3: Docker

1. Build the Docker image:
   ```bash
   docker build -t gym-tracker-api .
   ```

2. Run the container:
   ```bash
   docker run -d \
     -p 8000:8000 \
     --env-file .env \
     --name gym-tracker-api \
     gym-tracker-api
   ```

3. Or use Docker Compose:
   ```bash
   docker-compose up -d
   ```

4. Check logs:
   ```bash
   docker logs gym-tracker-api
   ```

### Option 4: VPS (DigitalOcean, AWS EC2, etc.)

1. SSH into your server:
   ```bash
   ssh user@your-server-ip
   ```

2. Install Python 3.11+:
   ```bash
   sudo apt update
   sudo apt install python3.11 python3.11-venv python3-pip
   ```

3. Clone your repository:
   ```bash
   git clone your-repo-url
   cd gym-tracker/backend
   ```

4. Create virtual environment:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   ```

5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

6. Create .env file with production variables

7. Install and configure Nginx as reverse proxy:
   ```bash
   sudo apt install nginx
   ```

8. Create Nginx configuration (`/etc/nginx/sites-available/gym-tracker`):
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

9. Enable site and restart Nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/gym-tracker /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

10. Set up SSL with Let's Encrypt:
    ```bash
    sudo apt install certbot python3-certbot-nginx
    sudo certbot --nginx -d your-domain.com
    ```

11. Create systemd service (`/etc/systemd/system/gym-tracker.service`):
    ```ini
    [Unit]
    Description=Gym Tracker API
    After=network.target

    [Service]
    User=your-user
    WorkingDirectory=/path/to/gym-tracker/backend
    Environment="PATH=/path/to/gym-tracker/backend/venv/bin"
    ExecStart=/path/to/gym-tracker/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
    Restart=always

    [Install]
    WantedBy=multi-user.target
    ```

12. Start and enable service:
    ```bash
    sudo systemctl start gym-tracker
    sudo systemctl enable gym-tracker
    ```

## Health Check

After deployment, verify the API is running:

```bash
curl https://your-api-domain.com/health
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

## Monitoring

### Health Check Endpoint

The `/health` endpoint provides:
- Service status
- Database connectivity
- Response time
- Environment information

Use this endpoint for:
- Load balancer health checks
- Uptime monitoring (UptimeRobot, Pingdom, etc.)
- CI/CD deployment verification

### Logging

In production, consider:
- Centralized logging (Papertrail, Loggly, CloudWatch)
- Error tracking (Sentry)
- Performance monitoring (New Relic, DataDog)

## Security Checklist

- [ ] Environment variables set correctly
- [ ] CORS origins restricted to frontend domain only
- [ ] HTTPS enabled (SSL certificate)
- [ ] API documentation disabled in production (`/docs`, `/redoc`)
- [ ] Database RLS policies enabled
- [ ] Supabase service key kept secure
- [ ] Regular security updates applied
- [ ] Rate limiting configured (if needed)
- [ ] Firewall rules configured

## Troubleshooting

### API not responding
1. Check health endpoint: `curl https://your-domain.com/health`
2. Check logs for errors
3. Verify environment variables are set
4. Check database connectivity

### CORS errors
1. Verify `CORS_ORIGINS` includes your frontend domain
2. Ensure protocol (http/https) matches
3. Check for trailing slashes

### Database connection errors
1. Verify Supabase URL and keys
2. Check Supabase project status
3. Verify RLS policies allow access
4. Check network connectivity

### 503 Service Unavailable
1. Check if database is accessible
2. Verify Supabase credentials
3. Check health endpoint for specific error

## Rollback

If deployment fails:

**Railway/Heroku:**
```bash
railway rollback  # or heroku rollback
```

**Docker:**
```bash
docker-compose down
docker-compose up -d --build
```

**VPS:**
```bash
git checkout previous-commit
sudo systemctl restart gym-tracker
```

## Updates

To deploy updates:

1. Test locally
2. Commit changes
3. Push to deployment platform
4. Verify health check
5. Monitor logs for errors

## Support

For issues:
- Check logs first
- Verify environment variables
- Test health endpoint
- Review Supabase dashboard
