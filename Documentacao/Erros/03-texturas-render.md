# 03 — Texturas e render

## 3.1 — Textura descartada sem aviso (olhos sem brilho)

Port: Nightmare.JAR.

- **Sintoma:** os olhos não brilhavam, nem com nem sem shaders.
- **Causa:** `nightmare_eyes_texture.png` tinha 1000×1000. A Sunrise **descarta sem aviso**
  texturas com largura > 1024 ou **altura > 512**.
- **Correção:** reduzida para 256×256 (o tamanho da pele), com um redimensionador em Python
  puro (média dos pixels visíveis, alfa máximo).
- **Regra do projeto:** textura de no máximo **512×512**. O `empacotar_smod.py` recusa PNG maior.
- **Como evitar:** antes de empacotar, checar o tamanho de todos os PNG:
  ```bash
  python3 - <<'EOF'
  import struct, glob
  for f in glob.glob('assets/**/*.png', recursive=True):
      w, h = struct.unpack('>II', open(f, 'rb').read()[16:24])
      if w > 512 or h > 512:
          print('GRANDE DEMAIS:', f, w, h)
  EOF
  ```

## 3.2 — Brilho (camada `eyes`)

- **Fato:** o Starling não aceita o render type `minecraft:eyes` com textura de mod.
- **Técnica que funciona** (Boiled, RustGeckoLib `glow_layer`): uma camada desenhada com
  `draw.unlit(true)` e escala 1,002. Em item (special model): `SpecialModelSubmitOptions` com
  `with_packed_light(0x00F0_00F0)`, `SpecialModelLighting::LightmapOnly` e
  `SpecialModelRenderType::ItemTranslucent` (o `attach_glow` do clarão do Scorched Guns).
- **Como evitar:** para brilho, copiar o Boiled; não inventar outro caminho.

## 3.3 — Cabeça virada para o lado errado

Port: Nightmare.JAR.

- **Sintoma:** parado, a cabeça ficava virada para o lado.
- **Causa:** o port pôs `head_bone("head")` (cabeça seguindo o olhar). No original (GeckoLib 3),
  o giro da cabeça era aplicado **antes** da animação, que o sobrescrevia: o original **não** tem
  cabeça seguindo o olhar.
- **Como evitar:** não "melhorar" o original sem pedir. Antes de ligar um recurso da lib, ver se
  o original realmente o usava no efeito final, não só no código.

## 3.4 — Registro de renderizador sobrescrito

- **Fato:** no registro de renderizadores de entidade, o registro mais tarde substitui o
  anterior. Para embrulhar o renderizador da lib (por exemplo, para esconder a entidade
  invisível), registrar o embrulho **depois** do da lib.

## Vida de mobs no cliente (Utilities, contador de dano, 2026-12-10)

**Sintoma:** um contador de dano feito só no cliente (comparar `host.living(e).health(h)` a cada
tick) não mostrava nada. Compilava sem erro.

**Causa:** no cliente, `Host::living` só devolve `Some` para o próprio jogador ("On a client,
only the local player is one", `host-3.md`). Os outros seres vivos não têm `LivingRef` no
cliente, então a vida deles nunca é lida.

**Certo:** ler o dano no servidor (`living_damage_post`, `event.container.new_damage()`),
guardar numa fila (o `HitHost` não envia pacote) e mandar no `server_tick` com
`ToClient::send_near(host, level, pos, raio, None, &valor)`. No cliente, a posição de qualquer
entidade vem de `host.entity(id)` + `position`, que funciona para todas.

## 3.5 — Passe de shaderpack ligado por opção booleana que nunca liga (StarlingBedrockShader 1.0.1, 2026-12-12)
- **Sintoma:** `program.composite3.enabled = DEPTH_OF_FIELD` com `#define DEPTH_OF_FIELD` ligado e o passe continua `unused`.
- **Causa:** o tradutor do Starling (`sunrise-shaders/src/options.rs`, `switches_on`) só conta como ligada uma opção booleana que algum arquivo testa com `#ifdef NOME` ou `#ifndef NOME`. Opção só declarada e usada no `shaders.properties` vale desligada.
- **Correção:** testar a opção dentro do próprio passe (`#ifndef OPCAO` -> cópia exata e `return`).
- **Como evitar:** validar com o `pack_report` do código do Starling 12.05 (`cargo build --release -p sunrise-shaders --example pack_report`), numa cópia com a opção ligada por padrão. O `sunrise_report` do Iris Visual Lab é da base 11.23 e não liga passe por opção nenhuma.

## 3.6 — Shaderpack só com `final`: o mundo some (exemplo do StarlingNative, 2026-12-22)
- **Sintoma:** o `sunrise_report` diz `no program for terrain; nothing draws it`; no jogo, não haveria terreno.
- **Causa:** sem nenhum programa da cadeia `gbuffers_terrain` → `textured_lit` → `textured` → `basic`, o Starling não desenha o terreno (`sunrise-shaders/src/post.rs`, `terrain_undrawn`). O mesmo vale para `gbuffers_water`.
- **Correção:** incluir pelo menos `gbuffers_textured_lit` e `gbuffers_basic`.
- **Como evitar:** ler `notes` e `draws_with` do relatório, não só `ok: true`.

## 3.7 — Profundidade invertida nos filtros de tela (2026-12-22)
- **Sintoma:** neblina ou contorno ao contrário: forte perto, nada longe.
- **Causa:** o Minecraft 26.3 e o Starling usam Z invertido: em `DepthSampler`, 1 é encostado na câmera e 0 é o céu (`post_chain.rs`).
- **Correção:** usar `sceneDistance(texCoord)` do StarlingNative, ou inverter a conta.

## 3.8 — Armadura 3D invisível (Ice and Fire 0.5.0, 2026-12-25)
- **Sintoma:** nenhuma armadura com `model` aparecia no corpo. Compilava sem erro e sem aviso.
- **Causa 1:** dos mods, o atlas de entidades só recebe `textures/entity/`, `particle/`, `mob_effect/` e `gui/` (`sunrise-client-render/src/hud/atlas_pack.rs`). As texturas estavam em `textures/armor/`, e `draw.quad` devolve `false` para um sprite que não existe.
- **Causa 2, escondida pela primeira:** a camada (`EntityRenderLayer`) começa nos pés, só com o giro do corpo. O jogo ainda encolhe o jogador para 0,9375 e gira o corpo ao nadar, planar, dormir e morrer; a camada tem de repetir tudo isso.
- **Correção:** `_sprite` em `core/compiler/pipeline.py` copia para `textures/entity/`; `body_frame` em `geckolib/armor.rs` repete as rotações.
- **Como evitar:** conferir no pacote pronto se todo sprite de modelo existe em `textures/entity/`. Os testes `a_armadura_cobre_o_corpo` (Rust) e `test_quem_desenha_e_a_biblioteca` (Python) cobrem os dois erros.
