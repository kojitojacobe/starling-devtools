# Empacotamento e integração com Starling

O `.smod` é um ZIP determinístico, com datas e ordem fixas. A leitura do `.star` de
entrada tem limites de tamanho e rejeita caminhos inseguros, colisões de
maiúsculas/minúsculas, symlinks e conteúdo executável. O compilador gera os
arquivos de dados Sunrise e os assets namespaced em `assets/<addon-id>/`.

Para addons com GeckoLib, scripts, `invulnerable` ou `[ai]`, também gera
`Cargo.toml` (só com o SDK `sunrise-mod-api`), `src/lib.rs` e, conforme o caso,
`src/geckolib/` (cópia da RustGeckoLib), `src/sm_rt.rs` e `src/script_<mob>.rs`.
O manifesto leva `[native]` com o pin de Sunrise/Starling registrado em
`core/compiler/pipeline.py` (`SUNRISE_PIN`). Nada de `runtime/`, `mlua` ou
dependências do crates.io (que exigiriam `Cargo.lock` com versões já conhecidas
pelo launcher).

Todo o Rust gerado pelos exemplos passa no `cargo check` contra o Starling 12.05
(`testes/checar_cargo.py`). Compilar não garante que o comportamento
está certo dentro do jogo: isso só se sabe testando.

Depois de mudanças no adapter, o próximo passo de integração é usar a ferramenta
`cargo sunrise-mod` do checkout Starling para compilar um `.smod` de teste e
corrigir incompatibilidades com a API real. Esse comando pode levar bastante
tempo; prefira uma checagem direcionada e interrompa se ficar preso em download
ou build prolongado. Não altere o código de Starling como atalho para mascarar
uma limitação do compilador sem confirmar que essa mudança faz parte do escopo.
