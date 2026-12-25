# Manter a documentação

## Onde cada coisa é escrita

| Pasta | O que tem | Como atualizar |
| --- | --- | --- |
| `docs/01-comecando/` | o que é, compilar, primeiro starmod, estrutura, manifesto, starconfig | à mão |
| `docs/tutoriais/` | passo a passo de um tema por vez | à mão; os blocos com `title="..."` são compilados pelo teste |
| `docs/02-conteudo/` | uma página por tipo de arquivo TOML de `behavior/` | à mão |
| `docs/propriedades/` | todas as propriedades de cada TOML, com valores e padrão | à mão; os blocos com `title="..."` são compilados e nenhuma chave aceita pode faltar (`testes/test_propriedades.py`) |
| `docs/03-scripts/` | guias dos scripts (como funcionam, linguagem, cada tipo de script) | à mão |
| `docs/04-referencia/` | métodos, eventos, gatilhos, hooks do Starling e funções globais | **gerada**: `python3 docs/gerar_referencia.py` |
| `docs/avancado/` | onde o código roda, Unbreakable, dados salvos, desempenho, erros | à mão; os erros da página de erros são conferidos pelo teste |
| `docs/editores/` | instalar e usar as extensões do Zed e do VS Code | à mão |
| `docs/exemplos/` | a galeria dos exemplos | à mão |
| `docs/05-desenvolvimento/` | arquitetura, empacotamento, testes, como acrescentar recursos | à mão |

## Regras

- **Uma informação, um lugar.** Tabela de métodos, eventos e gatilhos só existe na
  referência gerada; os guias apontam para ela em vez de copiar.
- **Uma página por tópico.** Um tipo novo de arquivo em `behavior/` ganha uma página em
  `02-conteudo/`, as propriedades dele entram em `propriedades/`, e a página entra no índice `docs/README.md`.
- **Links relativos** entre páginas (`../04-referencia/eventos.md`), sem âncoras
  longas, que quebram quando um título muda.
- **Exemplo em cada página**: um trecho TOML ou Lua que compila de verdade.
- **Sem promessa sem teste**: documente só o que o compilador aceita e o teste cobre;
  o que não foi testado no jogo, diga.
- O nome do compilador é **StarlingNative**; o formato é **starmod** (`.star`).

## Depois de mudar o core

```sh
python3 docs/gerar_referencia.py        # regera docs/04-referencia/
python3 -m unittest discover -s testes  # test_referencia_em_dia confere se ficou em dia
```

O texto de cada gatilho fica em `TRIGGER_DOCS` (`core/func/__init__.py`). O que ele entrega vai no fim, entre
parênteses: `(id: o bloco; valor: 0 a 7; lugar: o destino)`. O `docs/gatilhos_doc.py` separa essas partes para as
tabelas e os cartões, e `testes/test_site.py` falha se um gatilho entrega algo que o texto não diz.

## O site

O site (https://kojitojacobe.github.io/starling-devtools/) é montado a partir desta pasta pelo
`site/sincronizar.py` e se publica sozinho a cada push na `main` que mexa no StarlingNative
(workflow `.github/workflows/site.yml` na raiz do repositório). Detalhes em `site/README.md`.

- **Página nova:** um `.md` em `docs/<pasta>/NN-nome.md`, com `# Título` na 1ª linha. O número
  dá a ordem no menu; o endereço fica `/<seção>/nome/`. Nada para mexer no site.
- **Seção nova:** uma pasta nova em `docs/`, uma linha em `SECOES` (`site/sincronizar.py`) e uma
  em `sidebar` (`site/astro.config.mjs`).
- **Avisos:** use os do GitHub (`> [!TIP]`, `> [!NOTE]`, `> [!WARNING]`); no site viram caixas.
- **Imagens:** ponha em `imagens/`, dentro da pasta da seção, e use como qualquer imagem em Markdown, com
  uma descrição do que aparece. O sincronizador copia a pasta, e o site otimiza cada imagem.
- **Arquivos de um tutorial:** cada arquivo do mod num bloco com o caminho
  (```` ```toml title="behavior/items/rubi.toml" ````) e um bloco `title="manifest.toml"`. O teste
  `test_tutoriais_compilam` junta os blocos e compila.
- **Método novo:** além do `api.py`, ponha o nome numa categoria em `CATEGORIAS`
  (`docs/referencia_site.py`); marque-o em `CLIENTE` ou `SO_JOGADOR` (`api.py`) se for o caso. O
  teste `test_todo_metodo_tem_uma_categoria` avisa se esquecer.
- **Ver antes de publicar:** em `site/`, `npm install` (uma vez) e `npm run dev`. Precisa do Node
  22.23.4 ou mais novo.
