.PHONY: run down logs check

run:
	docker compose up --build --wait --wait-timeout 90

down:
	docker compose down

logs:
	docker compose logs -f

check:
	go test ./...
	go vet ./...
