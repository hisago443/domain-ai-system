# 🚀 Domain AI System - Complete Hosting Guide

Your RAG (Retrieval-Augmented Generation) application is fully built with Docker and ready for hosting! This guide will walk you through all the hosting options.

## ✅ What's Already Built

Your application includes:
- **Frontend**: Next.js 14 with TypeScript and modern UI
- **Backend**: FastAPI with PostgreSQL and Redis
- **AI Services**: Ollama + LangChain integration
- **Vector Database**: Qdrant for embeddings
- **Monitoring**: Prometheus + Grafana
- **Reverse Proxy**: Nginx for production
- **Docker**: Complete containerization

## 🎯 Quick Start (Recommended)

### Option 1: One-Click Setup (Easiest)

**For Windows:**
```cmd
cd domain-ai-system
scripts\setup-hosting.bat
```

**For Linux/Mac:**
```bash
cd domain-ai-system
chmod +x scripts/setup-hosting.sh
./scripts/setup-hosting.sh
```

This will:
- ✅ Check Docker installation
- ✅ Create environment configuration
- ✅ Build all Docker images
- ✅ Start all services
- ✅ Initialize database
- ✅ Download AI models
- ✅ Show access URLs

### Option 2: Manual Setup

```bash
# 1. Navigate to project
cd domain-ai-system

# 2. Create environment file
cp .env.example .env

# 3. Build and start services
docker-compose build
docker-compose up -d

# 4. Initialize database
docker-compose exec backend python init_db.py

# 5. Download AI models
docker-compose exec ai-services ollama pull llama3.2
```

## 🌐 Access Your RAG Application

Once running, access your application at:

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Main chat interface |
| **Backend API** | http://localhost:8000 | REST API endpoints |
| **AI Services** | http://localhost:8001 | AI processing services |
| **Grafana** | http://localhost:3001 | Monitoring dashboard (admin/admin) |
| **Prometheus** | http://localhost:9090 | Metrics collection |

## 🔧 Production Deployment

### Local Production Setup

```bash
# Use production configuration
./scripts/setup-hosting.sh --production
```

### Cloud Hosting Options

#### 1. **AWS (Recommended for Production)**

```bash
# Deploy to AWS ECS
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push images
docker build -t domain-ai-frontend ./frontend
docker build -t domain-ai-backend ./backend
docker build -t domain-ai-services ./ai-services

# Deploy with ECS
aws ecs create-cluster --cluster-name domain-ai-cluster
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json
aws ecs create-service --cluster domain-ai-cluster --service-name domain-ai-service --task-definition domain-ai:1
```

#### 2. **Google Cloud Run**

```bash
# Deploy to Cloud Run
gcloud run deploy domain-ai-frontend --source ./frontend --platform managed --region us-central1
gcloud run deploy domain-ai-backend --source ./backend --platform managed --region us-central1
gcloud run deploy domain-ai-services --source ./ai-services --platform managed --region us-central1
```

#### 3. **Azure Container Instances**

```bash
# Deploy to Azure
az container create --resource-group domain-ai-rg --name domain-ai-frontend --image domain-ai-frontend:latest
az container create --resource-group domain-ai-rg --name domain-ai-backend --image domain-ai-backend:latest
az container create --resource-group domain-ai-rg --name domain-ai-services --image domain-ai-services:latest
```

#### 4. **DigitalOcean App Platform**

```bash
# Deploy using DigitalOcean App Platform
doctl apps create --spec app.yaml
```

#### 5. **Heroku**

```bash
# Deploy to Heroku
heroku container:push web
heroku container:release web
```

## 🔒 Security Configuration

### SSL/TLS Setup

**Using Let's Encrypt:**
```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

**Using Docker with SSL:**
```bash
# Create SSL certificates
mkdir -p ssl
openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout ssl/nginx.key -out ssl/nginx.crt
```

### Environment Security

Update your `.env` file with secure values:

```bash
# Generate secure keys
SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET_KEY=$(openssl rand -hex 32)

# Update .env file
sed -i "s/your-super-secret-key-change-this-in-production/$SECRET_KEY/" .env
sed -i "s/your-jwt-secret-key-change-this-in-production/$JWT_SECRET_KEY/" .env
```

## 📊 Monitoring & Health Checks

### Health Check Endpoints

- **Frontend**: `http://localhost:3000/api/health`
- **Backend**: `http://localhost:8000/health`
- **AI Services**: `http://localhost:8001/health`

### Monitoring Setup

```bash
# Access Grafana dashboard
# URL: http://localhost:3001
# Default credentials: admin/admin

# View Prometheus metrics
# URL: http://localhost:9090
```

## 💾 Backup & Recovery

### Database Backup

```bash
# PostgreSQL backup
pg_dump -h localhost -U username -d domain_ai > backup_$(date +%Y%m%d_%H%M%S).sql

# Redis backup
redis-cli BGSAVE
cp /var/lib/redis/dump.rdb backup_redis_$(date +%Y%m%d_%H%M%S).rdb
```

### Vector Database Backup

```bash
# Qdrant backup
curl -X POST "http://localhost:6333/collections/domain_ai/snapshots/create" \
  -H "Content-Type: application/json" \
  -d '{"name": "backup_$(date +%Y%m%d_%H%M%S)"}'
```

## 🔄 Scaling & Performance

### Horizontal Scaling

```bash
# Scale backend services
docker-compose -f docker-compose.prod.yml up -d --scale backend=3 --scale ai-services=2
```

### Resource Optimization

```bash
# Monitor resource usage
docker stats

# Optimize memory usage
# Add memory limits to docker-compose.prod.yml
```

## 🛠️ Management Commands

### Development Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart services
docker-compose restart

# Update services
docker-compose pull && docker-compose up -d
```

### Production Commands

```bash
# Start production services
docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d

# View production logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop production services
docker-compose -f docker-compose.prod.yml down
```

## 🐛 Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Check what's using the port
   netstat -tulpn | grep :3000
   
   # Kill the process
   sudo kill -9 <PID>
   ```

2. **Docker Out of Space**
   ```bash
   # Clean up Docker
   docker system prune -a
   docker volume prune
   ```

3. **AI Models Not Loading**
   ```bash
   # Check Ollama status
   docker-compose exec ai-services ollama list
   
   # Pull model again
   docker-compose exec ai-services ollama pull llama3.2
   ```

4. **Database Connection Issues**
   ```bash
   # Check PostgreSQL logs
   docker-compose logs postgres
   
   # Restart database
   docker-compose restart postgres
   ```

### Log Analysis

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs frontend
docker-compose logs backend
docker-compose logs ai-services

# Follow logs in real-time
docker-compose logs -f --tail=100
```

## 📈 Performance Optimization

### Memory Optimization

```yaml
# Add to docker-compose.prod.yml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
```

### CPU Optimization

```yaml
# Add to docker-compose.prod.yml
services:
  ai-services:
    deploy:
      resources:
        limits:
          cpus: '2.0'
        reservations:
          cpus: '1.0'
```

## 🌍 Domain Configuration

### Custom Domain Setup

1. **Update Nginx Configuration**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://frontend:3000;
       }
       
       location /api {
           proxy_pass http://backend:8000;
       }
   }
   ```

2. **Update Environment Variables**
   ```bash
   NEXT_PUBLIC_API_URL=https://yourdomain.com/api
   CORS_ORIGINS=https://yourdomain.com
   ```

## 📞 Support

If you encounter issues:

1. **Check the logs**: `docker-compose logs -f`
2. **Verify services**: `docker-compose ps`
3. **Check health endpoints**: Visit the health check URLs
4. **Review documentation**: Check the `docs/` directory

## 🎉 Success!

Your RAG application is now ready for hosting! You can:

- ✅ Chat with your AI assistant
- ✅ Upload and process documents
- ✅ Use voice conversation features
- ✅ Monitor performance with Grafana
- ✅ Scale as needed

**Happy hosting! 🚀** 