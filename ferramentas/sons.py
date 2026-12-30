"""Amostras sintéticas curtas, geradas fora do jogo. As falas vêm de vozes.py."""
from pathlib import Path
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

# O boxer a ar tem batida irregular e o assobio da ventoinha; o diesel tem a
# pancada seca de cada combustão. Os três giros de cada um emendam sem salto.
def bandas(sinal,a,b):
    # volta contínua: filtra no espectro, que já é periódico
    e=np.fft.rfft(sinal);f=np.fft.rfftfreq(len(sinal),1/taxa);e*=np.exp(-np.clip((a-f)/(a*.25),0,9)**2-np.clip((f-b)/(b*.25),0,9)**2);return np.fft.irfft(e,len(sinal))
for rpm in [900,3000,6000]:
    t=np.arange(taxa*2)/taxa
    volta=t*rpm/60;f=2*np.pi*volta*2;chiado=np.random.default_rng(rpm).normal(size=len(t))
    pulso=np.abs(np.sin(np.pi*volta*2))**.35
    onda=sum(np.sin(f*k+k**2)*k**(-.95) for k in range(1,13))+.75*np.sin(f/2+.4)+.45*np.sin(f*1.5+1.1)+.22*np.sin(f*2.5)
    ventoinha=bandas(chiado,900,3400)*(.35+rpm/9000)+.16*np.sin(2*np.pi*round(rpm*.44)*t)
    salvar("boxer_"+str(rpm),np.tanh(onda*.8)*(.8+.2*pulso)+.42*ventoinha/np.max(np.abs(ventoinha)))
    queda=(volta*2)%1
    batida=bandas(chiado,1100,4200)*np.exp(-queda*9);batida/=np.max(np.abs(batida))
    onda=sum(np.sin(f*k+k**2*.7)*k**(-1.05) for k in range(1,11))+.3*np.sin(f/2)
    turbina=.05*np.sin(2*np.pi*(2400+round(rpm*.6))*t)
    salvar("diesel_"+str(rpm),np.tanh(onda*.7)+(.95 if rpm<2000 else .6)*batida+turbina)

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

# Canto de pneu em volta contínua: tons inteiros por segundo, com aspereza.
canto=sum(np.sin(2*np.pi*f*t+1.6*np.sin(2*np.pi*31*t)+k)*g for k,(f,g) in enumerate([(880,1),(947,.7),(1760,.25),(1893,.18)]))
salvar("canto",canto*(1+.18*np.sin(2*np.pi*13*t))+.35*sosfilt(butter(2,[700,3200],btype="bandpass",fs=taxa,output="sos"),ruido))

fase=2*np.pi*np.cumsum(34+114*np.sin(t*np.pi)**2)/taxa
salvar("acelerada",np.tanh(np.sin(fase)+.62*np.sin(fase*2)+.4*np.sin(fase*5))*np.sin(t*np.pi))
