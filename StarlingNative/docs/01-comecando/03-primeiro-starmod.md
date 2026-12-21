# Seu primeiro starmod

Neste passo a passo você cria um mod com um item novo, o **Rubi**: ele tem receita, cura quem
clica com ele na mão e o mod ainda dá boas-vindas a quem entra no mundo. Leva uns 10 minutos.

## O que você precisa

- **Python 3.11 ou mais novo** (`python3 --version` mostra a versão).
- A pasta **DevTools** baixada do [repositório](https://github.com/kojitojacobe/starling-devtools).
  Os comandos abaixo rodam dentro de `DevTools/StarlingNative`.
- O **Starling** com o launcher, para testar no jogo.

Não precisa instalar mais nada: o compilador só usa a biblioteca padrão do Python.

## 1. Criar a pasta do mod

```sh
python3 ferramentas/novo_starmod.py meu_mod --nome "Meu Mod" --autor "Eu" --pasta ~/mods
```

Isso cria `~/mods/meu_mod/` com tudo pronto para compilar. O `meu_mod` é o **id** do mod:
letras minúsculas, números e `_`. Ele aparece nos ids dos itens (`meu_mod:rubi`) e não deve
mudar depois que o mod for publicado.

## 2. Conhecer os arquivos

O manifesto diz o nome, a versão e o autor (veja [Manifesto](05-manifesto.md)):

```toml title="manifest.toml"
format_version = 1
id = "meu_mod"
name = "Meu Mod"
version = "0.1.0"
description = "Meu primeiro starmod."
author = "Eu"
uses_geckolib = false
```

O item. `template` diz em qual item vanilla ele se baseia (comportamento e modelo); a textura é
o PNG 16x16 que a ferramenta gerou:

```toml title="behavior/items/rubi.toml"
id = "rubi"
name = "Rubi"
template = "minecraft:diamond"
max_stack_size = 64
rarity = "uncommon"
texture = "assets/textures/item/rubi.png"
```

A receita: 4 pós de redstone em volta de uma esmeralda dão um rubi.

```toml title="behavior/recipes/rubi.toml"
id = "rubi"
type = "shaped"
pattern = [" R ", "RER", " R "]
result = "meu_mod:rubi"

[ingredients]
R = "minecraft:redstone"
E = "minecraft:emerald"
```

O que o Rubi faz. O nome do arquivo é o id do item; `on_use` roda no clique direito:

```lua title="behavior/scripts/items/rubi.lua"
function on_use(jogador)
  if jogador:cooldown("cura", 100) then      -- 100 ticks = 5 segundos
    jogador:heal(4)                           -- 4 pontos = 2 corações
    jogador:play_sound("minecraft:block.amethyst_block.chime")
    jogador:action_bar("O rubi brilha e te cura!")
    return true
  end
  jogador:action_bar("O rubi ainda está recarregando...")
  return false
end
```

Uma **função**: código que roda quando algo acontece, aqui quando o jogador entra no mundo:

```toml title="behavior/func/boas_vindas.toml"
[func]
script = "scripts/func/boas_vindas.lua"

[[trigger]]
type = "join"
```

```lua title="behavior/scripts/func/boas_vindas.lua"
function run(jogador)
  jogador:tell("Bem-vindo, " .. jogador:name() .. "! O mod Meu Mod está ativo.")
end
```

## 3. Compilar

```sh
python3 ferramentas/empacotar_starmod.py ~/mods/meu_mod
```

O resultado é `meu_mod-0.1.0.star` (o código-fonte, para compartilhar) e `meu_mod-0.1.0.smod` (o
mod que o Starling carrega), ao lado da pasta. Se algo estiver errado, o compilador para e diz o
arquivo, a linha e o que corrigir. Experimente trocar `heal` por `heall` no script e compilar de
novo: ele responde com
`método desconhecido :heall(); você quis dizer :heal(), :health(), :tell()?`. Mais em
[Erros do compilador](../avancado/05-erros-do-compilador.md).

## 4. Instalar e testar

Este mod tem scripts, então o `.smod` é um mod **nativo** (o compilador gerou código Rust):

1. No launcher, aba **Mods**, importe o `meu_mod-0.1.0.smod`.
2. Clique em **Compilar** e espere terminar.
3. Abra o jogo.

No mundo:

- a mensagem de boas-vindas aparece no chat;
- o Rubi está na aba criativa do mod e na bancada (redstone em cruz com a esmeralda no meio);
- com o Rubi na mão, clique com o botão direito: cura 2 corações, com som e uma mensagem.

Os detalhes de instalação estão em [Compilar e instalar](02-compilar-e-instalar.md).

## Próximos passos

- Os [tutoriais](../tutoriais/01-item-com-receita.md) ensinam um tema por vez: bloco, mob com IA,
  comando, poção.
- [Estrutura do starmod](04-estrutura-do-starmod.md) mostra todas as pastas que um `.star` pode ter.
- A [referência](../04-referencia/README.md) lista tudo o que um script pode chamar.
