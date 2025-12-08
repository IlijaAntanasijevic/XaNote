# Production Deployment Checklist

Use this checklist to ensure your Gym Tracker application is production-ready before deploying.

## Pre-Deployment Checklist

### Database & Supabase

- [ ] **Supabase project created** for production (separate from development)
- [ ] **Database migrations applied** successfully
- [ ] **Row Level Security (RLS) enabled** on all tables
- [ ] **RLS policies verified** and tested
- [ ] **Database backups configured** (automatic on Supabase)
- [ ] **Test user created** and verified
- [ ] **Production database credentials** saved securely

### Backend Configuration

- [ ] **Environment variables set** for production:
  - [ ] `SUPABASE_URL` (production URL)
  - [ ] `SUPABASE_KEY` (production anon key)
  - [ ] `SUPABASE_SERVICE_KEY` (production service key)
  - [ ] `CORS_ORIGINS` (production frontend URL only)
  - [ ] `ENVIRONMENT=production`
  - [ ] `RELOAD=false`
  - [ ] `ALLOWED_HOSTS` (production domain)
- [ ] **API documentation disabled** in production (`/docs`, `/redoc`)
- [ ] **Debug mode disabled**
- [ ] **Logging configured** (errors, warnings, info)
- [ ] **Health check endpoint** working (`/health`)
- [ ] **All tests passing** (`pytest`)
- [ ] **No hardcoded secrets** in code
- [ ] **Requirements.txt up to date**

### Frontend Configuration

- [ ] **Environment variables set** for production:
  - [ ] `VITE_API_URL` (production backend URL)
  - [ ] `VITE_SUPABASE_URL` (production Supabase URL)
  - [ ] `VITE_SUPABASE_ANON_KEY` (production anon key)
- [ ] **Production build tested** (`npm run build`)
- [ ] **Build output verified** (no errors or warnings)
- [ ] **Service role key NOT in frontend** (double-check)
- [ ] **Console.log statements removed** or disabled
- [ ] **Error boundaries implemented**
- [ ] **Loading states implemented**

### Security

- [ ] **HTTPS enabled** on both frontend and backend
- [ ] **CORS restricted** to frontend domain only
- [ ] **Service role key** never exposed in frontend
- [ ] **Environment files** in `.gitignore`
- [ ] **No secrets committed** to version control
- [ ] **Input validation** on all forms
- [ ] **SQL injection protection** verified (using parameterized queries)
- [ ] **XSS protection** verified (React escaping)
- [ ] **Authentication required** for all protected routes
- [ ] **JWT token expiration** configured
- [ ] **Password requirements** enforced (Supabase default)
- [ ] **Rate limiting** considered (if needed)

### Performance

- [ ] **Database indexes** created (included in migrations)
- [ ] **API response times** acceptable (< 500ms)
- [ ] **Frontend bundle size** optimized
- [ ] **Images optimized** (if any)
- [ ] **Lazy loading** implemented where appropriate
- [ ] **Caching strategy** considered
- [ ] **CDN configured** for static assets (automatic on Vercel/Netlify)

### Testing

- [ ] **All backend tests passing** (`pytest`)
- [ ] **Property-based tests passing** (Hypothesis)
- [ ] **Manual testing completed**:
  - [ ] User registration
  - [ ] User login
  - [ ] Create exercise
  - [ ] Create template
  - [ ] Start workout session
  - [ ] Log sets
  - [ ] Complete session
  - [ ] View progress
  - [ ] Mobile responsiveness
- [ ] **Cross-browser testing** (Chrome, Firefox, Safari, Edge)
- [ ] **Mobile device testing** (iOS, Android)
- [ ] **Error scenarios tested**:
  - [ ] Invalid login
  - [ ] Network errors
  - [ ] Invalid inputs
  - [ ] Session expiration

### Monitoring & Logging

- [ ] **Health check endpoint** configured
- [ ] **Uptime monitoring** set up (UptimeRobot, Pingdom, etc.)
- [ ] **Error tracking** configured (Sentry, optional)
- [ ] **Log aggregation** configured (optional)
- [ ] **Performance monitoring** configured (optional)
- [ ] **Alerts configured** for critical errors

### Documentation

- [ ] **README.md** updated with production info
- [ ] **DEPLOYMENT_GUIDE.md** reviewed
- [ ] **API documentation** available (if public)
- [ ] **Environment variables documented**
- [ ] **Deployment process documented**
- [ ] **Rollback procedure documented**

## Deployment Steps

### 1. Backend Deployment

#### Railway (Recommended)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Initialize project
cd backend
railway init

# Set environment variables
railway variables set SUPABASE_URL=<production_url>
railway variables set SUPABASE_KEY=<production_anon_key>
railway variables set SUPABASE_SERVICE_KEY=<production_service_key>
railway variables set CORS_ORIGINS=<frontend_url>
railway variables set ENVIRONMENT=production
railway variables set RELOAD=false

# Deploy
railway up

# Get deployment URL
railway domain
```

- [ ] Backend deployed successfully
- [ ] Health check endpoint accessible
- [ ] API responding correctly
- [ ] Logs checked for errors

#### Alternative: Heroku

```bash
# Create app
heroku create gym-tracker-api

# Set environment variables
heroku config:set SUPABASE_URL=<production_url>
heroku config:set SUPABASE_KEY=<production_anon_key>
heroku config:set SUPABASE_SERVICE_KEY=<production_service_key>
heroku config:set CORS_ORIGINS=<frontend_url>
heroku config:set ENVIRONMENT=production
heroku config:set RELOAD=false

# Deploy
git push heroku main

# Check logs
heroku logs --tail
```

### 2. Frontend Deployment

#### Vercel (Recommended)

```bash
# Install Vercel CLI
npm install -g vercel

# Login
vercel login

# Deploy
cd frontend
vercel

# Set environment variables in Vercel dashboard
# Then redeploy
vercel --prod
```

- [ ] Frontend deployed successfully
- [ ] Environment variables set
- [ ] Application loads correctly
- [ ] Can register and login
- [ ] All features working

#### Alternative: Netlify

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
cd frontend
netlify deploy --prod
```

### 3. Update CORS

After frontend deployment:

```bash
# Update backend CORS to include frontend URL
railway variables set CORS_ORIGINS=https://your-frontend.vercel.app

# Or for Heroku
heroku config:set CORS_ORIGINS=https://your-frontend.vercel.app
```

- [ ] CORS updated with production frontend URL
- [ ] Backend restarted
- [ ] Frontend can communicate with backend

## Post-Deployment Verification

### Smoke Tests

Run these tests immediately after deployment:

- [ ] **Health Check**: `curl https://your-api.com/health`
- [ ] **Frontend Loads**: Visit frontend URL
- [ ] **Registration**: Create new account
- [ ] **Login**: Login with new account
- [ ] **Create Exercise**: Add a test exercise
- [ ] **Create Template**: Create a test template
- [ ] **Start Session**: Start a workout session
- [ ] **Log Sets**: Add sets with weight and reps
- [ ] **Complete Session**: Complete the session
- [ ] **View Progress**: Check progress page
- [ ] **Logout**: Logout successfully
- [ ] **Login Again**: Login again to verify persistence

### Performance Tests

- [ ] **API Response Time**: < 500ms for most endpoints
- [ ] **Frontend Load Time**: < 3 seconds
- [ ] **Time to Interactive**: < 5 seconds
- [ ] **Mobile Performance**: Acceptable on 3G

### Security Tests

- [ ] **HTTPS Enforced**: HTTP redirects to HTTPS
- [ ] **CORS Working**: Only frontend can access API
- [ ] **Authentication Required**: Protected routes require login
- [ ] **RLS Working**: Users can't access other users' data
- [ ] **Service Key Secure**: Not exposed in frontend

### Monitoring Setup

- [ ] **Uptime Monitor**: Configured and working
- [ ] **Error Tracking**: Receiving test errors (if configured)
- [ ] **Alerts**: Test alert notifications
- [ ] **Logs**: Accessible and readable

## Rollback Plan

If deployment fails:

### Backend Rollback

**Railway:**
```bash
railway rollback
```

**Heroku:**
```bash
heroku rollback
```

**Docker:**
```bash
docker-compose down
docker-compose up -d
```

### Frontend Rollback

**Vercel:**
```bash
vercel rollback
```

**Netlify:**
- Go to Deploys in dashboard
- Click "Publish deploy" on previous version

### Database Rollback

If migrations fail:
1. Go to Supabase SQL Editor
2. Run rollback script: `backend/migrations/rollback_all.sql`
3. Re-apply working migrations

## Monitoring & Maintenance

### Daily Checks

- [ ] Check uptime monitor status
- [ ] Review error logs
- [ ] Check database size
- [ ] Verify backups are running

### Weekly Checks

- [ ] Review performance metrics
- [ ] Check for security updates
- [ ] Review user feedback
- [ ] Check database growth

### Monthly Checks

- [ ] Review and rotate credentials (if needed)
- [ ] Update dependencies
- [ ] Review and optimize database
- [ ] Check costs and usage

## Common Issues & Solutions

### Issue: CORS Errors

**Solution:**
1. Verify `CORS_ORIGINS` includes frontend URL
2. Check protocol (http vs https)
3. Remove trailing slashes
4. Restart backend

### Issue: 503 Service Unavailable

**Solution:**
1. Check health endpoint
2. Verify database connection
3. Check Supabase status
4. Review backend logs

### Issue: Authentication Fails

**Solution:**
1. Verify Supabase credentials
2. Check RLS policies
3. Verify JWT token format
4. Check token expiration

### Issue: Slow Performance

**Solution:**
1. Check database indexes
2. Review slow queries
3. Enable caching
4. Optimize frontend bundle
5. Use CDN for assets

## Emergency Contacts

- **Supabase Status**: https://status.supabase.com
- **Railway Status**: https://railway.app/status
- **Vercel Status**: https://www.vercel-status.com

## Success Criteria

Deployment is successful when:

- ✅ All checklist items completed
- ✅ All smoke tests passing
- ✅ No critical errors in logs
- ✅ Performance metrics acceptable
- ✅ Security tests passing
- ✅ Monitoring configured and working
- ✅ Team notified of deployment
- ✅ Documentation updated

## Post-Launch

After successful deployment:

1. **Monitor closely** for first 24 hours
2. **Be ready to rollback** if issues arise
3. **Collect user feedback**
4. **Document any issues** and solutions
5. **Plan next iteration**

## Notes

- Keep this checklist updated as requirements change
- Document any deployment-specific issues
- Share learnings with team
- Celebrate successful deployment! 🎉
