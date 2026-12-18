# Sons

Cada arquivo de `assets/sounds/` vira um evento de som: `assets/sounds/tbo/grito.ogg`
toca com `"<mod>:tbo.grito"`. Para subtítulos, variações sorteadas ou nomes
próprios, ponha um `assets/sounds.json` no formato vanilla (`"entity.tbo.spawn":
{ "subtitle": ..., "sounds": [{ "name": "<mod>:tbo_spawn_1" }, ...] }`); nele, o
compilador confere se cada `<mod>:arquivo` existe em `assets/sounds/`.
