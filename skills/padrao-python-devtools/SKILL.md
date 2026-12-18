---
name: padrao-python-devtools
description: "Use ao escrever ou mudar código Python da DevTools (Tools/*.py, StarlingNative/core, ferramentas, testes): padrões de código, mensagens traduzíveis, validação e testes."
---

# Padrão de código: Python da DevTools

## Base
- Python 3.11+, **só a biblioteca padrão** (quem usa a DevTools não instala nada).
- Ferramentas rodam com `python3 -I` (não carrega código da pasta atual).
- Caminhos com `pathlib.Path`; nunca caminho absoluto da máquina de quem escreveu.
- Nada de rede. Saída determinística: zips com data fixa e ordem estável.

## Mensagens
- Mensagens ao usuário em português, **frase inteira** no código (f-string com os valores).
  O tradutor (`StarlingNative/core/i18n.py`) casa o modelo inteiro; texto fixo montado por
  concatenação (`"a" + ("b" if x else "")`) não é traduzido. Faça dois `raise` com frases completas.
- Mensagem nova: rode `python3 StarlingNative/ferramentas/i18n_extrair.py` e acrescente a tradução
  em `core/i18n_en.py`. O teste `test_catalogo_completo` falha se faltar.
- Fragmentos em português que entram como valor (`"o campo "`, `"nenhum"`) vão na lista `VALORES`.
- Formato de erro: `arquivo:linha:coluna: mensagem`; a mensagem diz o que fazer, com exemplo.

## Validação
- Campo ou arquivo desconhecido é **erro**, nunca ignorado.
- Junte todos os erros e mostre de uma vez; erro em cascata de outro já relatado não aparece
  (`Silent` no gerador de scripts).

## Testes
- `unittest`, em `StarlingNative/testes/`; cada recurso novo tem um teste de sucesso e um de erro.
- Código Rust gerado: `python3 StarlingNative/testes/checar_cargo.py <arquivo.star>` (cargo de verdade).
- Docs geradas (`docs/04-referencia/`) são refeitas com `python3 docs/gerar_referencia.py`; o teste
  `test_referencia_em_dia` acusa se esquecer.

## Estilo
- Funções curtas, nomes em português como o resto do código (`compilar`, `empacotar`).
- Docstring curta em toda função pública, dizendo o porquê quando não é óbvio.
- Constantes e tabelas no topo do módulo; uma pasta em `core/` por tipo de arquivo do starmod.
