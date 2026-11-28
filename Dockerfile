# LiquidOracle in a container: the second, optional way to start the app (PRD §8, Story 9.1).
# The README's two commands:
#   docker build -t liquidoracle .
#   docker run --rm -p 127.0.0.1:8044:8080 liquidoracle
# Then open http://127.0.0.1:8044. The app starts in Offline Mode with the Sample Dataset loaded.

# The exact image this was tested on: Python 3.14 (what .python-version names) on Debian 13.
# A plain `3.14-slim` would move to a newer Python and Debian by itself after the repository is locked.
FROM python:3.14.10-slim-trixie

# The same uv version as CI (AD-17); it installs the packages from uv.lock.
COPY --from=ghcr.io/astral-sh/uv:0.13.4 /uv /bin/uv

# socat is the forwarder (AD-23, see the entry point below). The app runs as `app`, not as root.
RUN apt-get update \
 && apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home app \
 && mkdir /app \
 && chown app:app /app

# uv: use the image's Python, keep no download cache in the image, compile the packages once.
# PYTHONUNBUFFERED: the app's start-up lines show in `docker logs` as they are printed.
ENV UV_PYTHON_DOWNLOADS=never \
    UV_NO_CACHE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# The app reads `sample_data/` and `pyproject.toml` from the folder it starts in, and writes `instance/` there.
WORKDIR /app
USER app

# The packages first, so that a change to the code or the README does not install them again.
# --no-dev leaves out the test-only packages (pytest, Playwright): the tests do not run in the container.
COPY --chown=app:app pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project

# The app itself. README.md is here only because pyproject.toml names it as the project's readme.
# .dockerignore is an allowlist, so nothing else in the folder can be copied: no instance/, no git history.
COPY --chown=app:app README.md ./
COPY --chown=app:app src ./src
COPY --chown=app:app sample_data ./sample_data

# README commands 1 and 2, done once at build time: every start is the same image, and takes seconds.
# load-sample writes instance/offline.db and the 1,000 coin-flippers (FR-12, FR-14).
RUN uv sync --locked --no-dev \
 && liquidoracle load-sample

# The port the forwarder listens on. The app's own port, 8044, is reachable only inside the container.
EXPOSE 8080

# The app is process 1, where Python acts on Ctrl+C (SIGINT) but not on the default SIGTERM:
# with this line `docker stop` ends it at once instead of after 10 seconds.
STOPSIGNAL SIGINT

# AD-23: the app binds 127.0.0.1 only, in the container too, and a port published by Docker cannot reach that.
# So socat listens on 8080 and passes each connection to the app on 127.0.0.1:8044. It cannot use 8044 itself:
# the app's start check would find it there and refuse to start. A connection made in the first seconds waits
# (retry) until the app answers. `exec` makes the app process 1, so it gets Ctrl+C and `docker stop`.
# One line here and no script file, so a Windows checkout cannot break it with its line endings.
#
# The limit: socat listens on every address of the container, so who can reach the app is decided by how the
# port is published. The README's `-p 127.0.0.1:8044:8080` keeps it to the reader's own computer (and to other
# containers on the same Docker network); `-p 8044:8080` would open it to the network.
ENTRYPOINT ["sh", "-c", "socat TCP-LISTEN:8080,fork,reuseaddr TCP:127.0.0.1:8044,retry=20,interval=0.5 & exec liquidoracle \"$@\"", "liquidoracle"]

# Offline Mode by default (FR-14). `docker run ... liquidoracle run` starts live mode instead.
CMD ["run", "--offline"]
