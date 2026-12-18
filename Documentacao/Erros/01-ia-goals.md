# 01 — IA de mob em goals de mod

Port: Nightmare.JAR (2026-12-04). O erro mais caro: várias rodadas de teste perdidas.

## O erro

A IA inteira foi escrita como goals de mod (`EntityPart::register_goals`, trait `Goal`),
copiando a estrutura dos goals do Java, e confiando que o `GoalContext` faz o mesmo que o
vanilla. Não faz.

## 1.1 — O mob não anda (persegue parado)

- **Sintoma:** `/nightmare debug` mostrava `Chase alvo=sim AGR`, animação `run_idle` (corrida
  parada) e `perna=0.00`. O dano só acontecia quando o jogador chegava perto.
- **Causa:** `GoalContext::move_to` / `move_to_path` / `stop_navigation` não puseram o mob para
  andar no celular.
- **Correção:** os goals empurram `Action::MoveTo` / `StopNav`, e o `entity_tick_post` executa com
  o `ServerHost`: `host.mob(e).move_to(host, alvo, velocidade)` e `mob.stop(host)`. A perseguição
  refaz o caminho no tick da entidade (navegação acabou ou a cada 20 ticks).

## 1.2 — O mob nunca "avista" o jogador

- **Sintoma:** sem animação `spotted`, sem som de visto, sem sorteio encarar/fugir/perseguir. Só
  entrava em ataque a 12 blocos.
- **Causa:** dentro de um goal, a leitura do **jogador** só responde posição, velocidade, yaw,
  hitbox, olhos e "vivo". `view_vector`, `is_invisible`, `level`, `tick_count`, `direction` voltam
  `None` (`native_goal_ticks/live_entity.rs`, `entity_mob`). "Está olhando para mim" usa o
  `view_vector` → sempre falso.
- **Correção:** a percepção (quem encara, quem está perto, alvos válidos, linha de visão do alvo)
  é lida no `entity_tick_pre`, com o host completo, e guardada (`Night.seen`). Os goals leem
  essa cópia.

## 1.3 — Som de perseguição nunca toca; "revidar" esquece cedo

- **Causa:** as mesmas leituras dentro do goal: "caminho em andamento" e `has_line_of_sight`.
- **Correção:** som tocado no tick da entidade (navegação andando + linha de visão lida com o
  `ServerHost`); a linha de visão do alvo vem da percepção do tick.

## Como evitar

- **Regra:** em mob de mod, perceber, mover e golpear no `entity_tick_pre/post` com `ServerHost`,
  como os mobs do Don't Cry (que nunca usaram goals de mod e funcionam).
- Goal de mod serve para **decidir** (prioridade, flags, `can_use`) e empurrar ações para o
  tick. Toda leitura de jogador dentro de um goal é suspeita.
- Antes de usar um método do `GoalContext` pela primeira vez, procurar um port nosso que já o
  usou e funcionou no celular. Se não houver, preferir o caminho do tick.
- Pôr `/<mod> debug` desde a primeira versão: no Nightmare, foi o print do debug (goals rodando,
  `nav`, `perna`) que achou o problema em uma rodada.
