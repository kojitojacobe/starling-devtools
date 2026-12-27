# 05 — Animações (RustGeckoLib)

Port: Scorched Guns, lote 1 (2026-12-04).

## 5.1 — Recarga em loop infinito

- **Sintoma:** a animação de recarga nunca acabava.
- **Causas (três juntas):**
  1. O port usou `then_play` em animações com `"loop": true` no JSON. O `thenPlay` do Java também
     segue o JSON (repete); o original usava `PLAY_ONCE` **explícito**. Erro do port, não da lib.
  2. Um evento de keyframe no último quadro exato (`loop_end`) não dispara. O GeckoLib Java
     também o perde.
  3. A lógica da recarga dependia dos eventos do desenho, que não acontecem se a arma não é
     desenhada (ou se o quadro é pulado).
- **Correção:** `RawAnimation::begin().then(nome, Some(LoopType::PlayOnce))` para tiro, recarga,
  saque e inspeção; recarga **pelo relógio do jogo** com as durações lidas do `.animation.json`,
  e proteções (limite duro de tempo, bloqueio da recarga automática se a recarga não trouxe
  munição, no máximo um `loaded` a cada 4 ticks no servidor).

## Como evitar

- Ler o `loop` do JSON de cada animação usada e, se o original força o modo, forçar igual.
- Lógica de jogo (munição, dano, estado) nunca depende de evento de keyframe ou do render.
  Animação só acompanha.
- Todo estado temporário (recarga, cooldown) tem um limite duro de tempo como rede de segurança.

## 5.2 — Ler arquivos por tick

- **Erro:** as durações das recargas eram relidas e **copiadas** (a animação inteira, com todos os
  keyframes) do arquivo de animação a cada tick do cliente.
- **Correção:** cache por arma, limpo no `client_resources_reloaded`.
- **Como evitar:** dados derivados de assets são calculados uma vez por carga de recursos.

## 5.3 — `head_bone` girava errado (RustGeckoLib até a 0.5.0)

- **Erro:** a cabeça não seguia o olhar. O `y_rot` do estado do mob no Starling **já é** a diferença entre
  cabeça e corpo, e a biblioteca descontava o corpo de novo; além disso, o sinal era o contrário do GeckoLib
  (`-netHeadYaw`, `-headPitch`).
- **Correção:** 0.6.0. Mods que usam `head_bone` precisam ser recompilados; quem compensou o erro no modelo
  desfaz a compensação.
- **Como evitar:** antes de usar um ângulo do estado de desenho, ler no código do jogo se ele é do mundo ou
  relativo ao corpo, e testar o mob virado para mais de um lado.
