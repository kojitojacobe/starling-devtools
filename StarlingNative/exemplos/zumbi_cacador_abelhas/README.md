# Zumbi Caçador de Abelhas

Exemplo de script Lua do StarlingNative.

- Usa `minecraft:zombie` como base e tira a IA vanilla com `[ai]` (não persegue jogadores).
- `behavior/scripts/mobs/zumbi_cacador_abelhas.lua` faz a IA no tick: procura a abelha mais perto,
  olha, persegue e golpeia; passeia quando não há abelha; foge de jogadores a menos de 4 blocos.
- Guarda o alvo, o número de abates e o "furioso" em `mob.vars` (cada zumbi tem os seus).
- `on_hurt`: metade do dano de ferroada. `on_attack`: dano dobrado contra abelhas.

Fontes em `fonte/`. Para recompilar (na pasta do StarlingNative):

```sh
python3 exemplos/empacotar.py zumbi_cacador_abelhas
```

O `.smod` gerado compila com `cargo check` (Starling 12.05). Ainda não testado no jogo.
