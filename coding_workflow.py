#!/usr/bin/env python3
"""
Coding agent workflow using AgentCore Shell.

Demonstrates the recommended pattern:
  - InvokeAgentRuntime  → reasoning (analyze code, write fixes)
  - InvokeAgentRuntimeCommand → deterministic ops (test, lint, git)

Reference: https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-execute-command.html

Usage:
    python coding_workflow.py
"""

import sys

from shell_client import AgentCoreShell


def coding_workflow(shell: AgentCoreShell, task: str = "JIRA-1234"):
    """
    End-to-end coding agent workflow:
      1. Agent analyzes the issue and writes a fix (reasoning)
      2. Run tests deterministically (command)
      3. Run linter (command)
      4. If everything passes, commit and push (command)
    """
    print(f"🚀 Starting coding workflow for {task}\n")

    # ── Step 1: Ask the agent to reason and write code ─────────
    print("🧠 Step 1: Invoking agent to analyze and implement fix...")
    try:
        agent_response = shell.invoke_agent(
            f"Read {task} and implement the fix in /workspace. "
            "Write clean, tested code and explain your changes."
        )
        print(f"   Agent response: {agent_response[:200]}...")
    except Exception as e:
        print(f"   (Agent invocation skipped in demo: {e})")

    # ── Step 2: Install dependencies ───────────────────────────
    print("\n📦 Step 2: Installing dependencies...")
    result = shell.run(
        '/bin/bash -c "cd /workspace && npm install 2>&1"',
        timeout=120,
    )
    if not result.success:
        print("   ⚠ Dependency install failed, continuing anyway for demo...")

    # ── Step 3: Run tests ──────────────────────────────────────
    print("\n🧪 Step 3: Running test suite...")
    test_result = shell.run(
        '/bin/bash -c "cd /workspace && npm test 2>&1"',
        timeout=300,
    )

    if not test_result.success:
        print("\n🔄 Tests failed — feeding errors back to agent for retry...")
        try:
            shell.invoke_agent(
                f"The tests failed with this output:\n{test_result.stderr or test_result.stdout}\n"
                "Please fix the issues and try again."
            )
        except Exception:
            pass
        # In a real workflow you'd loop: agent fixes → re-run tests
        print("   (In production, you'd loop until tests pass or max retries)")
        return False

    # ── Step 4: Lint ───────────────────────────────────────────
    print("\n🔍 Step 4: Running linter...")
    lint_result = shell.run(
        '/bin/bash -c "cd /workspace && npx eslint src/ --format json 2>&1"',
        timeout=60,
    )
    if not lint_result.success:
        print("   ⚠ Lint issues found — agent could auto-fix these")

    # ── Step 5: Git operations ─────────────────────────────────
    print("\n📝 Step 5: Committing and pushing changes...")
    branch = f"fix/{task.lower()}"

    shell.run(f'/bin/bash -c "cd /workspace && git checkout -b {branch}"')
    shell.run('/bin/bash -c "cd /workspace && git add -A"')
    shell.run(
        f'/bin/bash -c "cd /workspace && git commit -m \'Fix {task}\'"'
    )
    shell.run(
        f'/bin/bash -c "cd /workspace && git push origin {branch}"'
    )

    print(f"\n✅ Workflow complete — branch '{branch}' pushed.")
    return True


def main():
    shell = AgentCoreShell()

    print("=" * 60)
    print("  AgentCore Coding Workflow Demo")
    print("=" * 60)

    task = sys.argv[1] if len(sys.argv) > 1 else "JIRA-1234"
    success = coding_workflow(shell, task)

    print("\n" + "=" * 60)
    status = "SUCCESS" if success else "NEEDS RETRY"
    print(f"  Result: {status}")
    print("=" * 60)


if __name__ == "__main__":
    main()
