# Abas do criativo: todas as propriedades

Arquivo: `behavior/creative_tabs/<id>.toml`.

```toml title="behavior/creative_tabs/joias.toml"
name = "Joias"                                  # o título da aba
icon = "minecraft:emerald"                      # o item desenhado na aba
items = ["minecraft:emerald", "minecraft:diamond"]   # os itens, nesta ordem
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id, diferente de `simplemod_items` | o nome do arquivo |
| `name` | texto | erro: é obrigatória |
| `icon` | id de um item seu ou id completo | o primeiro de `items` |
| `items` | lista de ids, sem repetir | erro: é obrigatória |

O que nenhuma aba lista continua na aba automática do starmod. Se tudo estiver listado, ela não aparece.
Para traduzir o título, use a chave `itemGroup.<mod>.<id>` em `assets/lang/pt_br.json`.
