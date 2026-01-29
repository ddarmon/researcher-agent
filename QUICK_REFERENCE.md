# Quick Reference Card

Essential commands and configurations at a glance.

## Setup (5 minutes)

```bash
# 1. Prepare environment
cp .env.example .env
vim .env  # Add your credentials

# 2. Build image
docker build -t researcher-agent:latest .

# 3. Verify
docker run researcher-agent:latest init-research
```

## Basic Usage

### Interactive Session
```bash
docker run -it --env-file .env researcher-agent:latest
init-research
ralph-loop "Your research question"
```

### Autonomous Batch
```bash
docker run --env-file .env researcher-agent:latest \
  -c "ralph-loop --max-iterations=15 'research prompt'"
```

### Mount Reports
```bash
docker run -it --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest
```

## Core Commands

| Command | Purpose |
|---------|---------|
| `init-research` | Validate environment |
| `ralph-loop PROMPT` | Start research |
| `research-export` | Generate reports |
| `git log` | View iteration history |

## Environment Variables

| Variable | Required | Example |
|----------|----------|---------|
| `AI_AGENT` | ✓ | `copilot` or `cursor` |
| `GITHUB_TOKEN` | ✓ | `ghp_xxxx...` |
| `GITHUB_ORG` | ✓ | `my-organization` |
| `ATLASSIAN_OAUTH_TOKEN` | - | `xxx.xxxxxx.xxxx` |
| `CURSOR_API_KEY` | If `AI_AGENT=cursor` | `cur_xxx...` |

## Ralph Loop Options

```bash
ralph-loop [OPTIONS] "prompt"

--agent AGENT              cursor or copilot (default: copilot)
--max-iterations N         Max iterations (default: 10)
--token-warning N          Warning threshold (default: 70000)
--token-limit N            Rotation threshold (default: 80000)
```

## Report Generation

```bash
# Markdown
research-export --format=markdown --output=report.md

# JSON
research-export --format=json --output=report.json

# Both
research-export --format=both
```

## File Locations

| File | Purpose |
|------|---------|
| `/research/state/progress.json` | Current progress |
| `/research/state/history.jsonl` | Iteration logs |
| `/research/reports/*.md` | Markdown reports |
| `/research/reports/*.json` | JSON exports |
| `/research/.git/` | Git history |

## Docker Compose

```bash
# Start
docker-compose up -d

# Run command
docker-compose exec researcher-agent ralph-loop "prompt"

# Logs
docker-compose logs -f

# Stop
docker-compose down
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Agent not found | `docker run researcher-agent:latest init-research` |
| Token limit hit | `ralph-loop --token-limit=150000 "prompt"` |
| No reports | Check git: `git log --oneline` |
| Permission denied | Make scripts executable: `chmod +x scripts/*` |
| Out of memory | Increase docker memory: `docker run --memory=8g` |

## Example Research Prompts

```bash
# Authentication patterns
ralph-loop "Find all authentication-related tickets and code patterns"

# API assessment
ralph-loop "Analyze API integration practices across our projects"

# Documentation gaps
ralph-loop "Identify documentation gaps and outdated content"

# Technology audit
ralph-loop "Audit all technologies and dependencies in use"

# Security review
ralph-loop "Review security practices and identify vulnerabilities"
```

## View Research Results

```bash
# Check progress
cat /research/state/progress.json | jq

# List findings
jq '.findings' /research/state/progress.json

# View iterations
cat /research/state/history.jsonl | jq -r '.iteration'

# Check token usage
jq '.total_tokens' /research/state/progress.json

# View git history
git log --oneline
git show COMMIT_HASH
```

## Docker Compose Examples

```bash
# Interactive research
docker-compose run --rm researcher-agent

# Background research
docker-compose run -d researcher-agent \
  -c "ralph-loop 'prompt'"

# Mount custom datasources
docker-compose run --rm -v ./custom-sources:/research/datasources/custom researcher-agent
```

## Add Data Sources

1. Create `datasources/plugin.json`:
```json
{
  "name": "plugin",
  "type": "cli",
  "config": {"command": "tool"},
  "tools": [{"name": "tool1", "description": "..."}]
}
```

2. Set env var: `-e TOOL_TOKEN=$TOOL_TOKEN`

3. Run: `ralph-loop "Your prompt mentioning the tool"`

## Performance Tips

```bash
# Faster research (fewer iterations)
ralph-loop --max-iterations=5 "prompt"

# Deeper research (more tokens)
ralph-loop --token-limit=150000 --max-iterations=30 "prompt"

# Use specific agent
ralph-loop --agent=cursor "prompt"

# Check resource usage
docker stats researcher-agent
```

## Security Checklist

- ✓ Use fine-grained GitHub token
- ✓ Set read-only permissions
- ✓ Store `.env` in `.gitignore`
- ✓ Don't commit credentials
- ✓ Rotate tokens regularly
- ✓ Monitor container logs
- ✓ Verify non-root execution

## Common Workflows

### Quick Assessment (10 minutes)
```bash
ralph-loop --max-iterations=5 "quick question"
research-export --format=markdown
```

### Comprehensive Analysis (1+ hour)
```bash
ralph-loop --max-iterations=30 --token-limit=150000 "detailed prompt"
research-export --format=both
```

### Batch Research (background)
```bash
for prompt in "prompt1" "prompt2" "prompt3"; do
  docker run -d --env-file .env \
    -v $(pwd)/reports:/research/reports \
    researcher-agent:latest \
    -c "ralph-loop '$prompt'"
done
```

### Team Collaboration
```bash
# Export reports to shared location
docker run --env-file .env \
  -v /shared/reports:/research/reports \
  researcher-agent:latest \
  -c "ralph-loop 'prompt'"
```

## Emergency Commands

```bash
# View container logs
docker logs researcher-agent

# Execute command in running container
docker exec researcher-agent cat /research/state/progress.json

# Stop running research
docker stop researcher-agent

# Remove container (keep volumes)
docker rm researcher-agent

# Force cleanup
docker system prune -a
```

## Links

- Full documentation: See `README.md`
- Deployment guide: See `DEPLOYMENT.md`
- Usage examples: See `EXAMPLES.md`
- Architecture details: See `ARCHITECTURE.md`
- Implementation notes: See `IMPLEMENTATION_SUMMARY.md`

---

**Pro Tip:** Bookmark this file for quick command reference while researching!

**Last Updated:** January 2026
