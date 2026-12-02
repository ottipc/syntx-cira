#!/usr/bin/env bash
# CIRA bundle import in one command: verify → import every branch in the bundle (fast-forward only) → backend
# verification → push → optionally the staging acceptance and/or a live run. main is never touched.
#
#   ./cira-import.sh <bundle> [--acceptance] [--live] [--no-push] [--no-verify]
#
#   <bundle>        path to the .bundle file (relative to the current directory or to the repo's parent folder)
#   --acceptance    afterwards: S1T-ACC-01…03 against a fresh local staging backend (fake provider, no cost)
#   --live          afterwards: tools/cira_live.py openai (2 calls, key from the vault ~/.cira/vault.key)
#   --no-push       import and verify only
#   --no-verify     skip `make verify-backend` (not recommended)
#
#   CIRA_REPO       repository path (default: the folder of this script if it is the repo, else ./syntx-cira
#                   next to this script, else ~/Entwicklung/syntx-circa/syntx-cira)
set -euo pipefail

say()  { printf '\033[1m▶ %s\033[0m\n' "$*"; }
ok()   { printf '\033[32m✔ %s\033[0m\n' "$*"; }
die()  { printf '\033[31m✘ %s\033[0m\n' "$*" >&2; exit 1; }

BUNDLE="" ; ACC=0 ; LIVE=0 ; PUSH=1 ; VERIFY=1
for a in "$@"; do
  case "$a" in
    --acceptance) ACC=1 ;;
    --live) LIVE=1 ;;
    --no-push) PUSH=0 ;;
    --no-verify) VERIFY=0 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    -*) die "unknown option $a" ;;
    *) [ -z "$BUNDLE" ] || die "only one bundle"; BUNDLE="$a" ;;
  esac
done
[ -n "$BUNDLE" ] || die "usage: cira-import.sh <bundle> [--acceptance] [--live] [--no-push]"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -n "${CIRA_REPO:-}" ]; then REPO="$CIRA_REPO"
elif git -C "$HERE/.." rev-parse --is-inside-work-tree >/dev/null 2>&1 && [ -f "$HERE/../Makefile" ] \
     && [ "$(basename "$HERE")" = "tools" ]; then REPO="$(cd "$HERE/.." && pwd)"
elif [ -d "$HERE/syntx-cira/.git" ]; then REPO="$HERE/syntx-cira"
else REPO="$HOME/Entwicklung/syntx-circa/syntx-cira"; fi
[ -d "$REPO/.git" ] || die "repository not found: $REPO (set CIRA_REPO)"

for cand in "$BUNDLE" "$PWD/$BUNDLE" "$(dirname "$REPO")/$BUNDLE" "$HERE/$BUNDLE"; do
  if [ -f "$cand" ]; then BUNDLE="$(cd "$(dirname "$cand")" && pwd)/$(basename "$cand")"; break; fi
done
[ -f "$BUNDLE" ] || die "bundle not found: $BUNDLE (looked here, in $(dirname "$REPO") and next to this script)"

cd "$REPO"
say "repository $REPO"
[ -z "$(git status --porcelain --untracked-files=no)" ] || die "working tree has uncommitted changes – commit or stash first"

say "verify bundle $(basename "$BUNDLE")"
git bundle verify "$BUNDLE" >/dev/null 2>&1 || { git bundle verify "$BUNDLE"; die "bundle does not fit this repository"; }
ok "bundle fits"

mapfile -t HEADS < <(git bundle list-heads "$BUNDLE" | awk '{print $2}' | grep '^refs/heads/' | sed 's#^refs/heads/##')
[ "${#HEADS[@]}" -gt 0 ] || die "bundle contains no branch"
for b in "${HEADS[@]}"; do [ "$b" != "main" ] || die "bundle contains main – refused (main stays unchanged)"; done

MAIN_BEFORE="$(git rev-parse --verify -q main || true)"
for b in "${HEADS[@]}"; do
  if git rev-parse --verify -q "refs/heads/$b" >/dev/null; then
    git checkout -q "$b"
    git pull -q --ff-only "$BUNDLE" "$b" || die "$b: not a fast-forward – nothing changed on $b"
    ok "$b updated → $(git log --oneline -1 | cut -c1-90)"
  else
    git fetch -q "$BUNDLE" "$b:$b"
    ok "$b new → $(git log --oneline -1 "$b" | cut -c1-90)"
  fi
done
LAST="${HEADS[${#HEADS[@]}-1]}"
git checkout -q "$LAST"
[ "$(git rev-parse --verify -q main || true)" = "$MAIN_BEFORE" ] || die "main changed – stop"
ok "on $LAST · main unchanged ($(git rev-parse --short main 2>/dev/null || echo '-'))"

if [ "$VERIFY" = 1 ]; then
  say "make verify-backend (a few minutes)"
  LOG="$(mktemp)"
  if make verify-backend >"$LOG" 2>&1; then
    T="$(grep -E '^[.sFE]+ *\[' "$LOG" | tr -cd '.sFE')"
    ok "verify-backend green · tests: $(printf '%s' "$T" | tr -cd '.' | wc -c) passed, $(printf '%s' "$T" | tr -cd 's' | wc -c) skipped"
  else
    tail -40 "$LOG"; die "verify-backend failed – nothing pushed (full log: $LOG)"
  fi
fi

if [ "$PUSH" = 1 ]; then
  say "push ${HEADS[*]}"
  for b in "${HEADS[@]}"; do git push -q origin "$b" && ok "pushed $b"; done
fi

if [ "$ACC" = 1 ]; then
  say "staging acceptance S1T-ACC-01…03 (local backend, fake provider, no cost)"
  python3 tools/cira_acceptance.py --local --dir "$REPO/staging-acceptance" \
    && ok "acceptance report: $REPO/staging-acceptance/acceptance_report.md" \
    || die "acceptance not green – report: $REPO/staging-acceptance/acceptance_report.md"
fi

if [ "$LIVE" = 1 ]; then
  say "live run against OpenAI (2 calls)"
  export CIRA_VAULT_KEY_FILE="${CIRA_VAULT_KEY_FILE:-$HOME/.cira/vault.key}"
  export CIRA_DATA="$REPO/experiments-live"
  [ -f "$CIRA_VAULT_KEY_FILE" ] || die "vault key $CIRA_VAULT_KEY_FILE missing"
  python3 tools/cira_live.py openai --export-recordings "$REPO/experiments-live/recordings"
fi

ok "done"
