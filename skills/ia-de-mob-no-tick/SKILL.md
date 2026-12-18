---
name: ia-de-mob-no-tick
description: "Use ao escrever a IA de um mob em mod nativo do Starling (perseguir, enxergar o jogador, atacar, fugir): goals de mod não movem nem enxergam; a IA roda no tick da entidade."
---

# IA de mob no tick da entidade

O erro mais caro dos ports (Nightmare.JAR, `Documentacao/Erros/01-ia-goals.md`): copiar os goals
do Java para goals de mod. No Starling, dentro de um goal:
- `GoalContext::move_to` / `move_to_path` / `stop_navigation` não põem o mob para andar;
- a leitura do jogador só responde posição, velocidade, yaw, hitbox, olhos e "vivo":
  `view_vector`, `is_invisible`, `level`, `tick_count` voltam `None`.

## O padrão que funciona
1. **Perceber** no `entity_tick_pre`, com o host completo: quem está perto, quem encara o mob,
   linha de visão. Guarde num estado por mob (id → struct).
2. **Decidir** (goal ou máquina de estados simples) lendo esse estado; a decisão vira uma ação
   (`MoveTo`, `Stop`, `Attack`) guardada para o tick.
3. **Agir** no `entity_tick_post` com `ServerHost`:
   `host.mob(e).move_to(host, alvo, velocidade)`, `mob.stop(host)`,
   golpe com `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`,
   olhar com `set_head_yaw` + `set_rotation` + `set_body_yaw`.
4. A perseguição refaz o caminho no tick (navegação acabou ou a cada 20 ticks).

## Junto
- O estado por mob é limpo quando o mob sai e no `server_stopped`.
- `/<mod> debug` mostra o estado da IA (estado, alvo, distância, velocidade das pernas): é o que
  permite diagnosticar no celular.
- Em starmod, o compilador já segue esse padrão: a IA vai no `on_tick` do script.
