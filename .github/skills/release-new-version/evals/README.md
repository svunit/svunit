# Release skill checkpoint evals

Run from the repository root with an authenticated Copilot CLI and Python 3:

```bash
python3 .github/skills/release-new-version/evals/run.py
```

Each case starts a separate, tool-free Copilot session in a temporary directory.
The runner supplies the skill text and a fictional release checkpoint, then
prints the response and assertions for manual pass/fail grading. Require concrete
evidence in the response for each pass. CLI calls may consume premium requests.

To compare a previous skill version, save its `SKILL.md` outside the repository
and run the same command with `--skill /path/to/old/SKILL.md`. Compare each
response against the same assertions.

These are simulations: they evaluate checkpoint responses, not skill discovery,
actual Git or GitHub operations, or full multi-turn execution. They do not merge,
tag, publish, or access the real release repository.
