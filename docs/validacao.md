# Validação da versão 0.4.0

Ambiente de desenvolvimento com Godot 4.7.1, Jolt, física a 120 Hz e renderização de compatibilidade. A suíte roda em uma cópia dos arquivos versionados, após importar os recursos. Os números abaixo descrevem a simulação em Linux. A opção `--fixed-fps` fixa o avanço do relógio do teste. Ela não mede desempenho gráfico.

| Ensaio | Resultado observado |
| --- | --- |
| Mecânica | 21 verificações, incluindo embreagem por botão, ABS por nível, recusa de redução perigosa, migração da garagem, perda de compressão após redução, sincronização sem cabo, superaquecimento, freios e reparos |
| Aceleração sem esterçar | Colisão na curva com avaria da barra de direção e do radiador |
| Frenagem sem ABS | No manual completo, rodas bloqueadas por 0,90 s com início a 43,1 km/h |
| Frenagem com ABS | No automático, nenhuma roda parada a partir de 49,6 km/h até a parada |
| Ladeira | Recuo de 3,6 cm em três segundos e saída a 21 km/h |
| Arrancada pelo botão de volume | Soltar o botão sem acelerar leva o carro a 6,9 km/h em 4 s sem apagar; troca para a 2ª no manual fácil sem arranhar |
| Corrida com dois adversários | Os seis carros e o Gol Turbo completam as duas voltas nos dois mapas, sem avarias. O Gol faz 1min52s96 na Vila Nova |
| Frota em reta plana | 0 a 100 km/h, simulado e publicado: Uno 20,6 e 19,7 s; Gol 13,0 e 11,8 s; Golf 9,0 e 7,8 s; Hilux 12,8 e 12,1 s; Spazio 14,9 e 15,9 s. Os dez carros param de 80 km/h em 32 a 35 m sem rodar |
| Garagem | 15 verificações: migração, desgaste por carro e troca pela tela |
| Classificados | 20 ofertas simuladas, com perda financeira e defeitos herdados verificados |
| Interface | 17 verificações sem tela, incluindo escolha de nível, ré, arrasto pelo H, toque sem arrasto, arranhado e botões de volume, e uma adicional de áudio com renderização e saída de áudio virtual |
| Mapas | Recorde antigo migrado para a Vila Nova, mapa e recorde gravados e lidos, os dois mapas montados e escolhidos pela tela |
| Corrida na Ladeira do Farol | Gol em 1min53s82, primeiro lugar, sem falhas |
| Batidas na barreira | Em 35 batidas (`ferramentas/durabilidade.gd`), 15 não quebram nada, contra 11 antes |
| Falas | 36 falas transcritas pelo faster-whisper; o sotaque não foi avaliado por ouvido |
| Android | Exportação ARM64, assinatura de teste v2 e v3 válida, manifesto com permissão de vibração, WAVs importados e fichas JSON |

A cena e os scripts compilados, extraídos do APK, também abriram na Godot para Linux em 1600 × 720. A validação móvel ainda exige instalação no aparelho, medição térmica e de tempo por quadro, confirmação da sensibilidade do volante com 40° de inclinação, teste dos botões de volume em aparelhos de fabricantes diferentes e teste das pulsações no motor de vibração físico.

Peso de cada quadro, somadas as sombras, em oito pontos da pista (1600 × 720 no Linux, com três carros na tela):

| Versão | Chamadas de desenho | Triângulos | Memória de textura |
| --- | --- | --- | --- |
| 0.2 | 131 a 140 | 155 a 188 mil | 32 MB |
| 0.3.0 | 216 a 247 | 348 a 376 mil | 77 MB |
| 0.3.1 | 156 a 185 | 204 a 230 mil | 62 MB |
| 0.3.2 | 156 a 185 | 205 a 231 mil | 62 MB |

A tabela usa Chevette e Kadett como rivais. Com o Uno e o Fusca, os dois rivais refeitos na 0.3.2, a versão 0.3.1 desenhava de 206 a 232 mil triângulos e a 0.3.2 desenha de 212 a 238 mil, com o mesmo número de chamadas.

O tempo de quadro em aparelho ainda não foi medido.

Depois da 0.3.2, com a câmera mais próxima e os cortes de geometria, a análise em três pontos da Vila Nova passou de 234 para 190 mil triângulos por quadro, com as mesmas chamadas de desenho (cerca de 171), e a memória de textura de 62 para 57 MB.

Na 0.4.0, em oito pontos da Vila Nova, a média fica entre 202 e 208 mil triângulos e entre 181 e 184 chamadas, dirigindo Gol, Golf ou Hilux.

Em aberto: de perto, a sombra parece descolada dos pneus, embora a física ponha as rodas no chão com erro de 1 mm.

## Escopo

- Cada carro tem a sua ficha mecânica, com marchas e distribuição de peso estimadas. Os carburados ligam como os de injeção. A inspeção de usados é esquemática e o vendedor tem duas falas por mapa. A partida a frio de motor carburado fica para outra versão.
- O traçado e a cidade são procedurais, com texturas fotográficas. O céu e os reflexos vêm de uma panorâmica HDR. Há poças localizadas, sem ciclo de chuva, tráfego civil ou uma simulação de pedestres. A reação de pedestre vem de uma posição na calçada.
- Impactos rígidos e raspadas alimentam falhas mecânicas. A carroceria não deforma nem solta peças. As falhas usam modelos simplificados, sem dados de bancada de motores reais.
- Os sons de motor misturam amostras sintéticas. As falas são de vozes sintéticas. O diagnóstico cobre as peças implementadas. Não há catálogo completo de manutenção.
