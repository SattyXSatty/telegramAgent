# Deployment Guide

Production deployment options for Cortex-R Telegram bot.

## Prerequisites

- Linux server (Ubuntu 20.04+ recommended)
- Python 3.11+
- Domain name (optional, for HTTPS)
- Ollama installed
- Systemd or Docker

## Option 1: Systemd Services (Recommended)

### 1. Setup Project

```bash
# Clone/copy project to server
cd /opt
sudo git clone <your-repo> cortex-r
cd cortex-r

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e .

# Configure environment
cp .env.example .env
nano .env  # Add your API keys
```

### 2. Create Systemd Services

#### SSE Server Service

```bash
sudo nano /etc/systemd/system/cortex-sse.service
```

```ini
[Unit]
Description=Cortex-R SSE Server
After=network.target ollama.service
Wants=ollama.service

[Service]
Type=simple
User=cortex
Group=cortex
WorkingDirectory=/opt/cortex-r
Environment="PATH=/opt/cortex-r/venv/bin"
ExecStart=/opt/cortex-r/venv/bin/python sse_server.py
Restart=always
RestartSec=10
StandardOutput=append:/var/log/cortex-sse.log
StandardError=append:/var/log/cortex-sse-error.log

[Install]
WantedBy=multi-user.target
```

#### Telegram Bot Service

```bash
sudo nano /etc/systemd/system/cortex-telegram.service
```

```ini
[Unit]
Description=Cortex-R Telegram Bot
After=network.target cortex-sse.service
Requires=cortex-sse.service

[Service]
Type=simple
User=cortex
Group=cortex
WorkingDirectory=/opt/cortex-r
Environment="PATH=/opt/cortex-r/venv/bin"
ExecStart=/opt/cortex-r/venv/bin/python telegram_bot.py
Restart=always
RestartSec=10
StandardOutput=append:/var/log/cortex-telegram.log
StandardError=append:/var/log/cortex-telegram-error.log

[Install]
WantedBy=multi-user.target
```

#### Ollama Service

```bash
sudo nano /etc/systemd/system/ollama.service
```

```ini
[Unit]
Description=Ollama Service
After=network.target

[Service]
Type=simple
User=cortex
Group=cortex
ExecStart=/usr/local/bin/ollama serve
Restart=always
RestartSec=10
Environment="OLLAMA_HOST=0.0.0.0:11434"
StandardOutput=append:/var/log/ollama.log
StandardError=append:/var/log/ollama-error.log

[Install]
WantedBy=multi-user.target
```

### 3. Create User and Setup Permissions

```bash
# Create dedicated user
sudo useradd -r -s /bin/bash -d /opt/cortex-r cortex

# Set ownership
sudo chown -R cortex:cortex /opt/cortex-r

# Create log directory
sudo mkdir -p /var/log
sudo touch /var/log/cortex-{sse,telegram,ollama}{,-error}.log
sudo chown cortex:cortex /var/log/cortex-*.log /var/log/ollama*.log
```

### 4. Enable and Start Services

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable services
sudo systemctl enable ollama cortex-sse cortex-telegram

# Start services
sudo systemctl start ollama
sleep 5  # Wait for Ollama to start
sudo systemctl start cortex-sse
sleep 5  # Wait for SSE server
sudo systemctl start cortex-telegram

# Check status
sudo systemctl status ollama cortex-sse cortex-telegram
```

### 5. Pull Ollama Models

```bash
sudo -u cortex ollama pull nomic-embed-text
sudo -u cortex ollama pull phi4
sudo -u cortex ollama pull gemma3:12b
```

### 6. Monitor Logs

```bash
# Follow all logs
sudo journalctl -u cortex-sse -u cortex-telegram -f

# Or individual logs
tail -f /var/log/cortex-sse.log
tail -f /var/log/cortex-telegram.log
```

## Option 2: Docker Compose

### 1. Create Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Expose SSE server port
EXPOSE 8000

# Default command
CMD ["python", "sse_server.py"]
```

### 2. Create docker-compose.yml

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3

  sse-server:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
      - OLLAMA_HOST=http://ollama:11434
    depends_on:
      ollama:
        condition: service_healthy
    restart: unless-stopped
    volumes:
      - ./config:/app/config
      - ./documents:/app/documents
      - ./faiss_index:/app/faiss_index

  telegram-bot:
    build: .
    command: python telegram_bot.py
    environment:
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
      - GEMINI_API_KEY=${GEMINI_API_KEY}
    depends_on:
      - sse-server
    restart: unless-stopped

volumes:
  ollama_data:
```

### 3. Deploy with Docker

```bash
# Build and start
docker-compose up -d

# Pull Ollama models
docker-compose exec ollama ollama pull nomic-embed-text
docker-compose exec ollama ollama pull phi4
docker-compose exec ollama ollama pull gemma3:12b

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Option 3: PM2 (Node.js Process Manager)

### 1. Install PM2

```bash
npm install -g pm2
```

### 2. Create ecosystem.config.js

```javascript
module.exports = {
  apps: [
    {
      name: 'cortex-sse',
      script: 'sse_server.py',
      interpreter: 'python3',
      cwd: '/opt/cortex-r',
      env: {
        PYTHONPATH: '/opt/cortex-r'
      },
      error_file: '/var/log/cortex-sse-error.log',
      out_file: '/var/log/cortex-sse.log',
      time: true,
      restart_delay: 5000,
      max_restarts: 10
    },
    {
      name: 'cortex-telegram',
      script: 'telegram_bot.py',
      interpreter: 'python3',
      cwd: '/opt/cortex-r',
      env: {
        PYTHONPATH: '/opt/cortex-r'
      },
      error_file: '/var/log/cortex-telegram-error.log',
      out_file: '/var/log/cortex-telegram.log',
      time: true,
      restart_delay: 5000,
      max_restarts: 10
    }
  ]
};
```

### 3. Start with PM2

```bash
# Start services
pm2 start ecosystem.config.js

# Save configuration
pm2 save

# Setup startup script
pm2 startup

# Monitor
pm2 monit

# Logs
pm2 logs
```

## Nginx Reverse Proxy (Optional)

If you want to expose SSE server via HTTPS:

```nginx
# /etc/nginx/sites-available/cortex-r
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        
        # SSE specific
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 86400s;
    }
}
```

Enable and restart:
```bash
sudo ln -s /etc/nginx/sites-available/cortex-r /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Security Hardening

### 1. Firewall

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (if using Nginx)
sudo ufw allow 443/tcp   # HTTPS (if using Nginx)
sudo ufw enable
```

### 2. Environment Variables

```bash
# Secure .env file
chmod 600 /opt/cortex-r/.env
chown cortex:cortex /opt/cortex-r/.env
```

### 3. Rate Limiting

Add to `sse_server.py`:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/query")
@limiter.limit("10/minute")
async def query_agent(request: Request):
    # ... existing code
```

### 4. Authentication (Optional)

Add API key authentication:

```python
from fastapi import Header, HTTPException

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != os.getenv("API_KEY"):
        raise HTTPException(status_code=401, detail="Invalid API key")

@app.post("/query", dependencies=[Depends(verify_api_key)])
async def query_agent(request: Request):
    # ... existing code
```

## Monitoring

### 1. Health Checks

```bash
# Add to crontab
*/5 * * * * curl -f http://localhost:8000/health || systemctl restart cortex-sse
```

### 2. Log Rotation

```bash
# /etc/logrotate.d/cortex-r
/var/log/cortex-*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 cortex cortex
    sharedscripts
    postrotate
        systemctl reload cortex-sse cortex-telegram
    endscript
}
```

### 3. Metrics (Optional)

Add Prometheus metrics:

```python
from prometheus_client import Counter, Histogram, generate_latest

query_counter = Counter('cortex_queries_total', 'Total queries')
query_duration = Histogram('cortex_query_duration_seconds', 'Query duration')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

## Backup

```bash
# Backup script
#!/bin/bash
BACKUP_DIR="/backup/cortex-r"
DATE=$(date +%Y%m%d_%H%M%S)

# Backup FAISS index
tar -czf $BACKUP_DIR/faiss_$DATE.tar.gz /opt/cortex-r/faiss_index

# Backup documents
tar -czf $BACKUP_DIR/documents_$DATE.tar.gz /opt/cortex-r/documents

# Backup config
tar -czf $BACKUP_DIR/config_$DATE.tar.gz /opt/cortex-r/config /opt/cortex-r/.env

# Keep only last 7 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

## Troubleshooting

### Service won't start
```bash
# Check logs
sudo journalctl -u cortex-sse -n 50
sudo journalctl -u cortex-telegram -n 50

# Check permissions
ls -la /opt/cortex-r
ls -la /var/log/cortex-*.log

# Test manually
sudo -u cortex /opt/cortex-r/venv/bin/python /opt/cortex-r/sse_server.py
```

### High memory usage
```bash
# Monitor resources
htop
docker stats  # if using Docker

# Restart services
sudo systemctl restart cortex-sse cortex-telegram
```

### Ollama issues
```bash
# Check Ollama
curl http://localhost:11434/api/tags

# Restart Ollama
sudo systemctl restart ollama

# Check models
ollama list
```

## Scaling

For high traffic:

1. **Multiple SSE servers** behind load balancer
2. **Redis** for shared memory/cache
3. **PostgreSQL** for persistent storage
4. **Kubernetes** for orchestration
5. **Separate Ollama** instances for embeddings

## Cost Optimization

- Use smaller Ollama models (phi4 instead of gemma3:12b)
- Cache embeddings in Redis
- Implement request queuing
- Use Gemini Flash instead of Pro
- Set up auto-scaling based on load

## Support

- Check logs first
- Run integration tests: `python test_integration.py`
- Review architecture: `ARCHITECTURE.md`
- Test SSE directly: `python test_sse.py`
