# StarlingNative para o Zed

Ícones, cores, sugestões e erros do compilador para starmods do
[StarlingNative](https://kojitojacobe.github.io/starling-devtools/).

A pasta desta extensão tem só a ligação com o Zed:

| Arquivo | O que tem |
| --- | --- |
| `src/lib.rs` | Abre o servidor de `../servidor/`, que faz as sugestões e mostra os erros |
| `gramatica/` | A gramática Tree-sitter dos `.target`. Mudou o `grammar.js`? Rode `tree-sitter generate` nela |
| `languages/contrato/` | As cores e o esquema dos `.target` |

O tema de ícones é montado por `ferramentas/empacotar_zed.py`, que gera o `starlingnative-zed.zip`. Ele copia o
[Material Icon Theme](https://github.com/zed-extensions/material-icon-theme) para o Zed e põe os dois ícones dos
starmods a mais; as licenças vão em `icons/`.

Créditos: Kojito Jacobe, com Claude (Anthropic). Licença GPL-3.0-only, com os termos do `NOTICE.md`.
