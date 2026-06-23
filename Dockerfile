# =============================================================================
# Word Generator agent image
#
# Extends mediforce-golden-image with an English wordlist (wamerican provides
# /usr/share/dict/words) and the run.py script that lists every dictionary word
# formable from the letters of an input word.
#
# The platform builds this lazily from the step's repo + commit + dockerfile.
# Build by hand for local testing (needs mediforce-golden-image present):
#   docker build -t mediforce-agent:word-generator .
# =============================================================================

FROM mediforce-golden-image

RUN apt-get update \
 && apt-get install -y --no-install-recommends wamerican \
 && rm -rf /var/lib/apt/lists/*

COPY container/run.py /app/run.py

WORKDIR /workspace
