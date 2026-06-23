# word-generator — mediforce demo workflow

A minimal 2-step workflow to learn the register → run mechanics on staging.

1. **Provide Word** (human) — you type a word.
2. **Generate Words** (script-container) — lists every dictionary word that can be
   formed from that word's letters, written to `/output/result.json` + `words.txt`.

The repo is **public**, so this needs **no secrets** — a clean end-to-end test.

## Files

```
Dockerfile                  extends mediforce-golden-image + an English wordlist
container/run.py            reads {word} from /output/input.json, writes results to /output
src/word-generator.wd.json  the workflow definition (CLI-register ready)
```

## How the input flows

The human step completes with `{"word": "..."}`. The engine stores that as the
step's output and writes it to the next step's **`/output/input.json`**. `run.py`
reads it there. (`/output` is per-step; `/workspace` is a shared worktree we
don't use here.)

## Runbook

Run the CLI from a mediforce checkout via `pnpm exec mediforce`. Staging base URL
is `https://staging.mediforce.ai/`. Namespace is `vedha`.

### 1. Push this repo (public — no secrets needed)

```bash
cd /Users/vedha/Repo/mediforce-word-generator
git init && git add -A && git commit -m "word-generator demo workflow"
gh repo create mediforce-word-generator --public --source=. --push
```

If your GitHub owner/repo differs from `vedhav/mediforce-word-generator`, update
the `repo` field in `src/word-generator.wd.json` to match.

### 2. Pin the commit

```bash
git rev-parse HEAD          # copy this SHA
```

Edit `src/word-generator.wd.json` → set `"commit"` to that SHA (replacing the
40 zeros). You don't have to push this edit: the platform builds the image from
the Dockerfile **at that SHA**, and the definition is read from your local
`--file`. (Optional: commit+push the pinned file for tidiness.)

### 3. Save the staging app key to a file (keeps it out of shell history)

```bash
mkdir -p ~/.config/mediforce
# paste the staging app key (1Password) into this file:
$EDITOR ~/.config/mediforce/staging-key
```

### 4. Validate, then register

```bash
cd /path/to/mediforce        # a mediforce checkout (for `pnpm exec mediforce`)

# local validation — no key/network needed:
pnpm exec mediforce workflow register \
  --file=/Users/vedha/Repo/mediforce-word-generator/src/word-generator.wd.json \
  --namespace=vedha --dry-run

# real register against staging:
MEDIFORCE_API_KEY=$(cat ~/.config/mediforce/staging-key) \
pnpm exec mediforce workflow register \
  --file=/Users/vedha/Repo/mediforce-word-generator/src/word-generator.wd.json \
  --namespace=vedha \
  --base-url=https://staging.mediforce.ai/
```

### 5. Start a run

```bash
MEDIFORCE_API_KEY=$(cat ~/.config/mediforce/staging-key) \
pnpm exec mediforce run start --workflow=word-generator --namespace=vedha \
  --base-url=https://staging.mediforce.ai/
```

No `--input` needed — the word is collected by the human step.

### 6. Complete the human step in the UI

Open `https://staging.mediforce.ai/` → namespace `vedha` → the `word-generator`
run → the **Provide Word** task → enter a word (e.g. `listen`) → submit. (The CLI
can `task list`/`claim` but cannot submit param values — that's a UI action.)

### 7. Watch + read the result

The **Generate Words** step runs automatically. The **first** run builds the
image from your repo (clones, builds the Dockerfile, installs the wordlist —
a few minutes); later runs reuse the cached image.

```bash
MEDIFORCE_API_KEY=$(cat ~/.config/mediforce/staging-key) \
pnpm exec mediforce run list --namespace=vedha --base-url=https://staging.mediforce.ai/
# then inspect a run (see `run get --help` for the id flag), or view it in the UI
```

The step output (`result.json`: `input_word`, `count`, `words`) and `words.txt`
appear on the **Generate Words** step.

## Local test (optional)

```bash
docker build -t mediforce-agent:word-generator .   # needs mediforce-golden-image
mkdir -p /tmp/out && echo '{"word":"listen"}' > /tmp/out/input.json
docker run --rm -v /tmp/out:/output mediforce-agent:word-generator python3 /app/run.py
cat /tmp/out/result.json
```

## Making the repo private later

Add `"repoAuth": "GITHUB_TOKEN"` to the `script` block and
`"env": { "GITHUB_TOKEN": "{{GITHUB_TOKEN}}" }` at the top level, then
`mediforce secret set --namespace=vedha --key=GITHUB_TOKEN --stdin`.
