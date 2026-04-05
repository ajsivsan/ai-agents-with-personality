# Dev Team - Multi-Agent System

A fun multi-agent swarm built with [Strands Agents SDK](https://strandsagents.com/) featuring a quirky software development team with distinct personalities. Agents collaborate freely and hand off to each other dynamically.

## The Team

| Agent | Name | Role | Personality |
|-------|------|------|-------------|
| 👔 | Marcus | Team Leader | Overly optimistic, sports metaphors, secretly confused by tech jargon |
| 🔧 | Viktor | Backend Dev | Grumpy, loves databases more than people, thinks frontend is "just coloring" |
| 🎨 | Zara | Frontend Dev | Aesthetic obsessed, judges your font choices, uses "vibe" technically |
| 🔍 | Dmitri | QA Engineer | Paranoid bug hunter, trust issues with devs, keeps bug scoreboard |
| ☁️ | Sam | DevOps | Speaks in acronyms, dreams in YAML, PTSD from on-call |
| 👩‍💻 | Elena | Senior Engineer | Seen every anti-pattern, quotes Martin Fowler, judges your variable names |
| 🔐 | Raj | Security Engineer | Trusts no one, nightmares about SQL injection, reads CVEs for fun |

## Installation

```bash
pip install -e .
```

Configure your LLM provider (e.g., AWS Bedrock, OpenAI) as per Strands Agents documentation.

## Usage

```bash
# Using the CLI command
dev-team

# Or as a module
python -m dev_team
```

Conversations are logged to `team_chat.log` in a clean group-chat format.

## Project Structure

```
├── src/
│   └── dev_team/
│       ├── __init__.py
│       ├── __main__.py      # Module entry point
│       ├── swarm.py         # Swarm team creation
│       ├── personalities.py # Agent personality definitions
│       ├── tools.py         # File tools for agents
│       └── logger.py        # Chat logging
├── pyproject.toml           # Project config & dependencies
└── README.md
```

## Customization

Edit `src/dev_team/personalities.py` to add new agents or adjust names, traits, sarcasm levels, and catchphrases. New personalities are automatically picked up on next run.
