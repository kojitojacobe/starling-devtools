# Instalar no VS Code

A extensão deixa o VS Code entender starmods: erros ao salvar, sugestões, cores nos contratos e ícones. O que cada
coisa faz está em [Usar as extensões](03-usar-as-extensoes.md).

## Antes de começar

- O [VS Code](https://code.visualstudio.com) 1.91 ou mais novo.
- Para ver os erros: o Python 3.11 ou mais novo e a [DevTools](../01-comecando/02-compilar-e-instalar.md#baixar-a-devtools).

## 1. Baixe

Baixe o [`starlingnative-vscode.vsix`](https://github.com/kojitojacobe/starling-devtools/releases/latest/download/starlingnative-vscode.vsix).
Não é preciso extrair.

A extensão não está na loja do VS Code: a instalação é por esse arquivo.

## 2. Instale

1. No VS Code, abra a aba **Extensões** (Ctrl+Shift+X; no macOS, Cmd+Shift+X).
2. No alto da aba, clique em `...` e escolha **Instalar do VSIX...** (*Install from VSIX...*).
3. Escolha o arquivo que você baixou.

Ou pelo terminal, na pasta em que o arquivo foi baixado:

```sh
code --install-extension starlingnative-vscode.vsix
```

## 3. Confira

1. Abra no VS Code a pasta de um starmod. Se ele perguntar, diga que **confia** nos autores: sem isso, os erros do
   compilador não aparecem.
2. Abra um `.target`: ele aparece colorido, e o canto de baixo mostra **Contrato StarlingNative (.target)**.
3. Abra um script de `behavior/scripts/` e digite `mob:`. Aparece a lista de métodos.
4. Escreva um erro de propósito, como `mob:pular_alto()`, e salve. A linha fica sublinhada.

Se só o último passo falhar, o VS Code não achou o compilador: veja
[Onde está o compilador](03-usar-as-extensoes.md#onde-está-o-compilador).

## Atualizar

Baixe o arquivo novo e instale por cima, do mesmo jeito.

## Remover

Na aba **Extensões**, procure **StarlingNative** e clique em **Desinstalar**. Pelo terminal:

```sh
code --uninstall-extension kojitojacobe.starlingnative
```

## Se algo der errado

| O que acontece | O que fazer |
| --- | --- |
| `code` não é reconhecido no terminal | Instale pela aba **Extensões** |
| Os ícones não aparecem | O seu tema de ícones tem um próprio para esses arquivos, ou não mostra os das linguagens. Troque em **Arquivo > Preferências > Tema > Tema de Ícone de Arquivo** |
| Nenhum erro aparece ao salvar | Confira se você confia na pasta e veja [Onde está o compilador](03-usar-as-extensoes.md#onde-está-o-compilador) |
| Tudo sublinhado num script com tipos | É outra extensão de Lua, que não conhece o [Unbreakable](../avancado/02-lua-unbreakable.md). Desative-a nessa pasta: na aba **Extensões**, engrenagem, **Desabilitar (Workspace)** |
