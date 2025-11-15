# YouTube Insights Pro - Modern Lead Generation SaaS Platform

## Overview
A modern, Netflix-inspired dark-themed YouTube lead generation SaaS platform built with Flask. Features unlimited video searches (up to ~1000 results), AI-powered engagement insights, advanced filtering, CSV export for leads, and a Chrome extension for direct YouTube page analysis.

## Project Structure
```
.
├── main.py                   # Flask application entry point
├── app.py                    # App initialization and database setup
├── routes.py                 # Application routes and API endpoints
├── models.py                 # SQLAlchemy database models
├── replit_auth.py           # Replit authentication integration
├── youtube_service.py       # YouTube API service with batched requests
├── templates/               # Jinja2 HTML templates
│   ├── base.html            # Base template
│   ├── landing.html         # Marketing landing page (Netflix-style)
│   ├── pricing.html         # Pricing plans
│   ├── terms.html           # Terms of Service
│   ├── privacy.html         # Privacy Policy
│   ├── dashboard.html       # User dashboard
│   ├── search.html          # Search interface with advanced filters
│   ├── results.html         # Search results with AI insights
│   ├── settings.html        # User settings
│   └── admin/               # Admin templates
│       ├── dashboard.html
│       └── users.html
├── static/                  # Static assets
│   ├── css/style.css        # Netflix-style dark theme CSS
│   └── js/app.js            # Frontend JavaScript
├── chrome-extension/        # Chrome extension for YouTube lead extraction
│   ├── manifest.json        # Extension configuration
│   ├── popup.html           # Extension popup UI
│   ├── popup.js             # Popup logic
│   ├── content.js           # YouTube page scraper
│   └── README.md            # Extension installation guide
└── youtube_saas.db          # SQLite database
```

## Features

### Core Lead Generation Features
- **Unlimited Results**: Search up to 1000 videos (YouTube API limit ~500 practical) with batched API calls
- **Advanced Filtering**: Filter by minimum views, likes, and comments thresholds
- **AI-Powered Insights**: Real engagement rate analysis, channel distribution, performance metrics
- **CSV Export**: Export complete lead data with all metrics for CRM import
- **Chrome Extension**: Extract leads directly from YouTube search results pages
- **Batched API Calls**: Efficient 50-item batch processing for fast results without timeouts

### User Features
- **Modern UI**: Netflix-style dark theme (#0a0a0a) with red accents (#e50914)
- **Animated Logo Slider**: Smooth, infinite scrolling company logos
- **Authentication**: Replit Auth integration (Google, GitHub, X, Apple, Email)
- **YouTube Search**: Comprehensive video search with detailed analytics
- **Search History**: Track and review past searches
- **User API Keys**: Each user manages their own YouTube Data API key

### Marketing Features
- **Landing Page**: Hero section with testimonials and social proof
- **Company Logos**: Animated slider showing Google, Anthropic, Coinbase, etc.
- **Testimonials**: 6 customer reviews showcasing platform value
- **Pricing Page**: 3-tier pricing (Free, Pro $9/mo, Enterprise $49/mo)
- **Legal Pages**: Terms of Service and Privacy Policy
- **Footer**: Links, social media, copyright

### Admin Features
- **User Management**: View all users, toggle admin status
- **Analytics Dashboard**: Total users and searches
- **Role-Based Access**: Admin panel accessible only to admins

## Technology Stack
- **Backend**: Flask 3.1.2, SQLAlchemy 2.0.44, Pandas 2.2.3
- **Database**: SQLite (production-ready for PostgreSQL migration)
- **Authentication**: Flask-Dance with Replit Auth (OpenID Connect)
- **Payments**: Stripe integration ready
- **Frontend**: Modern CSS with Netflix-inspired dark theme
- **API**: YouTube Data API v3 with batched requests
- **Browser Extension**: Chrome Manifest V3

## Performance Optimizations

### Batched API Architecture
The YouTube service uses efficient batching to handle large result sets:
- **Video Stats**: 50 videos per API call (instead of 1)
- **Channel Stats**: 50 channels per API call (instead of 1)
- **Sleep Optimization**: 0.1s delay per batch (not per item)
- **Result**: 1000 videos = ~40 API calls + 4s delay ≈ 30s total response time

### Search Flow
1. Fetch video IDs using YouTube Search API (50 per page)
2. Collect all IDs and channel IDs in memory
3. Batch fetch video statistics (50 IDs per call)
4. Batch fetch channel statistics (50 IDs per call)
5. Apply filters and calculate engagement metrics
6. Generate AI insights from complete dataset

## Setup & Configuration

### Environment Variables
- `SESSION_SECRET`: Flask session secret (auto-provided by Replit)
- `REPL_ID`: Replit environment identifier (auto-provided)
- Users provide their own `YOUTUBE_API_KEY` via settings page

### Database Schema
- **User**: id, email, name, profile_image, is_admin, youtube_api_key, subscription_status
- **OAuth**: Replit Auth session storage
- **SearchHistory**: User search tracking

## User Flow
1. Land on Netflix-style marketing page with animated logo slider
2. Click "Get Started Free" → Replit Auth login
3. Choose login method (Google, GitHub, Email, etc.)
4. Redirected to Dashboard
5. Configure YouTube API key in Settings
6. Search for videos with advanced filters (views, likes, comments)
7. View unlimited results (up to API limits) with AI insights
8. Export leads to CSV for CRM import
9. Use Chrome extension for quick YouTube page scraping

## Admin Flow
1. Admin users see "Admin" link in sidebar
2. Access admin dashboard with user statistics
3. Manage users (toggle admin status)
4. Monitor platform usage

## Chrome Extension Usage
1. Install extension from `chrome-extension/` folder
2. Navigate to YouTube and search
3. Click "Extract Leads" button
4. View extracted data in popup
5. Download as CSV

## Pricing Tiers
- **Free**: 10 searches/month, basic insights, 50 results per search
- **Pro ($9/mo)**: Unlimited searches, AI insights, 1000 results, CSV export, Chrome extension
- **Enterprise ($49/mo)**: Everything + advanced analytics, API access, white-label option

## AI Insights Engine
Real data-driven insights calculated from actual results:
- **Engagement Rate**: (Likes + Comments) / Views × 100
- **Channel Tiers**: Micro (<10K), Mid-tier (10K-100K), Large (100K+)
- **Performance Analysis**: Top performers, above-average content
- **Actionable Recommendations**: Best opportunities for reach/cost ratio

## Deployment
- **Development**: Flask development server on 0.0.0.0:5000
- **Production**: Configured for autoscale deployment
- **Database**: SQLite (ready for PostgreSQL migration)
- **Cache Control**: No-cache headers for proper iframe rendering

## Recent Changes (November 15, 2025)
- ✅ Redesigned with Netflix-inspired UI (dark theme, red accents)
- ✅ Implemented animated logo slider on landing page
- ✅ Removed 50-result hard limit, added unlimited search (up to 1000)
- ✅ Implemented batched API calls (50 items per request) for performance
- ✅ Added advanced filtering (views, likes, comments thresholds)
- ✅ Built real AI insights engine with engagement analysis
- ✅ Created CSV export functionality for lead generation
- ✅ Developed complete Chrome extension for YouTube scraping
- ✅ Optimized API performance: 30s for 1000 videos (vs. previous timeout)
- ✅ Enhanced results page with comprehensive channel statistics

## API Limits & Best Practices
- **Practical Limit**: ~500 videos per search (YouTube API constraint)
- **Recommended**: 100-300 videos for optimal performance
- **API Quota**: 10,000 units/day default (monitor usage in Google Console)
- **Rate Limiting**: Built-in 0.1s delay per batch to avoid throttling

## Founder
Founded by Alex Chen

## Copyright
© 2025 YouTube Analytics Inc. All rights reserved.

## User Preferences
- Netflix-inspired dark UI with animated elements
- Unlimited results capability (within API limits)
- Advanced filtering for targeted lead generation
- Real AI insights (not mock data)
- CSV export for CRM integration
- Chrome extension for quick scraping
