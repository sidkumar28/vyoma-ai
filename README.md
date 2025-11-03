# Vyoma Legal AI - Intelligent Legal Assistant

A powerful AI-powered legal assistant built with Google Cloud Vertex AI, designed to help legal professionals with document analysis, research, and case preparation.

## 🚀 Features

- **AI-Powered Legal Research**: Query legal documents and get intelligent responses
- **Document Corpus Management**: Create, manage, and query multiple document collections
- **Multi-turn Conversations**: Maintain context across multiple questions
- **Chat History**: Save and search through past conversations
- **Share Conversations**: Generate shareable links for any conversation
- **User Authentication**: Secure Google OAuth login
- **Trial System**: 14-day free trial for new users
- **Query Management**: Flexible pricing tiers for different usage needs

## 🏗️ Architecture

- **Frontend**: React.js with Vite, TailwindCSS
- **Backend**: FastAPI with Python
- **Database**: MongoDB for chat storage and user management
- **AI Engine**: Google Cloud Vertex AI with RAG (Retrieval Augmented Generation)
- **Authentication**: Google OAuth 2.0
- **Session Management**: JWT tokens with secure cookie handling

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- MongoDB (local or Atlas)
- Google Cloud Project with Vertex AI API enabled
- Google OAuth credentials

## 🛠️ Local Development Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd Vyoma-Legal
```

### 2. Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp rag_agent/.env.example rag_agent/.env
# Edit .env with your credentials
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 4. Start the Backend
```bash
python app.py
```

## 🌐 Production Deployment

### Phase 1: Database Migration (MongoDB Atlas)
1. Create MongoDB Atlas account (free tier: 512MB)
2. Create a new cluster in your preferred region
3. Get connection string and update `MONGO_URL` in production environment

### Phase 2: Backend Deployment (Google Cloud Run)
1. Build and deploy to Google Cloud Run:
```bash
gcloud run deploy vyoma-legal-backend \
  --source . \
  --platform managed \
  --region us-east4 \
  --allow-unauthenticated
```

### Phase 3: Frontend Deployment (Vercel)
1. Connect your repository to Vercel
2. Set environment variables:
   - `REACT_APP_BACKEND_URL`: Your Cloud Run URL
3. Deploy automatically on push to main branch

### Phase 4: Environment Configuration

#### Production Environment Variables
```bash
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_CLOUD_LOCATION="us-east4"
GOOGLE_GENAI_USE_VERTEXAI="True"

# OAuth Configuration
GOOGLE_CLIENT_ID="your-google-client-id"
GOOGLE_CLIENT_SECRET="your-google-client-secret"

# Database
MONGO_URL="mongodb+srv://username:password@cluster.mongodb.net/vyoma_ai"

# Security
JWT_SECRET="your-jwt-secret"
ENV="production"

# URLs
REACT_APP_BACKEND_URL="https://your-app.run.app"
BASE_URL="https://your-app.vercel.app"

# RAG Configuration
DEFAULT_CORPUS_NAME="your-corpus-name"
```

## 🔧 Configuration

### Google Cloud Setup
1. Enable Vertex AI API
2. Create service account with appropriate permissions
3. Download service account key (for local development)
4. Set up Application Default Credentials for production

### OAuth Setup
1. Go to Google Cloud Console → APIs & Credentials
2. Create OAuth 2.0 Client ID
3. Add authorized origins and redirect URIs:
   - Development: `http://localhost:8000`
   - Production: `https://your-domain.vercel.app`

## 📊 Usage

### For End Users
1. Visit the application URL
2. Click "Login with Google"
3. Start asking legal questions
4. Create new chats for different topics
5. Share conversations using the share button

### For Administrators
- Monitor usage through Google Cloud Console
- Manage user queries and billing
- Update document corpus as needed

## 💰 Pricing Structure

| Amount (₹) | Queries | Bonus |
|------------|---------|-------|
| 99         | 20      | 0     |
| 499        | 105     | 5     |
| 999        | 215     | 15    |
| 1999       | 440     | 40    |
| 4999       | 1100    | 100   |

## 🔒 Security Features

- HTTPS enforcement in production
- CSRF protection
- Rate limiting (20 requests/minute for queries)
- Input validation and sanitization
- Secure session management
- SQL injection prevention

## 📈 Monitoring & Analytics

- Google Cloud Logging for backend monitoring
- Error tracking and performance metrics
- User analytics through built-in feedback system
- Query usage tracking

## 🚀 Deployment Checklist

- [ ] MongoDB Atlas cluster created and configured
- [ ] Google Cloud Run service deployed
- [ ] Vercel frontend deployed
- [ ] Environment variables configured
- [ ] OAuth credentials updated for production domain
- [ ] SSL certificates configured
- [ ] Rate limiting configured
- [ ] Monitoring and logging set up

## 🔄 CI/CD Pipeline (Optional)

For automated deployments:
1. Set up GitHub Actions
2. Configure deployment secrets
3. Automate testing and deployment on push

## 📞 Support & Feedback

- Built-in feedback collection system
- Direct user interviews for improvements
- Email support for technical issues

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is proprietary software. All rights reserved.

## 🔗 Links

- [Google Cloud Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [MongoDB Atlas](https://www.mongodb.com/atlas)
- [Vercel Deployment Guide](https://vercel.com/docs)
- [Google Cloud Run Documentation](https://cloud.google.com/run/docs)

---

**Note**: This application is designed for legal professionals and should be used in compliance with applicable laws and regulations. Always verify AI-generated content with qualified legal experts.