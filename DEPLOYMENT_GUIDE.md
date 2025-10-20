# Vyoma Legal - Deployment Guide

## Deployment Options

### Option 1: Google Cloud Platform (Recommended)
Best choice since you're already using Vertex AI.

### Option 2: AWS with Google Cloud Integration
### Option 3: Azure with Google Cloud Integration

---

## Google Cloud Deployment (Recommended)

### Prerequisites
- Google Cloud Project with billing enabled
- `gcloud` CLI installed
- Docker installed locally

### Step 1: Prepare Environment Variables

Create `production.env`:
```bash
# Google Cloud
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-east4
GOOGLE_GENAI_USE_VERTEXAI=True

# OAuth (Create new credentials for production)
GOOGLE_CLIENT_ID=your-production-client-id
GOOGLE_CLIENT_SECRET=your-production-client-secret

# MongoDB Atlas (Use managed MongoDB)
MONGO_URL=mongodb+srv://username:password@cluster.mongodb.net/vyoma_legal?retryWrites=true&w=majority

# JWT Secret (Generate new one)
JWT_SECRET=your-secure-random-secret-here

# Backend URL
REACT_APP_BACKEND_URL=https://your-domain.com

# Corpus
DEFAULT_CORPUS_NAME=projects/your-project/locations/us-east4/ragCorpora/your-corpus-id
```

### Step 2: Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8080

# Run application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
```

### Step 3: Deploy to Cloud Run

```bash
# Build and push container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/vyoma-legal

# Deploy to Cloud Run
gcloud run deploy vyoma-legal \
  --image gcr.io/YOUR_PROJECT_ID/vyoma-legal \
  --platform managed \
  --region us-east4 \
  --allow-unauthenticated \
  --set-env-vars-file production.env \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300 \
  --max-instances 10
```

### Step 4: Setup MongoDB Atlas

1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free/paid cluster
3. Whitelist Cloud Run IP ranges or use 0.0.0.0/0 with strong auth
4. Create database user with strong password
5. Get connection string and update `MONGO_URL`

---

## Critical Security Measures

### 1. Environment Variables & Secrets

**NEVER commit these to Git:**
```bash
# Use Google Secret Manager
gcloud secrets create GOOGLE_CLIENT_SECRET --data-file=-
gcloud secrets create JWT_SECRET --data-file=-
gcloud secrets create MONGO_URL --data-file=-

# Grant Cloud Run access
gcloud secrets add-iam-policy-binding GOOGLE_CLIENT_SECRET \
  --member=serviceAccount:YOUR_SERVICE_ACCOUNT \
  --role=roles/secretmanager.secretAccessor
```

**Update app.py to use Secret Manager:**
```python
from google.cloud import secretmanager

def get_secret(secret_id):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")

# Use in production
if os.getenv("ENV") == "production":
    GOOGLE_CLIENT_SECRET = get_secret("GOOGLE_CLIENT_SECRET")
    JWT_SECRET = get_secret("JWT_SECRET")
    MONGO_URI = get_secret("MONGO_URL")
```

### 2. OAuth Security

**Update OAuth redirect URIs:**
```python
# In production
REDIRECT_URI = "https://your-domain.com/auth/callback"

# Add to Google Cloud Console:
# APIs & Services > Credentials > OAuth 2.0 Client IDs
# Authorized redirect URIs: https://your-domain.com/auth/callback
```

### 3. MongoDB Security

**Critical settings:**
```python
# Enable SSL/TLS
MONGO_URI = "mongodb+srv://...?ssl=true&authSource=admin"

# Create indexes for performance
db.messages.create_index([("chat_id", 1), ("timestamp", -1)])
db.chats.create_index([("user_id", 1), ("last_activity", -1)])
db.users.create_index([("email", 1)], unique=True)
db.users.create_index([("session_token", 1)])

# Set up backup schedule in MongoDB Atlas
```

### 4. Rate Limiting & DDoS Protection

**Add to app.py:**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/chat")
@limiter.limit("20/minute")  # 20 requests per minute per IP
async def chat(request: Request, chat_request: ChatRequest):
    # existing code
```

**Add to requirements.txt:**
```
slowapi==0.1.9
```

### 5. CORS Configuration

**Update app.py:**
```python
from fastapi.middleware.cors import CORSMiddleware

# Only allow your domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # NOT "*"
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

### 6. HTTPS/SSL

**Cloud Run automatically provides HTTPS, but:**
```bash
# Force HTTPS redirect
@app.middleware("http")
async def redirect_to_https(request: Request, call_next):
    if request.url.scheme == "http" and os.getenv("ENV") == "production":
        url = request.url.replace(scheme="https")
        return RedirectResponse(url)
    return await call_next(request)
```

### 7. Input Validation & Sanitization

**Add validation:**
```python
from pydantic import BaseModel, validator, constr

class ChatRequest(BaseModel):
    message: constr(min_length=1, max_length=5000)  # Limit message size
    session_id: constr(regex=r'^[a-zA-Z0-9_-]+$')
    chat_id: Optional[constr(regex=r'^chat_[0-9.]+$')] = None
    
    @validator('message')
    def sanitize_message(cls, v):
        # Remove potential XSS
        return v.strip()
```

### 8. Logging & Monitoring

**Setup Cloud Logging:**
```python
import google.cloud.logging

# In production
if os.getenv("ENV") == "production":
    client = google.cloud.logging.Client()
    client.setup_logging()

# Log security events
logger.info(f"User login: {user['email']}", extra={
    "user_id": user["_id"],
    "ip": request.client.host
})
```

### 9. Session Security

**Improve session tokens:**
```python
import secrets
from datetime import datetime, timedelta

# Generate secure token
session_token = secrets.token_urlsafe(32)

# Add expiration
session_expiry = datetime.now(timezone.utc) + timedelta(days=7)

users_collection.update_one(
    {"_id": user["_id"]},
    {
        "$set": {
            "session_token": session_token,
            "session_expiry": session_expiry.isoformat()
        }
    }
)

# Validate expiration
@app.get("/auth/user")
async def get_current_user(token: str):
    user = users_collection.find_one({"session_token": token})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    expiry = datetime.fromisoformat(user["session_expiry"])
    if datetime.now(timezone.utc) > expiry:
        raise HTTPException(status_code=401, detail="Session expired")
```

### 10. API Authentication

**Add API key for programmatic access:**
```python
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

def verify_api_key(api_key: str = Depends(api_key_header)):
    if api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=403, detail="Invalid API key")
    return api_key
```

---

## Security Checklist

- [ ] All secrets in Secret Manager (not in code)
- [ ] MongoDB Atlas with IP whitelist and strong password
- [ ] OAuth redirect URIs restricted to production domain
- [ ] CORS restricted to your domain only
- [ ] Rate limiting enabled (20 req/min per IP)
- [ ] HTTPS enforced
- [ ] Input validation on all endpoints
- [ ] Session tokens expire after 7 days
- [ ] Cloud Logging enabled
- [ ] MongoDB backups scheduled
- [ ] Error messages don't leak sensitive info
- [ ] `.env` files in `.gitignore`
- [ ] Service account has minimal permissions
- [ ] Regular security updates (`pip list --outdated`)

---

## Cost Optimization

### Cloud Run
- Set `--min-instances 0` (scale to zero when idle)
- Set `--max-instances 10` (prevent runaway costs)
- Use `--cpu 1` and `--memory 1Gi` initially

### Vertex AI RAG
- Monitor quota usage in Cloud Console
- Set budget alerts
- Use rate limiting to control costs

### MongoDB Atlas
- Start with M0 (free tier) or M10
- Enable auto-scaling
- Set up data retention policies

---

## Monitoring & Alerts

```bash
# Set up budget alerts
gcloud billing budgets create \
  --billing-account=YOUR_BILLING_ACCOUNT \
  --display-name="Vyoma Legal Budget" \
  --budget-amount=100USD \
  --threshold-rule=percent=50 \
  --threshold-rule=percent=90

# Monitor Cloud Run
gcloud monitoring dashboards create --config-from-file=dashboard.json
```

---

## Backup Strategy

1. **MongoDB**: Daily automated backups in Atlas
2. **Code**: Git repository with tags for releases
3. **Secrets**: Document in secure password manager
4. **Corpus Data**: Regular exports from Vertex AI

---

## Deployment Commands Summary

```bash
# 1. Setup
gcloud config set project YOUR_PROJECT_ID

# 2. Create secrets
echo -n "your-secret" | gcloud secrets create SECRET_NAME --data-file=-

# 3. Build
docker build -t vyoma-legal .

# 4. Deploy
gcloud run deploy vyoma-legal \
  --source . \
  --region us-east4 \
  --allow-unauthenticated

# 5. Get URL
gcloud run services describe vyoma-legal --region us-east4 --format='value(status.url)'
```

---

## Post-Deployment

1. Test all endpoints with production URL
2. Verify OAuth flow works
3. Check logs for errors
4. Monitor costs daily for first week
5. Set up uptime monitoring (Cloud Monitoring or UptimeRobot)
6. Document incident response procedures
