.PHONY: up down reset seed test

up:
	docker compose up -d

down:
	docker compose down

reset:
	docker compose down -v

seed:
	docker compose exec -T mysql mysql -uapp_user -pchange_me_local_password sportclub_quality < db/seed/001_demo_data.sql

test:
	php tests/CompetencyCalculatorTest.php
