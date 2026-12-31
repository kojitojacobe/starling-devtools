---
name: padrao-rust-mod-nativo
description: "Use ao escrever ou revisar código Rust de um mod nativo do Starling (src/*.rs de um .smod): padrões de código obrigatórios, IA no tick, estado global, travas, golpe, olhar e APIs."
---

# Padrão de código: Rust de mod nativo

Regras que vieram de ports que funcionam no jogo (Don't Cry, Nightmare, Boiled) e de erros
registrados em `Documentacao/Erros/`. Siga sempre; quebrar uma delas exige motivo escrito no código.

## API
- Toda chamada de API é conferida nos crates antes de escrever: `python3 -I Tools/buscar_api.py <nome>`
  (skill `buscar-api-starling`). Nada de nome "parecido com o do Java".
- Nunca use item marcado `#[doc(hidden)]`.
- Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost`. Em hooks com `HostSide`,
  faça `let HostSide::Server(host) = host else { return ... };` quando a ação é do servidor.
- Enums do Starling podem ser `#[non_exhaustive]`: todo `match` neles termina em `_ =>`.
- Sem crates externos além do SDK (o `.smod` compila no aparelho do jogador).

## Mobs
- Percepção, movimento e golpe ficam no `level_tick_post` com `ServerHost`, só nos mobs do mod.
  Nunca `entity_tick_pre/post`: pesa em todos os mobs do jogo (`Documentacao/Erros/09-desempenho.md`). Goals de mod
  só decidem (skill `ia-de-mob-no-tick`).
- Golpe: `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`, nunca `do_hurt_target`.
- Olhar: `set_head_yaw` + `set_rotation` + `set_body_yaw`, não `GoalContext::look_at`.
- Todo mob tem o comando `/<mod> debug` desde a primeira versão.

## Estado e travas
- Todo `static` com `Mutex`/`Atomic`/`OnceLock` mutável é zerado no `server_stopped` (o processo
  sobrevive à troca de mundo). Exceção consciente: comentário `// devtools: processo` na linha.
  O `Tools/compilar.py` acusa G001/G002.
- Nunca chame uma função que trava um `Mutex` de dentro do closure que já o travou (congela o jogo;
  no Android, crash). Leia o valor, solte a trava, depois chame.
- Ids de entidade guardados entre ticks são conferidos (ainda existe? é do tipo certo?) antes de agir.

## Estilo
- `Result` ignorado de propósito: `let _ = ...;`. Erro que importa: log com o id do mod.
- `let ... else { return };` em vez de `if let` aninhado.
- Funções pequenas por assunto, um módulo por sistema (`ia.rs`, `render.rs`, `rede.rs`).
- Comentários dizem o porquê (a regra do jogo, o erro que evitam), não o que a linha faz.
- Valores do script ou do jogador passam por `is_finite()`/`clamp` antes de ir para a API.
- Sem restos de Java: `null`, `getInstance()`, getters `getX()` (o `compilar.py` acusa J*).

## Antes de entregar
`python3 -I Tools/compilar.py <mod>` sem erro, `--cargo` limpo, checklist de
`Documentacao/Erros/README.md` (skill `empacotar-e-entregar-smod`).
