---
name: novo-mod-nativo
description: "Use para começar um mod nativo (Rust) ou só de conteúdo para o Starling com a DevTools: cria a pasta certa com Tools/novo_smod.py e explica o que cada arquivo faz."
---

# Novo mod nativo

```bash
python3 Tools/novo_smod.py meu_mod                       # nativo (Rust)
python3 Tools/novo_smod.py meu_mod --conteudo            # só assets/ e data/ (sem Rust)
python3 Tools/novo_smod.py meu_mod --geckolib            # nativo + RustGeckoLib embutida
python3 Tools/novo_smod.py meu_mod --original "Mod X" --destino ../port-x   # port, com créditos
python3 Tools/novo_smod.py --help                        # todas as opções
```
Sem argumentos, pergunta tudo. `--sdk <fonte do Starling>` usa o SDK local em vez de baixar.

## O que vem
- `sunrise-mod.toml`: id, créditos, `api = "0.2"`, `[native]` com o pin da DevTools.
- `Cargo.toml` e `src/lib.rs` com `/<id> debug` e a limpeza de estado no `server_stopped`.
- `assets/<id>/` e `data/<id>/` com lang `en_us` e `pt_br`.
- `AGENTS.md`: explica o Starling para um agente que nunca o viu. Leia antes de codar.
- Com `--geckolib`: `src/geckolib/` já ligada nos hooks, licença e documentação da lib.

## Antes de codar
- Não precisa de Rust? Talvez um **starmod** resolva (TOML + Lua, sem Rust):
  `python3 StarlingNative/ferramentas/novo_starmod.py meu_mod`.
- Siga a skill `padrao-rust-mod-nativo` e confirme cada API (skill `buscar-api-starling`).
- Porte de mod Java: skill `port-de-mod-neoforge`.
