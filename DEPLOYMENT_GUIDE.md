# Deployment Guide: Netlify + Render

This guide will help you deploy your Zomato delivery app with:
- **Frontend**: React app on Netlify
- **Backend**: Flask API on Render
- **Database**: PostgreSQL on Render

## 🚀 Part 1: Deploy Backend to Render

### Step 1: Prepare Your Repository
1. Push all your code to GitHub (including the recent changes)
2. Make sure `server.py`, `requirements.txt`, and `render.yaml` are in your repository

### Step 2: Create Render Account
1. Go to [render.com](https://render.com)
2. Sign up with your GitHub account
3. Connect your GitHub repository

### Step 3: Deploy PostgreSQL Database
1. In Render dashboard, click **"New +"** → **"PostgreSQL"**
2. Configure:
   - **Name**: `zomato-postgres` (or any name you prefer)
   - **Database**: `agentsdb`
   - **User**: `postgres`
   - **Region**: Choose closest to your users
   - **Plan**: Free
3. Click **"Create Database"**
4. **Save the connection details** - you'll need the internal connection string

### Step 4: Deploy Backend Web Service
1. In Render dashboard, click **"New +"** → **"Web Service"**
2. Connect your GitHub repository
3. Configure:
   - **Name**: `zomato-backend`
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave empty (unless backend is in subfolder)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --config gunicorn.conf.py server:app`
   - **Plan**: Free

### Step 5: Set Environment Variables
In your web service settings, add these environment variables:
```
FLASK_ENV=production
DATABASE_URL=<your-postgres-internal-connection-string>
FRONTEND_URL=https://your-netlify-app.netlify.app
```

### Step 6: Deploy
1. Click **"Create Web Service"**
2. Wait for deployment to complete
3. Test your API at: `https://your-backend-app.onrender.com/health`

## 🌐 Part 2: Deploy Frontend to Netlify

### Step 1: Create Netlify Account
1. Go to [netlify.com](https://netlify.com)
2. Sign up with your GitHub account

### Step 2: Build Settings
1. In Netlify dashboard, click **"New site from Git"**
2. Choose GitHub and select your repository
3. Configure build settings:
   - **Branch**: `main`
   - **Build command**: `npm run build`
   - **Publish directory**: `build`

### Step 3: Set Environment Variables
1. Go to Site settings → Environment variables
2. Add:
   ```
   REACT_APP_API_URL=https://your-backend-app.onrender.com
   ```

### Step 4: Deploy
1. Click **"Deploy site"**
2. Wait for build to complete
3. Your app will be available at: `https://your-app-name.netlify.app`

## 🔧 Part 3: Final Configuration

### Update Backend CORS
1. Go back to your Render backend service
2. Update the `FRONTEND_URL` environment variable with your Netlify URL:
   ```
   FRONTEND_URL=https://your-app-name.netlify.app
   ```

### Test Everything
1. Visit your Netlify app
2. Try registering a new agent
3. Test login functionality
4. Check agent location features

## 📝 Environment Variables Summary

### For Render (Backend):
```
FLASK_ENV=production
DATABASE_URL=<provided-by-render>
FRONTEND_URL=https://your-netlify-app.netlify.app
```

### For Netlify (Frontend):
```
REACT_APP_API_URL=https://your-backend-app.onrender.com
```

## 🐛 Troubleshooting

### Backend Issues:
- Check Render logs: Dashboard → Your Service → Logs
- Verify environment variables are set correctly
- Test database connection

### Frontend Issues:
- Check Netlify build logs: Site dashboard → Deploys
- Verify API URL is correct
- Check browser console for CORS errors

### Database Issues:
- Ensure DATABASE_URL is correctly set
- Check if database tables were created
- Verify connection from backend logs

## 🔄 Updating Your Deployment

### Backend Updates:
1. Push changes to GitHub
2. Render will automatically redeploy

### Frontend Updates:
1. Push changes to GitHub
2. Netlify will automatically rebuild and deploy

### Database Schema Updates:
- Backend will automatically run migrations on startup
- Monitor logs to ensure successful table creation

## 📊 Monitoring

### Render:
- Monitor backend health: `https://your-backend.onrender.com/health`
- Check service metrics in Render dashboard
- Review logs for errors

### Netlify:
- Monitor site analytics in Netlify dashboard
- Check function logs if using Netlify functions
- Review build logs for issues

## 💰 Costs

### Free Tier Limits:
- **Render**: 750 hours/month for web services, limited database storage
- **Netlify**: 100GB bandwidth/month, 300 build minutes/month

### Upgrade Considerations:
- Render: $7/month for always-on web service
- Netlify: $19/month for Pro features
- Consider paid database plans for production use

## 🔐 Security Notes

1. Never commit `.env` files with real credentials
2. Use environment variables for all sensitive data
3. Consider adding authentication tokens for production
4. Regularly rotate database passwords
5. Monitor for suspicious API usage

Your app should now be fully deployed and accessible worldwide! 🎉 