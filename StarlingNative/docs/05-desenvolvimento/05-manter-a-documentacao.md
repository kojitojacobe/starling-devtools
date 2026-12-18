# Manter a documentação

## Onde cada coisa é escrita

| Pasta | O que tem | Como atualizar |
| --- | --- | --- |
| `docs/01-comecando/` | o que é, compilar, estrutura, manifesto, exemplos | à mão |
| `docs/02-conteudo/` | uma página por tipo de arquivo TOML de `behavior/` | à mão |
| `docs/03-scripts/` | guias dos scripts (como funcionam, linguagem, cada tipo de script) | à mão |
| `docs/04-referencia/` | métodos, eventos, gatilhos e funções globais | **gerada**: `python3 docs/gerar_referencia.py` |
| `docs/05-desenvolvimento/` | arquitetura, empacotamento, testes, como acrescentar recursos | à mão |

## Regras

- **Uma informação, um lugar.** Tabela de métodos, eventos e gatilhos só existe na
  referência gerada; os guias apontam para ela em vez de copiar.
- **Uma página por tópico.** Um tipo novo de arquivo em `behavior/` ganha uma página em
  `02-conteudo/`, e a página entra no índice `docs/README.md`.
- **Links relativos** entre páginas (`../04-referencia/eventos.md`), sem âncoras
  longas, que quebram quando um título muda.
- **Exemplo em cada página**: um trecho TOML ou Lua que compila de verdade.
- **Sem promessa sem teste**: documente só o que o compilador aceita e o teste cobre;
  o que não foi testado no jogo, diga.
- O nome do compilador é **StarlingNative**; o formato é **starmod** (`.star`).

## Depois de mudar o core

```sh
python3 docs/gerar_referencia.py        # regera docs/04-referencia/
python3 -m unittest discover -s testes  # test_referencia_em_dia confere se ficou em dia
```
