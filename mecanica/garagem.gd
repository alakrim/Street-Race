extends RefCounted

const ARQ := "user://garagem.json"
const Sim = preload("res://mecanica/simulador.gd")
# O que é de quem joga. O resto da garagem (desgaste, avarias, combustível) é do carro.
const DONO := ["versao","vagas","saldo","mapa","recordes","nivel","novato","emb_tela","volume","som","sensor","divida","anuncio","orcamento"]

# O Gol e o Gol Turbo dividem a mesma vaga: um entra na troca pelo outro.
static func vaga(carro: String) -> String:
	return "gol" if carro=="gol_turbo" else carro

# Carro que está na vaga: o guardado, se já foi usado, ou um novo.
static func na_vaga(s: Dictionary, id: String) -> String:
	if vaga(s.carro)==id: return s.carro
	return s.vagas[id].carro if s.vagas.has(id) else id

# Guarda o carro atual do jeito que está e tira o outro da vaga.
static func trocar(s: Dictionary, id: String) -> bool:
	if vaga(s.carro)==id: return false
	var guardado := {}
	for chave in s:
		if not chave in DONO: guardado[chave] = s[chave]
	var outro: Dictionary = s.vagas[id] if s.vagas.has(id) else Sim.new(id).s
	s.vagas.erase(id)
	s.vagas[vaga(s.carro)] = guardado.duplicate(true)
	for chave in guardado: s[chave] = outro[chave]
	return true

static func carro_valido(dados, s: Dictionary) -> bool:
	if not dados is Dictionary or not FileAccess.file_exists("res://mecanica/fichas/%s.json"%dados.get("carro","")):
		return false
	for chave in s:
		if chave in DONO: continue
		if not dados.has(chave) or typeof(dados[chave])!=typeof(s[chave]) and not (typeof(s[chave]) in [TYPE_INT,TYPE_FLOAT] and typeof(dados[chave]) in [TYPE_INT,TYPE_FLOAT]):
			return false
	for id in dados.falhas:
		if not s.resistencia.has(id): return false
	for id in s.resistencia:
		if not dados.resistencia.has(id) or dados.resistencia[id]<=0 or not dados.desgaste.has(id):
			return false
	return true

static func salvar(s: Dictionary, caminho := ARQ) -> bool:
	var tmp := caminho+".novo"
	var f := FileAccess.open(tmp,FileAccess.WRITE)
	if not f: return false
	f.store_string(JSON.stringify(s))
	f.flush()
	var ok := f.get_error()==OK
	f.close()
	return ok and DirAccess.rename_absolute(tmp,caminho)==OK

static func carregar(s: Dictionary, caminho := ARQ) -> bool:
	if not FileAccess.file_exists(caminho):
		return false
	var dados = JSON.parse_string(FileAccess.get_file_as_string(caminho))
	if not dados is Dictionary or dados.get("versao")!=s.versao:
		return false
	# Atualiza garagens anteriores à introdução dos usados.
	# Antes das fichas por carro só havia o Gol e o Gol Turbo.
	if not dados.has("carro"): dados.carro = "gol_turbo" if dados.get("turbo",false) else "gol"
	dados.erase("turbo")
	if not dados.get("vagas") is Dictionary: dados.vagas = {}
	for chave in ["anuncio","divida","orcamento"]:
		if not dados.has(chave): dados[chave] = s[chave]
	# Garagens anteriores aos níveis: assistido vira automático, manual vira completo.
	if not dados.has("nivel"):
		dados.nivel = 0 if dados.get("ajuda",true) else 2
		dados.novato = false
	dados.erase("ajuda")
	for chave in ["novato","emb_tela","volume"]:
		if not dados.has(chave): dados[chave] = s[chave]
	# Garagens de um mapa só: o recorde guardado era o da Vila Nova.
	if not dados.has("mapa"): dados.mapa = "vila_nova"
	if not dados.has("recordes"):
		var antigo = dados.get("melhor",0.0)
		dados.recordes = {"vila_nova":antigo} if antigo is float and antigo>0 else {}
	dados.erase("melhor")
	dados.mapa = preload("res://mundo/mapas.gd").valido(dados.mapa)
	dados.nivel = clampi(int(dados.nivel),0,2)
	if not dados.get("resistencia") is Dictionary or not dados.get("desgaste") is Dictionary:
		return false
	for id in ["tuchos","aneis","bicos","cabo"]:
		if not dados.resistencia.has(id):
			dados.resistencia[id] = 1.0
			dados.desgaste[id] = 0.0
	for chave in s:
		if not dados.has(chave) or typeof(dados[chave])!=typeof(s[chave]) and not (typeof(s[chave]) in [TYPE_INT,TYPE_FLOAT] and typeof(dados[chave]) in [TYPE_INT,TYPE_FLOAT]):
			return false
	if not carro_valido(dados,s): return false
	for id in dados.vagas.keys():
		if not carro_valido(dados.vagas[id],s) or vaga(dados.vagas[id].carro)!=id or id==vaga(dados.carro):
			dados.vagas.erase(id)
	s.merge(dados,true)
	return true
