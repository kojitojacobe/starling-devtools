---
name: geckolib-modelos
description: "Use quando um mod nativo do Starling precisa de modelos e animações do Blockbench (GeckoLib/Bedrock): como embutir e usar a RustGeckoLib da DevTools."
---

# Modelos e animações com a RustGeckoLib

A RustGeckoLib (`lib/RustGeckoLib/`, MIT, versão em `ilibs.toml` e `lib/RustGeckoLib/VERSION`) é
uma adaptação do GeckoLib 4.9.6 para o Starling: lê `.geo.json` e `.animation.json` do Blockbench
(formato GeckoLib/Bedrock) e anima entidades, blocos com block entity, itens, armaduras e o jogador.

## Embutir
```bash
python3 Tools/novo_smod.py meu_mod --geckolib   # cópia em src/geckolib/, já ligada nos hooks
```
Para um mod que já existe, copie a versão de `lib/RustGeckoLib/` (as versões de `ilibs.toml` e
`VERSION` precisam bater) e siga a seção "Instalação" do `lib/RustGeckoLib/README.md`.

## Arquivos
Seção 3 do README da lib: onde vão modelo, animação e textura (textura de até 512×512).

## Regras que evitam bug
- Animação de "tocar uma vez" com `LoopType::PlayOnce` explícito.
- Lógica do jogo não depende de evento de keyframe (pode não chegar); use o tick.
- Animação disparada pelo servidor passa pela sincronização da lib (seção 8), não por estado local.
- Créditos da GeckoLib e da RustGeckoLib no manifesto (o `novo_smod.py` já escreve).

## Starmod
Em starmod não precisa de Rust: `behavior/controls/*.toml` e `[visual]` do mob geram o código da
lib (veja `StarlingNative/docs/02-conteudo/controles-de-animacao.md`).
