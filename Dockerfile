FROM python:3.12-slim

# Install uv (the project manager) and the few binaries the seed MCP servers
# spawn (npx via Node, uvx ships with uv). Keep the layer small.
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates nodejs npm \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /app

# Dependency layer first so application code edits don't bust the wheel cache.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

# Now copy the package + content and install the project itself.
COPY qrush/   ./qrush/
COPY content/ ./content/
COPY README.md ./
RUN uv sync --frozen

ENV QRUSH_CONTENT_ROOT=/app/content
ENV PYTHONIOENCODING=utf-8
ENV PATH="/app/.venv/bin:${PATH}"

# The wrapper shell function (`qrush setup` writes it) bind-mounts the
# developer's project at /workspace and the host home dirs at
# /host-claude / /host-qvantel. /root inside the container would
# otherwise be the (wrong) target for ~/.claude writes.
WORKDIR /workspace

ENTRYPOINT ["qrush"]
