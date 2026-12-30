#!/usr/bin/env bash
# Gera mundo/carros/*.glb. Uso: GIRO_FONTES=/pasta PYTHON=python3 bash ferramentas/carros/gerar.sh [carros]
# A pasta de fontes tem glb/ (modelos do Sketchfab, com o identificador no nome do arquivo),
# tex/ (texturas 1K da Poly Haven) e wide_street_01.hdr. O Python precisa do pacote bpy 5.3.
set -euo pipefail
aqui=$(cd "$(dirname "$0")" && pwd)
export GIRO_FONTES=$(cd "${GIRO_FONTES:?informe a pasta de fontes}" && pwd)
py=${PYTHON:-python3}
saida=${SAIDA:-$aqui/../../mundo/carros}
mkdir -p "$saida"
cd "$aqui"
[ -f gol.blend ] || "$py" -I gol.py "$GIRO_FONTES"/glb/2b5c1ffec3b545168ab5280296cd5ffa.glb "$aqui/gol"
printf '%s\n' ${@:-chevette spazio uno kadett fusca gol} | xargs -P 4 -I{} "$py" -I frota.py {} "$saida"
