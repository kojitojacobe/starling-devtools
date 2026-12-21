# Configuração do compilador: `starconfig.toml`

O `starconfig.toml` diz ao compilador **como** compilar o starmod, do mesmo jeito que o
`tsconfig.json` faz no TypeScript. Ele fica na raiz do starmod, ao lado do `manifest.toml`,
e é opcional: sem ele, vale o padrão de cada campo.

```toml
error_language = "pt"   # idioma dos erros e avisos
log_language = "pt"     # idioma do terminal e do arquivo em logs/
debug = false           # mais detalhes na compilação e log() nos scripts
lua = "5.4"             # versão da linguagem dos scripts
```

| Campo | Valores | Padrão | O que faz |
| --- | --- | --- | --- |
| `error_language` | `"pt"`, `"en"` | `"pt"` | Idioma das mensagens de erro e dos avisos. |
| `log_language` | `"pt"`, `"en"` | `"pt"` | Idioma das frases do terminal ("Compilação recusada", "Gerado") e do arquivo de log. |
| `debug` | `true`, `false` | `false` | Mostra a configuração, o tempo de compilação e os arquivos do `.smod`, e salva o Rust gerado em `logs/<mod>-rust/` para conferir. Também liga a função `log()` dos scripts. |
| `lua` | `"5.4"`, `"5.4-unbreakable"` | `"5.4"` | A linguagem dos scripts: o Lua 5.4 do StarlingNative ou o [Lua 5.4 Unbreakable](../avancado/02-lua-unbreakable.md), com tipos e classes. |

Um campo desconhecido ou um valor fora da lista é erro de compilação.

> [!NOTE]
> Até a versão 1.1.0, os três primeiros campos se chamavam `idioma_erros`, `idioma_logs` e
> `depuracao`. Os nomes antigos ainda funcionam, mas o compilador avisa para trocar pelos novos.

O `empacotar_starmod.py` põe o `starconfig.toml` dentro do `.star`; ele não vai para o
`.smod`, porque só serve na compilação.

## Mensagens em inglês

As mensagens são escritas em português no código e traduzidas na hora de mostrar, pelo
catálogo `core/i18n_en.py`. Ao criar uma mensagem nova no compilador, rode
`python3 ferramentas/i18n_extrair.py`: ele lista as que estão sem tradução (o teste
`test_catalogo_completo` falha enquanto faltar alguma).
