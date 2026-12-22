# StarlingNative para VS Code

Ícones, cores, sugestões e erros do compilador para quem faz starmods com o
[StarlingNative](https://kojitojacobe.github.io/starling-devtools/).

- **Erros ao salvar:** a linha errada fica sublinhada, inclusive quando um contrato não é cumprido.
- **Ícones:** uma mira vermelha para os contratos `.target` e uma estrela roxa para os `.star`.
- **Contratos (`.target`):** cores e sugestões de `with`, `when`, `always`, `calls`, `then` e das funções do
  script ao lado.
- **Scripts (`behavior/scripts/**/*.lua`):** ao digitar `mob:`, todos os métodos com a explicação; os eventos que
  valem na pasta do script; `mob.vars`, classes e tipos do Lua 5.4 Unbreakable.

## Instalar

Baixe o `starlingnative-vscode.vsix` da
[última Release](https://github.com/kojitojacobe/starling-devtools/releases/latest) e rode:

```sh
code --install-extension starlingnative-vscode.vsix
```

Ou, no VS Code: aba **Extensões** → menu `...` → **Instalar do VSIX...**

Os ícones aparecem se o seu tema de ícones não tiver um próprio para esses arquivos (o Material Icon Theme não tem).

## Mudar a extensão

Precisa do Node 22 ou mais novo.

```sh
npm --prefix ../servidor ci
npm ci
npm run pacote      # gera o starlingnative-vscode.vsix
```

| Arquivo | O que tem |
| --- | --- |
| `../servidor/src/sugestoes.ts` | O que sugerir em cada lugar |
| `../servidor/src/script.ts` | Lê as funções, classes e `vars` do script |
| `../servidor/src/compilador.ts` | Acha e roda o compilador, e diz o que sublinhar |
| `../servidor/src/servidor.ts` | Junta tudo e conversa com o editor (LSP) |
| `src/extensao.ts` | Inicia o servidor no VS Code |
| `syntaxes/target.tmLanguage.json` | As cores do `.target` |

Créditos: Kojito Jacobe, com Claude (Anthropic). Licença GPL-3.0-only, com os termos do `NOTICE.md`.
