#!/usr/bin/env bash
# Execute a partir da raiz. A Godot pode retornar 0 mesmo com erro de script.
set -euo pipefail
log=$(mktemp)
trap 'rm -f "$log"' EXIT
validar() {
  timeout 90 godot --headless "$@" 2>&1 | tee "$log"
  if grep -qE 'SCRIPT ERROR:|^ERROR:' "$log"; then exit 1; fi
}
validar --import
for prova in mecanica usados pista frenagem ladeira arrancada interface corrida; do
  validar --fixed-fps 30 --script "testes/$prova.gd"
done
for prova in mapas garagem frota; do
  validar --fixed-fps 30 --script "testes/$prova.gd"
done
validar --fixed-fps 30 --script testes/corrida.gd -- farol
for carro in fusca uno palio golf hilux; do
  validar --fixed-fps 30 --script testes/corrida.gd -- "$carro"
done
