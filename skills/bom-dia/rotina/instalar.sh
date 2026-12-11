#!/usr/bin/env bash
# Instala a rotina do bom-dia como timer do systemd do usuário (Linux/GNOME).
# Uso: instalar.sh [pasta onde o claude abre]   |   instalar.sh --remover
set -euo pipefail

origem="$(cd "$(dirname "$0")" && pwd)"
bin="$HOME/.local/bin/perro-bom-dia"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"

if [ "${1:-}" = "--remover" ]; then
  systemctl --user disable --now perro-bom-dia.timer 2>/dev/null || true
  rm -f "$units/perro-bom-dia.service" "$units/perro-bom-dia.timer" "$bin"
  systemctl --user daemon-reload
  echo "rotina removida"
  exit 0
fi

pasta="$(cd "${1:-$PWD}" && pwd)"
mkdir -p "$(dirname "$bin")" "$units"
install -m 755 "$origem/perro-bom-dia" "$bin"

cat > "$units/perro-bom-dia.service" <<EOF
[Unit]
Description=perro: bom dia (resumo de PRs e cards)

[Service]
Type=oneshot
Environment=PERRO_BOM_DIA_DIR=$pasta
ExecStart=$bin
EOF

cat > "$units/perro-bom-dia.timer" <<EOF
[Unit]
Description=perro: bom dia no primeiro uso do dia

[Timer]
OnStartupSec=90
OnCalendar=Mon..Fri *-*-* 07..18:00/10:00
Persistent=false

[Install]
WantedBy=timers.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now perro-bom-dia.timer
echo "rotina instalada: abre em $pasta"
systemctl --user list-timers perro-bom-dia.timer --no-pager
