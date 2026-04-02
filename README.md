# AgentCore Shell Demo

Demonstrates the `InvokeAgentRuntimeCommand` API from Amazon Bedrock AgentCore Runtime.
This API lets you execute shell commands inside a running AgentCore Runtime session
and stream the output back over HTTP/2.

## What This Demo Shows

- **Basic command execution** with streaming output
- **Coding agent workflow**: agent reasons → commands validate → deterministic git ops
- **Error handling** and timeout management
- **Environment inspection** and dependency installation

## Prerequisites

- Python 3.9+
- `boto3` with AgentCore support
- `bedrock-agentcore:InvokeAgentRuntimeCommand` IAM permission
- A deployed AgentCore Runtime agent (agents created after March 17, 2026 support this automatically)

## Setup

```bash
pip install -r requirements.txt
```

## Configuration

Set these environment variables (or edit `config.py`):

```bash
export AGENTCORE_AGENT_ARN="arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/my-agent"
export AGENTCORE_REGION="us-west-2"
```

## Usage

### Interactive Shell

Run commands on the AgentCore runtime interactively:

```bash
python interactive.py
python interactive.py --session-id "my-session-id-at-least-33-characters"
python interactive.py --timeout 120
```

This gives you an `agentcore$` prompt. Type any shell command and it runs on the runtime:

```
agentcore$ uname -a
▶ Running: /bin/bash -c "uname -a"
Linux localhost 6.1.158 ... aarch64 GNU/Linux
✓ exit=0 (COMPLETED)

agentcore$ python3 --version
▶ Running: /bin/bash -c "python3 --version"
Python 3.12.12
✓ exit=0 (COMPLETED)
```

Change the command timeout inline:

```
agentcore$ !timeout 300
   Timeout set to 300s
```

Type `exit` or press Ctrl+C to quit.

### File Transfer

Upload and download files between your local machine and the runtime:

```bash
# Upload a local file
python file_transfer.py upload ./myfile.py /tmp/myfile.py

# Download a file from the runtime
python file_transfer.py download /etc/os-release ./os-release.txt

# List a remote directory
python file_transfer.py ls /tmp
```

### Scripted Demos

```bash
# Run the automated demo (env inspection, file ops, error handling, timeouts)
python demo.py

# Run the coding agent workflow example
python coding_workflow.py
```

### Session Sharing

All scripts share the same session ID by default (set in `config.py`), so they see the same filesystem. To use a different session:

```bash
export AGENTCORE_SESSION_ID="my-custom-session-id-at-least-33chars"
```

## Reference

- [Execute shell commands in AgentCore Runtime sessions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-execute-command.html)
