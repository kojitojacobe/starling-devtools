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
| `on_mount(mob, veiculo, montando)` | sim | booleano | o mob sobe (montando = true) ou desce (false) de um veículo ou montaria; devolva false para impedir |
| `on_ridden(mob, passageiro, montando)` | sim | booleano | alguém sobe (montando = true) ou desce (false) do mob; devolva false para impedir |
| `on_tame(mob, jogador)` | sim | booleano | um jogador acertou a tentativa de domar o mob; devolva false para ela falhar |
| `on_breed(mob, parceiro, filhote)` | sim | — | o mob cruzou com outro (parceiro, filhote; o filhote pode ser nil) |
| `on_projectile(mob, projetil, tipo)` | sim | booleano | um projétil vai acertar o mob (o projétil, o tipo dele); devolva false para ele atravessar sem efeito |
| `on_equip(mob, encaixe, item)` | sim | — | um encaixe do equipamento do mob mudou (encaixe: main, off, head, chest, legs, feet, body ou saddle; o item novo, minecraft:air se ficou vazio) |
| `on_xp_drop(mob, quantidade)` | sim | número | o mob morreu e vai soltar experiência; devolva a nova quantidade (0 = nenhuma) |
| `on_teleport(mob, de, para)` | sim | — | o mob foi teleportado (de onde, para onde) |
| `on_knockback(mob, forca)` | não | número | o mob vai ser empurrado por um golpe (força); devolva a nova força (0 = sem empurrão) |
| `on_totem(mob)` | não | booleano | um Totem da Imortalidade vai salvar o mob; devolva false para o totem não agir |
| `on_drown(mob, dano)` | não | número | o mob vai tomar dano por afogamento (dano); devolva o novo dano (0 = não se afoga neste tick) |

## Item (`behavior/scripts/items/<item-id>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_use(jogador)` | sim | booleano | clique direito com o item na mão; devolva true para consumir o clique |
| `on_use_block(jogador, ponto, bloco)` | sim | booleano | clique direito num bloco com o item (centro do bloco, id do bloco); true consome |
| `on_hit(jogador, alvo)` | sim | booleano | o jogador bate numa entidade com o item; devolva false para cancelar |
| `on_break(jogador, ponto, bloco)` | sim | booleano | o jogador quebra um bloco com o item (centro do bloco, id); devolva false para impedir |
| `on_hold(jogador)` | sim | — | a cada tick com o item na mão principal |
| `on_consume(jogador)` | sim | — | terminou de usar o item (comer, beber) |
| `on_use_start(jogador)` | sim | booleano | começou a usar o item segurando o botão (comer, beber, puxar o arco, escudo); devolva false para impedir |
| `on_using(jogador, faltam)` | sim | — | a cada tick enquanto segura o uso (ticks que faltam para terminar) |
| `on_release(jogador, faltavam)` | sim | booleano | soltou o uso antes do fim, como ao atirar com o arco (ticks que faltavam); devolva false para o item não agir (o arco não atira) |
| `on_toss(jogador)` | sim | booleano | jogou o item no chão (tecla Q); devolva false para impedir |
| `on_pickup(jogador, quantidade)` | sim | — | pegou o item do chão (quantidade) |
| `on_craft(jogador, quantidade)` | sim | — | fabricou o item numa bancada (quantidade) |
| `on_smelt(jogador, quantidade)` | sim | — | tirou o item pronto de uma fornalha (quantidade) |
| `on_broken(jogador)` | sim | — | o item quebrou de tanto uso (ferramenta, arma, armadura) |
| `on_select(jogador, espaco)` | sim | — | passou a segurar o item ao trocar de espaço na barra (espaço, 1 a 9) |
| `on_critical(jogador, tipo, multiplicador)` | sim | número | acertou um golpe crítico com o item (tipo do alvo, multiplicador do dano, 1.5 no normal); devolva o novo multiplicador |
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
