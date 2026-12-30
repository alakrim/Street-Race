"""Gera as falas do jogo com vozes neurais, fora do aparelho.

Modelos (baixar antes, cada um em sua pasta):
  Piper pt_BR (huggingface.co/rhasspy/piper-voices, pt/pt_BR):
    faber-medium, cadu-medium, jeff-medium (dados CC0) e
    edresson-medium (TTS-Portuguese Corpus, CC BY 4.0)
  Kokoro-82M v1.0, voz pf_dora (Apache 2.0), pelos arquivos de
    github.com/thewh1teagle/kokoro-onnx (model-files-v1.0)
  Conferência: Systran/faster-whisper-small (MIT)

Requer: pip install piper-tts kokoro-onnx faster-whisper numpy scipy
Uso, na raiz do projeto:
  python ferramentas/vozes.py PASTA_PIPER PASTA_KOKORO [PASTA_WHISPER] [mapa[:i,j]]

O sotaque sai da fonética. O eSpeak pt-br já fala como paulistano (t e d
chiados antes de i, r batido no fim de sílaba). Para o Recife, t e d ficam
secos, o s de fim de sílaba chia, o r de fim de sílaba é aspirado e as
vogais antes da tônica abrem.
"""
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

TAXA = 22050
# Ordem dos arquivos 0.wav a 17.wav: duas falas por situação.
# impacto, arranhou, carter, oficina, calor, fechada, pedestre, vendedor, apagou
PAPEIS = ["rival", "carona", "carona", "mecanico", "carona", "rival", "pedestre", "vendedor", "carona"]
FALAS = {
    "vila_nova": [
        "Olha a minha porta, meu! Cê tá louco?", "Presta atenção, mano! Vai pagar o prejuízo!",
        "Ih, arranhou feio! Pisa na embreagem, meu!", "Nossa, que marcha mal engatada!",
        "Putz, raspou embaixo!", "Ai, meu cárter! Mó prejuízo, véi.",
        "Encosta aí, vamos dar uma olhada nesse carro.", "Fala, chefe! Deixa eu ver o estrago.",
        "Ferveu, mano! Tira o pé!", "Meu, a temperatura tá lá em cima!",
        "Sai da frente, tiozão!", "Tá me fechando, mano? Que isso!",
        "Cuidado aí, meu! Tem gente na calçada!", "Devagar, hein! Isso aqui não é Interlagos!",
        "Esse aqui é filé, mano. Era de uma senhorinha.", "Motor zerado, meu! Pode confiar.",
        "Ih, morreu! Que vergonha, meu.", "Peraí, peraí, deixa eu dar partida de novo.",
    ],
    "farol": [
        "Oxe! Tá doido, é? Olha a minha porta!", "Vixe Maria! Tu vai pagar esse estrago, visse?",
        "Eita, arranhou! Pisa direito nessa embreagem, homem!", "Oxente, que marcha foi essa?",
        "Eita, bateu embaixo!", "Ai, meu cárter! Que prejuízo da gota!",
        "Chega mais, que eu vou dar uma olhada nesse carro.", "Diz aí, meu velho! O que foi que houve?",
        "Ferveu, bicho! Tira o pé, tira o pé!", "Oxe, o bichinho tá fervendo de quente!",
        "Sai do meio, abestalhado!", "Tá me fechando, é, cabra?",
        "Ei, menino! Cuidado com o carro!", "Devagar, moço! Tu quer matar alguém?",
        "Esse aqui é arretado, visse? Era de uma velhinha.", "Motor novinho, meu filho. Pode levar sem medo.",
        "Oxe, morreu o bichinho!", "Peraí, que eu vou dar a partida de novo, visse?",
    ],
}
# Quem fala em cada mapa: modelo e ritmo (maior é mais lento).
ELENCO = {
    "vila_nova": {"rival": ("cadu", 0.92), "carona": ("faber", 0.95), "mecanico": ("jeff", 1.0),
                  "vendedor": ("edresson", 0.95), "pedestre": ("pf_dora", 1.0)},
    "farol": {"rival": ("edresson", 0.98), "carona": ("jeff", 1.03), "mecanico": ("cadu", 1.06),
              "vendedor": ("faber", 1.04), "pedestre": ("pf_dora", 1.08)},
}
VOGAIS = "aeiouɐɛɔɪʊ"


def recife(f: str) -> str:
    f = f.replace("tʃ", "t").replace("dʒ", "d").replace("x", "h")
    palavras = []
    for p in f.split(" "):
        # Pré-tônicas abertas, fora das nasais e dos ditongos.
        if "ˈ" in p:
            antes, depois = p.split("ˈ", 1)
            antes = re.sub("e(?![̃ɪʊ])", "ɛ", antes)
            antes = re.sub("(?<!ʊ)o(?![̃ɪʊ])", "ɔ", antes)
            p = antes + "ˈ" + depois
        palavras.append(p)
    f = " ".join(palavras)
    fim_de_silaba = r"(?=ˈ?ˌ?[ptkfsʃ]|[,.!?;:]|$)"
    f = re.sub("s" + fim_de_silaba, "ʃ", f)
    f = re.sub(r"z(?=ˈ?ˌ?[bdɡvmnlʒ])", "ʒ", f)
    f = re.sub(r"ɾ(?=ˈ?ˌ?[ptkbdɡfsʃvzʒmnl]|[,.!?;:]|$)", "h", f)
    return f


def limpar(audio: np.ndarray, taxa: int) -> np.ndarray:
    audio = audio.astype(np.float32)
    if taxa != TAXA:
        audio = resample_poly(audio, TAXA, taxa)
    forte = np.flatnonzero(np.abs(audio) > np.abs(audio).max() * 0.025)
    audio = audio[max(0, forte[0] - 300): forte[-1] + 1500]
    audio = audio / np.abs(audio).max()
    # Compressão leve, para se ouvir por cima do motor.
    audio = np.tanh(audio * 1.7) / np.tanh(1.7)
    n = min(200, len(audio) // 4)
    audio[:n] *= np.linspace(0, 1, n)
    audio[-n:] *= np.linspace(1, 0, n)
    return np.int16(audio * 27000)


def normal(t: str) -> list:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


def erro(esperado: str, ouvido: str) -> float:
    """Fração de letras erradas (distância de edição sobre o texto sem espaços)."""
    a, b = "".join(normal(esperado)), "".join(normal(ouvido))
    linha = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        nova = [i]
        for j, cb in enumerate(b, 1):
            nova.append(min(linha[j] + 1, nova[-1] + 1, linha[j - 1] + (ca != cb)))
        linha = nova
    return linha[-1] / max(1, len(a))


def main():
    from piper import PiperVoice, SynthesisConfig
    from kokoro_onnx import Kokoro

    piper, kokoro = Path(sys.argv[1]), Path(sys.argv[2])
    ouvinte = None
    if len(sys.argv) > 3:
        from faster_whisper import WhisperModel
        ouvinte = WhisperModel(sys.argv[3], device="cpu", compute_type="int8", cpu_threads=2)
    vozes = {n: PiperVoice.load(str(next(piper.glob(f"pt_BR-{n}-*.onnx"))))
             for n in ["faber", "cadu", "jeff", "edresson"]}
    base = vozes["faber"]
    dora = Kokoro(str(kokoro / "kokoro-v1.0.onnx"), str(kokoro / "voices-v1.0.bin"))
    # "farol" refaz um mapa; "farol:4,5" só as falas 4 e 5.
    pedido = dict((a.split(":") + [""])[:2] for a in sys.argv[4:])
    for mapa in [a for a in FALAS if not pedido or a in pedido]:
        pasta = Path("audio/vozes") / mapa
        pasta.mkdir(parents=True, exist_ok=True)
        for i, frase in enumerate(FALAS[mapa]):
            if pedido.get(mapa) and str(i) not in pedido[mapa].split(","):
                continue
            nome, ritmo = ELENCO[mapa][PAPEIS[i // 2]]
            fonemas = ["".join(s) for s in base.phonemize(frase)]
            if mapa == "farol":
                fonemas = [recife(s) for s in fonemas]
            melhor = None
            for tentativa in range(6 if ouvinte else 1):
                if nome == "pf_dora":
                    audio, taxa = dora.create(" ".join(fonemas), voice=nome, is_phonemes=True,
                                              speed=(1.0 + 0.05 * (tentativa % 3)) / ritmo)
                else:
                    voz = vozes[nome]
                    cfg = SynthesisConfig(length_scale=ritmo * (1.0 + 0.04 * (tentativa % 3)),
                                          noise_scale=0.6, noise_w_scale=0.6)
                    audio = np.concatenate([
                        voz.phoneme_ids_to_audio(voz.phonemes_to_ids(list(s)), cfg) for s in fonemas])
                    taxa = voz.config.sample_rate
                audio = limpar(audio, taxa)
                nota, ouvido = 0.0, ""
                if ouvinte:
                    # O Whisper recebe o sinal pronto, em 16 kHz.
                    sinal = resample_poly(audio / 32768.0, 16000, TAXA).astype(np.float32)
                    trechos, _ = ouvinte.transcribe(sinal, language="pt", beam_size=3)
                    ouvido = " ".join(t.text.strip() for t in trechos)
                    nota = erro(frase, ouvido)
                if melhor is None or nota < melhor[0]:
                    melhor = (nota, audio, ouvido)
                if nota < 0.04:
                    break
            wavfile.write(pasta / f"{i}.wav", TAXA, melhor[1])
            print(f"{mapa}/{i:2d} {nome:8s} {len(melhor[1]) / TAXA:4.1f}s erro {melhor[0]:.2f} | {frase} | {melhor[2]}", flush=True)


if __name__ == "__main__":
    main()
