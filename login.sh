#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"

case "$1" in
  codex)
    T=/tmp/codex-usage-test
    (
      export HOME="$T" CODEX_HOME="$T/.codex" PATH="$T/bin:$PATH"
      mkdir -p "$T/.codex" "$T/bin" && cd "$T"
      if ! command -v codex >/dev/null 2>&1; then
        a=$(uname -m); [ "$a" = arm64 ] && a=aarch64
        curl -fsSL "https://github.com/openai/codex/releases/latest/download/codex-$a-unknown-linux-musl.tar.gz" | tar -xz -C bin
        mv "bin/codex-$a-unknown-linux-musl" bin/codex
      fi
      printf 'cli_auth_credentials_store = "file"\n' > .codex/config.toml
      codex login --device-auth
    )
    python3 "$DIR/usage.py" import-codex "$T/.codex/auth.json"
    ;;
  claude)
    T=/tmp/claude-usage-test
    read -rp "claude を起動: /login のあと /exit を入力 [enter] "
    (
      export HOME="$T" PATH="$T/.local/bin:$PATH"
      mkdir -p "$T" && cd "$T"
      command -v claude >/dev/null 2>&1 || curl -fsSL https://claude.ai/install.sh | bash
      claude || true
    )
    python3 "$DIR/usage.py" import-claude "$T/.claude/.credentials.json"
    ;;
  *)
    echo "使い方: login.sh codex|claude"
    exit 1
    ;;
esac
python3 "$DIR/usage.py" collect
rm -rf "$T"
