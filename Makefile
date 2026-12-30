.DEFAULT_GOAL := help

.PHONY: bash build clean_output help run test

OS=$(shell uname -s)

# UID mapping between host and container only matters when running Docker on Linux
ifeq ($(OS),Linux)
MAPUSER=-u $(shell id -u):$(shell id -g)
else
MAPUSER=
endif

# Shared paths between host and container must be windows path when running Docker under Cygwin
# winpty must be executed as a prefix for a docker run interactive session under Cygwin
ifeq ($(OS),CYGWIN_NT-10.0)
INTERACTIVE=winpty
else
INTERACTIVE=
endif

INAME=ghcr.io/pgxkg/clinpgx2sql
VERSION=latest

bash: ## Start interactive mode with the Docker container
	@$(INTERACTIVE) docker run -it --rm --entrypoint=bash $(INAME):$(VERSION)

build: ## Build the clinpgx2sql Docker image
	@docker build -t $(INAME):$(VERSION) .

help: ## Display available commands in Makefile
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

clean_output: ## Remove output DB and log files
	@rm -f ${PWD}/data/clinpgx.db ${PWD}/data/clinpgx2sql.log

run: ## Run the Docker image
	@docker run --rm $(MAPUSER) -v ${PWD}/data:/data $(INAME):$(VERSION) --basedir /data --configuration /data/conf.json.example --database /data/clinpgx.db --logfile /data/clinpgx2sql.log

test: ## Run the tests (without Docker)
	@python -m unittest discover -s tests -t .
