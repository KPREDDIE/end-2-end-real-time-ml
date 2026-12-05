.DEFAULT_GOAL := help
PYTHON ?= python

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  %-20s %s\n",$$1,$$2}'

install:  ## Install pinned core deps + pytest (SDK comes from the devcontainer)
	$(PYTHON) -m pip install -r requirements-dev.txt

feature-pipeline:  ## Step 3: create datasets + feature definitions
	$(PYTHON) setup_feature_pipeline.py

model:  ## Step 4: deploy the model
	$(PYTHON) setup_model.py

live-data:  ## Step 5: stream simulated live transactions
	$(PYTHON) generate_live_data.py

all: feature-pipeline model live-data  ## Run steps 3-5

check-turbo-ml-installation:  ## Verify the SDK imports
	$(PYTHON) -c "import turboml; print('turboml OK')"

docker-smoke:  ## Run offline smoke tests in a clean Python 3.11 container
	docker run --rm -v "$(CURDIR)":/work:ro -w /work python:3.11-slim \
	  sh -c "pip install -q -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider -m 'not live'"

smoke:  ## Offline smoke tests (no credentials needed)
	$(PYTHON) -m pytest -q -m "not live"

smoke-live:  ## Live smoke test (needs real credentials in .env)
	$(PYTHON) -m pytest -q -m live

.PHONY: help install feature-pipeline model live-data all check-turbo-ml-installation smoke smoke-live docker-smoke
