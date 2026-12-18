# 04 — Mutex travado duas vezes

Port: Scorched Guns (2026-12-04, corrigido na 0.2.0-beta.2).

## O erro

- **Sintoma:** "se apertar repetidamente para atirar, o jogo crasha". Na verdade o jogo
  **congelava** e o Android fechava o app por não responder.
- **Causa:** o estado do cliente fica num `static STATE: Mutex<Option<State>>`, acessado por
  `with(|s| ...)`. A função `trigger()` (dispara uma animação) também chama `with()`. Ela era
  chamada **de dentro** de um `with()`:
  - recarga automática ao clicar com o pente vazio (`fire` → `with` → `start_reload` → `trigger`);
  - tecla R (`with(|s| start_reload(...))`);
  - atirar durante a recarga manual (`reload_stop`).

  O `Mutex` do Rust **não é reentrante**: a mesma thread esperava por ela mesma.
- **Por que só no clique rápido:** clicando rápido o pente esvaziava, e o clique seguinte caía na
  recarga automática.
- **Correção:** dentro do lock, `trigger_later(i, anim)` só guarda o pedido numa fila; depois que o
  lock é solto, `flush()` dispara as animações.

## Como evitar

- Nunca chamar, de dentro de `with(|s| ...)`, uma função que também chama `with()` (ou trava
  qualquer outro `Mutex` que possa travar o primeiro).
- Funções chamadas dentro do lock recebem `&mut State` e **não** tocam em estáticos. Efeitos
  (animação, som, pacote) saem do lock como valor de retorno ou numa fila.
- Ao revisar, procurar o padrão: `grep -n "with(" src/*.rs` e conferir, para cada função chamada
  dentro do closure, se ela trava algo.
- Ordem de travas sempre igual entre threads (render × tick): se o render trava A e depois B,
  o tick nunca trava B e depois A.
- Mesmo cuidado com `RefCell`: o empréstimo duplo vira panic (crash imediato).
