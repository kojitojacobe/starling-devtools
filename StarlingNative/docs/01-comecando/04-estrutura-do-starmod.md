# Estrutura do starmod (.star)

```text
meu_mod.star
├── manifest.toml
├── starconfig.toml         # opcional: como o compilador trata o mod (06-starconfig.md)
├── assets/
│   ├── textures/           # PNGs: entity/, item/, block/, gui/, particle/, mob_effect/
│   ├── models/             # modelos JSON de bloco e item
│   ├── geo/                # modelos GeckoLib .geo.json
│   ├── animations/         # animações GeckoLib .animation.json
│   ├── sounds/             # sons .ogg (Ogg Vorbis)
│   ├── sounds.json         # opcional: eventos de som no formato vanilla
│   ├── shaders/            # filtros de tela .fsh, .vsh e .toml (02-conteudo/filtros-de-tela.md)
│   ├── shaderpack/         # um shaderpack Iris inteiro (02-conteudo/shaders-do-jogo.md)
│   └── lang/               # JSON de idioma
└── behavior/
    ├── mobs/*.toml
    ├── items/*.toml
    ├── blocks/*.toml
    ├── controls/*.toml
    ├── recipes/*.toml
    ├── spawn_rules/*.toml
    ├── trades/*.toml              # trocas de aldeão
    ├── projectiles/<nome>.toml    # projéteis próprios
    ├── worldgen/*.toml            # minérios que nascem no mundo
    ├── loot/*.toml                # saques de baú
    ├── books/*.toml               # livros com capítulos e figuras
    ├── advancements/*.toml        # conquistas
    ├── professions/*.toml         # profissões de aldeão
    ├── village_houses/*.toml      # casas nas vilas do jogo
    ├── vanilla/<nome>.toml        # mobs vanilla modificados
    ├── func/<nome>.toml           # funções (comando, item, timer, eventos do jogador, call)
    ├── overlays/<nome>.toml       # imagens por cima do jogo
    ├── forms/<nome>.toml          # menus com campos e botões
    ├── hud/<nome>.toml            # barras, textos e ícones durante o jogo
    ├── particles/<nome>.toml      # partículas próprias
    ├── effects/<nome>.toml        # efeitos próprios (ícone, cor, modificadores)
    ├── damage_types/<nome>.toml   # tipos de dano próprios (mensagem de morte)
    ├── conf/config.toml           # opções do mod (Opções > Mods), lidas com config()
    └── scripts/
        ├── mobs/<mob-id>.lua      # script de um mob novo
        ├── vanilla/<nome>.lua     # script de um mob vanilla
        ├── items/<item-id>.lua    # script de um item
        ├── items/vanilla/<id>.lua # script de um item do jogo
        ├── blocks/<bloco-id>.lua  # script de um bloco
        ├── effects/<efeito>.lua   # script de um efeito (on_added, on_tick, on_removed)
        ├── projectiles/<nome>.lua # script de um projétil (on_hit, on_tick...)
        ├── forms/<nome>.lua       # script de um menu (on_submit)
        ├── hud/<nome>.lua         # desenho de um HUD (on_draw; o caminho vem do TOML)
        ├── lib/<nome>.lua         # módulos do require, usados por vários scripts
        └── func/<nome>.lua        # script de uma função (o caminho vem do TOML)
```

Use caminhos relativos com `/`. Referências a assets nos TOMLs começam na raiz
do `.star`, por exemplo `assets/textures/entity/new_mob.png`. As referências
precisam apontar para arquivos que realmente estejam no pacote.

## Onde cada pasta é explicada

| Pasta | Página |
| --- | --- |
| `behavior/mobs/` | [mobs.md](../02-conteudo/mobs.md) |
| `behavior/vanilla/` | [mobs-vanilla.md](../02-conteudo/mobs-vanilla.md) |
| `behavior/controls/` | [controles-de-animacao.md](../02-conteudo/controles-de-animacao.md) |
| `behavior/items/` | [itens.md](../02-conteudo/itens.md) |
| `behavior/blocks/` | [blocos.md](../02-conteudo/blocos.md) |
| `behavior/recipes/` | [receitas.md](../02-conteudo/receitas.md) |
| `behavior/spawn_rules/` | [regras-de-spawn.md](../02-conteudo/regras-de-spawn.md) |
| `behavior/trades/` | [trocas.md](../02-conteudo/trocas.md) |
| `behavior/projectiles/` | [projeteis.md](../02-conteudo/projeteis.md) |
| `behavior/worldgen/` | [geracao-de-mundo.md](../02-conteudo/geracao-de-mundo.md) |
| `behavior/loot/` | [saques](../propriedades/18-saques.md) |
| `behavior/books/` | [livros](../propriedades/19-livros.md) |
| `behavior/advancements/` | [conquistas](../propriedades/20-conquistas.md) |
| `behavior/professions/`, `behavior/village_houses/` | [profissões e vilas](../propriedades/21-profissoes-e-vilas.md) |
| `behavior/effects/` | [efeitos-e-pocoes.md](../02-conteudo/efeitos-e-pocoes.md) |
| `behavior/particles/` | [particulas.md](../02-conteudo/particulas.md) |
| `behavior/damage_types/` | [tipos-de-dano.md](../02-conteudo/tipos-de-dano.md) |
| `behavior/overlays/` | [overlays.md](../02-conteudo/overlays.md) |
| `behavior/title/` | [tela-de-titulo.md](../02-conteudo/tela-de-titulo.md) |
| `behavior/structures/` | [geracao-de-mundo.md](../02-conteudo/geracao-de-mundo.md#moldes-de-estrutura) |
| `behavior/forms/` | [menus.md](../02-conteudo/menus.md) |
| `behavior/hud/` | [hud.md](../02-conteudo/hud.md) |
| `behavior/conf/` | [opcoes-do-mod.md](../02-conteudo/opcoes-do-mod.md) |
| `behavior/func/` | [funcoes.md](../03-scripts/07-funcoes.md) |
| `behavior/scripts/lib/` | [módulos do `require`](../03-scripts/02-linguagem.md): funções usadas por vários scripts |
| `behavior/scripts/` | [como os scripts funcionam](../03-scripts/01-como-funcionam.md); um `.target` ao lado do `.lua` é o [contrato](../avancado/06-contratos.md) dele |
| `assets/sounds/`, `assets/sounds.json` | [sons.md](../02-conteudo/sons.md) |

## Mods feitos até a 2.0.0

Alguns nomes mudaram depois da 2.0.0. O jeito antigo **continua compilando**, com um aviso que diz o que trocar:

| Antes | Agora |
| --- | --- |
| `behavior/interface/` e `scripts/interface/` | `behavior/hud/` e `scripts/hud/` |
| `behavior/screens/` | `behavior/overlays/` |
| `behavior/scripts/<mob-id>.lua` | `behavior/scripts/mobs/<mob-id>.lua` |
| `[entity]`, `[vanilla]`, `[effect]`, `[particle]`, `[damage_type]`, `[screen]`, `[interface]` e `[func]` | as mesmas chaves no topo do arquivo, sem o cabeçalho |
| `:show_ui`, `:hide_ui`, `:set_ui_value`, `:set_ui_text` | `:show_hud`, `:hide_hud`, `:set_hud_value`, `:set_hud_text` |
| `:show_screen`, `:hide_screen` | `:show_overlay`, `:hide_overlay` |

Para tirar um cabeçalho, apague a linha e deixe as chaves dele antes de qualquer outra `[tabela]`. Uma tabela
dentro dele perde a primeira parte do nome: `[entity.spawn_egg]` vira `[spawn_egg]`.

O mesmo arquivo no lugar antigo e no novo é erro de compilação: deixe só o novo.
