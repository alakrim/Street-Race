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
