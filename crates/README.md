# crates/: a API de mods do Starling, direto do código

Uma pasta por versão do Starling (`starling-<versão>/`), cada uma com:

- os crates que um mod enxerga (`sunrise-mod-api`, `sunrise-mod-vocab`, `sunrise-mod-api-macros`, e `sunrise-core`/`sunrise-mod-runtime`, que o `mod_api` reexporta), sem testes;
- `gerado/`: a API como o mod a vê (trait `Hooks`, eventos, métodos dos handles), que o Starling gera na compilação;
- `VERSAO.toml` (de onde veio) e `INDICE.md` (onde está cada coisa).

Ordem de confiança: **crate > `Documentacao/Lacunas/` > `Documentacao/API/`**. A doc de API é
um atalho para achar nomes; a palavra final é o crate.

- Buscar: `python3 -I DevTools/Tools/buscar_api.py <nome>` (padrão: a versão mais nova).
- Versão nova do Starling: `python3 -I DevTools/Tools/atualizar_crates.py <checkout> <versão>`,
  depois copie e confira o `INDICE.md`. Não apague a pasta da versão anterior enquanto houver
  mod com o pin antigo.

| Pasta | Starling | Pin Sunrise |
| --- | --- | --- |
| [starling-12.05/](starling-12.05/INDICE.md) | preview-2026.12.05 | `7a34d592` |
