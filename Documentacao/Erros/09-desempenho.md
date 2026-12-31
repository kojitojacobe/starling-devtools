# 09 — Desempenho do servidor

## Entidades travando com FPS bom: `entity_tick_pre/post` (Ice and Fire, 2026-12-27)

- **Sintoma:** 50 fps, mas os mobs andam aos trancos. O F3 mostra `Integrated server @ 143/50.0 ms`.
- **Causa:** `entity_tick_pre` e `entity_tick_post` são tudo ou nada. Basta **um** mod ouvir para o Starling parar,
  desmontar e remontar o mundo em **cada mob**, até nos do próprio jogo (`borrowed_tick_server.rs`, fase
  `creature_prepare`). Sair cedo quando o `kind` não é seu não ajuda: o custo já foi pago.
- **Medido** num celular (Adreno 618), com `/profiler`: 131 ms por tick, 115 deles nessa fase; cerca de 0,8 ms por mob,
  igual para morcego, zumbi e dragão.
- **Correção:** guardar os ids dos mobs do mod no `entity_join_level`, tirar no `entity_leave_level` (só se o mundo for
  o mesmo: num portal a entrada pode vir antes) e cuidar deles num laço no `level_tick_post`. O StarlingNative já faz
  isso (`core/script/tick.rs`). Mods feitos antes disso precisam ser empacotados de novo.
- **Cuidado:** entre o script e o envio aos jogadores passa o tick do mob, que zera a inclinação da cabeça.
  Para inclinar, use `mob:look_at(...)`, e não só `set_rotation`.

## Como descobrir o que pesa

1. No jogo: `/profiler start server`, jogar 30 segundos, `/profiler stop server`. O arquivo `.hzperf` fica em `reports/`.
2. No PC, no código do Starling: `cargo build -p sunrise-perf` e `sunrise-perf summary ARQUIVO --side server`.
   `query world ARQUIVO --by cost` dá o custo por tipo de mob.

Meça antes de corrigir: aqui, os dois primeiros palpites (caminho dos dragões e construção dos ninhos) estavam errados.
