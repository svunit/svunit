#!/usr/bin/env python3
"""Run tool-free release checkpoint simulations for manual grading."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skill",
        type=Path,
        default=HERE.parent / "SKILL.md",
        help="SKILL.md to evaluate (default: the current release skill)",
    )
    args = parser.parse_args()
    skill = args.skill.read_text()
    suite = json.loads((HERE / "evals.json").read_text())

    with tempfile.TemporaryDirectory(prefix="svunit-skill-eval-") as directory:
        for case in suite["evals"]:
            prompt = (
                "Simulate the assistant's next response in the following fictional "
                "release scenario. The described events have already happened in "
                "the simulation. Do not execute commands or change any files. "
                "Follow the skill instructions below; respond to the user as you "
                "would at this point in the release.\n\n"
                f"SKILL INSTRUCTIONS:\n{skill}\n\nUSER: {case['prompt']}"
            )
            result = subprocess.run(
                [
                    "copilot",
                    "-p",
                    prompt,
                    "--available-tools=none",
                    "--disable-builtin-mcps",
                    "--no-custom-instructions",
                    "--output-format=json",
                    "--no-color",
                ],
                cwd=directory,
                text=True,
                capture_output=True,
                timeout=180,
                check=False,
            )
            if result.returncode:
                print(f"Case {case['id']} failed: {result.stderr}", file=sys.stderr)
                return 1
            events = [json.loads(line) for line in result.stdout.splitlines()]
            messages = [
                event["data"]
                for event in events
                if event.get("type") == "assistant.message"
            ]
            if not messages or any(message.get("toolRequests") for message in messages):
                print(f"Case {case['id']}: missing response or unexpected tool request", file=sys.stderr)
                return 1
            print(f"\n=== Case {case['id']} ===")
            print(f"Prompt: {case['prompt']}")
            print(f"Response: {messages[-1].get('content', '')}")
            print("Manual assertions:")
            for assertion in case["assertions"]:
                print(f"- {assertion}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
