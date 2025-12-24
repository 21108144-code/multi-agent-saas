# Multi-Agent SaaS Platform

A production-ready multi-agent AI platform built with Next.js, FastAPI, LangChain, and free LLM APIs.

## 🚀 Features

- **4 Specialized AI Agents**:
  - 🔬 **Research Agent**: Web search, Wikipedia, document analysis
  - 📋 **Planning Agent**: Strategic planning, task breakdown, timeline generation
  - 🎯 **Decision Agent**: Data-driven decision support with pros/cons analysis
  - 💻 **Coding Agent**: Code generation, debugging, and optimization

- **Free LLM Integration**: Uses Groq API (free tier) with Llama/Mixtral models
- **Local Embeddings**: Sentence Transformers for vector embeddings (no API costs)
- **Vector Storage**: ChromaDB for local vector database
- **Modern UI**: Next.js 14 with Tailwind CSS and shadcn/ui components
- **Secure Auth**: JWT-based authentication with session management
- **Database**: Supabase PostgreSQL with SQLite fallback for local development

## 📁 Project Structure

```
multi-agent-saas/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── requirements.txt    # Python dependencies
│   └── app/
│       ├── config.py       # Configuration management
│       ├── database.py     # Database setup
│       ├── agents/         # Multi-agent system
│       │   ├── orchestrator.py  # Agent coordination
│       │   └── schemas.py       # Pydantic models
│       ├── routers/        # API endpoints
│       │   ├── agents.py   # Agent interactions
│       │   ├── auth.py     # Authentication
│       │   ├── health.py   # Health checks
│       │   └── tasks.py    # Task management
│       └── tools/          # Agent tools
│           ├── search.py       # Web search (DuckDuckGo)
│           ├── wikipedia.py    # Wikipedia API
│           ├── embeddings.py   # Vector embeddings
│           ├── code_execution.py # Sandboxed code runner
│           └── document_parser.py # Document parsing
├── frontend/               # Next.js frontend
│   ├── package.json
│   └── src/
│       ├── app/           # App router pages
│       ├── components/    # React components
│       └── lib/           # Utilities and API client
├── tests/                 # Test suite
├── scripts/               # Utility scripts
├── docker-compose.yml     # Production Docker setup
└── docker-compose.dev.yml # Development Docker setup
```

## 🛠️ Tech Stack

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **React Query** - Server state management
- **React Hook Form + Zod** - Form handling and validation
- **Lucide React** - Icons

### Backend
- **FastAPI** - Modern Python web framework
- **LangChain** - Multi-agent orchestration
- **Groq API** - Free LLM access (Llama, Mixtral)
- **SQLAlchemy** - Async ORM
- **Pydantic** - Data validation
- **ChromaDB** - Vector database
- **Sentence Transformers** - Local embeddings

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **GitHub Actions** - CI/CD
- **Supabase** - PostgreSQL database (or SQLite locally)

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Git

### Environment Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/21108144-code/multi-agent-saas.git
   cd multi-agent-saas
   ```

2. **Configure environment variables** in `.env`:
   ```env
   # Required - Get free API key from https://console.groq.com
   GROQ_API_KEY=your_groq_api_key_here
   
   # Optional - Get free API key from https://tavily.com
   TAVILY_API_KEY=your_tavily_api_key_here
   
   # Optional - Supabase (uses SQLite if not set)
   SUPABASE_URL=your_supabase_url
   SUPABASE_ANON_KEY=your_supabase_anon_key
   DATABASE_URL=postgresql://...
   
   # Security
   JWT_SECRET=your-super-secret-jwt-key-change-in-production
   ```

### Local Development

#### Option 1: Docker Compose (Recommended)

**Development Mode** (with hot reload):
```bash
# Start both frontend and backend
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop containers
docker-compose -f docker-compose.dev.yml down
```

**Production Mode**:
```bash
# Start containers
docker-compose up -d --build

# Stop containers
docker-compose down
```

#### Option 2: Manual Setup

**Backend**:
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Run backend
uvicorn main:app --reload --port 8000
```

**Frontend**:
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### Access the Application

- **Frontend**: http://localhost:3001 (dev mode) or http://localhost:3000 (production)
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Interactive API Docs**: http://localhost:8000/redoc

## 🧪 Testing

### Run All Tests

```bash
cd backend
pytest tests/ -v
```

### Run Specific Test Categories

```bash
# API tests
pytest tests/test_api.py -v

# Agent tests
pytest tests/test_agents.py -v

# Tool tests
pytest tests/test_tools.py -v
```

### Test with Coverage

```bash
pytest tests/ --cov=app --cov-report=html
```

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/me` - Get current user

### Agents
- `POST /api/v1/agents/research` - Research agent query
- `POST /api/v1/agents/planning` - Planning agent query
- `POST /api/v1/agents/decision` - Decision agent query
- `POST /api/v1/agents/coding` - Coding agent query
- `GET /api/v1/agents/types` - List available agents

### Tasks
- `GET /api/v1/tasks` - List user tasks
- `GET /api/v1/tasks/{id}` - Get task details
- `DELETE /api/v1/tasks/{id}` - Delete task

### Health
- `GET /api/v1/health` - Health check
- `GET /api/v1/health/ready` - Readiness check

## 🐳 Docker Deployment

### Development

```bash
docker-compose -f docker-compose.dev.yml up --build
```

### Production

```bash
# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## 🔐 Security

- JWT-based authentication with configurable expiration
- Password hashing with bcrypt
- CORS configuration for API security
- Environment-based secret management
- Input validation with Pydantic

## 🆓 Free Tier Services

This project is designed to run on free tiers:

| Service | Purpose | Free Tier |
|---------|---------|-----------|
| Groq API | LLM inference | 14,400 requests/day |
| Supabase | PostgreSQL database | 500MB storage |
| Vercel | Frontend hosting | Unlimited |
| Railway/Render | Backend hosting | 500 hours/month |
| ChromaDB | Vector storage | Local (unlimited) |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LangChain](https://langchain.com/) - Multi-agent framework
- [Groq](https://groq.com/) - Free LLM API
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [Next.js](https://nextjs.org/) - React framework
- [Tailwind CSS](https://tailwindcss.com/) - CSS framework
- [shadcn/ui](https://ui.shadcn.com/) - UI components

## 📧 Support

For support, please open an issue in the GitHub repository.
