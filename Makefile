.RECIPEPREFIX = >
.PHONY: install lint test up down load drift repro

install:
> pip install -r requirements.txt
lint:
> ruff check src tests
test:
> python -m pytest -q
up:
> docker compose -f docker/docker-compose.yml up -d --build
down:
> docker compose -f docker/docker-compose.yml down
load:
> locust -f load/locustfile.py --headless -u 100 -r 20 -t 2m --host http://localhost:8000 --csv reports/load
drift:
> python -m src.monitoring.drift
repro:
> dvc repro
