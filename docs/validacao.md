# Validação da versão 0.1

Ambiente de desenvolvimento com Godot 4.7.2, Jolt, física a 120 Hz e renderização de compatibilidade. A suíte roda em uma cópia dos arquivos versionados, após importar os recursos. Os números abaixo descrevem a simulação em Linux. A opção `--fixed-fps` fixa o avanço do relógio do teste. Ela não mede desempenho gráfico.

| Ensaio | Resultado observado |
| --- | --- |
| Mecânica | 15 verificações, incluindo perda de compressão após redução, sincronização sem cabo, superaquecimento, freios e reparos |
| Aceleração sem esterçar | Colisão na curva com avaria da barra de direção e do radiador |
| Frenagem sem ABS | Rodas bloqueadas por 0,66 s com início a 35,3 km/h |
| Ladeira | Recuo de 3,6 cm em três segundos e saída a 21 km/h |
| Corrida com dois adversários | Duas voltas em 1min52s53, primeiro lugar, R$ 1.400 e abertura da oficina |
| Classificados | 20 ofertas simuladas, com perda financeira e defeitos herdados verificados |
| Interface | 9 verificações sem tela e uma adicional de áudio com renderização e saída de áudio virtual |
| Android | Exportação ARM64, assinatura de teste v2 e v3 válida, manifesto com permissão de vibração, 28 WAVs importados e duas fichas JSON |

A cena e os scripts compilados, extraídos do APK, também abriram na Godot para Linux em 1600 × 720. A validação móvel ainda exige instalação no aparelho, medição térmica e de tempo por quadro, confirmação da sensibilidade do volante e teste das pulsações no motor de vibração físico.

## Escopo

- Há dois conjuntos mecânicos em uma carroceria original. Ambos têm injeção eletrônica. A inspeção de usados é esquemática e o vendedor usa falas provisórias. A partida a frio de motor carburado fica para outra versão.
- O traçado, a cidade e a iluminação são procedurais e estilizados. Há poças localizadas, sem ciclo de chuva, tráfego civil ou uma simulação de pedestres. A reação de pedestre vem de uma posição na calçada.
- Impactos rígidos e raspadas alimentam falhas mecânicas. A carroceria não deforma nem solta peças. As falhas usam modelos simplificados, sem dados de bancada de motores reais.
- Os sons de motor misturam amostras sintéticas. As falas são temporárias. O diagnóstico cobre as peças implementadas. Não há catálogo completo de manutenção.
