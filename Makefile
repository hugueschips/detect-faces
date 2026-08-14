lint:
	uv run ruff check --fix src/ app.py scripts/
	uv run ruff format src/ app.py scripts/
	uv run isort src/ app.py scripts/
	uv run mypy src/ app.py scripts/
	uv run bandit -r src/ app.py scripts/
	uv run pip-audit --skip-editable

run:
	uv run python app.py

copy-faces:
	uv run python scripts/copy_faces.py

move-clean:
	uv run python scripts/move_clean.py
