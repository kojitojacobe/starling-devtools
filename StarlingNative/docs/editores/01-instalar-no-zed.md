# Instalar no Zed

A extensão deixa o Zed entender starmods: erros ao salvar, sugestões, cores nos contratos e ícones. O que cada coisa
faz está em [Usar as extensões](03-usar-as-extensoes.md).

## Antes de começar

- O [Zed](https://zed.dev) instalado.
- A extensão **Lua** do Zed: abra a paleta de comandos (Ctrl+Shift+P; no macOS, Cmd+Shift+P), escolha
  `zed: extensions` e procure **Lua**. Sem ela, as sugestões só funcionam nos `.target`.
- Para ver os erros: o Python 3.11 ou mais novo e a [DevTools](../01-comecando/02-compilar-e-instalar.md#baixar-a-devtools).

## 1. Baixe

Baixe o [`starlingnative-zed.zip`](https://github.com/kojitojacobe/starling-devtools/releases/latest/download/starlingnative-zed.zip).

## 2. Extraia na pasta de extensões

**Feche o Zed** antes. Depois, conforme o seu sistema:

**Linux**, na pasta em que o arquivo foi baixado:

```sh
mkdir -p ~/.local/share/zed/extensions/installed
unzip -o starlingnative-zed.zip -d ~/.local/share/zed/extensions/installed/
```

**macOS**, na pasta em que o arquivo foi baixado:

```sh
mkdir -p ~/Library/Application\ Support/Zed/extensions/installed
unzip -o starlingnative-zed.zip -d ~/Library/Application\ Support/Zed/extensions/installed/
```

**Windows**, no PowerShell, na pasta em que o arquivo foi baixado:

```powershell
Expand-Archive -Force starlingnative-zed.zip "$env:LOCALAPPDATA\Zed\extensions\installed"
```

No fim, `installed` precisa ter uma pasta `starlingnative` com o arquivo `extension.toml` dentro.

> [!NOTE]
> A extensão foi testada no Linux. No macOS e no Windows, o caminho é o que o Zed usa, mas ainda não testamos.

## 3. Ligue os ícones

Abra o Zed, abra a paleta de comandos, escolha `icon theme selector: toggle` e depois **Material + StarlingNative**.

O Zed usa um tema de ícones por vez. Por isso o nosso é uma cópia do Material Icon Theme com os dois ícones a mais.

## 4. Confira

1. Abra no Zed a pasta de um starmod.
2. Abra um `.target`: ele aparece colorido, e o rodapé mostra **Contrato StarlingNative**.
3. Abra um script de `behavior/scripts/` e digite `mob:`. Aparece a lista de métodos.
4. Escreva um erro de propósito, como `mob:pular_alto()`, e salve. A linha fica sublinhada.

Se só o último passo falhar, o Zed não achou o compilador: veja
[Onde está o compilador](03-usar-as-extensoes.md#onde-está-o-compilador).

## Tire os erros falsos da extensão Lua

A extensão Lua do Zed não conhece as classes e os tipos do [Unbreakable](../avancado/02-lua-unbreakable.md), e sublinha
tudo como erro. Para desligar só os erros dela nos seus starmods, crie `.zed/settings.json` na pasta que você abre no
Zed:

```json
{
  "languages": {
    "Lua": { "language_servers": ["starlingnative", "!lua-language-server"] }
  }
}
```

As cores do Lua continuam. A pasta `.zed/` não entra no `.star`.

## Atualizar

Feche o Zed, apague a pasta `starlingnative` de dentro de `installed` e repita os passos 1 e 2.

## Remover

Feche o Zed e apague a pasta `starlingnative` de dentro de `installed`. Se usava os ícones, escolha outro tema em
`icon theme selector: toggle`.

## Se algo der errado

| O que acontece | O que fazer |
| --- | --- |
| Os `.target` ficam sem cores | O Zed leu a pasta antes de a extração terminar. Feche o Zed, apague a pasta `starlingnative` e extraia de novo |
| Não aparece nada da extensão | Confira se ficou `installed/starlingnative/extension.toml`, e não uma pasta dentro da outra |
| Sugestões só nos `.target` | Instale a extensão **Lua** do Zed |
| Tudo sublinhado num script com tipos | São os erros da extensão Lua: veja [acima](#tire-os-erros-falsos-da-extensão-lua) |
| Nenhum erro aparece ao salvar | Veja [Onde está o compilador](03-usar-as-extensoes.md#onde-está-o-compilador) |
