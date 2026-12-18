---
name: empacotar-e-entregar-smod
description: "Use quando um mod do Starling estiver pronto para gerar o .smod e entregar: empacotamento, checklist antes de entregar e o que dizer sobre testes."
---

# Empacotar e entregar um .smod

## Empacotar
```bash
python3 -I Tools/empacotar_smod.py meu_mod                 # mod nativo ou de conteúdo -> meu_mod.smod
python3 StarlingNative/ferramentas/empacotar_starmod.py p  # starmod -> <id>-<versão>.star e .smod
```
O empacotador confere: manifesto (`api`, `[native] sunrise` com 40 hex), só arquivos permitidos
(`sunrise-mod.toml`, `icon.png`, `Cargo.*`, `build.rs`, `src/`, `assets/`, `data/`,
README/LICENSE/NOTICE), nada executável ou symlink, JSON válido, texturas de até 512×512.

## Checklist (resumo de `Documentacao/Erros/README.md`)
1. Comparado com um port que já funciona no jogo (Don't Cry para mobs, Boiled para brilho).
2. IA no tick da entidade, golpe com `hurt`, travas sem aninhar, estado zerado no `server_stopped`.
3. `/<mod> debug` presente em mobs.
4. Casos extremos: clique repetido, trocar de mundo, morrer no meio da ação, criativo.
5. Conteúdo por dados sem `P002`; tamanho do pacote enxuto.
6. Versão igual em todos os arquivos (skill `versao-e-changelog`).

## Ao entregar
- Diga o que foi testado (testes, `cargo check`) e o que **só o teste no jogo** confirma.
- Nunca chame de "final" o que não foi testado no jogo.
- Instalação: importar no launcher (aba Mods) ou pôr na pasta `sunrise-native-mods`, abrir a aba
  Mods, clicar em Compilar e reiniciar.
