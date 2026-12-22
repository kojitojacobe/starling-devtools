# Manifesto

`manifest.toml` fica na raiz do starmod e identifica o mod:

```toml
format_version = 1
id = "my_addon"
name = "My Addon"
version = "1.0.0"
description = "Um addon de exemplo."
author = "Nome do autor"
uses_geckolib = true
```

| Chave | Obrigatória | O que é |
| --- | --- | --- |
| `format_version` | sim | sempre `1` |
| `id` | sim | o nome interno: letras minúsculas, números e `_`, até 64 caracteres. Vira o começo de todos os ids (`my_addon:espada`) |
| `name` | sim | o nome que aparece no launcher |
| `version` | sim | no formato SemVer: `1.0.0`, `0.2.1` |
| `description` | sim | uma frase sobre o mod (não pode ficar vazia) |
| `author` ou `authors` | sim, uma das duas | `author = "Nome"` ou `authors = ["Nome", "Outro"]` |
| `uses_geckolib` | sim | `true` se o mod tem mobs ou itens com modelo do Blockbench (GeckoLib) |

Cuidados:

- **Não mude o `id` depois de publicar.** Os blocos e itens salvos nos mundos guardam o id do
  mod: com outro id, eles somem dos mundos de quem já usava.
- **Suba a `version` a cada nova versão**, para quem instala saber qual tem.
- A antiga chave `capabilities = ["inject"]` não existe mais: scripts não precisam ser
  declarados.
