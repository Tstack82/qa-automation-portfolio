# Reproducible test runner.
#
# The base image already carries the browser binaries and system libraries
# Playwright needs, which is the whole reason to containerize a test suite:
# "works on my machine" stops being a category of bug report.
#
#   docker build -t taskboard-tests .
#   docker run --rm taskboard-tests            # python suite
#   docker run --rm taskboard-tests make test-node
FROM mcr.microsoft.com/playwright/python:v1.56.0-noble

WORKDIR /work

# Dependencies first, so edits to test code do not invalidate the layer cache.
COPY python/requirements.txt python/requirements.txt
RUN pip install --no-cache-dir -r python/requirements.txt

COPY node/package.json node/package-lock.json node/
RUN cd node && npm ci

COPY . .

ENV PYTHONUNBUFFERED=1 CI=1
CMD ["make", "test-python"]
