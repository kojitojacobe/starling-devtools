---
name: versao-e-changelog
description: "Use ao subir a versão de um mod ou da DevTools e ao escrever changelog ou texto de lançamento: regras de número de versão, onde atualizar e o formato do changelog."
---

# Versão e changelog

## Número
- Siga a última versão **publicada** (olhe `versoes/`, o README e o changelog antes).
- Correção: patch (0.3.0 → 0.3.1). Novidade: minor (0.3.1 → 0.4.0). 1.0.0 só quando quem publica
  pedir. Na dúvida, pergunte.
- A DevTools tem **uma versão só** para tudo (arquivo `VERSION`; o StarlingNative lê dele).

## Onde atualizar (o mesmo número em todos)
`sunrise-mod.toml`/`manifest.toml`, `Cargo.toml`, README, nome do `.smod`, `CHANGELOG.md`, LEIA-ME.

## Changelog
- **Sem emoji**, nunca.
- Estrutura: título com nome e versão; se for versão final, dizer que daqui em diante só há
  correções de bugs e compatibilidade; em que versão do jogo funciona (ex.: "Funciona no
  Starling 0.9.2, com suporte a .smod"); **Novidades**; **Como instalar** (importar no launcher ou
  pasta `sunrise-native-mods` → aba Mods → Compilar → reiniciar); **Créditos** (autor do port,
  Claude, autor original e bibliotecas).
- Diga "no Starling", não "no Java"; cite a versão do jogo com o número (Starling 0.9.2).
- Curto: o que muda para quem joga, não a lista de commits.
- Não prometa o que não foi testado no jogo.
