---
name: atualizar-versao-starling
description: "Use quando sair uma versão nova do Starling e a DevTools precisar acompanhar: copiar os crates, regerar a documentação da API, revisar o pin e o que quebra nos mods."
---

# Atualizar a DevTools para uma versão nova do Starling

1. **Ler o que mudou**: a lista oficial de mudanças da API vem no código do Starling
   (`docs/creators/api-changes/`). Anote o que quebra mods.
2. **Copiar os crates**: compile qualquer mod nativo contra o SDK novo (para gerar o OUT_DIR) e rode
   ```bash
   python3 -I Tools/atualizar_crates.py <checkout do Starling> <versão> [--out <OUT_DIR>]
   ```
   Cria `crates/starling-<versão>/` (com a licença do Starling e sem caminhos pessoais). Escreva o
   `INDICE.md` a partir do anterior.
3. **Regerar a doc da API** (guarde a antiga em `_arquivo/`; mantenha os `*-complemento.md` e `.skill`):
   ```bash
   python3 -I Tools/gerar_api_docs.py <fonte> <OUT_DIR> Documentacao/API
   ```
4. **Pin e referências**: `[native] sunrise` do `Tools/novo_smod.py`, `Tools/compilar.py`,
   `StarlingNative/core/native/` e o README; `buscar_api.py` usa a pasta mais nova de `crates/`.
5. **Conferir**: `python3 StarlingNative/testes/checar_cargo.py` (todos os exemplos) e o
   `compilar.py --cargo` de um mod de cada tipo.
6. **Libs**: a RustGeckoLib compila na versão nova? Atualize `lib/RustGeckoLib/VERSION` e
   `ilibs.toml` juntos.
7. **Registrar**: o que quebrou vai para `Documentacao/Erros/`; versão nova da DevTools com
   changelog (skill `versao-e-changelog`).

Se a versão nova do jogo não muda a API (só correções), não troque o pin: confirme que os mods
carregam e só atualize os textos.
