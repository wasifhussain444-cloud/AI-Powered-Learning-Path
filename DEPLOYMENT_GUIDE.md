# Deployment Guide

## AI-Powered Personalized Learning Path Generator

**Author:** Ahmed Ziauddin
**Powered by:** EnochTech

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Deployment](#local-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Docker Desktop** (v20.10 or higher)
- **Docker Compose** (v2.0 or higher)
- **Git** (for version control)
- **Python 3.11+** (for local testing)
- **Node.js 18+** (for local frontend development)

### System Requirements
- **RAM:** Minimum 4GB, Recommended 8GB
- **Disk Space:** 2GB free space
- **OS:** Windows 10/11, Linux, or macOS
- **Ports:** 3000 and 8000 must be available

---

## Local Deployment

### Without Docker

#### Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run backend
python main.py
```

Backend will be available at: http://localhost:8000

#### Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will be available at: http://localhost:3000

---

## Docker Deployment

### Using start.bat (Windows)

**Easiest method for Windows users:**

```batch
# Navigate to project directory
cd Deploy

# Run the startup script
start.bat
```

This will:
- Check Docker installation
- Stop any existing containers
- Build Docker images
- Start all services
- Open application in browser

### Using Docker Compose (All Platforms)

```bash
# Navigate to project directory
cd Deploy

# Build and start containers
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop containers
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### Verify Deployment

```bash
# Check container status
docker-compose ps

# Test backend
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

Expected output:
- Both containers should be "Up"
- Backend health check should return `{"status": "healthy"}`
- Frontend should return HTTP 200

---

## Production Deployment

### Docker Compose Production Configuration

Create `docker-compose.prod.yml`:

```yaml
services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: ai-learning-backend
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
      - WORKERS=4
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    networks:
      - ai-learning-network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: ai-learning-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    environment:
      - REACT_APP_API_URL=http://your-domain.com/api
    restart: always
    networks:
      - ai-learning-network

networks:
  ai-learning-network:
    driver: bridge
```

Deploy:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Cloud Deployment Options

#### AWS ECS/Fargate
1. Push Docker images to ECR
2. Create ECS Task Definitions
3. Deploy to Fargate or EC2
4. Configure ALB for load balancing

#### Azure Container Instances
1. Push images to Azure Container Registry
2. Deploy container groups
3. Configure Azure Front Door

#### Google Cloud Run
1. Push images to Google Container Registry
2. Deploy to Cloud Run
3. Configure Cloud Load Balancing

#### DigitalOcean App Platform
1. Connect GitHub repository
2. Configure build settings
3. Deploy automatically

### Kubernetes Deployment

Create deployment files:

**backend-deployment.yaml**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-learning-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: backend
  template:
    metadata:
      labels:
        app: backend
    spec:
      containers:
      - name: backend
        image: your-registry/ai-learning-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: PYTHONUNBUFFERED
          value: "1"
```

**frontend-deployment.yaml**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-learning-frontend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: frontend
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
      - name: frontend
        image: your-registry/ai-learning-frontend:latest
        ports:
        - containerPort: 80
```

Deploy:
```bash
kubectl apply -f backend-deployment.yaml
kubectl apply -f frontend-deployment.yaml
```

---

## Environment Configuration

### Backend Environment Variables

**Development:**
```env
PYTHONUNBUFFERED=1
```

**Production:**
```env
PYTHONUNBUFFERED=1
WORKERS=4
LOG_LEVEL=info
```

### Frontend Environment Variables

**Development (.env):**
```env
REACT_APP_API_URL=http://localhost:8000
```

**Production (.env.production):**
```env
REACT_APP_API_URL=https://api.yourdomain.com
```

### Port Configuration

To change default ports, edit `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8080:8000"  # Change 8080 to desired port

  frontend:
    ports:
      - "80:80"      # Change first 80 to desired port
```

---

## SSL/HTTPS Configuration

### Using Nginx Reverse Proxy

Create `nginx-ssl.conf`:

```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /etc/ssl/certs/cert.pem;
    ssl_certificate_key /etc/ssl/private/key.pem;

    location / {
        proxy_pass http://frontend:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Using Let's Encrypt

```bash
# Install certbot
apt-get install certbot python3-certbot-nginx

# Obtain certificate
certbot --nginx -d yourdomain.com

# Auto-renewal
certbot renew --dry-run
```

---

## Monitoring and Logging

### View Container Logs

```bash
# All logs
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100
```

### Health Monitoring

```bash
# Check backend health
curl http://localhost:8000/health

# Check statistics
curl http://localhost:8000/statistics

# Continuous monitoring
watch -n 5 curl -s http://localhost:8000/health
```

### Performance Monitoring

Add monitoring tools:
- **Prometheus** for metrics
- **Grafana** for visualization
- **ELK Stack** for logging

---

## Scaling

### Horizontal Scaling with Docker Compose

```bash
# Scale backend to 3 instances
docker-compose up -d --scale backend=3

# Scale with load balancer
docker-compose -f docker-compose.yml -f docker-compose.lb.yml up -d
```

### Load Balancer Configuration

Add to `docker-compose.yml`:

```yaml
services:
  nginx-lb:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx-lb.conf:/etc/nginx/nginx.conf
    depends_on:
      - backend
```

**nginx-lb.conf:**
```nginx
upstream backend {
    server backend:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend;
    }
}
```

---

## Backup and Recovery

### Database Backup (if integrated)

```bash
# Backup
docker exec ai-learning-backend python backup.py

# Restore
docker exec ai-learning-backend python restore.py backup.sql
```

### Configuration Backup

```bash
# Backup entire deployment
tar -czf ai-learning-backup.tar.gz Deploy/

# Restore
tar -xzf ai-learning-backup.tar.gz
```

---

## Troubleshooting

### Container Won't Start

**Problem:** Container exits immediately

**Solution:**
```bash
# Check logs
docker-compose logs backend

# Check if port is in use
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/Mac

# Rebuild from scratch
docker-compose down -v
docker-compose up --build
```

### Frontend Can't Connect to Backend

**Problem:** Network errors in browser console

**Solution:**
```bash
# Check backend is running
curl http://localhost:8000/

# Check network
docker network inspect deploy_ai-learning-network

# Verify CORS settings
# Edit backend/main.py CORS configuration
```

### Out of Memory

**Problem:** Container crashes due to memory

**Solution:**

Edit `docker-compose.yml`:
```yaml
services:
  backend:
    mem_limit: 2g
    memswap_limit: 2g
```

### Slow Performance

**Problem:** Application responds slowly

**Solution:**
1. Check resource usage:
   ```bash
   docker stats
   ```

2. Increase worker processes (backend):
   ```bash
   uvicorn main:app --workers 4
   ```

3. Optimize images:
   ```bash
   docker image prune -a
   ```

### Port Conflicts

**Problem:** Port already in use

**Solution:**
```bash
# Find process using port
netstat -ano | findstr :3000  # Windows
lsof -i :3000                 # Linux/Mac

# Kill process or change port in docker-compose.yml
```

---

## Security Best Practices

### Production Checklist

- [ ] Change default ports
- [ ] Enable HTTPS/SSL
- [ ] Use environment variables for secrets
- [ ] Implement rate limiting
- [ ] Enable CORS restrictions
- [ ] Regular security updates
- [ ] Implement authentication
- [ ] Use security headers
- [ ] Regular backups
- [ ] Monitor logs for suspicious activity

### Docker Security

```bash
# Run containers as non-root user
# Add to Dockerfile:
USER nonroot

# Scan images for vulnerabilities
docker scan deploy-backend
docker scan deploy-frontend
```

---

## Maintenance

### Regular Updates

```bash
# Update base images
docker-compose pull

# Rebuild with latest dependencies
docker-compose up --build -d

# Clean unused resources
docker system prune -a
```

### Health Checks

Schedule regular health checks:
```bash
# Create healthcheck.sh
#!/bin/bash
curl -f http://localhost:8000/health || exit 1

# Add to crontab
*/5 * * * * /path/to/healthcheck.sh
```

---

## Support

For deployment issues:
1. Check logs: `docker-compose logs`
2. Verify all containers running: `docker-compose ps`
3. Test individual services: `curl http://localhost:8000/health`
4. Review this guide for common issues
5. Check Docker Desktop status

---

**Deployment Complete!** 🚀

Your AI-Powered Personalized Learning Path Generator is now deployed and ready to use.

Access at: http://localhost:3000
