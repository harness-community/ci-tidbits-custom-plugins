# CI Tidbit — Custom Plugins in Harness CI

A **plugin** is a Docker container with an `ENTRYPOINT`. Harness runs it via the native `Plugin` step and injects your `settings:` as `PLUGIN_*` env vars inside the container.

```
settings.greeting  →  PLUGIN_GREETING   (inside the container)
settings.repo_path →  PLUGIN_REPO_PATH
```

That one rule is the entire plugin contract.

---

## Plugin step vs Run step

| | `Run` step | `Plugin` step |
|---|---|---|
| What it does | Runs a shell script inline | Runs a container's `ENTRYPOINT` |
| How you pass inputs | Env vars / inline shell | `settings:` → `PLUGIN_*` env vars |
| Reuse | Copy/paste per pipeline | One image, any pipeline or team |
| Best for | One-off commands | Repeatable tasks (clone, publish, scan, notify) |

**Rule of thumb:** if you're copying the same script into multiple pipelines, make it a plugin.

---

## What this repo demos

Pipeline `.harness/pipeline.yaml` runs 5 steps on **Harness Cloud** (no delegate needed):

| Step | Type | What it shows |
|------|------|---------------|
| 1 — Native Plugin – Download | `Plugin` | Use a public Drone plugin (`plugins/download`) |
| 2 — Build and Push Custom Plugin | `BuildAndPushDockerRegistry` | Build your `Dockerfile` and push it to a registry — natively |
| 3 — Custom Plugin – Native | `Plugin` | Pull the just-pushed image and run it with `settings:` |
| 4 — Verify Plugin Outputs | `Run` | Confirm both plugins produced real files |
| 5 — Security Scan | `Run` | Trivy scan (non-blocking; satisfies CI governance) |

**The core skill is steps 2 + 3** — build your plugin image, push it, run it natively. Step 1 shows the same pattern with a public image so you can see the before and after.

---

## The custom plugin (`sample-plugin/`)

Two files:

- **`Dockerfile`** — builds `alpine` with bash, copies `entrypoint.sh`, sets it as `ENTRYPOINT`.
- **`entrypoint.sh`** — reads `PLUGIN_*` env vars, counts files, writes a manifest.

| `settings:` key | Env var in container | What it does |
|---|---|---|
| `greeting` | `PLUGIN_GREETING` | Banner line in the manifest |
| `repo_path` | `PLUGIN_REPO_PATH` | Directory the plugin scans |
| `output_file` | `PLUGIN_OUTPUT_FILE` | Where to write the manifest |
| `fail_if_empty` | `PLUGIN_FAIL_IF_EMPTY` | Exit 1 if no files found |

**Test it locally** — this is identical to how Harness runs it:

```bash
cd sample-plugin
docker build -t my/ci-tidbit-custom-plugin:1.0 .
docker run --rm \
  -e PLUGIN_GREETING="hi" \
  -e PLUGIN_REPO_PATH="/data" \
  -e PLUGIN_OUTPUT_FILE="/data/plugin-manifest.txt" \
  -v "$PWD":/data \
  my/ci-tidbit-custom-plugin:1.0
```

---

## Prerequisites

- A Harness account with a CI project (Harness Cloud works out of the box — no delegate).
- A **repo connector** pointing at your fork of this repo (so `sample-plugin/` is available to clone).
  - Harness Code repo → `repoName:` only (no `connectorRef:`).
  - GitHub/GitLab → add a connector and set `connectorRef:`.
- A **Docker registry connector** (`account.Docker`) with push access — used by Step 2 to push the plugin image and Step 3 to pull it back.

---

## Setup

1. **Fork this repo** so it includes `sample-plugin/`.
2. **Update every `# REPLACE:` line** in `.harness/pipeline.yaml`:
   - `projectIdentifier` / `orgIdentifier`
   - `repoName` → your fork
   - `repo:` in Step 2 → `<your-docker-user>/ci-tidbit-custom-plugin`
   - `image:` in Step 3 → same image name
3. **Import the pipeline**: Harness → Pipelines → *Import From Git* (or paste the YAML into Pipeline Studio).
4. **Run** → pick **Git Branch → `main`**.

**Expected output:**
- Step 1 log: file fetched from the URL.
- Step 2 log: Dockerfile built, image pushed with digest.
- Step 3 log: `PLUGIN_GREETING = Hello...`, file count, manifest written.
- Step 4 log: both artifacts confirmed present.

---

## Reuse your plugin in any pipeline

Once pushed, drop these two steps into any pipeline:

```yaml
# Build and push (do this once per release)
- step:
    type: BuildAndPushDockerRegistry
    name: Build and Push Custom Plugin
    identifier: build_push_custom_plugin
    spec:
      connectorRef: account.Docker           # REPLACE
      repo: <your-docker-user>/ci-tidbit-custom-plugin  # REPLACE
      tags:
        - <+pipeline.sequenceId>
      dockerfile: sample-plugin/Dockerfile
      context: sample-plugin

# Run it as a native Plugin step
- step:
    type: Plugin
    name: Custom Plugin - Native
    identifier: custom_plugin_native
    spec:
      connectorRef: account.Docker                                        # REPLACE
      image: <your-docker-user>/ci-tidbit-custom-plugin:<+pipeline.sequenceId>  # REPLACE
      settings:
        greeting: Hello from a custom Harness CI plugin
        repo_path: .
        output_file: plugin-manifest.txt
        fail_if_empty: "true"
```

To share your plugin publicly, submit a PR to the [Drone Plugin Index](https://github.com/drone/drone-plugin-index).

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Step 2 fails: `sample-plugin/Dockerfile` not found | Your codebase isn't pointing at this fork. The clone must contain `sample-plugin/`. |
| Step 2 fails to push | Your Docker connector doesn't have push access, or `repo:` isn't your namespace. |
| Step 3 can't pull the image | The image tag in Step 3 must match what Step 2 pushed (both use `<+pipeline.sequenceId>`). Private images need the fully-qualified name. |
| Settings don't reach the script | Write `greeting` in `settings:` — not `PLUGIN_GREETING`. Harness adds the prefix. |
| Pipeline blocked by policy | Your account requires a scan step. Keep **Security Scan** (Step 5). |

---

## Docs

- [Use Drone plugins in Harness CI](https://developer.harness.io/docs/continuous-integration/use-ci/use-drone-plugins/run-a-drone-plugin-in-ci/)
- [Write custom plugins](https://developer.harness.io/docs/continuous-integration/use-ci/use-drone-plugins/custom_plugins/)
- [Plugin step settings reference](https://developer.harness.io/docs/continuous-integration/use-ci/use-drone-plugins/plugin-step-settings-reference/)
