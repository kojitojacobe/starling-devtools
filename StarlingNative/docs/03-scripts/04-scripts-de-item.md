# Scripts de item

`behavior/scripts/items/<item-id>.lua`, com o mesmo id de um item de
`behavior/items/`. O 1º parâmetro de todo evento é o **jogador** que segura o item;
todos os métodos valem nele (`jogador:give(...)`, `jogador:look_dir()`...).

Eventos, parâmetros e retorno: [../04-referencia/eventos.md](../04-referencia/eventos.md).

`vars` e `:cooldown()` são **por jogador** (cada um tem a sua recarga).

**Itens vanilla**: `behavior/scripts/items/vanilla/<id>.lua` vale para `minecraft:<id>`
(ex.: `vanilla/filled_map.lua` para os mapas). Os mesmos eventos; no `on_use`, devolva
`false` para deixar o item fazer o que faz normalmente.

```lua
function on_use(jogador)
  if jogador:cooldown("pulo", 40) then
    jogador:push(jogador:look_dir() * 1.5)
    jogador:damage_held(1)
    return true
  end
  jogador:action_bar("Espere a varinha recarregar")
  return false
end
```

## Eventos novos da 1.1.0

- `on_use_start`, `on_using` e `on_release` acompanham o uso segurando o botão (comer,
  beber, arco, escudo, luneta). `on_use_start` devolve `false` para o uso não começar;
  `on_using` roda a cada tick com os ticks que faltam e só observa; `on_release` roda
  quando a pessoa solta antes do fim (é aí que o arco atira) e devolve `false` para o
  item não agir.
- `on_toss` devolve `false` para o item não sair da mão (tecla Q).
- `on_pickup`, `on_craft` e `on_smelt` recebem a quantidade.
- `on_broken` roda quando o item quebra de tanto uso; `on_select`, quando a pessoa troca
  de espaço na barra e passa a segurar o item (espaço de 1 a 9).
- `on_critical` roda num golpe crítico com o item na mão; recebe o tipo do alvo e o
  multiplicador (1.5 no normal) e devolve o novo multiplicador.

```lua
function on_critical(jogador, tipo, multiplicador)
  if tipo == "minecraft:zombie" then
    return multiplicador * 2
  end
  return multiplicador
end
```

Exemplo completo: [exemplos/eventos_novos](../../exemplos/eventos_novos/fonte/behavior/scripts/items/cajado.lua).

## Mais eventos

- Devolvem `false` para impedir: `on_click_block`, `on_interact`, `on_sweep` (golpe em área),
  `on_cooldown`, `on_deselect`, `on_swap` (tecla F) e `on_shear`.
- `on_shoot` recebe a carga do arco ou da besta e devolve a nova (`-1` = não atira).
- Só avisam: `on_broke_block`, `on_kill`, `on_enchant`, `on_smith`, `on_mend`, `on_swing` e `on_frame`.
- **Vestir:** `on_equip` e `on_unequip` recebem o encaixe (`main`, `off`, `head`, `chest`, `legs`,
  `feet`); trocar de item na barra também conta como `main`. `on_wear` roda a cada tick com o item
  vestido, e `on_offhand`, com ele na outra mão.
- **Pescar** (vara na mão principal; `false` impede): `on_cast`, `on_bite` e `on_fish`.
- **Arco e projéteis** (`false` impede): `on_nock` (começou a puxar o arco) e `on_shot_hit` (o projétil
  do jogador acertou algo).
- `on_fill` (encher o balde; `false` impede), `on_brew` (pegou a poção pronta) e `on_riptide`.

```lua
-- a espada cura quem mata com ela
function on_kill(jogador, vitima, tipo)
  jogador:heal(2)
end
```

## Fotos (`:take_photo`)

`jogador:take_photo(modelo?, preto_e_branco?, nome?, alcance?)` fotografa o que o
jogador está vendo. A foto chega ao inventário dele em 16 ticks (menos de 1 s).
Devolve `false` se o jogador já tem uma foto sendo revelada.

```lua
-- câmera: filme na mão secundária, clique direito fotografa
function on_use(jogador)
  if jogador:item_cooldown("meumod:camera") then
    return true
  end
  local filme = jogador:offhand_item()
  if filme ~= "meumod:filme" then
    jogador:action_bar("Ponha um filme na outra mão")
    return true
  end
  if jogador:take_photo("meumod:foto", false, "Foto") then
    jogador:damage_offhand(1)                       -- filme com max_damage = poses
    jogador:set_item_cooldown("meumod:camera", 20)
  end
  return true
end
```

| Argumento | Padrão | O que faz |
| --- | --- | --- |
| `modelo` | `""` (ícone de mapa) | item do starmod cujo visual a foto usa no inventário |
| `preto_e_branco` | `false` | foto em tons de cinza |
| `nome` | `""` (nome de mapa) | nome do item da foto |
| `alcance` | `96` | até quantos blocos a foto enxerga (8 a 128) |

Como funciona (vale saber para não estranhar o resultado):

- **A imagem é feita no servidor**, com 128 × 128 raios a partir dos olhos do
  jogador: cada pixel recebe a cor de mapa do bloco que o raio atinge, mais clara
  ou mais escura conforme a face e a luz. Mobs entram como silhuetas de uma cor
  só. Não é uma captura da tela: shaders, texturas e partículas não aparecem.
- **A foto é um mapa** (`minecraft:filled_map`) com a imagem guardada no próprio
  item. Na mão ou numa moldura comum (item frame), ela mostra a imagem. Não há
  nada salvo no mundo: a foto vai para onde o item for, e uma cópia do item é
  uma cópia da foto.
- O mod manda a imagem a cada jogador que tem a foto por perto (na mão de alguém
  ou numa moldura a até 64 blocos), conferindo a cada meio segundo. Uma foto que
  acabou de aparecer pode levar esse tempo para ser desenhada.

### Foto da tela de verdade (F2)

O script não pode pedir uma captura da tela, mas o jogador pode: com um item que
tem `on_screenshot(jogador)` na mão principal, o **F2** vira o botão da foto. O
cliente recorta o quadrado do meio da tela (dentro de um visor com
`layout = "fit"`), reduz para 128 x 128 nas cores de mapa e manda ao servidor.
Dentro do `on_screenshot`, `:take_photo()` e `:take_photo_into()` usam essa imagem
na hora, em vez dos raios: aparecem texturas, mobs, partículas e shaders.

```lua
function on_screenshot(jogador)
  if jogador:is_crouching() then        -- olhando pelo visor
    jogador:take_photo_into("off", false)
  end
end
```

- No celular (Starling Android) não há F2: o jogador cria um botão de toque do tipo
  "Keyboard key" → F2 no editor de controles de toque. O tipo "Game action" → "Screenshot
  (F2)" não tira screenshot no Starling. Avise isso no README do seu mod. A API não deixa o
  mod tirar o screenshot sozinho.
- Com o item na mão, o F2 **não grava PNG** na pasta de screenshots; o chat mostra
  a linha de tradução `starlingnative.photo_taken` ("Photo taken" sem tradução).
- Sem o mod no servidor, o F2 continua sendo um print normal.
- Para a foto sair sem mira e sem hotbar, abra um overlay com `hide_hud = true`
  (ver [Overlays](../02-conteudo/overlays.md)) enquanto o jogador mira.

### Exposição, filtro, cópias e fotos envelhecidas

`:take_photo()` e `:take_photo_into()` aceitam mais dois argumentos no fim:

| argumento | padrão | o que faz |
| --- | --- | --- |
| `exposicao` | `0` | -2 a 2: clareia (+, filme sensível, flash) ou escurece (-) a foto |
| `filtro` | `""` | cor de corante (`"red"`, `"light_blue"`, `"black"`...) que tinge a foto |

Com uma foto (o mapa) na mão:

- `:photo_generation(mao)`: 0 original, 1 cópia, 2 cópia de cópia; -1 se não é foto.
- `:copy_photo(mao, modelo?, nome?)`: dá uma cópia ao jogador, com a geração + 1.
- `:edit_photo(mao, efeito, modelo?, nome?)`: `"aged"` (sépia, desbotada) ou
  `"black_and_white"`; a foto ganha um id novo para os clientes redesenharem.

Exemplo: o Lightroom do port do Exposure.

### Molduras, álbuns, pilhas e folha cromática

- `:place_photo_frames(mao, tamanho?, invisivel?, item_moldura?)`: pendura a foto da mão
  onde o jogador olha (parede, chão ou teto), do maior tamanho que couber até
  `tamanho` x `tamanho` (1 a 3). São molduras vanilla fixas, cada uma com um pedaço
  da foto; `invisivel` esconde as molduras. A foto sai da mão.
- `:remove_photo_frames()`: desmonta a moldura que o jogador olha e devolve a foto
  inteira e o `item_moldura`.
- `:glow_photo_frames()`: a moldura que o jogador olha passa a brilhar no escuro.
- `:photo_list_add(mao, de, limite?)`, `:photo_list_count(mao)`,
  `:photo_list_take(mao, indice)`: uma lista de fotos dentro de um item (álbum).
- `:show_photo_list(mao, indice, ticks?)`: mostra a foto `indice` da lista no meio da
  tela; no `on_hold`, fica aberta enquanto o item está na mão.
- `:stack_photo(mao, de, limite?, modelo?, nome?)` e `:unstack_photo(mao)`: pilha de
  fotos. A pilha é a foto de cima (aparece na mão e na moldura) com as outras dentro.
- `:add_chromatic_layer(folha, filme, indice, modelo?, nome?)`: três poses preto e
  branco (vermelho, verde, azul) viram uma foto colorida.

Exemplo de tudo: o port do Exposure (`projetos/Exposure/starmod/`).

### Foto tirada às escondidas

`jogador:take_photo_from(ponto, alvo, preto_e_branco?, exposicao?, carimbo?)` põe a câmera em
qualquer ponto, e o próprio jogador aparece na foto, de corpo inteiro (com a armadura que veste e
a roupa padrão do jogo, não a skin dele). Ela é revelada como uma foto de câmera barata: textura
nos blocos, luz de tocha, grão, desfoque e zoom na pessoa. O `carimbo` é um texto curto no canto,
como a data (até 22 letras, sem acento). A câmera pode ficar atrás de um vidro. A foto não vai para o inventário: fica guardada no jogador, salva com o
mundo, e uma nova toma o lugar da anterior. Ela sai com `:drop_hidden_photo(ponto, nome?)`,
como item no chão, ou com `:give_hidden_photo(nome?)`.

### Fotos guardadas num item (filme)

`:take_photo_into(mao, preto_e_branco?, alcance?, limite?)` fotografa e guarda a
foto como uma **pose** no item da mão (`"main"` ou `"off"`), em vez de entregar
uma foto pronta. Devolve `false` se o item já tem `limite` poses (padrão 16).

- `:photo_count(mao)`: quantas poses o item guarda.
- `:print_photo(mao, indice, modelo?, nome?)`: imprime a pose `indice`
  (1 = a primeira) como uma foto no inventário. A pose continua no item.
- `:convert_item(mao, item)` troca o filme por outro item (o filme revelado)
  levando as poses junto.

As poses ficam comprimidas no próprio item: um filme cheio de 16 poses pesa
algumas dezenas de KB. Se o jogador trocar o item da mão antes de a foto ficar
pronta, a pose se perde. Exemplo completo: o port do Exposure
(`projetos/Exposure/starmod/`).

## Dados no item

Cada item guarda seus próprios dados, que vão junto com ele (para outro
jogador, para um baú, para o chão). `mao` é `"main"` ou `"off"`, escrito direto;
outra coisa é recusada na compilação.

```lua
-- varinha que conta quantas vezes foi usada
function on_use(jogador)
  local usos = jogador:item_number("main", "usos") + 1
  jogador:set_item_number("main", "usos", usos)
  jogador:set_item_data("main", "dono", jogador:name())
  jogador:action_bar("Uso " .. tostring(usos) .. " de " .. jogador:item_data("main", "dono"))
  return true
end
```

| Método | O que faz |
| --- | --- |
| `:item_data(mao, chave)` / `:set_item_data(mao, chave, texto)` | lê / guarda um texto |
| `:item_number(mao, chave)` / `:set_item_number(mao, chave, numero)` | lê / guarda um número |
| `:convert_item(mao, item)` | troca por outro item mantendo dados, fotos, nome e quantidade |

Um texto que não existe é `""`; um número que não existe é `0`. Os dados ficam
em `minecraft:custom_data` → `starlingnative`, então não se misturam com os de
outros mods.

## Inventário e mão secundária

| Método | O que faz |
| --- | --- |
| `:count_item(item)` | quantos desse item o jogador tem |
| `:take_item(item, quantidade?)` | tira do inventário; se não houver o bastante, não tira nada e devolve `false` |
| `:offhand_item()` / `:set_offhand_item(item)` | item da mão secundária |
| `:damage_offhand(quanto?)` | gasta durabilidade do item da mão secundária |
| `:item_cooldown(item)` / `:set_item_cooldown(item, ticks)` | recarga do item (a barra branca sobre o ícone) |
