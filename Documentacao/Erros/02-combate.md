# 02 — Combate

## 2.1 — O golpe não fere

Port: Nightmare.JAR (2026-12-04). Duas rodadas perdidas.

- **Sintoma:** o mob chegava no jogador e não causava dano, nem no sobrevivência nem no
  criativo.
- **Causa:** `mob.do_hurt_target(host, alvo)` não feriu no Starling. Quando falhou no
  `entity_tick_post`, o erro foi mudar só o **lugar** da chamada (para o `level_tick_post`) em vez
  de trocar o **método**.
- **Correção:** o padrão do Don't Cry:
  ```rust
  let _ = alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e));
  ```
  com o golpe decidido no `entity_tick_post` (alcance, intervalo de 20 ticks) e `swing` só como
  gesto.
- **Como evitar:** quando algo falha, trocar a abordagem pela que já funciona num port testado,
  não só mover a mesma chamada. Golpe de mob = `hurt` direto.

## 2.2 — Atacar no criativo

- **Contexto:** o usuário pediu que o Nightmare atacasse no criativo (extra do port,
  `target_creative = true`).
- **Detalhe:** no criativo o dano comum é ignorado. Usar um damage type do mod com a tag
  `minecraft:bypasses_invulnerability` (`data/<mod>/damage_type/*.json` +
  `data/minecraft/tags/damage_type/bypasses_invulnerability.json`), com fallback
  `minecraft:generic_kill`.

## 2.3 — O mob não some depois de matar o jogador

Port: Nightmare.JAR.

- **Sintoma:** depois de matar, o Nightmare ficava parado no lugar.
- **Causa:** no Java, o alvo morto vira nulo e o `canContinueToUse` da perseguição chama
  `disappear()` ("alvo nulo e o anterior era jogador"). No Starling, dentro do goal, o alvo
  morto continuava marcado, e o `stop` do goal apagava a lembrança do jogador antes do nulo.
- **Correção:** o tick da entidade guarda o jogador perseguido (`chased_player`) e, se ele
  morreu ou saiu, toca o som e some.
- **Como evitar:** para regras do tipo "quando X deixar de existir", não depender da ordem dos
  goals; guardar o id no estado do mod e conferir no tick.
