# Quick Start - Email Confirmation

## 🚀 Setup (5 minutes)

### Step 1: Database Migration
```sql
-- Run in Supabase SQL Editor
-- Copy from: backend/migrations/run_email_confirmation_migration.sql
```

### Step 2: Disable Supabase Confirmation
Supabase Dashboard → Authentication → Settings → Turn OFF "Confirm email"

### Step 3: Start Services
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

## ✅ Test It

1. Go to http://localhost:5173/register
2. Register with your email
3. Check your inbox
4. Click confirmation link
5. Login!

## 📧 Email Configuration

Already configured:
- **Email**: ilija.webdev@gmail.com
- **Password**: zphp jgsv ptgu bvbu

## 🔧 How It Works

```
Register → Email Sent → Click Link → Confirmed → Login ✓
                                              ↓
                                    Try Login Before → Error ✗
```

## 📝 Key Files

- **Backend Email**: `backend/app/services/email_service.py`
- **Backend Auth**: `backend/app/services/auth_service.py`
- **Frontend Page**: `frontend/src/components/auth/EmailConfirmation.jsx`
- **Migration**: `backend/migrations/run_email_confirmation_migration.sql`

## 🐛 Troubleshooting

**Email not arriving?**
- Check spam folder
- Check backend terminal for errors

**Link not working?**
- Verify migration ran successfully
- Check browser console

**Login fails after confirmation?**
- Make sure you clicked the link
- Check backend logs

## 📚 Full Documentation

See `EMAIL_CONFIRMATION_SETUP.md` for complete details.

## 🎯 What Changed

- ✅ Users must confirm email before login
- ✅ Custom email with your branding
- ✅ 24-hour token expiry
- ✅ Beautiful confirmation page
- ✅ Secure token system
