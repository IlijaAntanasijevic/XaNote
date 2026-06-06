# XaNote - Smart Gym Tracker & Workout Logger

A minimalist, powerful workout tracking application built with React and FastAPI. Track your exercises, monitor progress, and achieve your fitness goals with our clean, intuitive interface.

## 🏋️ Features

- **Exercise Tracking**: Comprehensive exercise database with custom exercise creation
- **Workout Templates**: Create and save reusable workout routines
- **Progress Monitoring**: Visual charts and analytics to track your fitness journey
- **Session Logging**: Easy-to-use interface for logging sets, reps, and weights
- **User Authentication**: Secure login with Google OAuth integration
- **Responsive Design**: Works seamlessly on desktop and mobile devices

## 🚀 SEO Optimizations

This application includes comprehensive SEO optimizations:

- **Meta Tags**: Dynamic meta tags for each page
- **Open Graph**: Social media sharing optimization
- **Structured Data**: JSON-LD schema markup
- **Sitemap**: XML sitemap for search engines
- **Robots.txt**: Search engine crawling instructions
- **Performance**: Optimized loading and Core Web Vitals
- **Security Headers**: Enhanced security for better SEO ranking

## 🛠️ Tech Stack

### Frontend
- React 18
- React Router DOM
- Vite
- React Helmet Async (SEO)
- Axios

### Backend
- FastAPI
- Python 3.9+
- Supabase (Database & Auth)
- Uvicorn

## 📦 Installation

### Prerequisites
- Node.js 16+
- Python 3.9+
- Supabase account

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## 🌐 Deployment

### Frontend (Vercel)
1. Connect your GitHub repository to Vercel
2. Set environment variables in Vercel dashboard
3. Deploy automatically on push to main branch

### Backend (Render)
1. Connect your GitHub repository to Render
2. Set environment variables in Render dashboard
3. Deploy automatically on push to main branch

## 📊 SEO Features

### Meta Tags
- Dynamic page titles and descriptions
- Open Graph tags for social sharing
- Twitter Card optimization
- Canonical URLs

### Technical SEO
- XML Sitemap (`/sitemap.xml`)
- Robots.txt (`/robots.txt`)
- Web App Manifest for PWA features
- Structured data markup
- Security headers

### Performance
- Optimized bundle size
- Lazy loading
- Image optimization
- Fast loading times

## 🔧 Configuration

### Environment Variables

#### Frontend (.env)
```
VITE_API_URL=your_backend_url
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
VITE_GA_MEASUREMENT_ID=your_google_analytics_id
```

#### Backend (.env)
```
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_key
CORS_ORIGINS=your_frontend_url
ENVIRONMENT=production
```

## 📈 Analytics

Optional Google Analytics 4 integration for tracking:
- Page views
- User interactions
- Conversion tracking
- Performance metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🔗 Links

- [Live Demo](https://xa-note.vercel.app) - Server need 1min to raised :)
- [API Documentation](https://your-backend.render.com/docs)
- [GitHub Repository](https://github.com/yourusername/gym-tracker)

---

Built with ❤️ for fitness enthusiasts who value simplicity and effectiveness.
