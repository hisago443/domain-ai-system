# Domain AI System

A comprehensive, open-source domain-specific conversational AI system with switchable knowledge bases.

## 🚀 Features

- **Domain-Specific AI**: Tailored conversational AI for specific domains
- **Switchable Knowledge Bases**: Dynamically switch between different knowledge domains
- **Modern Tech Stack**: Next.js 14, FastAPI, PostgreSQL, Redis, Qdrant
- **AI Integration**: Ollama, Llama 3.2, LangChain, sentence-transformers
- **Production Ready**: Docker, Nginx, Prometheus, Grafana monitoring
- **100% Open Source**: No proprietary dependencies or costs

## 📋 Prerequisites

- Docker and Docker Compose
- At least 8GB RAM (16GB recommended for AI models)
- 50GB+ free disk space
- Linux/macOS/Windows with Docker support

## 🛠️ Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd domain-ai-system
   ```

2. **Run the setup script**
   ```bash
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Grafana: http://localhost:3001
   - Prometheus: http://localhost:9090

## 🏗️ Architecture

```
domain-ai-system/
├── frontend/               # Next.js 14 + TypeScript + shadcn/ui
├── backend/               # FastAPI + Python + SQLAlchemy
├── ai-services/           # Ollama + LangChain integration
├── infrastructure/        # Docker, Nginx, monitoring
├── docs/                  # Documentation
├── scripts/               # Setup and deployment scripts
├── docker-compose.yml     # Development environment
├── docker-compose.prod.yml # Production environment
└── .env.example          # Environment template
```

## 🔧 Technology Stack

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first CSS framework
- **shadcn/ui**: Beautiful, accessible components
- **Framer Motion**: Smooth animations
- **React Query**: Server state management

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database with pgvector
- **Redis**: Caching and session storage
- **Qdrant**: Vector database for embeddings
- **SQLAlchemy**: ORM and database management
- **Alembic**: Database migrations

### AI Services
- **Ollama**: Local LLM inference
- **Llama 3.2**: Large language model
- **LangChain**: AI application framework
- **sentence-transformers**: Text embeddings
- **Transformers**: Hugging Face models

### Infrastructure
- **Docker**: Containerization
- **Nginx**: Reverse proxy and load balancer
- **Prometheus**: Metrics collection
- **Grafana**: Monitoring dashboards

## 📚 Documentation

- [Installation Guide](installation.md)
- [Configuration Guide](configuration.md)
- [API Documentation](api.md)
- [Development Guide](development.md)
- [Deployment Guide](deployment.md)
- [Troubleshooting](troubleshooting.md)

## 🔄 Development

### Local Development
```bash
# Start development environment
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment
```bash
# Deploy to production
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: [Wiki](https://github.com/your-repo/wiki)

## 🙏 Acknowledgments

- [Ollama](https://ollama.ai/) for local LLM inference
- [LangChain](https://langchain.com/) for AI application framework
- [shadcn/ui](https://ui.shadcn.com/) for beautiful components
- [Vercel](https://vercel.com/) for Next.js framework
- [FastAPI](https://fastapi.tiangolo.com/) for Python web framework

---

**Made with ❤️ by the open-source community** 