# Como ler esta seção

Aqui estão **todas as propriedades** que o compilador aceita em cada arquivo TOML, uma página por assunto. Cada
página tem duas partes:

1. **O arquivo comentado**, com todas as propriedades e o que cada uma faz. Copie e apague o que não precisar.
2. **A tabela**, com os valores aceitos e o que acontece se você não escrever a propriedade.

Para aprender com calma, com exemplos de uso, prefira a seção [Conteúdo (TOML)](../02-conteudo/itens.md).

## Ache o arquivo

| Arquivo | Página |
| --- | --- |
| `manifest.toml`, `starconfig.toml` | [Manifesto e starconfig](02-manifesto-e-starconfig.md) |
| `behavior/blocks/*.toml` | [Blocos](03-blocos.md) |
| `behavior/items/*.toml` | [Itens](04-itens.md) |
| `behavior/mobs/*.toml`, `behavior/vanilla/*.toml` | [Mobs](05-mobs.md) |
| `behavior/controls/*.toml` | [Animações](06-animacoes.md) |
| `behavior/recipes/*.toml`, `behavior/spawn_rules/*.toml` | [Receitas e spawn](07-receitas-e-spawn.md) |
| `behavior/effects/*.toml`, `behavior/particles/*.toml`, `behavior/damage_types/*.toml` | [Efeitos, partículas e dano](08-efeitos-particulas-e-dano.md) |
| `behavior/func/*.toml` | [Funções](09-funcoes.md) |
| `behavior/overlays/*.toml`, `behavior/hud/*.toml` | [Overlays e HUD](10-overlays-e-hud.md) |
| `behavior/conf/config.toml` | [Opções do mod](11-opcoes-do-mod.md) |
| `assets/shaders/*.toml` | [Filtros de tela](12-filtros-de-tela.md) |
| `behavior/worldgen/*.toml` | [Geração de mundo](13-geracao-de-mundo.md) |
| `behavior/forms/*.toml` | [Menus](14-menus.md) |
| `behavior/loot/*.toml` | [Saques](18-saques.md) |
| `behavior/books/*.toml` | [Livros](19-livros.md) |
| `behavior/advancements/*.toml` | [Conquistas](20-conquistas.md) |
| `behavior/professions/*.toml`, `behavior/village_houses/*.toml` | [Profissões e vilas](21-profissoes-e-vilas.md) |

## O TOML em um minuto

```toml
name = "Rubi"             # texto: sempre entre aspas
light = 3                 # número inteiro
hardness = 4.5            # número com casas: ponto, não vírgula
occludes = false          # sim ou não: true ou false, sem aspas
offset = [0, -40]         # lista: valores entre colchetes

[attributes]              # tabela: tudo abaixo pertence a "attributes"
"minecraft:max_health" = 40

[[drops]]                 # colchetes duplos: um item de uma lista
item = "minecraft:coal"

[[drops]]                 # outro item da mesma lista
item = "minecraft:diamond"
```

- Tudo depois de `#` é comentário: o compilador ignora.
- Escreva as propriedades soltas (`name`, `base`, `script`...) **no topo**, antes da primeira `[tabela]`. Depois dela,
  tudo pertence à tabela.
- Chaves com `:` precisam de aspas: `"minecraft:max_health" = 20`.
- Uma propriedade com o nome errado é **erro de compilação**, não é ignorada. O erro diz qual é.

## Valores que se repetem

| Valor | Como escrever |
| --- | --- |
| **id** (do arquivo) | letras minúsculas, números e `_`, até 64 caracteres: `bloco_de_rubi`. Sem `id`, vale o nome do arquivo |
| **id completo** | `"dono:nome"`: `"minecraft:diamond"`, `"meumod:rubi"` |
| **tag** | um grupo de ids, com `#` na frente: `"#minecraft:planks"` são todas as tábuas |
| **cor** | `"#RRGGBB"`: `"#FF0000"` é vermelho |
| **ticks** | o tempo do jogo: 20 ticks = 1 segundo |
| **arquivo** | o caminho a partir da raiz do starmod: `"assets/textures/item/rubi.png"` |
| **template** | o bloco ou item do Minecraft que serve de base. O que você não escrever vem dele |

> [!TIP]
> As [extensões para o Zed e o VS Code](../editores/01-instalar-no-zed.md) mostram os erros do TOML ao salvar.
