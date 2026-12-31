# Erros cometidos nos ports para o Starling, e como evitar

Registro dos erros que o Claude cometeu nos ports (Nightmare.JAR, Scorched Guns e outros) e
que custaram rodadas de teste no celular. Cada arquivo traz, para cada erro: **sintoma** (o que
apareceu no jogo), **causa**, **correção** e **como evitar**.

Starling de referência: preview-2026.12.05 (`sunrise = 7a34d592…`, `game = 26.3`, `api = 0.2`).
Docs oficiais: `CodigoFonte/starling-preview-2026.12.05/.../docs/modding/src/`.

| Arquivo | Assunto |
|---|---|
| [01-ia-goals.md](01-ia-goals.md) | IA de mob em goals de mod: não anda, não enxerga o jogador |
| [02-combate.md](02-combate.md) | Golpe que não fere; mob que não some depois de matar |
| [03-texturas-render.md](03-texturas-render.md) | Textura descartada sem aviso, cabeça virada, brilho |
| [04-concorrencia.md](04-concorrencia.md) | Mutex travado duas vezes: o jogo congela (crash no Android) |
| [05-animacoes.md](05-animacoes.md) | Recarga em loop, eventos de animação perdidos |
| [06-estado-global.md](06-estado-global.md) | Estado estático que sobra entre mundos (skill: [EstadoGlobal.skill](EstadoGlobal.skill); `compilar.py` avisa G001/G002) |
| [07-processo.md](07-processo.md) | Erros de método: entregar sem comparar, "final" sem teste, função oculta (`#[doc(hidden)]`) |
| [08-conteudo-por-dados.md](08-conteudo-por-dados.md) | Componente inválido num item por dados derruba todo o conteúdo do mod ("requested unknown block"); poção de mod sem efeito (o efeito é ligado ao id `minecraft:potion`) |
| [09-desempenho.md](09-desempenho.md) | Entidades travando com FPS bom: `entity_tick_pre/post` pesa em todos os mobs; como medir com `/profiler` |

## Checklist antes de entregar um `.smod`

1. **Comparar com um port que já funciona no celular** (Don't Cry para mobs, Boiled para
   brilho e partículas). Se o port novo faz algo de um jeito que nenhum port testado faz,
   desconfiar.
2. **Mob:** percepção, movimento e golpe com `ServerHost` no `level_tick_post`, só nos mobs do mod.
   **Nunca `entity_tick_pre/post`:** pesa em todos os mobs do jogo. Ver [09](09-desempenho.md). Goals de
   mod só decidem (e empurram ações para o tick). Ver [01](01-ia-goals.md).
3. **Golpe:** `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`, nunca
   `do_hurt_target`. Ver [02](02-combate.md).
4. **Texturas:** no máximo **512×512** (regra do projeto); as de modelos, sempre em `textures/entity/`. Ver [03](03-texturas-render.md).
5. **Travas:** nenhuma função que trava um `Mutex` estático chamada de dentro do closure que já
   o travou. Ver [04](04-concorrencia.md).
6. **Animações de "tocar uma vez":** `LoopType::PlayOnce` explícito; nada de lógica de jogo
   dependendo de evento de keyframe. Ver [05](05-animacoes.md).
7. **Estado global:** zerado no `server_stopped` (flags de "já carreguei" incluídas), save gravado
   no `server_stopping`; ids conferidos pelo tipo antes de agir; `compilar.py` sem G001/G002;
   testado trocando de mundo. Ver [06](06-estado-global.md) e [EstadoGlobal.skill](EstadoGlobal.skill).
8. **Comando `/<mod> debug`** desde a primeira versão de qualquer mob.
9. **Casos extremos pensados:** clique repetido e rápido, trocar de mundo, jogador morrer no
   meio da ação, item trocado no meio da recarga, criativo.
10. **Não chamar de "final"** o que não foi testado no celular. Ver [07](07-processo.md).
11. **Conteúdo por dados:** `python3 -I DevTools/Tools/compilar.py <mod>` sem erro `P002`; se o jogo
    disser "requested unknown block" de um bloco do próprio mod, procure `content not loaded` no
    `latest.log`. Ver [08](08-conteudo-por-dados.md).
12. **API achada no código do jogo** (lacuna): não é `#[doc(hidden)]`? Registrada em `Documentacao/Lacunas/`? Ver [07](07-processo.md).
13. **Tamanho do `.smod`:** sons longos recomprimidos (ver [07 §7.7](07-processo.md)); pacote enxuto.
14. **Dados de mobs no cliente:** `host.living` no cliente só serve para o próprio jogador; vida e dano de mobs vêm do servidor por pacote. Ver [03](03-texturas-render.md).
