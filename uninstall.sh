#!/usr/bin/env bash
DIR="$(cd "$(dirname "$0")" && pwd)"
sudo systemctl disable --now ai-usage-collect.timer ai-usage-serve.service 2>/dev/null
sudo rm -f /etc/systemd/system/ai-usage-collect.service /etc/systemd/system/ai-usage-collect.timer \
  /etc/systemd/system/ai-usage-serve.service
sudo systemctl daemon-reload
rm -rf "$DIR/data" "$DIR/config.json" /tmp/codex-usage-test /tmp/claude-usage-test
echo 削除完了
