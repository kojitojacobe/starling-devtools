# Zumbi Imortal — addon de teste

- `zumbi_vida_infinita.star`: o starmod (entrada do StarlingNative), para abrir/inspecionar ou recompilar.
- `zumbi_vida_infinita.smod`: saída do compilador para instalar no Starling.
- `fonte/`: o conteúdo do `.star` (`manifest.toml` e `behavior/mobs/`), para editar.

O addon registra `zumbi_imortal:zumbi_imortal`, um mob baseado no zumbi. O hook
zera o dano recebido por essa entidade. Ele não altera os zumbis vanilla.

Para invocá-lo no jogo, use:

```text
/summon zumbi_imortal:zumbi_imortal
```
