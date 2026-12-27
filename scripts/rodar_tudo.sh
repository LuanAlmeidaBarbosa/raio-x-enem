#!/usr/bin/env bash
# Refaz as contas do estudo a partir dos microdados do INEP. Python 3 puro (3.10 ou mais),
# sem pacotes externos. Tempo medido numa máquina de 4 núcleos: ~1h30 de download,
# ~3 min por ano de coleta (2025: +1h30 para descompactar o Deflate64 em Python puro),
# menos de 2 min para os passos 3 a 6. Disco: ~5 GB de zips + 2,1 GB temporários em 2025.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(cd "$S/.." && pwd)"
T="${ENEM_TRABALHO:-$RAIZ/trabalho}"
ANOS="${*:-2018 2019 2020 2021 2022 2023 2024 2025}"
nice -n 15 bash "$S/01_baixar.sh" $ANOS
for y in $ANOS; do
  nice -n 15 python3 -I "$S/02_coletar.py" "$y" "$T/inep/$y/microdados_enem_$y.zip"
done
for p in 03_analisar 04_faixa 05_histogramas_publicos 06_graficos; do
  nice -n 15 python3 -I "$S/$p.py"
done
