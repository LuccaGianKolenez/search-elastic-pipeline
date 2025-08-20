.PHONY: up down build test format lint precommit seed template

up:
	docker compose up -d --build

down:
	docker compose down -v

build:
	docker compose build

format:
	black .
	ruff check --fix .

lint:
	flake8 .
	ruff check .

precommit:
	pre-commit install

test:
	pytest -q

template:
	curl -X PUT http://localhost:9200/_index_template/events-v1 \
		-H 'Content-Type: application/json' \
		--data @infra/es/index_template_events.json ; \
	curl -X PUT http://localhost:9200/events-v1-000001 \
		-H 'Content-Type: application/json' \
		-d '{"aliases":{"events-v1":{"is_write_index":true}}}'

seed:
	docker compose exec api python -m app.seed_data --n 1000 --batch 1000
