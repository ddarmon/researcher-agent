# Architecture Documentation

Detailed technical architecture and design decisions for the Research Agent.

## System Overview

```
┌────────────────────────────────────────────────────────┐
│           Docker Container Environment                 │
│           (Ubuntu + Python 3.12 + Node.js)             │
├────────────────────────────────────────────────────────┤
│                                                        │
│  ┌──────────────────────────────────────────────┐    │
│  │     Ralph Loop Orchestrator (Python)         │    │
│  │  ┌────────────────────────────────────────┐  │    │
│  │  │ Iteration Management                   │  │    │
│  │  │ - Load context from history            │  │    │
│  │  │ - Execute AI agent                     │  │    │
│  │  │ - Track token usage                    │  │    │
│  │  │ - Commit to git                        │  │    │
│  │  │ - Check completion                     │  │    │
│  │  └────────────────────────────────────────┘  │    │
│  └──────────────────────────────────────────────┘    │
│                        ↓                              │
│  ┌──────────────────────────────────────────────┐    │
│  │    Agent Abstraction Layer (Python)          │    │
│  │  ┌──────────────────┐  ┌──────────────────┐ │    │
│  │  │ Cursor Backend   │  │ Copilot Backend  │ │    │
│  │  │ (cursor-agent)   │  │ (gh copilot)     │ │    │
│  │  └──────────────────┘  └──────────────────┘ │    │
│  │  Token counting, error handling, output     │    │
│  │  parsing, completion status tracking        │    │
│  └──────────────────────────────────────────────┘    │
│                        ↓                              │
│  ┌──────────────────────────────────────────────┐    │
│  │    Data Source Plugins (JSON Registry)       │    │
│  │  ┌──────────────────┐  ┌──────────────────┐ │    │
│  │  │ Atlassian MCP    │  │ GitHub CLI       │ │    │
│  │  │ (npx mcp-remote) │  │ (gh api)         │ │    │
│  │  └──────────────────┘  └──────────────────┘ │    │
│  │  Extensible: Add new plugins by creating     │    │
│  │  JSON config in /research/datasources/       │    │
│  └──────────────────────────────────────────────┘    │
│                        ↓                              │
│  ┌──────────────────────────────────────────────┐    │
│  │    Persistent Storage Layer                  │    │
│  │  ┌──────────────────┐  ┌──────────────────┐ │    │
│  │  │ Git Repository   │  │ State Files      │ │    │
│  │  │ (.git/)          │  │ (JSON/JSONL)     │ │    │
│  │  │ - Iteration hist │  │ - progress.json  │ │    │
│  │  │ - Git commits    │  │ - history.jsonl  │ │    │
│  │  └──────────────────┘  └──────────────────┘ │    │
│  └──────────────────────────────────────────────┘    │
│                        ↓                              │
│  ┌──────────────────────────────────────────────┐    │
│  │    Report Generation (Jinja2 Templates)      │    │
│  │  ├─ Markdown reports                         │    │
│  │  └─ JSON exports                             │    │
│  └──────────────────────────────────────────────┘    │
│                                                        │
└────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Ralph Loop Orchestrator (`scripts/ralph-loop`)

**Language:** Python 3.12
**Purpose:** Main research coordination engine

**Responsibilities:**
- Manage iteration loops (default max: 10)
- Load/persist research state
- Invoke AI agents via abstraction layer
- Track token usage and warn/rotate on limits
- Commit iteration results to git
- Check completion criteria
- Generate final reports

**Key Classes:**
- `RalphLoop` - Main orchestrator class
- `ResearchState` - State file management
- `GitPersistence` - Git commit operations

**Token Management:**
```
Iteration 1-9: Normal operation, track tokens
Iteration 10 (token >= 70k): Log warning
Iteration N (token >= 80k):
  1. Summarize findings → context_summary.json
  2. Commit current state
  3. Continue with summary context
```

**Completion Logic:**
```
Research completes when:
  1. iteration >= max_iterations, OR
  2. (iteration >= 3 AND findings >= 5)

This balances thoroughness with efficiency.
```

### 2. Agent Abstraction Layer (`scripts/agent-wrapper.py`)

**Language:** Python 3.12
**Pattern:** Abstract Factory with Strategy pattern

**Architecture:**
```python
AgentBackend (ABC)
├─ CursorBackend
│  ├─ execute() -> AgentResponse
│  └─ estimate_tokens()
└─ CopilotBackend
   ├─ execute() -> AgentResponse
   └─ estimate_tokens()

AgentWrapper
└─ _create_backend() -> AgentBackend
└─ execute() -> AgentResponse
```

**Features:**
- Unified interface for multiple AI agents
- Token counting: ~4 chars per token (Claude model rate)
- Timeout handling: 300 second limit per execution
- JSON output mode for programmatic access
- Error propagation with detailed messages

**Response Structure:**
```json
{
  "output": "Agent response text",
  "token_count": 12345,
  "completion_status": "complete|partial|error",
  "error_message": "Error details if status=error"
}
```

### 3. Data Source Plugin Architecture

**Format:** JSON-based configuration registry
**Location:** `/research/datasources/`

**Plugin Schema:**
```json
{
  "name": "plugin-name",
  "type": "mcp-remote|mcp-local|cli",
  "description": "Human-readable description",
  "config": {
    "command": "executable name or URL",
    "args": ["array", "of", "arguments"],
    "auth": {
      "type": "token|oauth",
      "env_var": "ENV_VARIABLE_NAME"
    }
  },
  "tools": [
    {
      "name": "tool_name",
      "description": "What it does",
      "params": {
        "param1": "description"
      }
    }
  ],
  "capabilities": ["capability1", "capability2"]
}
```

**Current Plugins:**

**Atlassian (MCP Remote)**
- Access: Jira, Confluence, Compass
- Protocol: JSON-RPC via npx mcp-remote
- Auth: OAuth 2.1 token
- Rate Limit: 300 req/min

**GitHub (CLI)**
- Access: Repositories, issues, PRs, code
- Protocol: GitHub CLI with GraphQL API
- Auth: Fine-grained PAT (read-only)
- Rate Limit: 5000 req/hour (REST), point-based (GraphQL)

**Extensibility:**
Add new plugins without modifying code:
1. Create `datasources/plugin-name.json`
2. Set env vars at runtime
3. Agents automatically discover and use

### 4. State Management

**State Directory:** `/research/state/`

**Files:**

**progress.json**
```json
{
  "iteration": 5,
  "total_tokens": 45000,
  "status": "in_progress",
  "start_time": "2026-01-29T14:30:00.000Z",
  "end_time": null,
  "findings": [
    "Finding 1 extracted from iteration output",
    "Finding 2 extracted from iteration output"
  ]
}
```

**history.jsonl** (Line-delimited JSON)
```jsonl
{"iteration": 1, "timestamp": "...", "prompt": "...", "response_length": 2500, "token_count": 600}
{"iteration": 2, "timestamp": "...", "prompt": "...", "response_length": 3000, "token_count": 750}
```

**context_summary.json** (On context rotation)
```json
{
  "iteration_range": "1-10",
  "key_findings": ["Finding 1", "Finding 2"],
  "total_tokens": 80000
}
```

**Git Integration:**
- Each iteration committed: `git commit -m "Iteration N: ..."`
- Full history available: `git log --oneline`
- Rollback capable: `git checkout commit-hash`

### 5. Report Generation

**Engine:** Jinja2 template rendering
**Location:** `/research/templates/`
**Formats:** Markdown, JSON

**Markdown Template Flow:**
```
research-report.md.j2
├─ Metadata (generated timestamp)
├─ Research objective summary
├─ Key findings (bulleted)
├─ Data sources queried
├─ Statistics table
├─ Iteration summary table
├─ Detailed iteration logs
├─ Context rotation summary (if applicable)
└─ Recommendations
```

**JSON Template Flow:**
```
research-export.json.j2
├─ metadata
│  ├─ report_type
│  ├─ generated_at
│  └─ version
├─ research_session
│  ├─ status
│  ├─ timestamps
│  ├─ iteration counts
│  └─ token usage
├─ findings (array)
├─ iteration_history (array)
├─ context_summary (if applicable)
└─ summary (statistics)
```

## Key Design Decisions

### 1. Python for Ralph Loop
**Decision:** Use Python, not bash or Go
**Rationale:**
- JSON handling and state management
- GitPython for robust git operations
- Jinja2 for template rendering
- Token counting accuracy
- Better error handling and debugging
- Cross-platform compatibility

### 2. Agent Abstraction Layer
**Decision:** Create factory-pattern abstraction
**Rationale:**
- Easy to add new AI agents without modifying ralph-loop
- Unified token counting across agents
- Consistent error handling
- Simple CLI interface for testing

### 3. JSON-based Plugin Registry
**Decision:** Configuration over code for data sources
**Rationale:**
- Add new sources without rebuilding image
- Non-technical users can configure
- Versioning and documentation in same file
- Self-documenting tool definitions

### 4. Git for Persistence
**Decision:** Use git instead of database
**Rationale:**
- Container-native (no external DB needed)
- Immutable iteration history
- Built-in versioning and diffs
- Easy debugging: `git log`, `git show`
- Familiar to developers
- Portable: export entire history in single commit

### 5. Token Rotation Strategy
**Decision:** Summarize and reset context at 80k tokens
**Rationale:**
- Claude model practical context window (~100k)
- Preserve key findings when rotating
- Automatic continuation without user intervention
- Warning at 70k gives visibility

### 6. MCP for Atlassian Integration
**Decision:** Use npx mcp-remote for Atlassian
**Rationale:**
- Official Atlassian integration point
- OAuth 2.1 security
- Single auth token works for Jira/Confluence/Compass
- Standardized tool interface
- Future-proof as MCP becomes standard

### 7. Fine-grained GitHub PAT
**Decision:** Use fine-grained tokens with read-only scopes
**Rationale:**
- Principle of least privilege
- Can expire or revoke without affecting other systems
- No write access even if compromised
- Org-specific access control
- Audit trail in GitHub

### 8. Jinja2 for Templates
**Decision:** Use Jinja2 instead of mustache or handlebars
**Rationale:**
- Powerful template logic (filters, macros)
- Python ecosystem (tight integration)
- Mature and well-documented
- Easy to extend with custom filters
- Good error messages

## Data Flow

### Research Iteration Cycle

```
1. Load State
   ↓
   Load progress.json, history.jsonl, git log
   ↓
2. Build Context
   ↓
   Summarize previous iterations, last findings
   ↓
3. Execute Iteration
   ↓
   ralph-loop → agent-wrapper → CursorBackend/CopilotBackend
   ↓
   AI Agent Response (with token count)
   ↓
4. Extract Findings
   ↓
   Parse response for bullet points and numbered items
   ↓
5. Update State
   ↓
   Write to progress.json
   Append to history.jsonl
   ↓
6. Persist to Git
   ↓
   git add state/
   git commit -m "Iteration N: ..."
   ↓
7. Check Completion
   ↓
   iteration >= max_iterations OR
   (iteration >= 3 AND findings >= 5)
   ↓
8. Either continue or generate report
```

### Token Tracking Flow

```
Iteration Start
↓
Check total_tokens
↓
├─ < 70k: Normal (print token count)
├─ >= 70k: Warning (⚠️  Token warning)
└─ >= 80k: Rotate (summarize & reset)
  ├─ Extract key findings
  ├─ Save to context_summary.json
  ├─ Include summary in next iteration prompt
  └─ Continue research with fresh context
```

## Security Architecture

### Authentication Layers

```
Container Runtime (Non-root user: researcher)
↓
Agent Execution (subprocess with env vars)
├─ Cursor: CURSOR_API_KEY passed only at execution
├─ Copilot: GITHUB_TOKEN passed only at execution
└─ Atlassian: ATLASSIAN_OAUTH_TOKEN via MCP config
↓
Data Source Access
├─ Atlassian MCP: OAuth 2.1 authorization code flow
├─ GitHub CLI: Fine-grained PAT with read-only scopes
└─ No credentials persisted on disk
```

### Privilege Boundaries

```
Host System
  ↓ (Docker volume mount)
Container Filesystem
  ├─ /research/          (Container working dir)
  ├─ /usr/local/bin/     (System binaries, read-only)
  └─ /usr/local/lib/     (Libraries, read-only)

Container Process (researcher user, UID 1000)
  ├─ Read: All mounted volumes, system binaries
  ├─ Write: /research/state/, /research/reports/
  └─ Execute: scripts/, git, npm, python
```

## Scaling Considerations

### Single Iteration Scaling

For very large research prompts:
- Chunk prompts into multiple smaller iterations
- Use context rotation to manage token usage
- Increase token limits with `--token-limit=150000`

### Parallel Research

Run multiple independent containers:
```bash
for i in {1..4}; do
  docker run -d \
    -e RESEARCH_PROMPT="prompt-$i" \
    researcher-agent:latest &
done
```

### Kubernetes Scaling

Deploy as Job or StatefulSet:
```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: research-job-1
spec:
  template:
    spec:
      containers:
      - name: researcher
        image: researcher-agent:latest
        command: ["ralph-loop", "research prompt"]
```

## Error Handling Strategy

### Agent Failures

```
Agent Execution Error
├─ Timeout (300s): Log warning, mark iteration as failed
├─ Return code != 0: Log stderr, mark iteration as failed
├─ JSON parse error: Log error, mark iteration as failed
└─ Network error: Retry logic (not yet implemented)

Failed iterations:
- Don't increment total_tokens
- Don't commit to git
- Log to history with error status
- Continue to next iteration
```

### Data Source Failures

```
Data Source Unavailable
├─ Jira: Agent continues without Jira data
├─ GitHub: Agent continues without GitHub data
└─ Both unavailable: Warn user, continue with what's available

Graceful degradation: Partial results better than complete failure
```

### State Corruption

```
Recovery Strategy
├─ Keep git history (immutable)
├─ Reload from last known good state
├─ Reset progress.json to last good iteration
└─ Document recovery action in git log
```

## Performance Characteristics

### Time Complexity

- **Per iteration:** O(response_length) for token counting
- **Report generation:** O(history_size) to read state files
- **Completion check:** O(1) - simple numeric comparisons

### Space Complexity

- **State files:** O(iterations × avg_output_size)
- **Git history:** O(iterations × state_size)
- **Reports:** O(history_size) - regenerated each time

### Network I/O

- **Atlassian MCP:** 1 request per tool invocation (~300 tokens → 300 chars → 1 request)
- **GitHub CLI:** 1-3 requests per query (depends on query complexity)
- **AI Agent:** 1 API call per iteration

### Memory Usage

- **Container baseline:** ~500MB (Python + Node.js)
- **Per iteration:** ~100MB for agent response processing
- **Total:** Keep under 4GB with token limits

## Testing Strategy

### Unit Tests (Not yet implemented)

```python
# test_agent_wrapper.py
def test_cursor_token_counting():
    # 100 char string = ~25 tokens
    pass

def test_copilot_response_parsing():
    # Verify JSON output parsing
    pass

# test_ralph_loop.py
def test_completion_criteria():
    # 3 iterations, 5 findings = complete
    pass
```

### Integration Tests

```bash
# Start container, verify init-research passes
docker run researcher-agent:latest init-research

# Run minimal ralph-loop (2 iterations)
docker run researcher-agent:latest \
  ralph-loop --max-iterations=2 "test prompt"

# Verify outputs exist
docker exec researcher-agent test -f /research/reports/*.md
```

### Manual Testing

```bash
# Interactive shell
docker run -it researcher-agent:latest

# Verify tools
init-research
which ralph-loop
which research-export

# Test with minimal prompt
ralph-loop --max-iterations=1 "test"
```

## Monitoring and Observability

### Logs

**Container logs:**
```bash
docker logs researcher-agent
```

**Application logs:**
- Ralph loop prints to stdout
- Errors to stderr
- No separate log files (use docker logging)

### Metrics

**Accessible via state files:**
```bash
# Token usage
jq '.total_tokens' /research/state/progress.json

# Iteration count
jq '.iteration' /research/state/progress.json

# Findings count
jq '.findings | length' /research/state/progress.json

# Total research time
jq -r '.end_time - .start_time' /research/state/progress.json
```

### Health Checks

```bash
# Basic health
init-research

# Agent availability
curl https://api.github.com/rate_limit \
  -H "Authorization: token $GITHUB_TOKEN"

# Git repo health
git fsck --full
```

## Future Architecture Improvements

1. **Real-time progress monitoring** - WebSocket connection to status endpoint
2. **Parallel iteration execution** - Thread-based or async execution
3. **Custom completion criteria** - Pluggable completion logic
4. **Database persistence** - PostgreSQL for better queryability
5. **Embedding-based deduplication** - Use vector DB for finding similarity
6. **LLM-based summary generation** - Smarter summaries during context rotation
7. **Distributed Ralph Loop** - Multiple nodes coordinating research

---

**Version:** 1.0
**Last Updated:** January 2026
**Maintainer:** R&D Infrastructure Team
