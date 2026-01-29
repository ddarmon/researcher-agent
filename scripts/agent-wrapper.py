#!/usr/bin/env python3
"""
Agent abstraction layer providing unified interface for Cursor CLI and GitHub Copilot.
Supports both agents and handles token counting, output parsing, and completion status.
"""

import os
import sys
import json
import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Tuple
import re


@dataclass
class AgentResponse:
    """Response from AI agent execution."""
    output: str
    token_count: int
    completion_status: str  # "complete", "partial", "error"
    error_message: Optional[str] = None


class AgentBackend(ABC):
    """Abstract base class for AI agent implementations."""

    @abstractmethod
    def execute(self, prompt: str, context: Optional[str] = None) -> AgentResponse:
        """Execute research prompt with optional context."""
        pass

    @abstractmethod
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text."""
        pass


class CursorBackend(AgentBackend):
    """Cursor CLI backend implementation."""

    def __init__(self):
        self.api_key = os.getenv("CURSOR_API_KEY")
        if not self.api_key:
            raise ValueError("CURSOR_API_KEY environment variable not set")

    def execute(self, prompt: str, context: Optional[str] = None) -> AgentResponse:
        """Execute research prompt using Cursor CLI."""
        try:
            # Build command with context if provided
            full_prompt = prompt
            if context:
                full_prompt = f"{context}\n\n{prompt}"

            # Execute cursor-agent command
            # Note: Actual cursor CLI integration depends on available CLI
            result = subprocess.run(
                ["cursor-agent", "research"],
                input=full_prompt,
                capture_output=True,
                text=True,
                timeout=300,
                env={**os.environ, "CURSOR_API_KEY": self.api_key}
            )

            if result.returncode != 0:
                return AgentResponse(
                    output="",
                    token_count=0,
                    completion_status="error",
                    error_message=result.stderr or "Cursor execution failed"
                )

            output = result.stdout
            token_count = self.estimate_tokens(output)

            return AgentResponse(
                output=output,
                token_count=token_count,
                completion_status="complete"
            )

        except subprocess.TimeoutExpired:
            return AgentResponse(
                output="",
                token_count=0,
                completion_status="error",
                error_message="Cursor execution timeout"
            )
        except Exception as e:
            return AgentResponse(
                output="",
                token_count=0,
                completion_status="error",
                error_message=str(e)
            )

    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens using simple heuristic: ~4 chars per token."""
        # Claude models use approximately 1 token per 4 characters
        return len(text) // 4


class CopilotBackend(AgentBackend):
    """GitHub Copilot CLI backend implementation."""

    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN")
        if not self.github_token:
            raise ValueError("GITHUB_TOKEN environment variable not set")

    def execute(self, prompt: str, context: Optional[str] = None) -> AgentResponse:
        """Execute research prompt using GitHub Copilot CLI."""
        try:
            # Build command with context if provided
            full_prompt = prompt
            if context:
                full_prompt = f"{context}\n\n{prompt}"

            # Execute gh copilot command
            result = subprocess.run(
                ["gh", "copilot", "explain", full_prompt],
                capture_output=True,
                text=True,
                timeout=300,
                env={**os.environ, "GITHUB_TOKEN": self.github_token}
            )

            if result.returncode != 0:
                return AgentResponse(
                    output="",
                    token_count=0,
                    completion_status="error",
                    error_message=result.stderr or "Copilot execution failed"
                )

            output = result.stdout
            token_count = self.estimate_tokens(output)

            return AgentResponse(
                output=output,
                token_count=token_count,
                completion_status="complete"
            )

        except subprocess.TimeoutExpired:
            return AgentResponse(
                output="",
                token_count=0,
                completion_status="error",
                error_message="Copilot execution timeout"
            )
        except Exception as e:
            return AgentResponse(
                output="",
                token_count=0,
                completion_status="error",
                error_message=str(e)
            )

    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens using simple heuristic: ~4 chars per token."""
        return len(text) // 4


class AgentWrapper:
    """Factory class for creating and managing AI agent instances."""

    def __init__(self):
        self.agent_type = os.getenv("AI_AGENT", "copilot").lower()
        self.backend = self._create_backend()

    def _create_backend(self) -> AgentBackend:
        """Create appropriate backend based on AI_AGENT environment variable."""
        if self.agent_type == "cursor":
            return CursorBackend()
        elif self.agent_type == "copilot":
            return CopilotBackend()
        else:
            raise ValueError(f"Unknown AI_AGENT: {self.agent_type}")

    def execute(self, prompt: str, context: Optional[str] = None) -> AgentResponse:
        """Execute research prompt with selected agent backend."""
        return self.backend.execute(prompt, context)

    def get_agent_type(self) -> str:
        """Return the active agent type."""
        return self.agent_type


def main():
    """CLI interface for agent wrapper."""
    import argparse

    parser = argparse.ArgumentParser(description="AI Agent Wrapper for Research")
    parser.add_argument("prompt", help="Research prompt to execute")
    parser.add_argument(
        "--context",
        help="Optional context to include before prompt"
    )
    parser.add_argument(
        "--agent",
        default=os.getenv("AI_AGENT", "copilot"),
        help="Agent to use: cursor or copilot"
    )
    parser.add_argument(
        "--output-json",
        action="store_true",
        help="Output response as JSON"
    )

    args = parser.parse_args()

    # Override agent if specified
    if args.agent != os.getenv("AI_AGENT", "copilot"):
        os.environ["AI_AGENT"] = args.agent

    try:
        wrapper = AgentWrapper()
        response = wrapper.execute(args.prompt, args.context)

        if args.output_json:
            output = {
                "agent": wrapper.get_agent_type(),
                "status": response.completion_status,
                "token_count": response.token_count,
                "output": response.output,
                "error": response.error_message
            }
            print(json.dumps(output, indent=2))
        else:
            if response.completion_status == "error":
                print(f"Error: {response.error_message}", file=sys.stderr)
                sys.exit(1)
            else:
                print(response.output)
                print(f"\n[Agent: {wrapper.get_agent_type()} | Tokens: {response.token_count}]")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
