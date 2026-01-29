# Data Source Plugins

This directory contains data source configurations for the Research Agent. Each JSON file defines a data source that can be accessed by the AI agents during research.

## Current Data Sources

### Atlassian (atlassian.json)
- **Type:** MCP Remote Server
- **Services:** Jira, Confluence, Compass
- **Authentication:** OAuth 2.1
- **Environment Variable:** `ATLASSIAN_OAUTH_TOKEN`
- **Tools:**
  - `search_jira` - Search Jira issues using JQL
  - `read_confluence` - Read Confluence pages
  - `query_compass` - Query Compass components
  - `get_issue_details` - Get detailed issue information

### GitHub (github.json)
- **Type:** CLI (GitHub CLI)
- **Services:** Repositories, Issues, Pull Requests, Code Search
- **Authentication:** Fine-grained Personal Access Token
- **Environment Variable:** `GITHUB_TOKEN`
- **Scope:** Read-only
- **Tools:**
  - `list_repos` - List repositories
  - `list_issues` - Search issues
  - `list_prs` - List pull requests
  - `api_query` - Run GraphQL queries
  - `search_code` - Search code
  - `get_repo_details` - Get repository details

## Creating New Data Sources

To add a new data source:

1. Create a new JSON file in this directory (e.g., `slack.json`)
2. Define the plugin structure:

```json
{
  "name": "slack",
  "type": "mcp-local",
  "description": "Slack workspace archive search",
  "version": "1.0",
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
      "description": "Search Slack messages",
      "params": {
        "query": "Search query",
        "channel": "Channel name (optional)"
      }
    }
  ],
  "capabilities": ["message_search", "channel_list"]
}
```

3. Set environment variables at runtime:
```bash
docker run -e SLACK_BOT_TOKEN=$SLACK_BOT_TOKEN ...
```

## Plugin Schema

Each plugin JSON file should follow this structure:

- **name** (string, required) - Plugin identifier
- **type** (string, required) - Plugin type: `mcp-remote`, `mcp-local`, or `cli`
- **description** (string, required) - Human-readable description
- **version** (string) - Plugin version
- **config** (object, required) - Configuration object
  - **command** (string) - Command to execute or URL for remote servers
  - **args** (array) - Command arguments
  - **auth** (object) - Authentication details
    - **type** (string) - Auth type: `token`, `oauth`, etc.
    - **env_var** (string) - Environment variable containing credentials
- **tools** (array) - Available tools provided by this plugin
- **capabilities** (array) - Capability tags
- **rate_limit** (object, optional) - Rate limit configuration

## Using Data Sources in Research

The AI agents automatically discover and use available data sources. You can reference them in your research prompts:

```bash
ralph-loop "Search our Jira tickets for authentication patterns using the atlassian data source"
```

## Best Practices

1. **Minimal Permissions** - Use read-only access whenever possible
2. **Environment Variables** - Never hardcode credentials in JSON files
3. **Error Handling** - Provide fallback behavior if a data source is unavailable
4. **Rate Limiting** - Respect API rate limits to avoid throttling
5. **Documentation** - Keep descriptions and tool definitions clear

## Troubleshooting

### Data Source Not Found
Ensure the JSON file is in this directory and follows the correct format.

### Authentication Failed
Check that required environment variables are set and contain valid credentials.

### Tool Execution Failed
Verify the command/tool exists and is properly configured for your system.
