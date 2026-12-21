# Onde o código roda

Resposta curta: **todo script de starmod roda no servidor**. Alguns métodos, além disso, mandam
algo para a tela do jogador. E nem todo evento pode mexer no mundo.

## Servidor e cliente

O Minecraft (e o Starling) se divide em duas partes:

- o **servidor** decide o que acontece: onde cada mob está, quanto de vida tem, que bloco existe
  em cada lugar;
- o **cliente** é o jogo de cada jogador: desenha o mundo e manda o que o jogador faz.

Mesmo no single player existe um servidor, que roda escondido dentro do jogo. Por isso um starmod
funciona igual no single player e num servidor.

Os scripts (`on_tick`, `on_use`, as funções...) rodam **no servidor**. É lá que o mob anda, o item
cura e o bloco solta drops. O jogador vê o resultado porque o servidor avisa o cliente, como faz
com tudo no jogo.

A exceção é o [script de interface](../02-conteudo/interface.md#desenho-em-lua-script-de-interface)
(`on_draw`): ele roda **no jogo do jogador**, a cada quadro, e só desenha no HUD. Por isso não tem
acesso ao mundo, e o compilador recusa métodos como `:give()` dentro dele.

## Métodos com efeito no cliente

Alguns métodos mudam só o que **um jogador vê**, e isso precisa ser desenhado pelo jogo dele. O
script continua rodando no servidor: ele manda um aviso, e a parte do mesmo mod que roda no jogo do
jogador desenha. Na referência, esses métodos têm o selo **Efeito no cliente**:

| Grupo | Métodos |
| --- | --- |
| Telas | `:show_screen`, `:hide_screen`, `:flash`, `:show_text` |
| Câmera | `:view_from`, `:view_reset` |
| Filtros de tela | `:add_post_effect`, `:remove_post_effect`, `:clear_post_effects` |
| Animações do modelo | `:play_animation`, `:stop_animation` |
| Fotos | `:take_photo`, `:take_photo_into`, `:show_photo_list` |
| Interface (HUD) | `:show_ui`, `:hide_ui`, `:set_ui_value`, `:set_ui_text`, `:show_boss_bar`, `:hide_boss_bar`, `:toast`, `:set_sidebar`, `:clear_sidebar` |

Por isso, num servidor dedicado, instale o mesmo `.smod` **no servidor e no jogo de cada jogador**:
o servidor roda os scripts e o jogo do jogador desenha as telas, a interface, os filtros e as
animações.

## Só jogadores

Vários métodos só fazem sentido num jogador: chat (`:tell`), fome (`:set_food`), experiência,
modo de jogo, inventário completo, telas. Num mob, eles não fazem nada (ou devolvem o valor neutro:
`0`, `""`, `false`). Na referência, têm o selo **Só jogadores**. Para saber quem é jogador, use
`:is_player()`.

## Eventos com e sem acesso ao mundo

A maioria dos eventos roda num momento tranquilo do jogo e pode usar qualquer método. São os
eventos **com acesso ao mundo** (`on_tick`, `on_spawn`, `on_death`, `on_use`, `run`...).

Alguns eventos rodam **no meio de um cálculo do jogo**, como o dano sendo aplicado. Mexer no mundo
nessa hora poderia quebrar o cálculo, então o Starling não dá acesso a ele. São os eventos **sem
acesso ao mundo**: `on_hurt`, `on_attack`, `on_heal`, `on_fall`, `on_target`, `on_knockback`,
`on_totem` e `on_drown`. Neles valem só:

- contas e variáveis locais;
- `mob.vars` (ler e escrever);
- `mob:cooldown()` e `mob:age()`;
- `config()`;
- o `return` (o novo dano, a nova cura...).

Para reagir a um golpe com algo no mundo (som, partícula, contra-ataque), guarde em `mob.vars` e
faça no próximo `on_tick`:

```lua
vars = { apanhou = false, agressor = nil }

function on_hurt(mob, dano, fonte)
  mob.vars.apanhou = true
  mob.vars.agressor = fonte.attacker        -- aqui é só o id; no on_tick vira a entidade
end

function on_tick(mob)
  if mob.vars.apanhou then
    mob.vars.apanhou = false
    mob:play_sound("minecraft:entity.wolf.growl")
    local quem = mob.vars.agressor
    if quem ~= nil then
      mob:look_at(quem)
    end
  end
end
```

Se um evento sem acesso ao mundo chamar um método como `mob:play_sound()`, o compilador recusa com
a mensagem `precisa do mundo, e este evento roda sem acesso a ele`. Cada evento da
[referência](../04-referencia/eventos.md) tem o selo **Com acesso ao mundo** ou **Sem acesso ao
mundo**.

## Quando cada coisa acontece

- O jogo roda **20 ticks por segundo**. O `on_tick` de cada mob com script roda uma vez por tick.
- O `on_tick` de um efeito roda a cada tick para cada entidade com o efeito.
- O gatilho `timer` de uma função roda para cada jogador online, a cada `every` ticks.
- O estado em `vars` some quando o mob sai do mundo ou o servidor para. O que precisa ficar salvo
  vai em [Dados salvos](03-dados-salvos.md).
