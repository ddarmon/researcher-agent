# Deployment Guide

This guide covers building, configuring, and deploying the Research Agent in various environments.

## Prerequisites

- Docker 20.10+ or Docker Desktop
- Docker Compose 2.0+ (optional, for easier management)
- Environment credentials (see "Credentials Setup" below)

## Quick Deploy

### 1. Setup Environment

```bash
cp .env.example .env
# Edit .env with your credentials
vim .env
```

### 2. Build Image

```bash
# Using Docker
docker build -t researcher-agent:latest .

# Or using Docker Compose
docker-compose build
```

### 3. Run Container

```bash
# Interactive session with Docker
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest

# Or with Docker Compose
docker-compose run --rm researcher-agent
```

## Advanced Deployment

### Production Deployment with Docker Compose

```bash
# Start background service
docker-compose up -d

# Execute research in running container
docker-compose exec researcher-agent \
  ralph-loop "Your research prompt"

# View logs
docker-compose logs -f researcher-agent

# Stop service
docker-compose down
```

### Kubernetes Deployment

Create `researcher-agent-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: researcher-agent
  namespace: research
spec:
  replicas: 1
  selector:
    matchLabels:
      app: researcher-agent
  template:
    metadata:
      labels:
        app: researcher-agent
    spec:
      serviceAccountName: researcher-agent
      containers:
      - name: researcher-agent
        image: researcher-agent:latest
        imagePullPolicy: IfNotPresent
        stdin: true
        tty: true
        env:
        - name: AI_AGENT
          valueFrom:
            configMapKeyRef:
              name: researcher-config
              key: ai-agent
        - name: GITHUB_TOKEN
          valueFrom:
            secretKeyRef:
              name: researcher-secrets
              key: github-token
        - name: GITHUB_ORG
          valueFrom:
            configMapKeyRef:
              name: researcher-config
              key: github-org
        - name: ATLASSIAN_OAUTH_TOKEN
          valueFrom:
            secretKeyRef:
              name: researcher-secrets
              key: atlassian-token
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        volumeMounts:
        - name: research-data
          mountPath: /research/reports
      volumes:
      - name: research-data
        persistentVolumeClaim:
          claimName: researcher-pvc
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: researcher-pvc
  namespace: research
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: researcher-config
  namespace: research
data:
  ai-agent: "copilot"
  github-org: "your-org"
---
apiVersion: v1
kind: Secret
metadata:
  name: researcher-secrets
  namespace: research
type: Opaque
stringData:
  github-token: "ghp_xxxxx"
  atlassian-token: "xxx.xxxxxx"
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: researcher-agent
  namespace: research
```

Deploy to Kubernetes:

```bash
kubectl create namespace research
kubectl apply -f researcher-agent-deployment.yaml
kubectl -n research exec -it deployment/researcher-agent -- bash
```

### AWS ECS Deployment

Create `task-definition.json`:

```json
{
  "family": "researcher-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "researcher-agent",
      "image": "your-registry.dkr.ecr.region.amazonaws.com/researcher-agent:latest",
      "interactive": true,
      "pseudoTerminal": true,
      "environment": [
        {
          "name": "AI_AGENT",
          "value": "copilot"
        }
      ],
      "secrets": [
        {
          "name": "GITHUB_TOKEN",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:github-token"
        },
        {
          "name": "ATLASSIAN_OAUTH_TOKEN",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:atlassian-token"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/researcher-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

Register and run:

```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
aws ecs run-task --cluster research --task-definition researcher-agent
```

## Credentials Setup

### GitHub Token

1. Navigate to https://github.com/settings/tokens?type=beta
2. Click "Generate new token"
3. Configure:
   - Token name: `research-agent`
   - Expiration: 90 days (recommended for security)
   - Repository access: Select specific repositories or all
   - Permissions:
     - ✓ Read access to code, issues, and metadata
     - ✗ No write permissions
4. Copy token and add to `.env`:
   ```
   GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Atlassian OAuth Token

1. Go to https://developer.atlassian.com/apps
2. Create new app or select existing
3. Configure OAuth 2.1 with scopes:
   - `read:jira:user`
   - `read:jira:issue.changelog`
   - `read:jira:issue:searchable.jql`
   - `read:confluence:page`
   - `read:compass:component`
4. Generate authorization code flow token
5. Add to `.env`:
   ```
   ATLASSIAN_OAUTH_TOKEN=xxx.xxxxxxx.xxxxxxxxxxxxx
   ```

### Cursor API Key

1. Visit https://cursor.com/settings
2. Generate API key
3. Add to `.env`:
   ```
   CURSOR_API_KEY=cur_xxxxxxxxxxxxx
   ```

## Environment Variables

### Required Variables

```bash
# Container startup requires at least:
export AI_AGENT=copilot                           # or 'cursor'
export GITHUB_TOKEN=ghp_xxxx
export GITHUB_ORG=your-organization
```

### Full Variable List

See `.env.example` for complete reference.

## Building Custom Images

### With Custom Data Sources

1. Create custom datasource files:
   ```bash
   mkdir custom-datasources
   cp datasources/slack.json custom-datasources/
   ```

2. Modify Dockerfile to include them:
   ```dockerfile
   COPY custom-datasources/ /research/datasources/custom/
   ```

3. Build:
   ```bash
   docker build -t researcher-agent:custom .
   ```

### With Additional Python Dependencies

Edit Dockerfile:

```dockerfile
# Add after existing pip install
RUN pip install --no-cache-dir \
    requests==2.31.0 \
    pandas==2.1.0
```

Build:

```bash
docker build -t researcher-agent:with-pandas .
```

### Multi-stage Build for Smaller Image

```dockerfile
FROM python:3.12-slim as builder

# ... installation steps ...

FROM python:3.12-slim
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /usr/local/lib /usr/local/lib
# ... rest of Dockerfile ...
```

## Network Configuration

### Docker Network

For multi-container setup with external services:

```bash
# Create network
docker network create research-network

# Run with network
docker run -it \
  --network research-network \
  --env-file .env \
  researcher-agent:latest
```

### Firewall Rules (For Cloud Deployments)

Required outbound access:
- HTTPS 443 to: `api.github.com`, `*.atlassian.com`, `*.copilot.dev`
- DNS 53 for domain resolution

## Monitoring and Logging

### Local Logs

```bash
# View research state
cat /research/state/progress.json | jq

# View iteration history
cat /research/state/history.jsonl | jq -r

# Git log
docker run -it researcher-agent:latest -c "git log --oneline"
```

### Docker Logs

```bash
# View container logs
docker logs researcher-agent

# Tail logs
docker logs -f researcher-agent

# With timestamps
docker logs --timestamps researcher-agent
```

### Container Inspection

```bash
# Check running processes
docker top researcher-agent

# Inspect container
docker inspect researcher-agent

# View environment
docker exec researcher-agent env | sort
```

## Performance Tuning

### Memory Configuration

```bash
# Increase memory limit
docker run -it \
  --memory=8g \
  --memory-swap=8g \
  researcher-agent:latest
```

### CPU Configuration

```bash
# Limit to specific CPUs
docker run -it \
  --cpus="2.0" \
  researcher-agent:latest
```

### Token Limits

Adjust for faster/slower research:

```bash
ralph-loop --token-limit=150000 --max-iterations=30 "prompt"
```

## Health Checks

Add to docker-compose.yml:

```yaml
healthcheck:
  test: ["CMD", "init-research"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

## Backup and Recovery

### Backup Research Data

```bash
# Backup state and reports
docker exec researcher-agent tar czf /research/reports/backup-$(date +%Y%m%d).tar.gz /research/state

# Download to host
docker cp researcher-agent:/research/reports/backup-*.tar.gz .
```

### Restore Research Data

```bash
# Copy backup to container
docker cp backup-20260129.tar.gz researcher-agent:/research/

# Extract
docker exec researcher-agent tar xzf /research/backup-20260129.tar.gz -C /
```

## Troubleshooting

### Container won't start

```bash
# Check logs
docker logs researcher-agent

# Verify environment
docker run researcher-agent:latest env | grep -E "AI_AGENT|GITHUB"

# Test image
docker run -it researcher-agent:latest init-research
```

### Out of memory

```bash
# Increase memory
docker run -it --memory=8g researcher-agent:latest

# Or adjust token limits
ralph-loop --token-limit=100000 "prompt"
```

### Network connectivity issues

```bash
# Test connectivity
docker exec researcher-agent curl -I https://api.github.com

# Check DNS
docker exec researcher-agent nslookup api.github.com
```

### Performance issues

```bash
# Check resource usage
docker stats researcher-agent

# Reduce token limit for faster iteration
ralph-loop --token-limit=50000 "prompt"
```

## Security Hardening

### Image Scanning

```bash
# Scan with Trivy
trivy image researcher-agent:latest

# Scan with Docker Scout (if available)
docker scout cves researcher-agent:latest
```

### Secret Management

Use Docker Secrets (Swarm) or Kubernetes Secrets instead of .env:

```bash
# Kubernetes
kubectl create secret generic researcher-secrets \
  --from-literal=github-token=ghp_xxx \
  --from-literal=atlassian-token=xxx
```

### Registry Security

Push to private registry:

```bash
docker tag researcher-agent:latest myregistry.azurecr.io/researcher-agent:latest
docker push myregistry.azurecr.io/researcher-agent:latest
```

## Cleanup

```bash
# Stop and remove container
docker stop researcher-agent && docker rm researcher-agent

# Remove image
docker rmi researcher-agent:latest

# Cleanup unused resources
docker system prune -a
```

## Support

For deployment issues, check:
1. Docker daemon running: `docker ps`
2. Environment variables: `docker run researcher-agent:latest env`
3. Image built correctly: `docker images`
4. Logs for errors: `docker logs --tail=100`

---

**Version:** 1.0
**Last Updated:** January 2026
