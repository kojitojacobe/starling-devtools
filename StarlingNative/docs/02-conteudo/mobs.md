# Mobs

Cada `behavior/mobs/<arquivo>.toml` declara um mob. Exemplo:

```toml
id = "new_mob"
name = "New Mob"
base = "minecraft:zombie"
invulnerable = false
shadow_radius = 0.6
shadow_strength = 1.0
tags = ["minecraft:undead"]
spawn_egg = true

[attributes]
"minecraft:max_health" = 20.0
"minecraft:movement_speed" = 0.25
"minecraft:attack_damage" = 3.0

[visual]
texture = "assets/textures/entity/new_mob.png"
model = "assets/geo/entity/new_mob.geo.json"
animation = "assets/animations/entity/new_mob.animation.json"

[animations]
idle = "animation.new_mob.idle"
walk = "animation.new_mob.walk"
death = "animation.new_mob.death"
water = "animation.new_mob.swim"
baby = "animation.new_mob.baby"

[sounds]
ambient = "minecraft:entity.zombie.ambient"
hurt = "minecraft:entity.zombie.hurt"
death = "minecraft:entity.zombie.death"
step = "minecraft:entity.zombie.step"

[[drops]]
item = "minecraft:rotten_flesh"
min_count = 0
max_count = 2
chance = 0.5
```

Só `base` é obrigatório. Ele aceita `minecraft:zombie`,
`minecraft:skeleton`, `minecraft:drowned`, `minecraft:villager`,
`minecraft:wandering_trader`, `minecraft:wolf`, `minecraft:cat` ou
`minecraft:parrot`, os templates vivos suportados pelo Starling. O tipo herda
classe, tamanho, modelo, textura, sons, comportamento e goals do template; os
atributos são próprios. Wolf, cat e parrot mantêm o comportamento domesticável;
skeleton e drowned mantêm seus comportamentos especiais. O id é
o de `id` ou, sem ele, o nome do arquivo.
`[attributes]` pode substituir atributos numéricos aceitos pelo compilador;
valores omitidos continuam herdados do template. Os atributos reconhecidos no
momento são `minecraft:max_health`, `minecraft:movement_speed`,
`minecraft:attack_damage`, `minecraft:follow_range`,
`minecraft:knockback_resistance`, `minecraft:armor`,
`minecraft:armor_toughness`, `minecraft:step_height`,
`minecraft:spawn_reinforcements` e `minecraft:scale`. O atributo `scale` altera
o tamanho efetivo conforme o suporte da entidade base. A lista de implementação fica em
`core/behaviors/mobs.py` (`ATTRIBUTES`). Não adicione um atributo a esta página sem
confirmar que essa lista e a saída gerada o suportam.

`name`, `allowed_in_peaceful`, `invulnerable`, `shadow_radius` e
`shadow_strength` são opcionais. `invulnerable = true` gera um hook nativo que
zera o dano recebido pela entidade. Os raios/sombras precisam ser números finitos
não negativos. `[sounds]` aceita `ambient`, `hurt`, `death` e `step`; cada valor
deve ser `none` ou um id namespace/caminho. `tags` aceita IDs completos
de tags de entidade; o compilador acrescenta o mob às tags declaradas, inclusive
tags vanilla como `minecraft:undead`.
Regras que viram código (hooks nativos), também opcionais e no topo do arquivo:

```toml
size = [0.6, 4.5, 3.825]   # largura, altura e (opcional) altura dos olhos; padrão dos olhos: 85% da altura
persistent = true          # não some sozinho por distância (despawn negado)
convert = false            # não vira outro mob (zumbi afogado, aldeão no raio...)
immune = ["minecraft:fall", "minecraft:lava", "meumod:fervura"]   # tipos de dano que não chegam
spectator_shader = "noturna"   # filtro de tela de quem olha pelos olhos dele, no modo espectador
seats = [[0, 1.2, 0.3], [0, 1.2, -0.6]]   # onde sentam o 1º e o 2º passageiro: [lado, altura, frente]
```

## Mob que se pilota

`seats` diz onde o quadril de quem monta fica, em blocos a partir dos pés do mob. Os lugares giram com ele e
crescem com `minecraft:scale`. Quem sobe e para onde o mob vai é o script que decide: `jogador:ride(mob)` monta e
`jogador:move_input()` diz o que o jogador aperta, no teclado, no controle ou no toque.

```lua
function on_interact(mob, item, jogador)
  jogador:ride(mob)
  return true
end

function on_tick(mob)
  for _, jogador in ipairs(mob:passengers()) do
    local aperta = jogador:move_input()   -- x = direita, y = pulo, z = frente
    local olha = jogador:look_dir()
    mob:set_rotation(jogador:yaw(), 0)
    mob:set_velocity(vec(olha.x * aperta.z * 0.4, mob:velocity().y, olha.z * aperta.z * 0.4))
  end
end
```

Agachar desmonta, como em qualquer montaria.

Em `[visual]`, `glow = "assets/textures/entity/olhos.png"` acrescenta uma camada
que brilha no escuro (os olhos do Boiled One): a textura tem o mesmo molde da
principal, transparente onde não brilha.

Um mob pode ter várias aparências e trocar entre elas pelo script. Cada uma é uma tabela
`[visual.variants.<nome>]`, com `texture` e, se quiser, `glow` e `model` próprios:

```toml
[visual.variants.angry]
texture = "assets/textures/entity/bicho_bravo.png"
```

```lua
function on_tick(mob)
  if mob:target() ~= nil then
    mob:set_variant("angry")          -- todos os jogadores veem
  else
    mob:set_variant("default")
  end
end
```

Olhos que brilham, manchas ou roupas que se combinam com várias peles ficam em
[camadas](../propriedades/05-mobs.md#camadas-visuallayersnome).

A aparência fica salva com o mob. `mob:variant()` diz qual é a de agora, e `"default"` é a de
`[visual]`. Com uma lista de texturas, elas tocam em sequência. `billboard = true` em
`[visual]` deixa uma figura plana sempre de frente para quem olha. As propriedades estão em
[Mobs](../propriedades/05-mobs.md). Ainda não foi testado no jogo.

`spawn_egg = true` gera um ovo de spawn para a entidade e o inclui na aba
criativa StarlingNative. Para escolher as cores (como o ovo do Boiled One), troque por
uma tabela:

```toml
[spawn_egg]
base_color = "#3B5B2A"   # casca
spot_color = "#8FBF5A"   # manchas
```

O compilador pinta a textura 16x16 do ovo (formato clássico: borda, casca, brilho e
manchas) com essas cores. Sem cores, o ovo sai cinza. Para usar um desenho próprio:

```toml
[spawn_egg]
texture = "assets/textures/item/meu_ovo.png"
```

Use `texture` ou as cores, não os dois.

Cada tabela opcional `[[drops]]` adiciona uma entrada à tabela de loot padrão do
mob (`data/<addon-id>/loot_table/entities/<mob-id>.json`). `item` é obrigatório;
`min_count` e `max_count` definem uma quantidade uniforme (ambos padrão `1`) e
`chance` opcional varia de `0` a `1`. Itens StarlingNative inexistentes são recusados.

Quando `uses_geckolib = true`, `[visual]` é obrigatório e exige textura PNG,
modelo `.geo.json` e animação `.animation.json` existentes no `.star`. O JSON de
modelo/animação também passa por validação estrutural. Cada id declarado em
`[animations]` tem de existir na tabela `animations` do arquivo de animação.
`idle` e `walk` são necessários; outros nomes são livres (`run`, `roar`...) e
servem aos controls. Sem um arquivo de controls, o renderer usa as que foram
declaradas: `death` ao morrer (toca uma vez e para no fim), `hurt` enquanto pisca
vermelho, `water`, `baby`, `walk` em movimento e `idle` parado.

Os mobs GeckoLib levam uma cópia da RustGeckoLib (`DevTools/lib/RustGeckoLib`,
versão em `VERSION`) em `src/geckolib/`, com `LICENSE-RustGeckoLib` e o crédito no
manifesto. Não é dependência do crates.io nem um mod à parte. Para
herdar o visual da entidade definida em `base` sem GeckoLib, omita `[visual]` e use
`uses_geckolib = false`.

O mob declarativo gera `data/<addon-id>/sunrise/entity_type/<mob-id>.json`, com
`template` igual ao valor de `base`. O compilador só aceita templates
vivos que o Starling documenta; propriedades não suportadas, como hostilidade,
gravidade ou abertura de portas, não devem ser silenciosamente aceitas.

A entidade herda as metas de IA (goals) do template. Para tirá-las e deixar a IA
com um script, use `[ai]`:

```toml
[ai]
vanilla_goals = false    # tira andar, atacar, passear... do template
vanilla_targets = false  # tira a escolha de alvo (ex.: o zumbi para de caçar jogadores)
```

As duas são opcionais (padrão `true`). Os goals saem quando o mob entra no mundo
(também ao carregar um chunk): o Starling só aceita mexer neles nesse momento,
nunca no tick.

## Partes do corpo que recebem golpes

Num mob grande, a cabeça e a cauda ficam fora da caixa de `size` e os golpes passam direto. `[[hitboxes]]` põe
caixas nelas (até 16):

```toml
[[hitboxes]]
name = "head"
position = [0, 0.6, 1.5]   # lado, altura e frente, em blocos a partir dos pés, com escala 1
size = 0.5                 # o lado da caixa
damage = 1.5               # a cabeça recebe 50% a mais
```

Elas giram com o corpo, crescem com `"minecraft:scale"` e não empurram ninguém. Clicar numa parte chama o
`on_interact` do mob. O tamanho é arredondado para uma de 13 medidas (até 15% de diferença), e quem monta o mob
não acerta as partes dele.
