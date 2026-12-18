# 06 — Estado global entre mundos

Port: Nightmare.JAR (achado na revisão geral, antes de causar bug no jogo).

## O erro

- **Causa:** o estado do mod (`static SERVER: Mutex<Option<Server>>`, com um mapa por id de
  entidade) é do **processo**, não do mundo. No celular, sair de um mundo e entrar em outro
  mantém o processo: os ids do mundo antigo sobravam, e o jogo reaproveita ids.
- **Consequência possível:** `/nightmare clear` podia apagar outra criatura (uma vaca com o mesmo
  id); o debug mostrava outra entidade; timers de um mundo continuavam no outro.
- **Correção:**
  - o hook `server_stopped` zera o estado (`*s = Server::default()`);
  - os comandos conferem o tipo da entidade antes de agir:
    ```rust
    host.entity(id).filter(|e| e.kind(host).and_then(|k| k.id(host)).as_deref() == Some(KIND))
    ```
  - mapas do cliente (por exemplo, a escolha de animação por entidade) são podados junto com as
    entidades que somem.

## Como evitar

- Todo `static` com dados de mundo é zerado no `server_stopped` (servidor) e na saída do mundo
  (cliente).
- Id de entidade guardado é só uma pista: antes de agir, conferir que ainda é o tipo esperado.
- Mapas por id sempre têm um caminho de limpeza (`entity_leave_level`, poda periódica).

## Caso 2 — Knock Knock (PlayMate) 0.2.0 (achado na migração para a 12.05, 2026-12-05)

- **Causa:** nenhum `static` do mod era zerado (`GAME`, `SAVED`, `LOADED`, a fila `QUEUE` da IA,
  o registro `REG`/`NODE_BORN`/`LAST_POS`, o `LAST` do HUD e as hitboxes `LIVE`). O save do mundo
  (`<mundo>/sunrise-mod-data/knock_knock/state.txt`) era lido uma vez só, protegido por
  `static LOADED: AtomicBool` com `LOADED.swap(true)`.
- **Consequência:** no 2º mundo da mesma sessão o flag já estava `true`, então o save dele nunca era
  lido. O jogo em andamento e as noites sem dormir do 1º mundo continuavam no 2º, e a gravação
  periódica seguinte **sobrescrevia o save do 2º mundo** com o estado do 1º. A fila da IA guardava
  `LevelRef` de um mundo já fechado.
- **Correção (0.2.1):** `server_stopping` grava o save (só se já tiver carregado); `server_stopped`
  chama `reset()` de cada módulo, e o `LOADED` volta a `false`.
- **Lição nova:** flag de "carregar uma vez" é estado de mundo, não de processo. Gravar no
  `server_stopping`, e não só a cada N ticks.

## Checagem automática

`Tools/compilar.py` avisa **G001** (`static` com Mutex/RwLock/Atomic/Cell e nenhum
`server_stopped` no mod) e **G002** (o arquivo do `static` não tem `reset*`/`clear*`). Um `static`
que é mesmo do processo (semente de RNG, contador de diagnóstico) leva `// devtools: processo` na
linha. Skill para IAs: [EstadoGlobal.skill](EstadoGlobal.skill).
