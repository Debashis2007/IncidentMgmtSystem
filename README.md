---
title: Autonomous Incident Management System
emoji: 🚨
colorFrom: blue
colorTo: indigo
sdk: docker
app_file: Dockerfile.frontend-hf
pinned: false
---

# Autonomous Incident Management System (AIMS)

An AI-powered incident management and alert correlation system with autonomous response capabilities using free Ollama LLM.

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ 
- npm or yarn

### Installation & Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Start development server
npm run dev

# Backend should be running on http://localhost:8001
```

The frontend will start on `http://localhost:3000`

## 📋 Features

- **Dashboard** - System health, statistics, and component status
- **Alerts List** - View all alerts with filtering and pagination
- **Create Alert** - Form to create new alerts with multiple services and tags
- **Incidents List** - View all incidents with their status
- **Real-time Updates** - Auto-refresh every 5 seconds
- **Material-UI Design** - Modern, responsive interface

## 🛠️ Development

### Available Scripts

```bash
npm run dev      # Start dev server (hot reload)
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

### Project Structure

```
frontend/
├── src/
│   ├── main.tsx              # React entry point
│   ├── App.tsx               # Main app component
│   ├── api.ts                # API client
│   ├── index.css             # Global styles
│   └── components/
│       ├── HealthDashboard.tsx    # Dashboard
│       ├── AlertsList.tsx         # Alerts list
│       ├── CreateAlert.tsx        # Create alert form
│       └── IncidentsList.tsx      # Incidents list
├── index.html                # HTML template
├── vite.config.ts            # Vite configuration
├── tsconfig.json             # TypeScript configuration
└── package.json              # Dependencies
```

## 📡 API Integration

The frontend communicates with the FastAPI backend at `http://localhost:8001/api/v1`

### Available Endpoints

- `GET /health` - System health check
- `GET /stats` - System statistics
- `GET /alerts` - List alerts
- `POST /alerts` - Create alert
- `GET /incidents` - List incidents
- `POST /incidents` - Create incident

## 🎨 UI Components

### Dashboard Tab
- System health status
- Component status (Database, LLM, Cache)
- Statistics cards (Open incidents, Total alerts, MTTR)
- System information

### Alerts Tab
- Paginated table of all alerts
- Severity and status badges
- Auto-refresh
- Source chips

### Create Alert Tab
- Form with validation
- Dynamic service selection
- Tag management
- Severity dropdown
- Success/error messages

### Incidents Tab
- Incident list with status
- Severity indicators
- Created/updated timestamps

## 🔧 Troubleshooting

### Issue: CORS errors
- Make sure backend is running on port 8001
- Check that CORS is enabled in backend

### Issue: API connection refused
```bash
# Check if backend is running
curl http://localhost:8001/api/v1/health

# Start backend if needed
cd ../backend
docker compose up
```

### Issue: npm install fails
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Issue: Port 3000 already in use
```bash
# Use different port
npm run dev -- --port 3001
```

## 📚 Dependencies

- **react**: UI library
- **@mui/material**: Material Design components
- **@emotion/react**: CSS-in-JS styling
- **axios**: HTTP client
- **vite**: Build tool
- **typescript**: Type safety

## 🚀 Production Build

```bash
# Create optimized production build
npm run build

# Output goes to dist/ directory
# Deploy contents of dist/ to your server
```

## 📖 Additional Resources

- [React Documentation](https://react.dev)
- [Material-UI Documentation](https://mui.com)
- [Vite Documentation](https://vitejs.dev)
- [AIMS Backend API Docs](http://localhost:8001/docs)

## 📝 Notes

- Frontend auto-refreshes every 5 seconds
- All timestamps are displayed in local time
- API calls use CORS proxy configured in vite.config.ts
- Error handling with user-friendly messages

---

**Happy coding! 🎉**
