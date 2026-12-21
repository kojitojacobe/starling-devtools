# Manifesto

`manifest.toml` identifica o addon:

```toml
format_version = 1
id = "my_addon"
name = "My Addon"
version = "1.0.0"
description = "Um addon de exemplo."
author = "Nome do autor"
uses_geckolib = true
```

`format_version` deve ser `1`. `id` usa letras minúsculas, números e `_` (até
64 caracteres). A versão segue SemVer. Use `author` ou, alternativamente,
`authors = ["Nome", "Outro nome"]`. `uses_geckolib` é booleano e obrigatório:
ative-o quando o addon declara visuals de entidades GeckoLib. A antiga chave
`capabilities = ["inject"]` não existe mais: scripts não precisam ser declarados.
