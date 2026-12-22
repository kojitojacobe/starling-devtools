---
name: starmod-novo-recurso
description: "Use ao acrescentar um recurso ao compilador StarlingNative (método Lua, evento, gatilho de função, campo ou pasta TOML): passo a passo com validação, testes, cargo, i18n e documentação."
---

# Acrescentar um recurso ao StarlingNative

Guia completo: `StarlingNative/docs/05-desenvolvimento/04-acrescentar-recursos.md`.
Regra geral: campo ou arquivo desconhecido é erro; todo recurso vem com validação, teste de
sucesso, teste de erro e documentação.

## Método Lua (o caso mais comum)
1. Confirme a API nos crates (`Tools/buscar_api.py`).
2. Função no arquivo do assunto em `core/script/metodos/` (ou em `runtime.rs`, se for comum a todos): leitura `&dyn Host`, escrita `&mut dyn ServerHost`;
   entidade `nil` devolve o valor neutro; números passam por `is_finite`/`clamp`.
3. Linha em `METHODS` de `core/script/api.py` com `doc` (vira a referência). Argumento que só aceita
   alguns textos: `LITERAL` + `LITERAL_CHOICES`. Dado salvo por mod: passe `MOD_ID` no template.
4. `python3 docs/gerar_referencia.py`.
5. Um starmod de teste que chama o método e `python3 testes/checar_cargo.py <arquivo.star>`
   (0 erros, 0 avisos).
6. Teste em `testes/` e `python3 -m unittest discover -s testes`.

## Evento, gatilho, campo TOML
- Evento: `EVENTS`/`ITEM_EVENTS`/... em `api.py`, chamada em `gerador.py` (`module_source`), hook
  em `core/native/librs.py`.
- Gatilho do jogador: `PLAYER_TRIGGERS` (`core/func/__init__.py`) e `PLAYER_HOOKS`
  (`core/native/librs.py`) com as mesmas chaves.
- Mais curto, para os dois: uma linha em `core/native/ganchos.py` (`EVENTO`, `ESTADO`, `MOB`,
  `MOB_LEVE`, `ITEM`, `BLOCO`, `EFEITO`, `EFEITO_LEVE`), a doc em `core/func` ou `api.py`, `ferramentas/gerar_assinaturas.py`
  e `testes/checar_cargo.py --ganchos`. Leia o texto oficial do hook: os campos enganam (em
  `living_drops`, `player` é quem morreu).
- Campo/pasta TOML: validação no módulo do behavior; pasta nova em `ALLOWED_BEHAVIOR_DIRS`.

## Sempre
- Mensagem nova: `ferramentas/i18n_extrair.py` e tradução em `core/i18n_en.py`
  (skill `padrao-python-devtools`).
- Página da doc atualizada à mão (`docs/02-conteudo/` ou `docs/03-scripts/`).
- Diga o que só o teste no jogo confirma.
