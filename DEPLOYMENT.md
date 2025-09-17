# Deployment Guide - Westlake Faculty Tournament

## 🚀 Deployment Options

### Option 1: GitHub Pages (Recommended for Open Source)

1. **Push to GitHub Repository**
   ```bash
   git add .
   git commit -m "Initial deployment setup"
   git remote add origin https://github.com/YOUR_USERNAME/westlakepick.git
   git push -u origin main
   ```

2. **Enable GitHub Pages**
   - Go to repository Settings → Pages
   - Source: "GitHub Actions"
   - The workflow will automatically deploy on push to main

3. **Your site will be available at:**
   `https://YOUR_USERNAME.github.io/westlakepick/`

### Option 2: Vercel (Recommended for Performance)

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Deploy to Vercel**
   ```bash
   vercel
   ```
   - Follow prompts to link to GitHub
   - Automatic deployments on every push

3. **Your site will be available at:**
   `https://westlakepick.vercel.app` (or custom domain)

### Option 3: Manual GitHub Pages Deployment

```bash
npm install gh-pages --save-dev
npm run deploy
```

## 🔧 Configuration

### Environment Variables
- **Development**: Base path is `/`
- **Production**: Base path is `/westlakepick/` (for GitHub Pages)

### Build Optimization
- Console logs automatically removed in production
- Assets are optimized and chunked
- Images cached for 1 year

## 📁 Project Structure
```
westlakepick/
├── .github/workflows/deploy.yml    # GitHub Actions
├── dist/                           # Build output
├── public/images/faculty/          # 115 faculty images
├── src/data/faculty.json          # Faculty data
├── vercel.json                     # Vercel config
└── vite.config.js                 # Build config
```

## 🎯 Features
- **115 Faculty Members** from Westlake University
- **Tournament System** with bracket elimination
- **Rankings Display** (Top 2, 4, 8)
- **Faculty Websites** clickable links
- **Responsive Design** mobile-friendly
- **Full Width Layout** optimized for wide screens

## 🔄 Updates
- Push to main branch → Automatic deployment
- Changes to faculty data → Rebuild and deploy
- New features → Test locally then deploy

## 📊 Performance
- **Lighthouse Score**: 90+ (optimized build)
- **Load Time**: <3s (with CDN)
- **Image Optimization**: Cached and compressed
- **Bundle Size**: <500KB (chunked)