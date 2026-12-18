# Configuração do compilador: `starconfig.toml`

O `starconfig.toml` diz ao compilador **como** compilar o starmod, do mesmo jeito que o
`tsconfig.json` faz no TypeScript. Ele fica na raiz do starmod, ao lado do `manifest.toml`,
e é opcional: sem ele, vale o padrão de cada campo.

```toml
idioma_erros = "pt"     # idioma dos erros e avisos
idioma_logs = "pt"      # idioma do terminal e do arquivo em logs/
depuracao = false       # mais detalhes na compilação e log() nos scripts
lua = "5.4"             # versão da linguagem dos scripts
```

| Campo | Valores | Padrão | O que faz |
| --- | --- | --- | --- |
| `idioma_erros` | `"pt"`, `"en"` | `"pt"` | Idioma das mensagens de erro e dos avisos. |
| `idioma_logs` | `"pt"`, `"en"` | `"pt"` | Idioma das frases do terminal ("Compilação recusada", "Gerado") e do arquivo de log. |
| `depuracao` | `true`, `false` | `false` | Mostra a configuração, o tempo de compilação e os arquivos do `.smod`, e salva o Rust gerado em `logs/<mod>-rust/` para conferir. Também liga a função `log()` dos scripts. |
| `lua` | `"5.4"`, `"5.4-unbreakable"` | `"5.4"` | A linguagem dos scripts: o Lua 5.4 do StarlingNative ou o [Lua 5.4 Unbreakable](../03-scripts/09-lua-unbreakable.md), com tipos e classes. |

Um campo desconhecido ou um valor fora da lista é erro de compilação.

O `empacotar_starmod.py` põe o `starconfig.toml` dentro do `.star`; ele não vai para o
`.smod`, porque só serve na compilação.

## Mensagens em inglês

As mensagens são escritas em português no código e traduzidas na hora de mostrar, pelo
catálogo `core/i18n_en.py`. Ao criar uma mensagem nova no compilador, rode
`python3 ferramentas/i18n_extrair.py`: ele lista as que estão sem tradução (o teste
`test_catalogo_completo` falha enquanto faltar alguma).
