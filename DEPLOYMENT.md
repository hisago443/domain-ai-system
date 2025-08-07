# Domain AI System - Deployment Guide

This guide covers deploying the Domain AI System in both development and production environments.

## 🚀 Quick Start (Development)

### Prerequisites

- Docker and Docker Compose installed
- At least 8GB RAM available
- 20GB free disk space

### 1. Clone and Setup

```bash
git clone <repository-url>
cd domain-ai-system
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 2. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **AI Services**: http://localhost:8001
- **Grafana**: http://localhost:3001
- **Prometheus**: http://localhost:9090

## 🏭 Production Deployment

### Prerequisites

- Ubuntu 20.04+ or CentOS 8+
- Docker and Docker Compose
- At least 16GB RAM
- 50GB free disk space
- Domain name (optional but recommended)

### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 2. Clone and Configure

```bash
git clone <repository-url>
cd domain-ai-system

# Create environment file
cp .env.example .env
nano .env  # Edit with your configuration
```

### 3. Environment Configuration

Edit `.env` file with your production settings:

```env
# Database
DATABASE_URL=postgresql://postgres:your_secure_password@postgres:5432/domain_ai
POSTGRES_PASSWORD=your_secure_password

# Security
SECRET_KEY=your_very_long_random_secret_key
JWT_SECRET_KEY=your_jwt_secret_key

# Redis
REDIS_PASSWORD=your_redis_password

# Monitoring
GRAFANA_PASSWORD=your_grafana_password

# Production URLs (if using domain)
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_AI_SERVICES_URL=https://ai.yourdomain.com
```

### 4. Deploy

```bash
# Make deployment script executable
chmod +x scripts/deploy.sh

# Deploy to production
sudo ./scripts/deploy.sh
```

### 5. SSL Certificate (Optional)

For production with domain:

```bash
# Install Certbot
sudo apt install certbot

# Get SSL certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Copy certificates
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./infrastructure/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./infrastructure/ssl/key.pem
```

## 📊 Monitoring

### Grafana Dashboards

Access Grafana at http://yourdomain.com:3001 (default: admin/admin)

Key metrics to monitor:
- CPU and Memory usage
- Database connections
- AI model response times
- Error rates
- User activity

### Prometheus Metrics

Access Prometheus at http://yourdomain.com:9090

## 🔧 Maintenance

### View Logs

```bash
# All services
docker-compose -f docker-compose.prod.yml logs -f

# Specific service
docker-compose -f docker-compose.prod.yml logs -f backend
```

### Update Services

```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml build --no-cache
docker-compose -f docker-compose.prod.yml up -d
```

### Backup Database

```bash
# Create backup
docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U postgres domain_ai > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore backup
docker-compose -f docker-compose.prod.yml exec -T postgres psql -U postgres domain_ai < backup_file.sql
```

## 🚨 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   sudo lsof -i :3000  # Check what's using port 3000
   sudo kill -9 <PID>   # Kill process if needed
   ```

2. **Out of memory**
   ```bash
   # Increase Docker memory limit
   # Edit /etc/docker/daemon.json
   {
     "default-shm-size": "2G"
   }
   ```

3. **AI models not loading**
   ```bash
   # Check Ollama logs
   docker-compose -f docker-compose.prod.yml logs ai-services
   
   # Pull model manually
   docker-compose -f docker-compose.prod.yml exec ai-services ollama pull llama3.2
   ```

### Health Checks

```bash
# Check all services
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:3000

# Check database
docker-compose -f docker-compose.prod.yml exec postgres pg_isready -U postgres

# Check Redis
docker-compose -f docker-compose.prod.yml exec redis redis-cli ping
```

## 🔒 Security Considerations

1. **Change default passwords** in `.env` file
2. **Use strong secrets** for JWT and database
3. **Enable firewall** and only expose necessary ports
4. **Regular updates** of base images
5. **Monitor logs** for suspicious activity
6. **Backup regularly** your data and configuration

## 📈 Scaling

### Horizontal Scaling

For high traffic, consider:
- Load balancer (Nginx/HAProxy)
- Multiple backend instances
- Database read replicas
- Redis clustering

### Vertical Scaling

Increase server resources:
- More CPU cores
- More RAM (16GB+ recommended)
- SSD storage for better I/O

## 🆘 Support

For issues and questions:
1. Check the logs: `docker-compose logs -f`
2. Review this documentation
3. Check GitHub issues
4. Create a new issue with detailed information

---

**Remember**: Always test in development before deploying to production! 