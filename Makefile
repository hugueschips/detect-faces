lint:
	uv run ruff check --fix src/ app.py
	uv run ruff format src/ app.py
	uv run flake8 src/
	uv run isort src/ app.py
	uv run mypy src/ app.py
	uv run bandit -r src/ app.py
	uv run pip-audit --skip-editable

run:
	uv run python app.py
