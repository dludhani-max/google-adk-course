# Contributing

Thanks for helping improve this Google ADK learning repo! Fixes, clearer explanations,
and new mini-projects that teach one ADK concept are all welcome.

## Setup

```bash
git clone https://github.com/dludhani-max/google-adk-course.git
cd google-adk-course
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp google_agent/.env.example google_agent/.env   # repeat for the agents you run
adk web
```

See the [README](README.md#4-setting-up-google-adk) for the full setup.

## Adding a new agent

Each project teaches **one** concept and follows the same layout:

```
my_agent/
├── __init__.py       # from . import agent
├── agent.py          # defines root_agent
└── .env.example      # every key the agent needs, with placeholder values
```

Checklist:

- [ ] Run it with `adk web` (or `python run_agent.py` for script demos).
- [ ] Add a `.env.example`; never commit a real `.env`.
- [ ] Pin any new third-party package in [`requirements.txt`](requirements.txt).
- [ ] Add a row to the README's [project index](README.md#12-project-index), and a
      short explanation in the matching concept section if it teaches something new.
- [ ] Keep it small and readable: this repo is for learning, so clarity beats features.

## Rules

- **No secrets.** No API keys, tokens, GCP project IDs, or Memory Bank IDs in code;
  read them from `.env`. Local databases (`*.db`, `.adk/`) stay git-ignored.
- **Don't break existing demos.** If you change shared files (`requirements.txt`,
  the README), check that the affected agents still run.
- **Explain the why.** Comments should say what an ADK concept is doing, not restate
  the code.

## Pull requests

1. Fork the repo and create a branch: `git checkout -b add-callback-demo`.
2. Make your change and run the agents it touches.
3. Open a PR describing which concept it teaches or what it fixes.

Found a bug or an unclear explanation? [Open an issue](https://github.com/dludhani-max/google-adk-course/issues).

By contributing, you agree your contributions are licensed under the [MIT License](LICENSE).
