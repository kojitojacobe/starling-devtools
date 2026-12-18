---
name: padrao-conteudo-e-assets
description: "Use ao criar ou revisar o conteúdo de um mod do Starling (TOML, JSON, texturas, sons, lang, manifesto e versão): padrões de ids, tamanhos, traduções e números de versão."
---

# Padrão: conteúdo, assets e manifesto

## Ids e nomes
- Ids de mod, item, bloco, mob e arquivo: `[a-z0-9_]`, sem acento e sem espaço.
- Id completo sempre com namespace (`meu_mod:rubi`, `minecraft:stone`).

## Texturas e modelos
- PNG de no máximo **512×512** (regra do projeto; textura maior pode ser descartada sem aviso).
- Item e bloco: 16×16 ou múltiplo; modelos do Blockbench no formato GeckoLib/Bedrock
  (`.geo.json`, `.animation.json`).

## Sons
- `.ogg`; sons longos recomprimidos (o `.smod` fica enxuto).
- Com mais de um som por evento, declare `assets/sounds.json` (sem ele, cada arquivo vira um evento).

## Traduções
- Todo nome visível em `en_us.json` e `pt_br.json`, com as mesmas chaves.
- Nome de mob, item e bloco vem do lang; não é texto fixo no código.

## JSON e TOML
- JSON válido (o empacotador recusa), sem comentários; TOML com só os campos documentados
  (campo desconhecido é erro no StarlingNative).
- Nada de executável, symlink ou pasta `target/`/`.git/` dentro do pacote.

## Manifesto e versão
- O mesmo número de versão em todo lugar: `sunrise-mod.toml` (ou `manifest.toml` do starmod),
  `Cargo.toml`, README, nome do `.smod`, changelog e LEIA-ME.
- Mod nativo: `[native] sunrise` com o pin da DevTools (`7a34d592...`), `api = "0.2"`.
- Créditos no manifesto: autor do port, autor original (se for port) e bibliotecas usadas, com a
  licença de cada uma (ex.: RustGeckoLib, MIT).
- Versão: skill `versao-e-changelog`.
