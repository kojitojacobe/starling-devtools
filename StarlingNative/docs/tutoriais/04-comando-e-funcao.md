# Comando e função

**O que você vai fazer:** o comando **`/casa`**: `/casa salvar` guarda onde o jogador está e
`/casa ir` o leva de volta, mesmo depois de fechar o jogo. De quebra, um lembrete a cada 10 minutos.

**O que você vai aprender:** funções (`behavior/func/`), gatilhos `command` e `timer`, argumentos de
comando e números salvos no jogador.

## 1. O manifesto

```toml title="manifest.toml"
format_version = 1
id = "casa"
name = "Comando Casa"
version = "0.1.0"
description = "Salve um ponto e volte para ele com /casa."
author = "Eu"
uses_geckolib = false
```

## 2. A função e o comando

Uma **função** é código que não pertence a um mob ou item. O TOML diz **quando** ela roda e **qual
script** roda:

```toml title="behavior/func/casa.toml"
[func]
script = "scripts/func/casa.lua"

[[trigger]]
type = "command"
command = "casa"
permission = 0
args = [{ name = "acao", type = "word" }]
```

- `command = "casa"` cria o comando `/casa`; `permission = 0` deixa todo mundo usar (2 exigiria
  cheats).
- `args` são as palavras depois do comando. `word` é uma palavra; outros tipos (`integer`, `number`,
  `text`...) estão em [Gatilhos de função](../04-referencia/gatilhos.md).

## 3. O script

O script tem `function run(jogador, ...)`; os parâmetros depois do jogador são os `args`, na mesma
ordem:

```lua title="behavior/scripts/func/casa.lua"
function run(jogador, acao)
  if acao == "salvar" then
    local p = jogador:pos()
    jogador:set_entity_number("casa_x", math.floor(p.x))
    jogador:set_entity_number("casa_y", math.floor(p.y))
    jogador:set_entity_number("casa_z", math.floor(p.z))
    jogador:set_entity_number("tem_casa", 1)
    jogador:tell("Casa salva!")
  elseif acao == "ir" then
    if jogador:entity_number("tem_casa") == 0 then
      jogador:tell("Você ainda não salvou uma casa. Use /casa salvar")
      return
    end
    local destino = vec(jogador:entity_number("casa_x"), jogador:entity_number("casa_y"),
                        jogador:entity_number("casa_z"))
    jogador:teleport(destino + vec(0.5, 0, 0.5))      -- meio do bloco
    jogador:play_sound("minecraft:entity.enderman.teleport")
  else
    jogador:tell("Use /casa salvar ou /casa ir")
  end
end
```

- `:set_entity_number` guarda um número **inteiro** no jogador. Ele fica salvo no mundo e sobrevive
  a fechar o jogo. Por isso guardamos o bloco (`math.floor` tira a parte quebrada). Veja
  [Dados salvos](../avancado/03-dados-salvos.md).
- O que nunca foi salvo lê `0`; o `tem_casa` serve para saber se já existe uma casa.
- `vec(x, y, z)` monta uma posição; `+` soma posições.

## 4. Um lembrete com timer

Uma segunda função, com o gatilho `timer`, roda para cada jogador online a cada N ticks
(20 ticks = 1 segundo, então 12000 = 10 minutos):

```toml title="behavior/func/lembrete.toml"
[func]
script = "scripts/func/lembrete.lua"

[[trigger]]
type = "timer"
every = 12000
```

```lua title="behavior/scripts/func/lembrete.lua"
function run(jogador)
  if jogador:entity_number("tem_casa") == 0 then
    jogador:action_bar("Dica: use /casa salvar para marcar sua casa")
  end
end
```

## 5. Compilar e testar

```sh
python3 ferramentas/empacotar_starmod.py casa
```

Instale pelo launcher (aba Mods, **Compilar**). No jogo, digite `/casa salvar`, ande para longe e
digite `/casa ir`. Feche e abra o mundo: a casa continua salva.

## Para ir além

- Gatilhos de evento do jogador (`join`, `respawn`, `level_up`, `craft`...) rodam a função quando o
  jogador passa pelo evento. A lista completa está em [Gatilhos de função](../04-referencia/gatilhos.md).
- Outros scripts chamam uma função com `call("casa", jogador, "ir")`.
- O guia completo é [Funções](../03-scripts/07-funcoes.md).
