# Plano de aulas (starmod)

Cada aula: conceito, exemplo, exercício, teste no jogo. Marque no PROGRESSO.md.

| Aula | Tema | Doc | Exercício |
|---|---|---|---|
| 0 | Preparar: criar o mod com `novo_starmod.py`, empacotar, instalar no launcher e Compilar | `01-comecando/02-compilar-e-instalar.md` | Instalar o mod inicial e ver a mensagem de boas-vindas |
| 1 | TOML e o `manifest.toml`: chaves, textos entre aspas, números, `true/false` | `01-comecando/05-manifesto.md` | Mudar nome, versão e descrição do mod |
| 2 | Itens: `template`, `rarity`, `max_stack_size`, textura | `02-conteudo/itens.md` | Criar um segundo item (ex.: Safira) com textura própria |
| 3 | Receitas: `shaped`, `shapeless`, `smelting` | `02-conteudo/receitas.md` | Receita da Safira e uma de fornalha |
| 4 | Lua 1: `function`, `local`, `if ... then ... end`, `..`, `~=`, comentários `--` | `03-scripts/02-linguagem.md` | Mudar o `on_use` do Rubi: mensagem diferente se estiver agachado (`:is_crouching()`) |
| 5 | Métodos do jogador: ler e agir; `:cooldown()` | `04-referencia/metodos-leitura.md`, `metodos-acao.md` | Item que dá um efeito (`:add_effect`) com recarga de 10 s |
| 6 | Funções e gatilhos: `join`, `command`, `timer`, eventos do jogador | `03-scripts/07-funcoes.md`, `04-referencia/gatilhos.md` | Comando `/sorte` que dá um item aleatório com `math.random` |
| 7 | Laços e listas: `for i = 1, n do`, `for i, e in ipairs(...)`, `:nearby()` | `03-scripts/02-linguagem.md` | Item que cura todos os jogadores num raio de 8 blocos |
| 8 | `vars`: guardar valores entre um evento e outro | `03-scripts/02-linguagem.md` | Contador de usos do item, mostrado na barra de ações |
| 9 | Blocos e scripts de bloco | `02-conteudo/blocos.md`, `03-scripts/05-scripts-de-bloco.md` | Bloco que solta partículas ao ser clicado |
| 10 | Opções do mod e overlays | `02-conteudo/opcoes-do-mod.md`, `overlays.md` | Opção liga/desliga para a mensagem de boas-vindas |
| 11 | Mobs (GeckoLib) e scripts de mob | `02-conteudo/mobs.md`, `03-scripts/03-scripts-de-mob.md` | Ler o exemplo `mob_zumbi` e mudar a vida e a velocidade |
| 12 | Projeto final, escolhido pelo aluno | toda a doc | Planejar em lista curta, fazer em partes, revisar a cada parte |
