# Ferramentas de Esmeralda

Starmod com espada, machado e picareta verdes. A fonte fica em `fonte/`, empacotada em `ferramentas_esmeralda.star`; o `.smod` compilado é o que se instala no Starling.

## Crafting

- Espada: duas esmeraldas na coluna central e um graveto abaixo.
- Machado: duas esmeraldas no canto superior esquerdo, uma esmeralda ao lado da segunda e dois gravetos na diagonal inferior.
- Picareta: três esmeraldas na linha superior e dois gravetos no centro.

Cada item usa a ferramenta Netherite correspondente como template, durabilidade `4096`, raridade `rare` e modificador de dano acima do valor Netherite. O campo `attack_damage` é o modificador aditivo do atributo; o Starling soma o atributo base do jogador.

O compilador gera uma aba criativa com as três ferramentas e advancements que desbloqueiam cada receita no livro de crafting depois que os ingredientes forem obtidos. O pacote foi regenerado depois dessa mudança. Para instalação manual, coloque o `.smod` na pasta `sunrise-mods/`, ative `mod.ferramentas_esmeralda:true` em `sunrise-mods.txt` e reinicie o jogo.
