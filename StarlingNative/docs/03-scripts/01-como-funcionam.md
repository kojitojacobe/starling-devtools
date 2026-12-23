# Como os scripts funcionam

Cada `behavior/scripts/mobs/<mob-id>.lua` dá comportamento ao mob de mesmo id. O Lua
**não roda dentro do jogo**: o compilador lê o script, confere os tipos e o
traduz para Rust (`src/script_<mob>.rs`, que chama `src/sm_rt.rs`). O `.smod` sai
só com Rust e o SDK do Starling: sem interpretador, sem `Cargo.lock`, sem
dependência do crates.io. Erros aparecem na compilação, com arquivo:linha:coluna,
todos de uma vez.

A IA roda no tick da entidade, no servidor. É o jeito que funciona no Starling
(goals de mod não movem nem enxergam; ver `DevTools/Documentacao/Erros/`). Para o
mob não brigar com a IA do template, use `[ai]` no TOML do mob.

```lua
local RAIO = 24                -- constante (só literais no topo)

vars = {                       -- variáveis de cada mob; duram entre ticks
  alvo = nil,                  -- nil = guarda uma entidade
  abates = 0,
  furioso = false,
  casa = vec(0, 0, 0),
}

local function passear(mob)    -- funções auxiliares
  if mob:cooldown("passeio", 100) then
    mob:move_to(mob:pos() + vec(math.random(-8, 8), 0, math.random(-8, 8)), 0.8)
  end
end

function on_tick(mob)
  local alvo = mob:nearest("minecraft:bee", RAIO)
  if alvo then
    mob:look_at(alvo)
    mob:move_to(alvo, 1.2)
    if mob:distance(alvo) < 2 and mob:cooldown("golpe", 20) then
      if mob:attack(alvo, 4) and not alvo:is_alive() then
        mob.vars.abates = mob.vars.abates + 1
      end
    end
  else
    passear(mob)
  end
end

function on_hurt(mob, dano, fonte)
  if fonte.damage_type == "minecraft:sting" then return dano * 0.5 end
end
```

Exemplos completos: `exemplos/zumbi_cacador_abelhas/` e `exemplos/opcoes/`. Mais na [galeria de exemplos](../exemplos/01-galeria.md).
(este usa todos os recursos e serve de teste de regressão).

## Onde cada script fica

| Arquivo | O que controla | Guia |
| --- | --- | --- |
| `behavior/scripts/mobs/<mob-id>.lua` | um mob novo | [03-scripts-de-mob.md](03-scripts-de-mob.md) |
| `behavior/scripts/vanilla/<nome>.lua` | um mob vanilla | [03-scripts-de-mob.md](03-scripts-de-mob.md) |
| `behavior/scripts/items/<item-id>.lua` | um item | [04-scripts-de-item.md](04-scripts-de-item.md) |
| `behavior/scripts/blocks/<bloco-id>.lua` | um bloco | [05-scripts-de-bloco.md](05-scripts-de-bloco.md) |
| `behavior/scripts/effects/<efeito>.lua` | um efeito | [06-scripts-de-efeito.md](06-scripts-de-efeito.md) |
| o `script` de um `behavior/func/<nome>.toml` | uma função (comando, timer, evento do jogador...) | [07-funcoes.md](07-funcoes.md) |

O que cada script pode chamar está em [../04-referencia/](../04-referencia/README.md).
