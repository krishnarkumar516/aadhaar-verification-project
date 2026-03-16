# 🚀 Quick Start & Deployment Guide
## Privacy-First Aadhaar & PAN Verification System

---

## ⚡ 5-Minute Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone or download the project
cd privacy-verification

# Start with Docker Compose (full stack)
docker-compose up -d

# Wait for services to start (30 seconds)
sleep 30

# Test the API
curl http://localhost:8000/api/v1/health

# You should see:
# {"status": "healthy", "service": "Privacy-First Identity Verification"}
```

**Services Now Running:**
- 🔷 API: http://localhost:8000
- 🐘 PostgreSQL: localhost:5432
- 🔴 Redis: localhost:6379
- 📊 PgAdmin: http://localhost:5050

---

### Option 2: Local Python Setup (2 minutes)

```bash
# Prerequisites: Python 3.10+

# 1. Clone project
cd privacy-verification

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the API
python main.py

# 5. API will be running at http://localhost:8000
```

---

## 🧪 Test the API (2 minutes)

### Health Check
```bash
curl http://localhost:8000/api/v1/health
```

**Response:**
```json
{"status": "healthy", "service": "Privacy-First Identity Verification"}
```

### Verify Aadhaar Document
```bash
curl -X POST \
  -F "file=@path/to/aadhaar.jpg" \
  "http://localhost:8000/api/v1/verify?document_type=aadhaar"
```

### Verify PAN Document
```bash
curl -X POST \
  -F "file=@path/to/pan.jpg" \
  "http://localhost:8000/api/v1/verify?document_type=pan"
```

---

## 📊 Example API Response

```json
{
  "verification_id": "a1b2c3d4e5f6g7h8",
  "document_type": "aadhaar",
  "status": "verified",
  "confidence_score": 96.45,
  "risk_score": 5.32,
  "extracted_data": {
    "aadhaar_number": "224451234567",
    "name": "JOHN DOE",
    "date_of_birth": "15/08/1990",
    "gender": "Male"
  },
  "quality_assessment": {
    "overall_quality": 92.3,
    "resolution_score": 95.0,
    "brightness_score": 88.5,
    "blur_score": 91.2
  },
  "fraud_indicators": {
    "forgery_risk": 2.1,
    "manipulation_risk": 3.5,
    "is_copy": false
  },
  "validation_errors": [],
  "recommendations": [],
  "timestamp": "2025-03-16T10:30:45.123456"
}
```

---

## 🐳 Docker Deployment (Full Stack)

### Services Included:
1. **Verification API** (FastAPI on port 8000)
2. **PostgreSQL** (port 5432) - Audit logs & data storage
3. **Redis** (port 6379) - Caching & session management
4. **PgAdmin** (port 5050) - Database management UI

### Start Full Stack:
```bash
docker-compose up -d
```

### View Logs:
```bash
docker-compose logs -f verification-api
```

### Stop All Services:
```bash
docker-compose down
```

### Stop and Remove Volumes (⚠️ Deletes all data):
```bash
docker-compose down -v
```

---

## 🔧 Configuration

### Environment Variables (`.env` file)

Create a `.env` file in the project root:

```bash
# Database
DATABASE_URL=postgresql://verification_user:strong_password_123@postgres:5432/verification_db

# Redis
REDIS_URL=redis://redis:6379

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Logging
LOG_LEVEL=INFO

# Security
SECRET_KEY=your-super-secret-key-change-this

# Environment
ENVIRONMENT=development
```

---

## 📈 Performance Benchmarking

### Load Testing with Locust

Create `locustfile.py`:

```python
from locust import HttpUser, task, between
import os

class VerificationUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def health_check(self):
        self.client.get("/api/v1/health")
    
    @task(3)
    def verify_document(self):
        with open("sample_aadhaar.jpg", "rb") as f:
            self.client.post(
                "/api/v1/verify?document_type=aadhaar",
                files={"file": f}
            )
```

Run load test:
```bash
locust -f locustfile.py --host=http://localhost:8000 -u 100 -r 10
```

---

## 🧪 Run Tests

### Run All Tests:
```bash
pytest tests_verification.py -v
```

### Run Specific Test Class:
```bash
pytest tests_verification.py::TestDocumentQualityAnalyzer -v
```

### Generate Coverage Report:
```bash
pytest tests_verification.py --cov=verification_engine --cov-report=html
```

### Expected Output:
```
tests_verification.py::TestDocumentQualityAnalyzer::test_good_quality_image PASSED
tests_verification.py::TestDocumentQualityAnalyzer::test_low_quality_image PASSED
tests_verification.py::TestFraudDetectionEngine::test_fraud_analysis_structure PASSED
...
===================== 25 passed in 3.45s =====================
```

---

## 🔐 Security Setup

### Enable HTTPS (Production)

```bash
# Generate self-signed certificate
openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365

# Run with HTTPS
uvicorn main:app --ssl-keyfile=key.pem --ssl-certfile=cert.pem
```

### Enable Authentication

Update `main.py`:

```python
from fastapi.security import HTTPBearer, HTTPAuthCredentials

security = HTTPBearer()

@app.post("/api/v1/verify")
async def verify_document(
    credentials: HTTPAuthCredentials = Depends(security),
    file: UploadFile = File(...),
    document_type: str = "aadhaar"
):
    # Verify JWT token
    token = credentials.credentials
    # ... token validation logic
```

---

## 📊 Monitoring & Logging

### View API Logs:
```bash
tail -f logs/verification.log
```

### Docker Container Logs:
```bash
docker-compose logs -f verification-api
```

### Database Queries:
```bash
# Connect to PostgreSQL
psql -U verification_user -d verification_db -h localhost

# View verification records
SELECT verification_id, status, confidence_score, risk_score, created_at 
FROM verification_results 
ORDER BY created_at DESC 
LIMIT 10;
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use different port
uvicorn main:app --port 8001
```

### Database Connection Error
```bash
# Check PostgreSQL is running
docker-compose ps

# Check connection
psql -U verification_user -d verification_db -h localhost -c "SELECT 1"
```

### OCR Not Working
```bash
# Reinstall easyocr
pip install --upgrade --force-reinstall easyocr

# Verify installation
python -c "import easyocr; print('OCR OK')"
```

### Out of Memory
```bash
# Increase Docker memory
# In docker-compose.yml add:
services:
  verification-api:
    deploy:
      resources:
        limits:
          memory: 4G
```

---

## 🚀 Production Deployment

### Pre-Deployment Checklist:
- [ ] Update `SECRET_KEY` in environment
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure database backups
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure logging aggregation (ELK stack)
- [ ] Set up alerting rules
- [ ] Load test the system
- [ ] Security audit completed
- [ ] All tests passing (pytest --cov)
- [ ] Documentation updated

### Deploy to Production:

**Option 1: AWS EC2**
```bash
# SSH into instance
ssh -i key.pem ubuntu@instance-ip

# Clone repository
git clone <repo-url>
cd privacy-verification

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Start services
docker-compose up -d

# Setup SSL with Let's Encrypt
sudo apt install certbot python3-certbot-nginx
```

**Option 2: Kubernetes**
```bash
# Create deployment
kubectl apply -f k8s-deployment.yaml

# Check status
kubectl get pods
kubectl logs <pod-name>
```

**Option 3: Docker Swarm**
```bash
docker swarm init
docker stack deploy -c docker-compose.yml verification
```

---

## 📈 Scaling for High Traffic

### Option 1: Multiple API Instances
```bash
# In docker-compose.yml
services:
  verification-api-1:
    build: .
    ports:
      - "8001:8000"
  
  verification-api-2:
    build: .
    ports:
      - "8002:8000"
  
  verification-api-3:
    build: .
    ports:
      - "8003:8000"

  # Add Nginx load balancer
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### Option 2: Kubernetes Auto-scaling
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: verification-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: verification-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 📞 API Documentation

### Auto-Generated Swagger UI
```
http://localhost:8000/docs
```

### ReDoc Documentation
```
http://localhost:8000/redoc
```

---

## 🎯 Performance Targets

| Metric | Target | How to Achieve |
|--------|--------|---|
| Response Time | <2 sec | Use async/await, Redis caching |
| Throughput | 150+ docs/min | Load balance across instances |
| Uptime | 99.9% | Health checks, auto-restart |
| Accuracy | 96%+ | ML model optimization |
| False Positives | <2% | Fine-tune scoring thresholds |

---

## 🔗 Additional Resources

- API Docs: `http://localhost:8000/docs`
- Database: `http://localhost:5050` (PgAdmin)
- Source Code: `/home/claude/verification_engine.py`
- Tests: `/home/claude/tests_verification.py`

---

## ✅ Deployment Success Indicators

```bash
# 1. All services running
docker-compose ps
# CONTAINER           STATUS
# verification-api    Up 2 minutes
# postgres           Up 2 minutes
# redis              Up 2 minutes

# 2. API responding
curl http://localhost:8000/api/v1/health
# {"status": "healthy"}

# 3. Tests passing
pytest tests_verification.py -v
# ===================== 25 passed in 3.45s =====================

# 4. Logs clean
docker-compose logs verification-api | grep ERROR
# (No errors)
```

---

## 🎓 Quick Reference Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f verification-api

# Stop services
docker-compose down

# Rebuild image
docker-compose build --no-cache

# Test API
curl http://localhost:8000/api/v1/health

# Run tests
pytest tests_verification.py -v

# Check Docker status
docker-compose ps

# Database access
psql -U verification_user -d verification_db -h localhost
```

---

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs verification-api`
2. Run tests: `pytest tests_verification.py -v`
3. Check health: `curl http://localhost:8000/api/v1/health`
4. Review docs: `http://localhost:8000/docs`

---

**You're ready to deploy! 🚀**

*Last Updated: March 16, 2025*
*Version: 1.0.0 - Production Ready*
