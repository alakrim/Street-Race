"""Amostras sintéticas curtas, geradas fora do jogo. Requer eSpeak NG com pt-br."""
from pathlib import Path
import subprocess
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt

taxa = 22050
rng = np.random.default_rng(16)
def salvar(nome,sinal):
    write("audio/"+nome+".wav",taxa,np.int16(sinal/np.max(np.abs(sinal))*24200))

for rpm in [900,3000,6000]:
    t=np.arange(taxa*2)/taxa
    f=2*np.pi*t*rpm/30
    onda=sum(np.sin(f*k+np.sin(2*np.pi*t*3)*0.12+k**2)*k**(-0.77) for k in range(1,17))
    onda+=.35*np.sin(f/2)+.18*np.sin(f/4 if rpm%120==0 else f*1.5)
    salvar(str(rpm),np.tanh(onda*.82))

t=np.arange(taxa)/taxa
ruido=rng.normal(size=len(t))
baixo=sosfilt(butter(2,450,fs=taxa,output="sos"),ruido)
for nome,sinal in {
    "batida": (baixo*4+ruido*.2)*np.exp(-t*9)+np.sin(t*411)*np.exp(-t*20),
    "tec": (ruido+.5*np.sin(t*3811))*np.exp(-(t%.14)*125),
    "raspa": (.5*ruido+np.sign(np.sin(t*4690)))*(1+np.sin(t*270))*np.exp(-t*5),
    "vapor": ruido*np.exp(-t*2),
    "patina": np.sin(t*5300+4*np.sin(t*89))+.22*ruido,
    "partida": baixo+np.sin(t*390+np.sin(t*23)*7)*np.sin(t*19)
}.items():
    salvar(nome,sinal*np.minimum(1,(1-t)*15))

for i,frase in enumerate([
    "Vai pagar minha porta!", "Olha o retrovisor, rapaz!",
    "Arranhou! Pisei pouco na embreagem.", "Eita! Errei a marcha.",
    "Raspou embaixo!", "Ai, meu cárter!",
    "Vamos conferir esse carro.", "Fala, piloto! Vamos dar uma olhada?",
    "Ferveu! Tira o pé!", "A temperatura tá subindo!",
    "Ô, dá espaço!", "Tá me fechando, pô!",
    "Cuidado aí!", "Devagar, motorista!",
    "Era de senhorinha!", "Motor recém feito!",
    "Ih, morreu!", "Opa, deixa eu ligar de novo."
]):
    subprocess.run(["espeak-ng","-v","pt-br","-s","168","-p",str(35+(i//2)%4*9),"-w",str(Path("audio")/f"voz{i}.wav"),frase],check=True)

fase=2*np.pi*np.cumsum(34+114*np.sin(t*np.pi)**2)/taxa
salvar("acelerada",np.tanh(np.sin(fase)+.62*np.sin(fase*2)+.4*np.sin(fase*5))*np.sin(t*np.pi))
