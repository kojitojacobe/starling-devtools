# Manifesto e starconfig

Os dois arquivos da raiz do starmod. O manifesto diz **qual** é o mod; o starconfig diz **como** compilar.

## manifest.toml

```toml title="manifest.toml"
format_version = 1                 # versão do formato: sempre 1
id = "meumod"                      # nome interno: começa todos os ids (meumod:rubi)
name = "Meu Mod"                   # nome que aparece no launcher
version = "1.0.0"                  # versão do mod: suba a cada lançamento
description = "Rubis e um guarda." # uma frase sobre o mod
author = "Seu nome"                # quem fez (com mais de uma pessoa, use authors)
uses_geckolib = false              # true se os mobs têm modelo do Blockbench
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `format_version` | `1` | erro: é obrigatória |
| `id` | id: minúsculas, números e `_`, até 64 caracteres | erro: é obrigatória |
| `name` | texto | erro: é obrigatória |
| `version` | três números: `"1.0.0"`; aceita final como `"1.0.0-beta"` | erro: é obrigatória |
| `description` | texto, não pode ficar vazio | erro: é obrigatória |
| `author` | texto | use `authors` no lugar |
| `authors` | lista: `["Ana", "Beto"]` | use `author` no lugar |
| `uses_geckolib` | `true` ou `false` | erro: é obrigatória |
| `capabilities` | não é mais usada: apague a linha | nada muda |

> [!WARNING]
> Não mude o `id` depois de publicar. Os mundos guardam os blocos e itens com ele: com outro id, eles somem.

Com `uses_geckolib = true`, todo mob de `behavior/mobs/` precisa de `[visual]` ([Mobs](05-mobs.md)).

## starconfig.toml

Opcional. Sem ele, valem os padrões.

```toml title="starconfig.toml"
error_language = "pt"   # idioma dos erros e avisos
log_language = "pt"     # idioma do terminal e do arquivo de log
debug = false           # true: liga o log() dos scripts e mostra mais detalhes ao compilar
lua = "5.4"             # linguagem dos scripts
```

| Propriedade | Valores | Padrão |
| --- | --- | --- |
| `error_language` | `"pt"`, `"en"` | `"pt"` |
| `log_language` | `"pt"`, `"en"` | `"pt"` |
| `debug` | `true`, `false` | `false` |
| `lua` | `"5.4"`, `"5.4-unbreakable"` (tipos obrigatórios, classes e contratos) | `"5.4"` |

Os nomes antigos `idioma_erros`, `idioma_logs` e `depuracao` ainda funcionam, com um aviso.

Mais sobre eles: [Manifesto](../01-comecando/05-manifesto.md) e
[Configuração do compilador](../01-comecando/06-starconfig.md).
