# Gerador (script Lua -> Rust)

Recebe a árvore do `parser.py`, confere os tipos e escreve um módulo Rust por script
(`src/script_<mob>.rs`, `src/item_<id>.rs`...), que chama as funções de `runtime.rs`.

A classe `Compiler` (em `nucleo.py`) é montada com várias partes, uma por arquivo.
Toda parte usa `self`, então um método de um arquivo chama o de outro normalmente
(`self.value(...)`, `self.err(...)`).

| Arquivo | O que tem |
| --- | --- |
| `__init__.py` | `compile_script` (a entrada usada pelo resto do compilador) |
| `comum.py` | Peças de todos: `Ctx`, `Var`, `ScriptResult`, `ClassInfo`, `rust_str`, `rust_num`, `Silent`, constantes |
| `nucleo.py` | `Compiler`: `__init__`, `compile()` (ordem geral) e utilidades (`err`, `value`, `truthy`, `to_text`, `fits`...) |
| `declaracoes.py` | Topo do script: literais de `vars`/constantes e as classes do Unbreakable |
| `funcoes.py` | Eventos (`on_tick`...), funções do script viradas em Rust, tipos dos parâmetros, `check_uncalled` |
| `comandos.py` | `local`, `if`, `while`, `repeat`, `for`, `return`, atribuição, `mob.vars` |
| `expressoes.py` | Nomes, campos (`a.b`), índices (`lista[1]`) e operadores (`+ .. == and not #`...) |
| `chamadas.py` | `print`/`vec`/`chance`/`tostring`/`tonumber`, funções do script, `Classe.new`, `call()`, `config()`, `math.*` |
| `metodos.py` | `mob:metodo(...)`, conferência dos argumentos (cor, tela, partícula...), `:cooldown()`/`:age()` |
| `listas.py` | `{1, 2, 3}`, `t[i]`, `table.*`, `ipairs` das listas do script e a descoberta do tipo de `{}` (compila de novo até saber) |
| `texto.py` | `texto:upper()`, `string.format(...)` e as outras funções de texto |
| `modulo.py` | Montagem do arquivo `.rs`: struct de estado, funções públicas (`tick`, `spawn`...), structs das classes |

## Onde mexer

- **Método novo de entidade:** não mexa aqui. É só `runtime.rs` + uma linha em `api.py`
  (ver `docs/05-desenvolvimento/04-acrescentar-recursos.md`).
- **Evento novo:** `api.py` + a função pública em `modulo.py` (`module_source`).
- **Função embutida nova** (como `chance`): `chamadas.py`, em `call`, e o nome em
  `BUILTINS` (`comum.py`).
- **Função de texto nova:** `STR_METHODS` em `api.py`; só mexa em `texto.py` se ela
  precisar de regra especial (como `format`).
- **Comando novo da linguagem:** o nó em `parser.py` + um ramo em `statement`
  (`comandos.py`).
- **Operador novo:** `binop`/`unop` em `expressoes.py`.
- **Tipo novo de argumento** (como `HAND`): constante em `api.py` + um ramo em `arg`
  (`metodos.py`).
- **Arquivo novo de parte:** crie `class NomeParte:` num arquivo novo e acrescente-a na
  lista de classes de `Compiler` em `nucleo.py`. Dois métodos com o mesmo nome em
  partes diferentes não são permitidos (um esconderia o outro); o teste
  `test_gerador_sem_metodo_repetido` confere isso.

Depois de mexer: `python3 -m unittest` em `testes/` e, para recurso que gera Rust novo,
`python3 testes/checar_cargo.py`.
