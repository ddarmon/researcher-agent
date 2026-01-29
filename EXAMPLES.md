# Research Agent Examples

Practical examples for common research scenarios.

## Example 1: Authentication Pattern Analysis

**Objective:** Analyze authentication patterns across Jira tickets and GitHub code to identify security improvements.

### Setup

```bash
cp .env.example .env
# Edit .env with your Atlassian and GitHub credentials
vim .env
```

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --agent=copilot \
      --max-iterations=15 \
      'Find all Jira tickets related to authentication and authorization from the last 6 months. \
       Cross-reference with GitHub repositories to identify code patterns, security concerns, and \
       recent improvements. Focus on OAuth2, JWT, SAML, and API key management strategies.'
  "
```

### Output

Reports generated in `./reports/`:
- `research-20260129-143022.md` - Markdown report with findings
- `research-20260129-143022.json` - Structured JSON export

### Expected Findings

- Authentication frameworks used (e.g., Spring Security, OAuth2 libraries)
- Common security patterns and anti-patterns
- Recent PRs and tickets addressing auth issues
- Recommendations for standardization

---

## Example 2: API Integration Assessment

**Objective:** Evaluate API integration practices and identify improvement opportunities.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=20 \
      'Research our organization API integrations. Search Jira for API-related tickets. \
       Find GitHub repositories with API clients and review their implementation patterns. \
       Look for REST, GraphQL, gRPC, and webhook implementations. \
       Identify common libraries and frameworks used. \
       Flag any deprecated or vulnerable patterns in use.'
  "
```

### Output

- API framework inventory
- Integration patterns and best practices
- Security and performance findings
- Dependency analysis
- Upgrade recommendations

---

## Example 3: Documentation Assessment

**Objective:** Evaluate and improve internal documentation coverage.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --agent=copilot \
      --max-iterations=12 \
      'Analyze our organization documentation. Search Confluence for all spaces and pages. \
       Check GitHub repositories for README.md files and API documentation. \
       Find gaps in documentation by identifying recent code changes without corresponding \
       documentation updates. Identify outdated documentation references.'
  "
```

### Expected Findings

- Documentation gaps and coverage analysis
- Outdated or inaccurate documentation
- Missing API documentation
- Best practices not yet documented
- Recommended documentation structure improvements

---

## Example 4: Technology Stack Audit

**Objective:** Comprehensive audit of technology choices and dependencies.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=25 \
      'Perform a comprehensive technology stack audit. \
       Search for all package.json, requirements.txt, pom.xml, build.gradle files. \
       Identify all frameworks, libraries, and tools in use. \
       Find which technologies are most used and which are underutilized. \
       Identify outdated versions and security vulnerabilities. \
       Find conflicting or duplicate dependencies across projects.'
  "
```

### Output

- Technology inventory across organization
- Version analysis and upgrade paths
- Security vulnerability report
- Consolidation opportunities
- Standardization recommendations

---

## Example 5: Code Quality and Standards Review

**Objective:** Evaluate code quality metrics and identify standardization opportunities.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --agent=cursor \
      --max-iterations=18 \
      'Review code quality standards across our codebase. \
       Search for linting configs (eslintrc, pylintrc, checkstyle). \
       Find testing frameworks and coverage tools in use. \
       Identify code review standards and PR approval processes in Jira. \
       Find performance optimization opportunities. \
       Look for code duplication and refactoring candidates.'
  "
```

### Expected Findings

- Code quality tooling inventory
- Testing coverage and strategies
- Style guide compliance
- Performance bottleneck identification
- Refactoring priorities

---

## Example 6: Infrastructure and DevOps Assessment

**Objective:** Analyze infrastructure practices and deployment patterns.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=20 \
      'Analyze infrastructure and DevOps practices. \
       Search for Dockerfiles, Kubernetes manifests, Terraform files, CloudFormation templates. \
       Find CI/CD pipeline configurations (GitHub Actions, Jenkins). \
       Identify monitoring and logging infrastructure. \
       Look for infrastructure-as-code compliance and standardization gaps. \
       Find security hardening opportunities (e.g., secrets management).'
  "
```

### Output

- Infrastructure tooling inventory
- CI/CD pipeline analysis
- Deployment pattern standardization
- Security hardening recommendations
- Cost optimization opportunities

---

## Example 7: Competitive Technology Research

**Objective:** Research how competitors implement similar features.

### Execute

```bash
# Note: This example uses public GitHub repositories
docker run -it \
  -e AI_AGENT=copilot \
  -e GITHUB_TOKEN=$GITHUB_TOKEN \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=15 \
      'Research real-time collaboration features in open-source projects. \
       Search public GitHub repositories for WebSocket implementations, \
       operational transformation patterns, CRDTs, and conflict resolution strategies. \
       Identify popular libraries and frameworks used for this functionality. \
       Find best practices and common pitfalls from implementation examples.'
  "
```

### Output

- Technology comparison matrix
- Implementation pattern analysis
- Best practices from competitors
- Recommended frameworks and libraries
- Architecture recommendations

---

## Example 8: Security Audit and Compliance

**Objective:** Security-focused research for compliance requirements.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=20 \
      'Perform security and compliance audit. \
       Search Jira for security-related tickets and incidents. \
       Find security policies and standards documentation in Confluence. \
       Search code for sensitive data handling patterns. \
       Identify dependency vulnerabilities and patching status. \
       Find authentication and authorization implementations. \
       Check for encryption, secrets management, and audit logging practices.'
  "
```

### Expected Findings

- Security incident history
- Vulnerability landscape
- Compliance gaps
- Data handling practices
- Authentication/authorization strength
- Secrets management assessment

---

## Example 9: Custom Data Source Integration

**Objective:** Research with additional data sources beyond Atlassian and GitHub.

### Setup with Slack

```bash
# Create custom datasource config
mkdir -p custom-datasources
cat > custom-datasources/slack.json << 'EOF'
{
  "name": "slack",
  "type": "mcp-local",
  "description": "Slack workspace discussion archive",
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
EOF
```

### Execute

```bash
docker run -it \
  --env-file .env \
  -e SLACK_BOT_TOKEN=$SLACK_BOT_TOKEN \
  -v $(pwd)/custom-datasources:/research/datasources/custom \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --max-iterations=12 \
      'Research team discussion around API design decisions. \
       Search Slack for discussions about REST vs GraphQL API design. \
       Cross-reference with Jira tickets for implementation decisions. \
       Find GitHub PRs implementing these decisions. \
       Identify consensus patterns and decision-making process.'
  "
```

---

## Example 10: Rapid Prototype Assessment

**Objective:** Quick evaluation of technology suitability for new projects.

### Execute

```bash
docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "
    init-research
    ralph-loop \
      --agent=copilot \
      --max-iterations=8 \
      --token-limit=50000 \
      'Quickly assess suitability of React with TypeScript for our next project. \
       Find examples in our codebase of React implementations. \
       Research TypeScript best practices used in our existing projects. \
       Identify potential challenges and successful patterns from our team experiences.'
  "
```

---

## Batch Processing Multiple Requests

### Research Queue Script

```bash
#!/bin/bash
# batch-research.sh

RESEARCH_PROMPTS=(
  "Analyze authentication patterns"
  "Assess API integration practices"
  "Evaluate documentation coverage"
)

docker build -t researcher-agent:latest .

for prompt in "${RESEARCH_PROMPTS[@]}"; do
  echo "Starting research: $prompt"
  docker run -d \
    --name "research-$(date +%s)" \
    --env-file .env \
    -v $(pwd)/reports:/research/reports \
    researcher-agent:latest \
    -c "init-research && ralph-loop '$prompt'"
done

echo "Research tasks queued"
```

---

## Performance Comparison

Compare different agents:

```bash
# Test with Copilot
time docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "ralph-loop --agent=copilot --max-iterations=5 'Test prompt'"

# Test with Cursor
time docker run -it \
  --env-file .env \
  -v $(pwd)/reports:/research/reports \
  researcher-agent:latest \
  -c "ralph-loop --agent=cursor --max-iterations=5 'Test prompt'"
```

## Customization Tips

### Adjust Completion Criteria

Modify ralph-loop in scripts/:

```python
def _check_completion(self, iteration: int) -> bool:
    """Custom completion logic."""
    # Complete after 5+ findings and 3+ iterations
    if iteration >= 3 and len(self.progress["findings"]) >= 5:
        return True
    return iteration >= self.max_iterations
```

### Add Custom Report Template

Create `templates/custom-report.md.j2`:

```jinja2
# Custom Research Report

## Executive Summary
[Your custom format]

## Key Findings
{% for finding in state.progress.findings %}
- {{ finding }}
{% endfor %}
```

Use with:
```bash
research-export --template=custom-report.md.j2
```

### Filter Data Sources

Restrict research to specific sources:

```bash
# Only search GitHub, not Atlassian
export DISABLED_DATASOURCES=atlassian
ralph-loop "Your prompt"
```

---

## Troubleshooting Examples

### Example: "Token limit reached too quickly"

Adjust limits:
```bash
ralph-loop \
  --token-warning=100000 \
  --token-limit=150000 \
  --max-iterations=25 \
  "Your prompt"
```

### Example: "Data source not accessible"

Verify connectivity:
```bash
docker run -it --env-file .env researcher-agent:latest init-research
```

### Example: "Report not generated"

Manually generate:
```bash
docker exec researcher-agent research-export --format=markdown
```

---

## Next Steps

After completing research:

1. **Review Reports** - Examine markdown and JSON outputs
2. **Extract Findings** - Create action items from findings
3. **Plan Implementation** - Develop execution strategy
4. **Track Decisions** - Document decisions made based on research
5. **Archive Results** - Backup research state and reports

---

**Version:** 1.0
**Last Updated:** January 2026
