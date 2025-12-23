# =============================================================================
# Skills Extraction Pipeline - Production Dockerfile
# =============================================================================
# Build: docker build -t skills-extraction:latest -f docker/Dockerfile .
# Run:   docker run -v $(pwd)/data:/app/data skills-extraction:latest
# =============================================================================

FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install dependencies
COPY pyproject.toml .
COPY src/ src/
COPY configs/ configs/

RUN pip install --upgrade pip && \
    pip install .

# =============================================================================
# Production image
# =============================================================================
FROM python:3.11-slim as production

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

# Create non-root user
RUN groupadd --gid 1000 appuser && \
    useradd --uid 1000 --gid 1000 --shell /bin/bash --create-home appuser

# Copy from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=appuser:appuser src/ src/
COPY --chown=appuser:appuser configs/ configs/
COPY --chown=appuser:appuser scripts/ scripts/

# Create data directories
RUN mkdir -p data/01_raw data/02_interim data/03_processed data/04_external logs && \
    chown -R appuser:appuser data logs

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "from skills_extraction import __version__; print(__version__)"

# Default command
ENTRYPOINT ["python", "scripts/cli.py"]
CMD ["run", "--config", "configs/config.yaml"]
