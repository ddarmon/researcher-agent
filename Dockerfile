FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js (for npm/npx)
RUN curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && \
    apt-get install -y nodejs && \
    npm install -g npm@latest

# Install GitHub CLI
RUN curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | gpg --dearmor -o /usr/share/keyrings/githubcli-archive-keyring.gpg && \
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | \
    tee /etc/apt/sources.list.d/github-cli.sources > /dev/null && \
    apt-get update && apt-get install -y gh && \
    rm -rf /var/lib/apt/lists/*

# Install GitHub Copilot CLI
RUN npm install -g @github/copilot

# Install Cursor CLI (if available)
RUN npm install -g cursor-agent || echo "Cursor CLI not available in npm, will install manually if needed"

# Install Python dependencies
RUN pip install --no-cache-dir \
    jinja2==3.1.2 \
    gitpython==3.1.37 \
    pyyaml==6.0.1 \
    python-dotenv==1.0.0

# Create non-root user
RUN useradd -m -s /bin/bash researcher

# Set working directory
WORKDIR /research

# Copy scripts, templates, and config files
COPY scripts/ /research/scripts/
COPY templates/ /research/templates/
COPY datasources/ /research/datasources/
COPY .mcp/ /research/.mcp/

# Initialize git repository
RUN git init && \
    git config user.email "researcher@agent.local" && \
    git config user.name "Research Agent"

# Set permissions
RUN chown -R researcher:researcher /research && \
    chmod +x /research/scripts/ralph-loop \
    /research/scripts/research-export \
    /research/scripts/init-research

# Switch to non-root user
USER researcher

# Set entrypoint to bash for interactive shell
ENTRYPOINT ["/bin/bash"]
