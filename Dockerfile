# Build stage for frontend
FROM node:18-alpine AS frontend-build

WORKDIR /app/frontend

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm install --prefer-offline --no-audit

# Copy source code
COPY frontend/src ./src
COPY frontend/index.html .
COPY frontend/vite.config.ts .
COPY frontend/tsconfig.json .
COPY frontend/tsconfig.node.json .

# Build for production
RUN npm run build

# Build stage for backend
FROM python:3.11-slim AS backend-build

WORKDIR /app/backend

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY backend/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Final stage - Runtime
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Node for serving frontend
RUN apt-get update && apt-get install -y \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists*

# Install serve globally
RUN npm install -g serve

# Copy Python dependencies from builder
COPY --from=backend-build /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend-build /usr/local/bin /usr/local/bin

# Copy backend code
COPY backend ./backend
COPY prompts ./prompts

# Copy frontend build
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Expose port (Hugging Face expects 7860)
EXPOSE 7860

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:7860/ || exit 1

# Start script
RUN echo '#!/bin/bash\n\
set -e\n\
echo "Starting AIMS on Hugging Face Spaces..."\n\
echo "Port: 7860"\n\
cd /app/backend && python -m uvicorn src.main:app --host 0.0.0.0 --port 8001 &\n\
sleep 5\n\
cd /app && serve -s frontend/dist -l 7860\n\
' > /app/start.sh && chmod +x /app/start.sh

CMD ["/app/start.sh"]
