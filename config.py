"""Configuration for AgentCore Shell demo."""

import os
import uuid

# Agent Runtime ARN — set via env var or replace the default
AGENT_ARN = os.environ.get(
    "AGENTCORE_AGENT_ARN",
    "arn:aws:bedrock-agentcore:us-east-1:632930644527:runtime/codespace_agent-6zfzhmBnqr",
)

REGION = os.environ.get("AGENTCORE_REGION", "us-east-1")

# Session IDs must be >= 33 characters. UUIDs (36 chars) work well.
DEFAULT_SESSION_ID = os.environ.get(
    "AGENTCORE_SESSION_ID", str(uuid.uuid4())
)
