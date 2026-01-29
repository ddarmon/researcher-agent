# Research Agent - Docker-based R&D Environment

A production-ready Docker container providing an interactive research environment with integrated AI coding assistants (Cursor CLI or GitHub Copilot) and access to internal data sources (Atlassian, GitHub, and extensible MCP servers).

## Features

- **Dual AI Agent Support** - Choose between Cursor CLI or GitHub Copilot
- **Ralph Loop Orchestrator** - Autonomous multi-iteration research with state persistence
- **Data Source Integration** - Access to Atlassian (Jira, Confluence, Compass) and GitHub with extensible MCP plugin architecture
- **Token Tracking** - Automatic token usage monitoring and context rotation
- **Report Generation** - Markdown and JSON export with Jinja2 template support
- **Git-based Persistence** - All research iterations tracked in git history
- **Non-root Execution** - Runs as unprivileged user for security

## Quick Start

### 1. Setup

Clone the repository and prepare environment:

```bash
cd researcher-agent
cp .env.example .env
# Edit .env with your credentials
```

### 2. Build Docker Image

```bash
docker build -t researcher-agent:latest .
```

### 3. Interactive Session

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest
```

Inside the container, initialize and start researching:

```bash
init-research  # Verify environment
ralph-loop "Your research question here"
```

### 4. Autonomous Research

Run Ralph Loop with custom parameters:

```bash
ralph-loop \
  --agent=copilot \
  --max-iterations=20 \
  "Analyze authentication patterns in our Jira tickets from the last 6 months"
```

## Architecture

### Core Components

```
┌─────────────────────────────────────────────────┐
│ Docker Container (Ubuntu + Python 3.12 + Node)  │
├─────────────────────────────────────────────────┤
│  Ralph Loop Orchestrator                        │
│  ├─ Iteration Management                        │
│  ├─ State Persistence (Git)                     │
│  └─ Token Tracking & Rotation                   │
├─────────────────────────────────────────────────┤
│  AI Agent Abstraction Layer                     │
│  ├─ Cursor Backend                              │
│  └─ Copilot Backend                             │
├─────────────────────────────────────────────────┤
│  Data Source Plugins                            │
│  ├─ Atlassian MCP Server                        │
│  ├─ GitHub CLI                                  │
│  └─ Extensible Registry                         │
├─────────────────────────────────────────────────┤
│  Report Generation                              │
│  ├─ Markdown Templates                          │
│  └─ JSON Export                                 │
└─────────────────────────────────────────────────┘
```

## Environment Variables

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| `AI_AGENT` | AI agent to use | `cursor` or `copilot` |
| `GITHUB_TOKEN` | GitHub PAT (read-only) | `ghp_xxxxx` |
| `GITHUB_ORG` | Organization name | `my-org` |

### Agent-specific

| Variable | Required When | Description |
|----------|---------------|-------------|
| `CURSOR_API_KEY` | `AI_AGENT=cursor` | Cursor CLI API key |
| `ATLASSIAN_OAUTH_TOKEN` | Using Atlassian data | Atlassian OAuth token |

### Optional

| Variable | Default | Description |
|----------|---------|-------------|
| `RALPH_MAX_ITERATIONS` | 10 | Maximum research iterations |
| `RALPH_TOKEN_WARNING` | 70000 | Token usage warning threshold |
| `RALPH_TOKEN_LIMIT` | 80000 | Context rotation threshold |

## Usage Examples

### Interactive Research Session

```bash
docker run -it \
  -e AI_AGENT=copilot \
  -e GITHUB_TOKEN=$GITHUB_TOKEN \
  -e GITHUB_ORG=myorg \
  researcher-agent:latest
```

Inside container:
```bash
init-research
ralph-loop "Find all recent authentication-related tickets in Jira"
```

### Automated Research with Output Mounting

```bash
docker run \
  -e AI_AGENT=copilot \
  -e GITHUB_TOKEN=$GITHUB_TOKEN \
  -e GITHUB_ORG=myorg \
  -e ATLASSIAN_OAUTH_TOKEN=$ATLASSIAN_TOKEN \
  -v $(pwd)/research-output:/research/reports \
  researcher-agent:latest \
  -c "ralph-loop --max-iterations=15 'Analyze our API authentication patterns'"
```

### Custom Agent and Iterations

```bash
docker run -it \
  -e AI_AGENT=cursor \
  -e CURSOR_API_KEY=$CURSOR_KEY \
  -e GITHUB_TOKEN=$GITHUB_TOKEN \
  -e GITHUB_ORG=myorg \
  researcher-agent:latest \
  -c "ralph-loop --agent=cursor --max-iterations=20 'Research prompt'"
```

## Commands

### ralph-loop

Orchestrate iterative research:

```bash
ralph-loop [OPTIONS] "research prompt"

Options:
  --agent AGENT              AI agent: cursor or copilot (default: copilot)
  --max-iterations N         Maximum iterations (default: 10)
  --token-warning N          Token warning threshold (default: 70000)
  --token-limit N            Context rotation limit (default: 80000)
```

### init-research

Validate environment and check dependencies:

```bash
init-research
```

Verifies:
- Environment variables
- AI agent availability
- Directory structure
- Data source configurations
- Python dependencies

### research-export

Generate reports from research state:

```bash
research-export [OPTIONS]

Options:
  --format FORMAT            markdown, json, or both (default: markdown)
  --output FILE              Output file path (auto-generated if not provided)
  --template FILE            Custom Jinja2 template
  --state-dir DIR            State directory (default: /research/state)
```

### agent-wrapper.py

Direct AI agent interface (used internally by ralph-loop):

```bash
python3 /research/scripts/agent-wrapper.py [OPTIONS] "prompt"

Options:
  --context TEXT             Context to include before prompt
  --agent AGENT              AI agent (cursor or copilot)
  --output-json              Output JSON response
```

## Research Workflow

### Phase 1: Research Initialization
1. Container starts with bash shell
2. User runs `init-research` to validate environment
3. Ralph Loop reads initial research prompt

### Phase 2: Iterative Research
For each iteration:
1. Load context from git history and state files
2. Execute AI agent with research prompt
3. Track token usage
4. Persist results to git and state files
5. Check completion criteria

### Phase 3: Context Rotation (if needed)
When token limit approached:
1. Summarize findings
2. Save summary to context_summary.json
3. Reset context with summary context
4. Continue research

### Phase 4: Report Generation
On completion:
1. Read git history and state files
2. Render Jinja2 templates
3. Export markdown and/or JSON reports
4. Save to /research/reports/

## Data Sources

### Atlassian Integration

Access Jira, Confluence, and Compass:

```bash
ralph-loop "Search Jira for authentication-related tickets from last 6 months"
```

Available tools:
- `search_jira` - JQL-based issue search
- `get_issue_details` - Detailed issue information
- `read_confluence` - Read documentation
- `query_compass` - Component search

### GitHub Integration

Access repositories, issues, and code:

```bash
ralph-loop "Find authentication-related PRs and code in our organization"
```

Available tools:
- `list_repos` - List organization repositories
- `list_issues` - Search issues
- `list_prs` - Search pull requests
- `search_code` - Code search across org
- `api_query` - GraphQL API access

## Adding Custom Data Sources

### Example: Slack Integration

1. Create `/research/datasources/slack.json`:

```json
{
  "name": "slack",
  "type": "mcp-local",
  "description": "Slack workspace search",
  "config": {
    "command": "npx",
    "args": ["@slack/mcp-server"],
    "auth": {
      "type": "token",
      "env_var": "SLACK_BOT_TOKEN"
    }
  },
  "tools": [
    {
      "name": "search_messages",
      "description": "Search Slack messages"
    }
  ]
}
```

2. Run with Slack token:

```bash
docker run -it \
  -e AI_AGENT=copilot \
  -e GITHUB_TOKEN=$GITHUB_TOKEN \
  -e SLACK_BOT_TOKEN=$SLACK_TOKEN \
  researcher-agent:latest \
  -c "ralph-loop 'Search Slack for authentication discussions'"
```

See `datasources/README.md` for complete plugin documentation.

## State Management

Research state is tracked in `/research/state/`:

- **progress.json** - Current research progress and findings
- **history.jsonl** - Line-delimited JSON of all iterations
- **context_summary.json** - Summary created on context rotation

All changes are committed to git:

```bash
git log  # View iteration history
git show ITERATION_HASH  # View specific iteration details
```

## Reports

Generated reports are saved to `/research/reports/`:

```bash
research-export --format=markdown  # Generate markdown report
research-export --format=json      # Generate JSON report
research-export --format=both      # Both formats
```

Reports include:
- Research objective summary
- Key findings (extracted and deduplicated)
- Iteration statistics
- Data sources accessed
- Token usage breakdown
- Recommendations for follow-up

## Security Considerations

1. **Non-root Execution** - Container runs as `researcher` user
2. **Read-only Access** - GitHub PAT scoped to read-only operations
3. **Token Security** - Credentials via environment variables only, never in image
4. **OAuth Authentication** - Atlassian uses OAuth 2.1
5. **Container Isolation** - Research data persists locally, not in image

### Creating Secure Credentials

**GitHub Token:**
1. Go to https://github.com/settings/tokens?type=beta
2. Create fine-grained token with:
   - Permissions: `repo:read`, `org:read`, `metadata:read`
   - Resources: Select your organization
3. Copy token to `.env`

**Cursor API Key:**
1. Get from https://cursor.com/settings
2. Add to `.env`

**Atlassian OAuth Token:**
1. Go to https://developer.atlassian.com/apps
2. Create OAuth 2.1 application
3. Generate authorization code flow token
4. Add to `.env`

## Troubleshooting

### Agent Not Found
```bash
# Verify agent is installed
docker run researcher-agent:latest -c "gh copilot --version"
docker run researcher-agent:latest -c "cursor-agent --version"
```

### Token Limit Reached Too Quickly
Adjust token limits:
```bash
ralph-loop --token-limit=100000 --token-warning=80000 "prompt"
```

### Data Source Not Accessible
1. Run `init-research` to verify configuration
2. Check environment variables: `docker run ... -e VAR=value`
3. Verify token credentials have required permissions

### Report Not Generated
```bash
# Manually generate report
docker run -it researcher-agent:latest \
  -c "research-export --format=markdown --output=/research/reports/manual.md"
```

## Development

### Building with Debug Output

```bash
docker build --build-arg DEBUG=1 -t researcher-agent:dev .
```

### Testing Locally

```bash
# Without Docker (requires dependencies)
python3 scripts/agent-wrapper.py "test prompt" --agent=copilot
python3 scripts/ralph-loop "test prompt" --max-iterations=2
python3 scripts/research-export --format=markdown
```

### Running Tests

```bash
docker run researcher-agent:latest -c "python3 -m pytest tests/ -v"
```

## Architecture Decisions

### Why Python for Ralph Loop?
- Better state management with JSON
- Easier template rendering with Jinja2
- Git integration via GitPython
- Token counting accuracy

### Why Agent Abstraction Layer?
- Easy to add new AI backends
- Consistent interface for Cursor/Copilot
- Unified token counting
- Error handling across agents

### Why Git for Persistence?
- Immutable iteration history
- Built-in versioning and diffs
- Container-native (no external database)
- Easy debugging and auditing

### Why MCP for Atlassian?
- Official Atlassian integration
- OAuth 2.1 security
- Standardized tool interface
- Extensible for future services

## Future Enhancements

Potential additions:
- [ ] Slack MCP integration
- [ ] Notion API integration
- [ ] Custom embedding models for semantic search
- [ ] Parallel iteration execution
- [ ] Web UI for monitoring progress
- [ ] Integration with data warehouses
- [ ] Custom RAG for internal documents
- [ ] Automated finding deduplication

## Contributing

To contribute improvements:

1. Create a feature branch
2. Test Docker build and basic workflows
3. Submit PR with description of changes
4. Ensure backward compatibility

## License

Proprietary - For authorized use only

## Support

For issues or questions:
1. Check `init-research` output
2. Review logs in `/research/state/history.jsonl`
3. Consult `datasources/README.md` for data source issues
4. Contact your R&D infrastructure team

## Quick Reference

| Task | Command |
|------|---------|
| Build image | `docker build -t researcher-agent .` |
| Start session | `docker run -it --env-file .env researcher-agent` |
| Initialize | `init-research` |
| Research | `ralph-loop "question"` |
| Generate report | `research-export --format=markdown` |
| View history | `git log` |
| Check state | `cat /research/state/progress.json` |
| List findings | `jq '.findings' /research/state/progress.json` |

---

**Version:** 1.0
**Last Updated:** January 2026
**Maintainer:** R&D Infrastructure Team
