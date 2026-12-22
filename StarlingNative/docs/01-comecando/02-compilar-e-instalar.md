# Compilar e instalar

## Baixar a DevTools

O compilador vem na DevTools. Baixe o `DevTools-<versão>.zip` da
[última versão no GitHub](https://github.com/kojitojacobe/starling-devtools/releases/latest) e extraia onde quiser. Ou,
com o Git:

```sh
git clone https://github.com/kojitojacobe/starling-devtools.git DevTools
```

Confira o Python: `python3 --version` precisa mostrar 3.11 ou mais novo. No Windows, o comando costuma ser `python`:
troque-o nos exemplos desta documentação.

## Compilar

Execute na pasta `DevTools/StarlingNative`:

```sh
python3 -m core exemplos/mob_zumbi/mob_zumbi.star
python3 -m core exemplos/mob_zumbi/mob_zumbi.star -o build/mob_zumbi.smod
python3 -m core --version
```

O compilador só aceita arquivos `.star`; qualquer outra extensão é recusada.
Sem `-o`, a saída é criada ao lado do `.star` com a extensão `.smod` (o Starling
só carrega `.smod`). O comando
retorna código `0` quando compila, `1` para erros de validação e `2` para erros
de arquivo. Em caso de falha de validação, imprime os caminhos e mensagens dos
problemas. O compilador deve recusar o pacote completo em vez de ignorar campos
ou arquivos que ainda não reconhece.

Avisos (`Aviso: ...`) não impedem a compilação: apontam algo que pode conflitar
com outros mods, como trocar a loot table ou a textura de um mob vanilla.

O CLI também grava um arquivo `.log` na pasta interna `logs/`, com entrada,
saída, status da compilação e diagnósticos. Se a saída for
`build/meu_addon.smod`, o log será `logs/meu_addon.log`.

Não há dependências Python externas: o compilador usa a biblioteca padrão do
Python 3.11 ou mais recente. O CLI fica em `core/cli.py` e o ponto de entrada é
`core/__main__.py`.

## Atalho: criar e empacotar com as ferramentas

Em `ferramentas/` há dois scripts, só com a biblioteca padrão do Python:

```sh
python3 ferramentas/novo_starmod.py meu_mod --nome "Meu Mod" --autor "Eu" --pasta ~/mods
python3 ferramentas/empacotar_starmod.py ~/mods/meu_mod
```

- `novo_starmod.py` cria uma pasta pronta para compilar: `manifest.toml`, um item
  (Rubi) com receita, textura e script, e uma função que dá boas-vindas ao entrar
  no mundo. `--sem-exemplos` cria só o manifesto e as pastas.
- `empacotar_starmod.py` junta `manifest.toml`, `assets/` e `behavior/` num
  `<id>-<versão>.star` e compila o `<id>-<versão>.smod` ao lado da pasta
  (`--saida` muda o lugar; `--so-star` não compila). Outros arquivos da pasta,
  como um `LEIA-ME.md`, ficam fora. Erros saem com arquivo e linha, como no CLI.

## Instalar no jogo

Quase todo starmod gera código Rust (scripts, funções, GeckoLib, `[ai]`): o
`.smod` tem `Cargo.toml` e é um mod nativo. Esse tipo é compilado pelo launcher:

1. Importe o `.smod` no launcher (aba Mods) ou copie-o para a pasta
   `sunrise-native-mods/`.
2. Na aba Mods, clique em **Compilar** e espere terminar.
3. Reinicie o jogo.

Um starmod só de conteúdo (itens, blocos e receitas sem nenhum script) não tem
`Cargo.toml`. Ele vai para a pasta `sunrise-mods/` (a que contém `options.txt`) e
precisa estar ativado: pela aba Mods, ou com `mod.<id-do-addon>:true` em
`sunrise-mods.txt`, e reiniciando o jogo.
