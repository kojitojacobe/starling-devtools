<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Eventos

O 1º parâmetro é sempre a entidade dona do script; os outros podem ser omitidos.
Sem acesso ao mundo, valem só contas, `vars`, `:cooldown()`, `:age()` e `config()`.

## Mob (`behavior/scripts/<mob-id>.lua` e `scripts/vanilla/<nome>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_spawn(mob)` | sim | — | quando o mob nasce (não ao recarregar o mundo) |
| `on_tick(mob)` | sim | — | a cada tick (20 por segundo); é onde a IA roda |
| `on_death(mob, fonte)` | sim | — | quando o mob morre |
| `on_hurt(mob, dano, fonte)` | não | número | antes de o mob tomar dano; devolva o novo dano |
| `on_attack(mob, alvo, dano, tipo)` | não | número | antes de o mob ferir alguém; devolva o novo dano |
| `on_load(mob)` | sim | — | quando o mob volta ao carregar o mundo ou o chunk |
| `on_kill(mob, vitima, tipo)` | sim | — | quando o mob mata alguém (vítima, tipo da vítima) |
| `on_lightning(mob)` | sim | — | quando um raio atinge o mob |
| `on_interact(mob, item, jogador)` | sim | booleano | clique direito no mob (item na mão de quem clicou, quem clicou); devolva true para consumir o clique |
| `on_heal(mob, quanto)` | não | número | antes de o mob se curar; devolva a nova cura (0 cancela) |
| `on_fall(mob, distancia)` | não | número | quando o mob cai no chão (distância da queda); devolva a nova distância (0 = sem dano) |
| `on_target(mob, alvo)` | não | booleano | quando o mob escolhe um alvo novo; devolva false para recusar |

## Item (`behavior/scripts/items/<item-id>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_use(jogador)` | sim | booleano | clique direito com o item na mão; devolva true para consumir o clique |
| `on_use_block(jogador, ponto, bloco)` | sim | booleano | clique direito num bloco com o item (centro do bloco, id do bloco); true consome |
| `on_hit(jogador, alvo)` | sim | booleano | o jogador bate numa entidade com o item; devolva false para cancelar |
| `on_break(jogador, ponto, bloco)` | sim | booleano | o jogador quebra um bloco com o item (centro do bloco, id); devolva false para impedir |
| `on_hold(jogador)` | sim | — | a cada tick com o item na mão principal |
| `on_consume(jogador)` | sim | — | terminou de usar o item (comer, beber) |
| `on_screenshot(jogador)` | sim | — | F2 com o item na mão principal: a captura não vira PNG; dentro deste evento :take_photo() e :take_photo_into() usam a imagem da tela em vez dos raios |

## Bloco (`behavior/scripts/blocks/<bloco-id>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_use(jogador, ponto)` | sim | booleano | clique direito no bloco; devolva true para consumir o clique (o item da mão não é usado) |
| `on_break(jogador, ponto)` | sim | booleano | o jogador quebra o bloco; devolva false para impedir |
| `on_place(jogador, ponto)` | sim | booleano | o jogador coloca o bloco; devolva false para impedir |

## Efeito (`behavior/scripts/effects/<efeito>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_added(alvo, nivel)` | sim | — | o efeito começou na entidade (nível: 1 = I) |
| `on_tick(alvo, nivel)` | sim | — | a cada tick enquanto a entidade tem o efeito (nível) |
| `on_removed(alvo)` | sim | — | o efeito acabou ou foi tirado |

## Função (o script de um `behavior/func/<nome>.toml`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `run(jogador)` | sim | — | quando a função é executada (um dos gatilhos do TOML ou call()) |

Os parâmetros depois de `jogador` são os `args` do comando (veja [gatilhos.md](gatilhos.md)).
