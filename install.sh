#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
for t in curl python3; do command -v $t >/dev/null || { echo "$t が必要: apt install -y $t"; exit 1; }; done
chmod +x "$DIR"/*.sh
python3 "$DIR/usage.py" init

U=$(id -un)
sudo tee /etc/systemd/system/ai-usage-collect.service >/dev/null <<UNIT
[Unit]
Description=AI利用状況の取得
After=network-online.target
Wants=network-online.target
[Service]
Type=oneshot
User=$U
WorkingDirectory=$DIR
ExecStart=/usr/bin/python3 $DIR/usage.py collect
UNIT
sudo tee /etc/systemd/system/ai-usage-collect.timer >/dev/null <<UNIT
[Unit]
Description=AI利用状況の取得（10分ごと）
[Timer]
OnBootSec=1min
OnUnitActiveSec=10min
[Install]
WantedBy=timers.target
UNIT
sudo tee /etc/systemd/system/ai-usage-serve.service >/dev/null <<UNIT
[Unit]
Description=AI利用状況のJSON配信
After=network-online.target
[Service]
User=$U
WorkingDirectory=$DIR
ExecStart=/usr/bin/python3 $DIR/usage.py serve
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
UNIT
sudo systemctl daemon-reload
sudo systemctl enable --now ai-usage-collect.timer ai-usage-serve.service

echo
echo "次の手順: ./login.sh codex && ./login.sh claude"
