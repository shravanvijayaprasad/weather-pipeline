# Weather Pipeline

Fetches New York, London and Tokyo weather from Open-Meteo and stores it in
DuckDB. `observed_at` is stored in UTC.

## Commands
- Run the pipeline: `uv run weather-pipeline`
- Run the tests: `uv run pytest`
- Add a package: `uv add <name>`
- Lint and format: `uv run ruff check --fix` and `uv run ruff format`

## Rules
- Work on a branch and open a PR. Never commit directly to main.
- Rerunning the pipeline must never create duplicate readings.
- Tests must not touch `weather.duckdb` or call the real API.
- Keep the virtual environment outside OneDrive, using `UV_PROJECT_ENVIRONMENT`
  as set in `.vscode/settings.json`.