# Site do StarlingNative

Site de documentação feito com [Starlight](https://starlight.astro.build) (Astro), publicado no
GitHub Pages em https://kojitojacobe.github.io/starling-devtools/ pelo workflow
`.github/workflows/site.yml` (na raiz do repositório) a cada push na `main` que mexa no
StarlingNative.

## Onde fica cada coisa

| Caminho | O que é |
| --- | --- |
| `../docs/` | **O texto do site.** Uma página = um `.md`; uma seção = uma pasta (veja `SECOES` em `sincronizar.py`) |
| `sincronizar.py` | Copia `../docs/` para `src/content/docs/` e gera a referência (`../docs/referencia_site.py`) |
| `src/content/docs/index.mdx` | A capa (a única página escrita aqui) |
| `src/components/` | Cartões da referência (`CartaoMetodo`, `CartaoEvento`), `Selo` e o rodapé |
| `src/styles/starling.css` | Cores e fontes (as do tema do Starling) |
| `astro.config.mjs` | Título, endereço, barra lateral |

`src/content/docs/<seção>/` e `src/data/contagens.json` são gerados: não edite à mão.

## Ver no PC antes de publicar

Precisa do Node 22.23.4 ou mais novo (neste PC: `nvm use 26`).

```sh
npm install        # uma vez
npm run dev        # http://localhost:4321/starling-devtools/ (recarrega ao salvar)
npm run build      # monta em dist/ e confere os links (falha se algum estiver quebrado)
npm run preview    # serve o dist/ montado
```

O `pagefind` (a busca) fica preso na 1.5.2 (`overrides` no `package.json`): a 1.6 usa instruções
AVX, que processadores como o Celeron N3450 não têm, e a montagem morria sem aviso.
