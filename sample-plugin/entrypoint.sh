#!/bin/sh
# Plugin entrypoint. Harness injects settings as PLUGIN_* env vars:
#   settings.greeting  → PLUGIN_GREETING
#   settings.repo_path → PLUGIN_REPO_PATH
set -e

GREETING="${PLUGIN_GREETING:-hello}"
REPO_PATH="${PLUGIN_REPO_PATH:-.}"
OUTPUT_FILE="${PLUGIN_OUTPUT_FILE:-plugin-manifest.txt}"
FAIL_IF_EMPTY="${PLUGIN_FAIL_IF_EMPTY:-false}"

echo "=== Custom plugin ==="
echo "PLUGIN_GREETING      = ${GREETING}"
echo "PLUGIN_REPO_PATH     = ${REPO_PATH}"
echo "PLUGIN_OUTPUT_FILE   = ${OUTPUT_FILE}"
echo "PLUGIN_FAIL_IF_EMPTY = ${FAIL_IF_EMPTY}"
echo "DRONE_COMMIT_BRANCH  = ${DRONE_COMMIT_BRANCH:-<unset>}"

if [ ! -d "${REPO_PATH}" ]; then
  echo "ERROR: repo_path '${REPO_PATH}' does not exist" >&2
  exit 1
fi

FILE_COUNT=$(find "${REPO_PATH}" -type f | wc -l | tr -d ' ')
echo "Found ${FILE_COUNT} file(s) under ${REPO_PATH}"

if [ "${FAIL_IF_EMPTY}" = "true" ] && [ "${FILE_COUNT}" -eq 0 ]; then
  echo "ERROR: fail_if_empty=true and no files were found" >&2
  exit 2
fi

{
  echo "${GREETING}"
  echo "scanned_path=${REPO_PATH}"
  echo "file_count=${FILE_COUNT}"
  echo "branch=${DRONE_COMMIT_BRANCH:-unknown}"
  echo "generated_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "${OUTPUT_FILE}"

echo "--- ${OUTPUT_FILE} ---"
cat "${OUTPUT_FILE}"
echo "=== plugin completed ok ==="
