---
name: buscar-api-starling
description: "Use antes de escrever qualquer chamada à API de mods do Starling (hook, handle, método de host, tipo): confirma nome e assinatura nos crates da DevTools em vez de adivinhar."
---

# Buscar a API do Starling

Ordem de confiança:
1. `crates/starling-12.05/` (cópia dos crates da API + `gerado/`, a API gerada no build).
   Se não está ali, não existe.
2. `Documentacao/Lacunas/` (APIs achadas fora da doc, já conferidas).
3. `Documentacao/API/` (atalho por tema; pode estar incompleta).

## Comandos
```bash
python3 -I Tools/buscar_api.py hurt                    # qualquer nome: método, hook, tipo
python3 -I Tools/buscar_api.py LivingRef::knockback    # assinatura + comentário oficial + arquivo:linha
python3 -I Tools/buscar_api.py --metodos PlayerRef     # todos os métodos de um handle
python3 -I Tools/buscar_api.py --texto scoreboard      # procura nos comentários oficiais
```
Mapa da pasta: `crates/starling-12.05/INDICE.md`. Handles principais: `EntityRef`, `LivingRef`,
`PlayerRef`, `MobRef`, `LevelRef`, `ItemStack`; o host do servidor reúne áreas como
`ScoreboardServerHost` (em `sunrise-mod-vocab/src/host/`).

## Leia o comentário inteiro
- `Side: server/client/both`: chamar do lado errado devolve `None`/`false` sem erro.
- O que devolve em cada caso (`None` para handle velho, `false` quando recusa).
- Se pede `&mut dyn ServerHost` mesmo sendo leitura (ex.: `uuid`, `arrow_count`).
- `#[non_exhaustive]` em enums: `match` com `_ =>`.

## Achou fora da doc?
Confira que não é `#[doc(hidden)]` e registre em `Documentacao/Lacunas/README.md` (fonte,
assinatura, exemplo) e no complemento da página da API onde alguém procuraria.
