# Usar as extensões

A extensão faz o mesmo nos dois editores. Para instalar: [Zed](01-instalar-no-zed.md) ou
[VS Code](02-instalar-no-vs-code.md).

## O que ela faz

- **Erros ao salvar:** o editor roda o compilador e sublinha a linha errada, inclusive quando um
  [contrato](../avancado/06-contratos.md) não é cumprido. Nenhum arquivo é gerado na pasta do mod.
- **Scripts:** ao digitar `mob:`, aparecem os métodos com a explicação de cada um. Também completa os eventos que
  valem na pasta do script, `mob.vars`, classes e os tipos do [Lua 5.4 Unbreakable](../avancado/02-lua-unbreakable.md).
- **Contratos:** cores no `.target` e sugestões de `with`, `when`, `always`, `calls`, `then` e das funções do script
  ao lado. Depois de `calls`, só aparecem ações; no `with`, só o que o script lê.
- **Ícones:** uma mira vermelha nos contratos `.target` e uma estrela roxa nos `.star`.

## Onde está o compilador

Para mostrar os erros, a extensão precisa do Python 3.11 ou mais novo e da pasta `StarlingNative`, que vem na
[DevTools](../01-comecando/02-compilar-e-instalar.md#baixar-a-devtools). Ela procura essa pasta sozinha em volta do
starmod: `StarlingNative/` ou `DevTools/StarlingNative/`, em qualquer pasta acima dele. Por exemplo, isto funciona sem
configurar nada:

```text
mods/
├── DevTools/
│   └── StarlingNative/
└── meu_mod/
    ├── manifest.toml
    └── behavior/
```

Se a sua fica em outro lugar, diga onde.

**No Zed**, abra a paleta de comandos, escolha `zed: open settings` e acrescente:

```json
{
  "lsp": {
    "starlingnative": {
      "initialization_options": { "compilador": "/caminho/DevTools/StarlingNative" }
    }
  }
}
```

**No VS Code**, abra as configurações (Ctrl+,), procure **StarlingNative** e preencha **Compilador** com o caminho.

No Windows, a extensão chama `python`; no Linux e no macOS, `python3`. Digite o comando num terminal, com
`--version` no fim, para conferir se ele existe.

## Bom saber

- As sugestões nos `.lua` só aparecem dentro de `behavior/scripts/`. Seus outros projetos em Lua ficam como estavam.
- A extensão começa a trabalhar quando você abre um `.lua` ou `.target`. A partir daí, salvar um `.toml` ou uma
  textura do mod também confere tudo de novo.
- Os erros são os da validação do StarlingNative. Ela não compila o Rust gerado: isso acontece no launcher.
- As sugestões leem o script sem compilar, então não sabem o tipo de tudo. Quando não sabem, mostram os métodos de
  entidade.
