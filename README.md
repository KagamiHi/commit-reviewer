# Commit Reviewer

AI assistant that helps developers understand the impact of their commits. Fetches the diff from a git provider, runs a two-stage analysis, and posts the result as a commit comment.

**Stage 1** — checks the commit message against your team's convention, suggests a fix if needed.
**Stage 2** — summarizes the commit and highlights which changes are critical (affect the whole stack) vs local (affect a single component).

The stack is detected automatically by fetching key project files (`pyproject.toml`, `package.json`, `Dockerfile`, etc.) from the repo.

## Run modes

The app is started with two positional arguments: `git_provider` and `ai_provider`.

| Git provider | AI provider | Command |
|---|---|---|
| GitLab | OpenAI | `uv run python run.py gitlab openai` |
| GitLab | Codex CLI | `uv run python run.py gitlab codex` |
| GitLab | Claude | `uv run python run.py gitlab claude` |
| GitHub | OpenAI | `uv run python run.py github openai` |
| GitHub | Codex CLI | `uv run python run.py github codex` |
| GitHub | Claude | `uv run python run.py github claude` |

## Configuration

Copy `.env.example` to `.env` and fill in the values:

```bash
cp .env.example .env
```

| Variable | Description |
|---|---|
| `API_KEY` | Secret key for authenticating API requests (`X-API-Key` header) |
| `GITLAB_TOKEN` | GitLab personal access token (required for `gitlab` mode) |
| `GITHUB_TOKEN` | GitHub personal access token (required for `github` mode) |
| `OPENAI_API_KEY` | OpenAI API key (required for `openai` and `codex` modes) |
| `ANTHROPIC_API_KEY` | Anthropic API key (required for `claude` mode) |

## Running locally

```bash
uv run python run.py gitlab openai
```

Health check:

```bash
curl http://localhost:5000/health
```

Trigger a review:

```bash
curl -X POST http://localhost:5000/review \
  -H "Content-Type: application/json" \
  -H "X-API-Key: <your-api-key>" \
  -d '{"project_id": "<id>", "commit_sha": "<sha>"}'
```

For GitLab `project_id` is a numeric project ID. For GitHub it is `owner/repo`.

## Deployment

Services are defined in `docker-compose.yaml`. Each service corresponds to a run mode.

Build and run a specific service:

```bash
docker compose build gitlab-openai
docker compose up -d gitlab-openai
```

Available services: `gitlab-openai`, `gitlab-codex`, `github-openai`, `github-codex`, `gitlab-claude`, `github-claude`.

## Customisation

### Commit message convention

Rules are defined in `reviewer_api/prompts/review.toml` under `[convention]`:

```toml
[convention]
rules = """
Conventional Commits: type(scope): description
Allowed types: feat, fix, chore, docs, refactor, test, style, perf
"""
```

Edit this section to match your team's standards — no code changes required.

### AI provider settings

Each provider has its own `config.toml` under `reviewer_api/ai/providers/<name>/`:

```toml
[provider]
model = "gpt-4.1"
max_prompt_tokens = 100000  # diff token budget
max_retries = 3
```

## Adding a new AI provider

1. Create `reviewer_api/ai/providers/<name>/`
2. Add `config.toml` with a `[provider]` section
3. Add `__init__.py` with a `Config` class extending `ProviderConfig`
4. Add `client.py` with a class extending `BaseLLM` implementing `async chat()`
5. Register in `reviewer_api/ai/__init__.py` and `reviewer_api/run_mode.py`
