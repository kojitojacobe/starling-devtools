# Desempenho e limites

O jogo tem **50 milissegundos** para fazer cada tick (20 por segundo). Tudo o que os scripts fazem
entra nessa conta: se passar, o servidor atrasa e o jogo fica "travando". Os scripts de starmod
viram Rust compilado, então contas e `if` são baratos. O que pesa é **o que se pede ao mundo**, e
quantas vezes.

## As regras de ouro

1. **Não faça tudo em todo tick.** Um `on_tick` roda 20 vezes por segundo para **cada** mob com
   script. Use `:cooldown()` para o que pode esperar:

   ```lua
   function on_tick(mob)
     if mob:cooldown("procurar", 10) then      -- 2 vezes por segundo, não 20
       local alvo = mob:nearest("player", 16)
       if alvo ~= nil then
         mob:move_to(alvo)
       end
     end
   end
   ```

2. **Raios pequenos.** `:nearest()` e `:nearby()` olham todas as entidades numa caixa em volta do
   mob; o raio vai até 128 blocos, mas um raio de 64 olha uma caixa 64 vezes maior que um de 16.
   Procure só até onde o mob precisa enxergar.

3. **Guarde o que já descobriu.** Achou o alvo? Guarde em `mob.vars` e só procure de novo quando ele
   sumir ou de tempos em tempos.

4. **Cuidado com o que roda para todo mundo.** O `on_tick` de um efeito roda para cada entidade com
   o efeito, e um gatilho `timer` com `every` pequeno roda para cada jogador online.

## O que custa mais

| Mais caro | Por quê | Dica |
| --- | --- | --- |
| `:nearby()` / `:nearest()` com raio grande | olham muitas entidades | raio pequeno + `:cooldown()` |
| `:fill_blocks()` | troca até 32768 blocos de uma vez, como `/fill` | use poucas vezes; prefira caixas pequenas |
| `:explode()`, `:strike_lightning()` | mexem em muitos blocos e entidades | só em eventos raros |
| `:spawn()` | cria uma entidade nova | limite com um contador em `vars` |
| `:run_command()` e métodos que usam comandos (`:show_title`, `:set_game_rule`, `:set_spawnpoint`, `:clear_inventory`) | o comando é lido como texto a cada vez | não chame todo tick |
| Dados salvos (`:add_world_number`...) | gravam no placar do mundo | grave quando o valor muda, não todo tick |

Ler a posição, a vida, o bloco de um ponto ou um atributo é barato.

## Limites que o compilador garante

- **Laços:** um `while`, `repeat` ou `for` que passa de **100000 voltas num tick** é parado, e o log
  do jogo mostra `arquivo:linha: laço passou de 100000 voltas num tick; parado`. Isso evita que um
  laço infinito trave o servidor, mas um laço que chega perto disso já pesa: divida o trabalho
  entre vários ticks.
- **Sem recursão:** uma função não pode chamar a si mesma (o compilador recusa). Use um laço.
- **Valores conferidos:** raio de explosão até 16, raio de busca até 128, vetores sem `NaN`. Valores
  fora do intervalo são limitados no jogo, sem travar.

## Quando o jogo começa a travar

Se o jogo fica lento quando seus mobs aparecem (ou quando um evento acontece), tire as coisas uma
por vez para achar a culpada: comente (`--`) a parte suspeita do script, compile e teste de novo.
Quase sempre é uma busca com raio grande, ou algo caro rodando em todo tick sem `:cooldown()`.

### FPS bom, mas os mobs andam aos trancos

É o servidor que está atrasado, não o desenho na tela. Aperte F3 e veja a linha `Integrated server`: o primeiro
número é quanto cada tick demora, e acima de **50 ms** o servidor não acompanha.

> [!IMPORTANT]
> Mods com mobs compilados na DevTools 2.3.0 ou mais antiga pesam em **todos** os mobs do mundo, até nos do
> próprio jogo. A 2.3.1 corrige isso: compile o mod de novo.

Se continuar lento, meça antes de mudar o script:

1. No jogo, use `/profiler start server`, jogue uns 30 segundos e use `/profiler stop server`.
2. O resultado fica num arquivo `.hzperf`, na pasta `reports/` do jogo.
3. No PC, com o código do Starling, `sunrise-perf summary ARQUIVO --side server` mostra o que mais pesou.
