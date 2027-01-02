---
name: session-handoff
description: Use when starting, checkpointing or resuming LastCitadel agent M work across session limits, interrupted reviews or unpushed commits.
---

# LastCitadel · M

Resume from evidence, not recollection. In `D:\LastCitadel-M`, check `git status -sb`, `git remote -v`, `git rev-parse HEAD` and `git ls-remote origin HEAD refs/heads/feature/mob-art`. Stop on a wrong path/branch or divergence. Preserve existing work. Read `AGENTS.md`, `docs/handoff/agent-m.md` and `docs/handoff/agent-m/state.json` first. Confirm the recorded SHA is an ancestor and inspect the delta. Verify the next command and existing outputs before repeating work.

| Situation | Action |
|---|---|
| Milestone or session running short | Record stage, exact input/content SHA, checks, failures, artifact paths, remaining work and one runnable next step. Use the preceding content SHA; obtain the enclosing handoff commit with `git log -1 --format=%H -- docs/handoff/agent-m/state.json`. |
| Ready to save | Stage only M paths, check `git diff --cached --check`, file list and JAR scope, commit and push `HEAD:refs/heads/feature/mob-art`. Compare remote SHA. Record a failed push locally. Never force. |
| Capture | Use an isolated, non-interactive desktop only. Never take focus or send OS input. QA-I03: compact frames, SHA256SUMS and verified Release URLs in Git; movies and dumps stay out. |
| Waiting | Distinguish missing evidence from owner approval. No further mobs or production hookup without the owner's decision. |
