# Acrescentar recursos

Regra geral: campo ou arquivo desconhecido é **erro**, nunca ignorado. Todo recurso
novo vem com validação, um teste de sucesso, um teste de erro e a documentação.

## Um método Lua

1. Procure a API em `DevTools/Documentacao/API/` (e, se faltar lá, no código do
   Starling; registre a falta em `DevTools/Documentacao/Lacunas/`). Prefira o que já
   funciona em ports testados no celular.
2. Escreva a função no arquivo do assunto em `core/script/metodos/` (`entidade.rs`,
   `jogador.rs`, `mundo.rs`, `mob.rs`): leitura recebe `&dyn Host`, escrita
   `&mut dyn ServerHost`. Numa entidade `nil`, devolva o valor neutro. Cada arquivo só entra
   no mod que usa um dos seus métodos; o `runtime.rs` entra em todos, então deixe nele só o
   que é comum. Arquivo novo entra também em `METHOD_MODULES` (`core/script/api.py`).
3. Acrescente a linha em `METHODS` de `core/script/api.py`, **com `doc`**: é o texto
   que aparece na referência.
4. Ponha o método numa categoria de `CATEGORIAS` em `docs/referencia_site.py`.
5. Rode `python3 docs/gerar_referencia.py`, `python3 ferramentas/gerar_extensao.py` e `python3 testes/checar_cargo.py --metodos`
   (compila uma chamada de cada método de `metodos/`).

## Um evento de script

1. Acrescente o `Event` em `core/script/api.py` (`EVENTS`, `ITEM_EVENTS` ou
   `EFFECT_EVENTS`), com `names` (os nomes dos parâmetros) e `doc`.
2. Gere a chamada em `core/script/gerador/modulo.py` (`module_source`) e o hook em
   `core/native/librs.py`.
3. Regere a referência.

Mais curto: um evento de mob, item, bloco ou efeito que só precisa de um hook é uma linha em `MOB`,
`MOB_LEVE` (sem mundo), `ITEM`, `BLOCO`, `EFEITO` ou `EFEITO_LEVE` (sem mundo) de `core/native/ganchos.py`, mais o `Event` em `api.py`.
Dois recursos no mesmo hook não brigam: `inserir` junta as linhas num método só.

## Um gatilho de função

- Evento do jogador (o hook do Starling traz `event.player`): uma linha em
  `PLAYER_TRIGGERS` (`core/func/__init__.py`) e uma em `PLAYER_HOOKS`
  (`core/native/librs.py`). As duas tabelas precisam ter as mesmas chaves.
- Pela fila (roda um tick depois; serve para qualquer hook, até os sem acesso ao mundo): uma linha
  em `QUEUED_TRIGGERS`, `WORLD_TRIGGERS` ou `GLOBAL_TRIGGERS` e uma em `EVENTO`
  (`core/native/ganchos.py`). Estado do jogador: `STATE_TRIGGERS`, `ESTADO` e o `ler` de
  `core/script/metodos/evento.rs`.
- Hook novo em `ganchos.py`: rode `python3 ferramentas/gerar_assinaturas.py`. Depois,
  `python3 testes/checar_cargo.py --ganchos` compila todos juntos.
- Outro tipo: acrescente em `TRIGGER_DOCS`, valide em `compile_func` e gere o hook em
  `_items_and_funcs`.
- Regere a referência.

## Um campo ou arquivo TOML

1. Valide no módulo do behavior (`core/behaviors/`, ou a pasta própria em `core/`
   quando for um tipo novo de arquivo; cada tipo novo ganha a sua pasta).
2. Se for uma pasta nova de `behavior/`, acrescente em `ALLOWED_BEHAVIOR_DIRS`
   (`core/compiler/pipeline.py`) e na árvore de
   [../01-comecando/04-estrutura-do-starmod.md](../01-comecando/04-estrutura-do-starmod.md).
3. Documente o campo na página de `docs/02-conteudo/` e, se for tópico novo, crie a
   página e ponha no índice [../README.md](../README.md).

Ao acrescentar estado de runtime, confirme primeiro que a versão do Starling em
`starling/` fornece essa informação; documente a limitação quando não fornecer.
