#!/usr/bin/env python3
"""
Interactive AgentCore Shell — type commands, run them on AgentCore Runtime.

Usage:
    python interactive.py
    python interactive.py --timeout 120
    python interactive.py --session-id <existing-session-uuid>
"""

import argparse
import sys

from shell_client import AgentCoreShell


def main():
    parser = argparse.ArgumentParser(description="Interactive AgentCore Shell")
    parser.add_argument("--timeout", type=int, default=60, help="Default command timeout in seconds")
    parser.add_argument("--session-id", type=str, default=None, help="Reuse an existing AgentCore runtime session ID")
    args = parser.parse_args()

    kwargs = {"session_id": args.session_id} if args.session_id else {}
    shell = AgentCoreShell(**kwargs)
    print(f"🐚 AgentCore Shell — session {shell.session_id[:8]}...")
    print(f"   Runtime: {shell.agent_arn.split('/')[-1]}")
    print(f"   Timeout: {args.timeout}s (override per-command with !timeout <secs>)")
    print("   Type 'exit' or Ctrl+C to quit.\n")

    timeout = args.timeout

    while True:
        try:
            cmd = input("agentcore$ ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not cmd:
            continue
        if cmd.lower() in ("exit", "quit"):
            print("Bye.")
            break

        # Allow changing timeout inline: !timeout 300
        if cmd.startswith("!timeout "):
            try:
                timeout = int(cmd.split()[1])
                print(f"   Timeout set to {timeout}s")
            except ValueError:
                print("   Usage: !timeout <seconds>")
            continue

        result = shell.run(f'/bin/bash -c "{cmd}"', timeout=timeout)
        print()


if __name__ == "__main__":
    main()
