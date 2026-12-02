# syntax=docker/dockerfile:1
# Reference workload image.
# - Pinned base image tag (Renovate pins/updates the digest: renovate.json "pinDigests").
# - Non-root numeric UID (works with Kubernetes runAsNonRoot), no shell needed at runtime.
# - Read-only root filesystem compatible: no writes outside /tmp.

FROM python:3.14.9-slim-trixie AS runtime

LABEL org.opencontainers.image.title="reference-app" \
      org.opencontainers.image.description="Dependency-free reference workload for production-infrastructure-blueprint" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_PORT=8080

WORKDIR /app

# Dedicated unprivileged user with a fixed UID/GID (10001) and no login shell.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

COPY --chown=root:root --chmod=0444 app.py /app/app.py

USER 10001:10001
EXPOSE 8080
STOPSIGNAL SIGTERM

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2).status == 200 else 1)"]

ENTRYPOINT ["python", "/app/app.py"]
