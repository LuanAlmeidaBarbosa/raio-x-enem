#!/usr/bin/env bash
# Passo 1: baixa os microdados do ENEM do portal do INEP, um ano por vez, e confere o SHA-256
# contra dados/fontes_inep.csv. São cerca de 5 GB no total (de 0,5 a 1 GB por ano).
# Uso: scripts/01_baixar.sh [anos...]        (padrão: 2018 a 2025)
# Se o curl recusar o certificado do INEP: rode 00_cadeia_tls_inep.py e exporte
#   CACERT=trabalho/cadeia_inep.pem
# Se o SHA-256 não bater, o script PARA. Para usar mesmo assim um arquivo republicado pelo INEP:
#   ACEITAR_OUTRO_HASH=1
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
T="${ENEM_TRABALHO:-$RAIZ/trabalho}"
ANOS="${*:-2018 2019 2020 2021 2022 2023 2024 2025}"
CA=(); [ -n "${CACERT:-}" ] && CA=(--cacert "$CACERT")
for y in $ANOS; do
  d="$T/inep/$y"; mkdir -p "$d"; f="$d/microdados_enem_$y.zip"
  esperado=$(awk -F, -v y="$y" 'NR>1 && $1==y {print $5}' "$RAIZ/dados/fontes_inep.csv")
  if [ ! -f "$d/.ok" ] && ! { [ "${ACEITAR_OUTRO_HASH:-0}" = 1 ] && [ -f "$f" ]; }; then
    echo "baixando $y"; baixou=0
    for t in 1 2 3 4 5; do
      if curl -sS --fail --retry 3 -C - ${CA[@]+"${CA[@]}"} -o "$f" "https://download.inep.gov.br/microdados/microdados_enem_$y.zip"; then baixou=1; break; fi
      echo "tentativa $t falhou"; sleep 20
    done
    [ "$baixou" = 1 ] || { echo "$y: download não terminou" >&2; exit 1; }
  fi
  obtido=$(sha256sum "$f" | cut -d' ' -f1)
  if [ "$obtido" = "$esperado" ]; then touch "$d/.ok"; echo "$y ok $obtido"
  else
    echo "$y SHA-256 DIFERENTE: $obtido (esperado $esperado). O INEP pode ter republicado o arquivo; os números podem mudar." >&2
    if [ "${ACEITAR_OUTRO_HASH:-0}" != 1 ]; then
      echo "Parei aqui. Apague $f para baixar de novo, ou repita com ACEITAR_OUTRO_HASH=1 se confiar no arquivo." >&2; exit 1
    fi
  fi
done
