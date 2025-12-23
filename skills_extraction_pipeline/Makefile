.PHONY: help install install-dev test test-unit test-integration lint format type-check \
        clean clean-pyc clean-build run run-dev docs docs-serve docker-build docker-run

# ============================================================================
# VARIABLES
# ============================================================================
PYTHON := python
PIP := pip
PROJECT_NAME := skills_extraction
SRC_DIR := src/$(PROJECT_NAME)
TEST_DIR := tests
CONFIG_FILE := configs/config.yaml

# Colors for terminal output
BLUE := \033[34m
GREEN := \033[32m
YELLOW := \033[33m
RED := \033[31m
RESET := \033[0m

# ============================================================================
# HELP
# ============================================================================
help: ## Show this help message
	@echo "$(BLUE)Skills Extraction Pipeline$(RESET) - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(RESET) %s\n", $$1, $$2}'
	@echo ""

# ============================================================================
# INSTALLATION
# ============================================================================
install: ## Install production dependencies
	@echo "$(BLUE)Installing production dependencies...$(RESET)"
	$(PIP) install -e .
	@echo "$(GREEN)✓ Installation complete$(RESET)"

install-dev: ## Install development dependencies
	@echo "$(BLUE)Installing development dependencies...$(RESET)"
	$(PIP) install -e ".[dev]"
	pre-commit install
	@echo "$(GREEN)✓ Development installation complete$(RESET)"

install-all: ## Install all dependencies (dev + notebooks + docs)
	@echo "$(BLUE)Installing all dependencies...$(RESET)"
	$(PIP) install -e ".[all]"
	pre-commit install
	@echo "$(GREEN)✓ Full installation complete$(RESET)"

# ============================================================================
# TESTING
# ============================================================================
test: ## Run all tests with coverage
	@echo "$(BLUE)Running all tests...$(RESET)"
	pytest $(TEST_DIR)/ -v --cov
	@echo "$(GREEN)✓ All tests passed$(RESET)"

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(RESET)"
	pytest $(TEST_DIR)/unit/ -v -m "unit or not integration"
	@echo "$(GREEN)✓ Unit tests passed$(RESET)"

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running integration tests...$(RESET)"
	pytest $(TEST_DIR)/integration/ -v -m integration
	@echo "$(GREEN)✓ Integration tests passed$(RESET)"

test-fast: ## Run tests without coverage (faster)
	@echo "$(BLUE)Running tests (fast mode)...$(RESET)"
	pytest $(TEST_DIR)/ -v --no-cov -x
	@echo "$(GREEN)✓ Tests passed$(RESET)"

test-watch: ## Run tests in watch mode
	@echo "$(BLUE)Running tests in watch mode...$(RESET)"
	ptw $(TEST_DIR)/ -- -v --no-cov

# ============================================================================
# CODE QUALITY
# ============================================================================
lint: ## Run linting checks
	@echo "$(BLUE)Running linting checks...$(RESET)"
	ruff check $(SRC_DIR)/ $(TEST_DIR)/ scripts/
	@echo "$(GREEN)✓ Linting passed$(RESET)"

format: ## Format code with black and ruff
	@echo "$(BLUE)Formatting code...$(RESET)"
	black $(SRC_DIR)/ $(TEST_DIR)/ scripts/
	ruff check --fix $(SRC_DIR)/ $(TEST_DIR)/ scripts/
	@echo "$(GREEN)✓ Code formatted$(RESET)"

type-check: ## Run type checking with mypy
	@echo "$(BLUE)Running type checks...$(RESET)"
	mypy $(SRC_DIR)/
	@echo "$(GREEN)✓ Type checking passed$(RESET)"

quality: lint type-check ## Run all code quality checks
	@echo "$(GREEN)✓ All quality checks passed$(RESET)"

pre-commit: ## Run pre-commit hooks on all files
	@echo "$(BLUE)Running pre-commit hooks...$(RESET)"
	pre-commit run --all-files
	@echo "$(GREEN)✓ Pre-commit hooks passed$(RESET)"

# ============================================================================
# PIPELINE EXECUTION
# ============================================================================
run: ## Run the extraction pipeline
	@echo "$(BLUE)Running skills extraction pipeline...$(RESET)"
	$(PYTHON) scripts/cli.py run --config $(CONFIG_FILE)
	@echo "$(GREEN)✓ Pipeline completed$(RESET)"

run-dev: ## Run pipeline in development mode (verbose)
	@echo "$(BLUE)Running pipeline in development mode...$(RESET)"
	$(PYTHON) scripts/cli.py run --config configs/config.dev.yaml --verbose
	@echo "$(GREEN)✓ Pipeline completed$(RESET)"

run-dry: ## Run pipeline in dry-run mode (no output)
	@echo "$(BLUE)Running pipeline in dry-run mode...$(RESET)"
	$(PYTHON) scripts/cli.py run --config $(CONFIG_FILE) --dry-run
	@echo "$(GREEN)✓ Dry run completed$(RESET)"

validate: ## Validate configuration
	@echo "$(BLUE)Validating configuration...$(RESET)"
	$(PYTHON) scripts/cli.py validate --config $(CONFIG_FILE)
	@echo "$(GREEN)✓ Configuration valid$(RESET)"

report: ## Generate extraction report
	@echo "$(BLUE)Generating report...$(RESET)"
	$(PYTHON) scripts/cli.py report --input data/03_processed/extracted_skills.csv
	@echo "$(GREEN)✓ Report generated$(RESET)"

# ============================================================================
# DOCUMENTATION
# ============================================================================
docs: ## Build documentation
	@echo "$(BLUE)Building documentation...$(RESET)"
	mkdocs build
	@echo "$(GREEN)✓ Documentation built$(RESET)"

docs-serve: ## Serve documentation locally
	@echo "$(BLUE)Serving documentation at http://localhost:8000...$(RESET)"
	mkdocs serve

# ============================================================================
# DOCKER
# ============================================================================
docker-build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(RESET)"
	docker build -t skills-extraction:latest -f docker/Dockerfile .
	@echo "$(GREEN)✓ Docker image built$(RESET)"

docker-run: ## Run Docker container
	@echo "$(BLUE)Running Docker container...$(RESET)"
	docker run -v $(PWD)/data:/app/data skills-extraction:latest

docker-dev: ## Run Docker container in development mode
	@echo "$(BLUE)Running Docker container (dev mode)...$(RESET)"
	docker-compose -f docker/docker-compose.yaml up

# ============================================================================
# CLEANUP
# ============================================================================
clean: clean-pyc clean-build clean-test ## Clean all generated files
	@echo "$(GREEN)✓ All clean$(RESET)"

clean-pyc: ## Clean Python bytecode files
	@echo "$(BLUE)Cleaning Python bytecode...$(RESET)"
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

clean-build: ## Clean build artifacts
	@echo "$(BLUE)Cleaning build artifacts...$(RESET)"
	rm -rf build/ dist/ .eggs/
	rm -rf .mypy_cache/ .ruff_cache/

clean-test: ## Clean test artifacts
	@echo "$(BLUE)Cleaning test artifacts...$(RESET)"
	rm -rf .pytest_cache/ .coverage htmlcov/
	rm -rf reports/coverage/

# ============================================================================
# DATA MANAGEMENT
# ============================================================================
data-init: ## Initialize data directories
	@echo "$(BLUE)Initializing data directories...$(RESET)"
	mkdir -p data/01_raw data/02_interim data/03_processed data/04_external
	touch data/01_raw/.gitkeep
	touch data/02_interim/.gitkeep
	touch data/03_processed/.gitkeep
	touch data/04_external/.gitkeep
	@echo "$(GREEN)✓ Data directories initialized$(RESET)"

# ============================================================================
# UTILITIES
# ============================================================================
version: ## Show package version
	@$(PYTHON) -c "from skills_extraction import __version__; print(__version__)"

info: ## Show project information
	@echo "$(BLUE)Project Information$(RESET)"
	@echo "  Name: Skills Extraction Pipeline"
	@echo "  Python: $(shell $(PYTHON) --version)"
	@echo "  Pip: $(shell $(PIP) --version)"
	@echo "  Location: $(PWD)"

tree: ## Show project structure
	@tree -I '__pycache__|*.pyc|.git|.venv|*.egg-info|node_modules' -L 3
