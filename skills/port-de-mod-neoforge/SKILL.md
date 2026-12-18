---
name: port-de-mod-neoforge
description: "Use ao portar um mod NeoForge/Java para o Starling: como achar o equivalente de eventos e métodos, o que respeitar de licença e créditos, e como organizar o port."
---

# Port de mod NeoForge para o Starling

## Antes de começar
- Leia a licença do mod original. Port só com licença que permite (ou permissão do autor).
  Respeite pedidos do autor (ex.: não descompilar, não publicar sem revisão).
- Créditos do autor original no manifesto, no README e no changelog, sempre.
- Assets do original (texturas, modelos, sons) não são alterados nem apresentados como próprios.

## Achar o equivalente
1. `Documentacao/API/NeoForge-para-Starling.md`: evento ou método Java → hook do Starling ou
   método de Part, com o grau de confiança (`oficial`, `curado`, `media`, `baixa`). `baixa` exige
   ler o comentário do hook.
2. Confirme a assinatura nos crates: `python3 -I Tools/buscar_api.py <hook>`.
3. Sem equivalente: procure por palavra (`buscar_api.py --texto`), ou reescreva o comportamento com
   o que existe e documente a diferença no README do port.

## Organizar
- `projetos/<mod>/` com `original/`, `port/`, `docs/`, `versoes/`.
- Crie com `python3 Tools/novo_smod.py <id> --original "Nome do mod"`.
- Porte em lotes pequenos e testáveis (um sistema por vez), cada lote com versão própria.
- Não traduza Java linha a linha: IA de mob vai para o tick (skill `ia-de-mob-no-tick`), estado
  global é zerado no `server_stopped`, nada de `null`/`getInstance()`.
- Modelos e animações do Blockbench: skill `geckolib-modelos`.
