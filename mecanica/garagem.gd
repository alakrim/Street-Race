extends RefCounted

const ARQ := "user://garagem.json"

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
	for chave in ["turbo","anuncio","divida","orcamento"]:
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
	for id in dados.falhas:
		if not s.resistencia.has(id): return false
	for id in s.resistencia:
		if not dados.resistencia.has(id) or dados.resistencia[id]<=0 or not dados.desgaste.has(id):
			return false
	s.merge(dados,true)
	return true
