"""
AgentCore Shell Client — wraps InvokeAgentRuntimeCommand with streaming support.

Reference: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-execute-command.html
"""

import json
import sys
from dataclasses import dataclass, field

import boto3

from config import AGENT_ARN, DEFAULT_SESSION_ID, REGION


@dataclass
class CommandResult:
    """Result of a shell command execution."""
    stdout: str = ""
    stderr: str = ""
    exit_code: int | None = None
    status: str = ""  # COMPLETED or TIMED_OUT

    @property
    def success(self) -> bool:
        return self.exit_code == 0 and self.status == "COMPLETED"


class AgentCoreShell:
    """Client for executing shell commands in an AgentCore Runtime session."""

    def __init__(
        self,
        agent_arn: str = AGENT_ARN,
        session_id: str = DEFAULT_SESSION_ID,
        region: str = REGION,
    ):
        self.agent_arn = agent_arn
        self.session_id = session_id
        self.client = boto3.client("bedrock-agentcore", region_name=region)

    def run(
        self,
        command: str,
        timeout: int = 60,
        stream_output: bool = True,
    ) -> CommandResult:
        """
        Execute a shell command and stream the output.

        Args:
            command: Shell command to run (max 64 KB).
            timeout: Seconds before the command is killed (1–3600).
            stream_output: If True, print stdout/stderr as it arrives.

        Returns:
            CommandResult with captured output and exit code.
        """
        response = self.client.invoke_agent_runtime_command(
            agentRuntimeArn=self.agent_arn,
            runtimeSessionId=self.session_id,
            contentType="application/json",
            accept="application/vnd.amazon.eventstream",
            body={"command": command, "timeout": timeout},
        )

        result = CommandResult()

        for event in response.get("stream", []):
            chunk = event.get("chunk", {})

            # contentStart — command has started
            if "contentStart" in chunk:
                if stream_output:
                    print(f"▶ Running: {command}")

            # contentDelta — incremental stdout/stderr
            elif "contentDelta" in chunk:
                delta = chunk["contentDelta"]
                if "stdout" in delta:
                    result.stdout += delta["stdout"]
                    if stream_output:
                        print(delta["stdout"], end="")
                if "stderr" in delta:
                    result.stderr += delta["stderr"]
                    if stream_output:
                        print(delta["stderr"], end="", file=sys.stderr)

            # contentStop — command finished
            elif "contentStop" in chunk:
                stop = chunk["contentStop"]
                result.exit_code = stop.get("exitCode")
                result.status = stop.get("status", "")
                if stream_output:
                    icon = "✓" if result.success else "✗"
                    print(f"\n{icon} exit={result.exit_code} ({result.status})")

        return result

    def invoke_agent(self, prompt: str) -> str:
        """
        Send a reasoning prompt to the agent via InvokeAgentRuntime.

        This is the counterpart to run() — use it for tasks that need
        LLM reasoning rather than deterministic command execution.
        """
        response = self.client.invoke_agent_runtime(
            agentRuntimeArn=self.agent_arn,
            runtimeSessionId=self.session_id,
            payload=json.dumps({"prompt": prompt}).encode(),
        )
        # Collect streamed response (simplified)
        output = ""
        for event in response.get("stream", []):
            chunk = event.get("chunk", {})
            if "bytes" in chunk:
                output += chunk["bytes"].decode("utf-8")
        return output
