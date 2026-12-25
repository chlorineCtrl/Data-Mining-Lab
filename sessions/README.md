# Session / chat history

This folder stores the OpenCode sessions from preparing for CSE 906 Midterm 2.

## Readable transcripts (`transcripts/`)

| File | Session | Content |
|---|---|---|
| `01_getting_started.md` | `ses_d56ba7fe4ffeV15EQd2ioQWWYL` | Initial read-only inspection of the workspace |
| `02_agent_md_exercise_setup.md` | `ses_d568e6a09ffeeyWp6kgp150PRw` | Reading `AGENT.md`, planning the practice setup |
| `03_midterm_2_apriori_prep.md` | `ses_d51eab59bffed4tuPD8F1bDUtI` | Main session: venv, Apriori + FP-Growth walkthroughs, exam notes, hooks file, USB kit, git push |

Only visible user and assistant messages are included. Internal reasoning, tool calls, and system notices are omitted.

## Raw exports (`raw/`)

Full OpenCode session exports as JSON (including tool calls and internal reasoning). They can be re-imported on another machine with the OpenCode CLI:

```bash
opencode session import sessions/raw/<session-id>.json
```
