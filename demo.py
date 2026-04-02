#!/usr/bin/env python3
"""
Interactive demo of AgentCore Shell (InvokeAgentRuntimeCommand).

Shows basic command execution, environment inspection, and error handling.

Usage:
    python demo.py
"""

from shell_client import AgentCoreShell


def main():
    shell = AgentCoreShell()

    print("=" * 60)
    print("  AgentCore Shell Demo — InvokeAgentRuntimeCommand")
    print("=" * 60)

    # ── 1. Environment inspection ──────────────────────────────
    print("\n📋 1. Inspecting the runtime environment\n")
    shell.run('/bin/bash -c "uname -a && whoami && pwd"')

    # ── 2. Check installed tools ───────────────────────────────
    print("\n🔧 2. Checking available tools\n")
    shell.run('/bin/bash -c "python3 --version; node --version; git --version"')

    # ── 3. File operations ─────────────────────────────────────
    print("\n📁 3. Writing and reading a file\n")
    shell.run('/bin/bash -c "echo \'hello from agentcore\' > /tmp/demo.txt && cat /tmp/demo.txt"')

    # ── 4. Handling a failing command ──────────────────────────
    print("\n❌ 4. Running a command that fails (non-zero exit code)\n")
    result = shell.run('/bin/bash -c "ls /nonexistent 2>&1"')
    print(f"   Success? {result.success}")

    # ── 5. Timeout demonstration ───────────────────────────────
    print("\n⏱  5. Command with a short timeout (will be killed)\n")
    result = shell.run('/bin/bash -c "sleep 30"', timeout=3)
    print(f"   Status: {result.status}")

    # ── 6. Multi-step pipeline ─────────────────────────────────
    print("\n🔗 6. Multi-step pipeline in a single command\n")
    shell.run(
        '/bin/bash -c "'
        "mkdir -p /tmp/demo-project && "
        "cd /tmp/demo-project && "
        "echo '{\"name\": \"demo\"}' > package.json && "
        "cat package.json"
        '"'
    )

    print("\n" + "=" * 60)
    print("  Demo complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
