# RustGeckoLib

> Versão 0.6.2 (Starling preview-2026.12.05). O que mudou: [seção 20](#20-histórico-de-versões); as novidades, com exemplos: [seção 27](#27-novidades-da-060).

**Modelos e animações do Blockbench para mods nativos do Starling.**

A RustGeckoLib lê os arquivos que o Blockbench exporta no formato *GeckoLib / Bedrock*
(`.geo.json` e `.animation.json`) e anima o modelo do jeito que o GeckoLib faz no NeoForge:
controladores, transições suaves, mais de 30 curvas de easing, Molang, animações disparadas e
eventos de som, partícula e instrução. Ela desenha:

- **entidades** (mobs e criaturas);
- **blocos** com block entity;
- **itens** (uma animação por tipo ou uma por cópia);
- **armaduras** vestidas por jogadores e mobs;
- e anima o **jogador**, em terceira e em primeira pessoa, com os mesmos arquivos e controladores.

Também escolhe o tipo de render (sólido, recorte, translúcido) e anima texturas com `.png.mcmeta`.

É uma adaptação não oficial do **GeckoLib 4.9.6** (NeoForge 1.21.1), reescrita em Rust sobre a
API de mods do Starling, sem crates externos.

---

## Sumário

1. [Créditos e licença](#1-créditos-e-licença)
2. [Instalação: dois jeitos de usar](#2-instalação-dois-jeitos-de-usar)
3. [Arquivos: onde pôr cada coisa](#3-arquivos-onde-pôr-cada-coisa)
4. [Conceitos em 2 minutos](#4-conceitos-em-2-minutos)
5. [Entidades](#5-entidades)
6. [Controladores e animações](#6-controladores-e-animações)
7. [Animações disparadas (triggers)](#7-animações-disparadas-triggers)
8. [Sincronização: o servidor manda, todos veem](#8-sincronização-o-servidor-manda-todos-veem)
9. [Eventos de keyframe: som, partícula, instrução](#9-eventos-de-keyframe-som-partícula-instrução)
10. [Ajustes de pose e Molang](#10-ajustes-de-pose-e-molang)
11. [Camadas, textura por osso e coisas presas em ossos](#11-camadas-textura-por-osso-e-coisas-presas-em-ossos)
12. [Blocos](#12-blocos)
13. [Itens](#13-itens)
14. [O jogador: terceira e primeira pessoa](#14-o-jogador-terceira-e-primeira-pessoa)
15. [Desenhar em qualquer lugar](#15-desenhar-em-qualquer-lugar)
16. [Padrões de uso recomendados](#16-padrões-de-uso-recomendados)
17. [Referência rápida da API](#17-referência-rápida-da-api)
18. [Problemas comuns](#18-problemas-comuns)
19. [Diferenças em relação ao GeckoLib do Java](#19-diferenças-em-relação-ao-geckolib-do-java)
20. [Histórico de versões](#20-histórico-de-versões)
21. [Armaduras](#21-armaduras)
22. [Tipo de render e texturas animadas](#22-tipo-de-render-e-texturas-animadas)
23. [Substituir o modelo de um mob do vanilla](#23-substituir-o-modelo-de-um-mob-do-vanilla)
24. [Itens animados por cópia](#24-itens-animados-por-cópia)
25. [Revisão de bugs (0.3.1)](#25-revisão-de-bugs-031)
26. [Novidades da 0.3.5](#26-novidades-da-035)

---

## 1. Créditos e licença

- **GeckoLib original**: Gecko, Eliot, AzureDoom, DerToaster, Tslat e Witixin
  (https://geckolib.com). O desenho da biblioteca, as contas de montagem do modelo, a máquina de
  estados dos controladores e as curvas de easing vêm de lá. **Nós apenas portamos.**
- **Port para o Starling**: Kojito Jacobe (port e testes), com código escrito por Claude (Anthropic).

**Licença: MIT** (a mesma do GeckoLib). Veja `LICENSE` e `NOTICE.md`. Em resumo:

| Pode | Precisa |
|---|---|
| Usar em projetos **abertos ou fechados**, grátis ou pagos | Manter o aviso de copyright e a licença (`LICENSE`) em toda cópia |
| Copiar, modificar e **redistribuir** | Não apagar o cabeçalho de `src/geckolib/mod.rs` se copiar a pasta |
| Embutir no seu mod | (Pedido nosso) dar os créditos no `credits` do seu mod |

Sugestão de crédito no `sunrise-mod.toml` do seu mod:

```toml
credits = "... Bibliotecas: RustGeckoLib (adaptação do GeckoLib de Gecko e equipe GeckoLib, MIT; port de Kojito Jacobe e Claude/Anthropic)."
```

---

## 2. Instalação: dois jeitos de usar

### 2.1 Copiando o núcleo (recomendado hoje)

É o jeito que funciona na compilação na nuvem do Starling Android.

1. Copie a pasta `src/geckolib/` deste pacote para o `src/` do seu mod.
2. No `src/lib.rs`, declare o módulo: `mod geckolib;`.
3. Ligue os hooks abaixo no seu `impl Hooks`. Copie só os que você usa:

```rust
use mod_api::{
    ClientHost, ClientReloadHost, ClientResourcesReloadedEvent, ClientSetupContext, ClientSetupEvent,
    ClientTickPostEvent, Flow, Hooks, LivingModelPosedEvent, LoopContext, PlayerArmSwingEvent, RegisterEntityLayersEvent,
    Registrar, RegistrationContext, RenderHandEvent, ServerHost, ServerTickEvent,
};

#[mod_api::sunrise_mod]
impl Hooks for MeuMod {
    // Sempre: carrega os .geo.json e .animation.json.
    fn client_setup(&self, context: &mut dyn ClientSetupContext, _: &mut ClientSetupEvent) {
        geckolib::reload(&*context);
    }
    fn client_resources_reloaded(&self, context: &dyn ClientReloadHost, _: &mut ClientResourcesReloadedEvent) {
        geckolib::reload(context);
    }
    // Sempre: relógio, arquivos pendentes, sons e animações vindas do servidor.
    fn client_tick_post(&self, host: &mut dyn ClientHost, _: &mut ClientTickPostEvent) {
        geckolib::client_tick(host);
    }

    // Só se usar a sincronização pelo servidor (seção 8), armaduras (seção 21) e/ou os estados
    // do jogador que vêm do servidor (seção 14.5).
    fn register(&self, registrar: &mut dyn Registrar, _: &RegistrationContext) {
        geckolib::sync::register(registrar, "meumod");
        geckolib::armor::register(registrar, "meumod");
        geckolib::player_state::register(registrar, "meumod");
    }

    // Só se usar armaduras (seção 21) e/ou os estados do jogador (seção 14.5).
    fn server_tick(&self, host: &mut dyn ServerHost, _: &mut ServerTickEvent<'_>) {
        geckolib::armor::server_tick(host);
        geckolib::player_state::server_tick(host);
    }
    // Só para o golpe de braço nos estados do jogador (seção 14.5).
    fn player_arm_swing(&self, host: &mut dyn ServerHost, event: &mut PlayerArmSwingEvent<'_>) {
        geckolib::player_state::arm_swing(host, event.player, event.hand);
    }
    fn register_entity_layers(&self, _: &RegistrationContext, event: &mut RegisterEntityLayersEvent<'_>) {
        geckolib::armor::register_layers(event);
    }

    // Só se animar o jogador (seção 14).
    fn living_model_posed(&self, _: &dyn LoopContext, event: &mut LivingModelPosedEvent<'_>) {
        geckolib::player::living_model_posed(event);
    }
    fn render_hand(&self, host: &dyn ClientHost, event: &mut RenderHandEvent<'_, '_>) -> Flow {
        geckolib::player::render_hand(host, event)
    }
}
```

> Se o seu mod usa só uma parte da biblioteca, o compilador pode avisar de código não usado.
> Ponha `#[allow(dead_code)]` em cima do `mod geckolib;`.

### 2.2 Como mod-biblioteca

Instale `RustGeckoLib.smod` e declare a dependência no `sunrise-mod.toml` do seu mod:

```toml
[dependencies]
rustgeckolib = "^0.3"
```

Nesse modo, o mod `rustgeckolib` liga todos os hooks da seção 2.1 sozinho. O attachment de
sincronização dele se chama `rustgeckolib:anim_trigger`, e o da armadura, `rustgeckolib:armor`. No seu código, use os caminhos
`rustgeckolib::...`. Uma dica para os exemplos deste README valerem igual nos dois modos:
escreva no `lib.rs` `use rustgeckolib as geckolib;`.

> **Atenção:** a dependência entre mods nativos só compila se a biblioteca vier do registro
> do Starling ou for passada com `cargo sunrise-mod build --with <pasta ou .smod>`. Na
> compilação na nuvem do celular, use o núcleo copiado (2.1).

---

## 3. Arquivos: onde pôr cada coisa

São os mesmos caminhos do GeckoLib:

| Arquivo | Pasta no mod | ID no código |
|---|---|---|
| Modelo de entidade | `assets/<mod>/geo/entity/coisa.geo.json` | `<mod>:geo/entity/coisa.geo.json` |
| Animações de entidade | `assets/<mod>/animations/entity/coisa.animation.json` | `<mod>:animations/entity/coisa.animation.json` |
| Textura de entidade | `assets/<mod>/textures/entity/coisa.png` | sprite `<mod>:entity/coisa` |
| Modelo de bloco | `assets/<mod>/geo/block/maquina.geo.json` | `<mod>:geo/block/maquina.geo.json` |
| Textura de bloco | `assets/<mod>/textures/block/maquina.png` | sprite `<mod>:block/maquina` |
| Modelo de item | `assets/<mod>/geo/item/espada.geo.json` | embutido com `include_str!` (seção 13) |
| Textura de item | `assets/<mod>/textures/item/espada.png` | sprite `<mod>:item/espada` |
| Animações de jogador | `assets/<mod>/animations/player/emotes.animation.json` | `<mod>:animations/player/emotes.animation.json` |
| Modelo de armadura | `assets/<mod>/geo/armor/dragao.geo.json` | `<mod>:geo/armor/dragao.geo.json` |
| Textura de armadura | `assets/<mod>/textures/entity/armor/dragao.png` | sprite `<mod>:entity/armor/dragao` |
| Textura animada | `.../coisa.png.mcmeta`, ao lado do PNG | (automático) |
| Brilho automático | `.../coisa_glowmask.png`, ao lado da textura | sprite `<mod>:entity/coisa_glowmask` |

Regras:

- Todo `geo/**/*.geo.json` e `animations/**/*.animation.json` de todos os mods é lido ao
  abrir o jogo e de novo no **F3+T**. Arquivos em outras pastas são lidos quando pedidos.
- Erros de leitura aparecem no log com o prefixo `[geckolib]`.
- **No celular, as texturas podem ter no máximo 512×512.**
- No Blockbench, exporte com *File → Export → Export GeckoLib Model* (ou *Bedrock Geometry*) e
  *Export Animations*.

---

## 4. Conceitos em 2 minutos

- **Modelo (`GeoModel`)**: ossos (*bones*) em árvore. Cada osso tem um pivô, uma rotação de
  repouso e cubos. A biblioteca monta o modelo exatamente como o `BakedModelFactory` do GeckoLib
  (X espelhado, UV de caixa com `floor`, UV por face, mirror e inflate).
- **Animação**: keyframes de rotação, posição e escala por osso, com easing e Molang. Pode ter
  loop (`loop: true`), tocar uma vez ou segurar no último quadro (`hold_on_last_frame`).
- **Controlador (`AnimationController`)**: uma função que roda a cada quadro e escolhe o que
  tocar. Vários controladores rodam juntos. Quando dois mexem no mesmo osso, o último ganha.
- **Transição**: ao trocar de animação, o controlador mistura a pose atual com a nova durante
  `N` ticks.
- **Volta ao repouso**: um osso que nenhuma animação mexe volta sozinho à pose de repouso em
  `bone_reset_time` ticks (5, como no GeckoLib).
- **Animador (`Animator`)**: o estado de animação de **uma** coisa (uma entidade, um bloco, um
  jogador). Os renderizadores guardam um por entidade, posição de bloco ou jogador.

---

## 5. Entidades

A entidade é criada como sempre no Starling (por exemplo em
`data/<mod>/sunrise/entity_type/coisa.json`). A RustGeckoLib cuida só do desenho.

### 5.1 O mínimo

```rust
use crate::geckolib::{AnimationController, GeoEntityRenderer, register_entity};

fn register_entity_renderers(&self, _: &RegistrationContext, event: &mut RegisterEntityRenderersEvent<'_>) {
    let renderer = GeoEntityRenderer::defaulted("meumod", "coisa")      // geo, animações e sprite padrão
        .controller(AnimationController::new("movimento", 5, |s| {
            if s.is_moving() {
                s.loop_anim("animation.coisa.walk")
            } else {
                s.loop_anim("animation.coisa.idle")
            }
        }));
    register_entity(event, "meumod:coisa", renderer);
}
```

`defaulted("meumod", "coisa")` usa `meumod:geo/entity/coisa.geo.json`,
`meumod:animations/entity/coisa.animation.json` e o sprite `meumod:entity/coisa`. Para outros
caminhos, use `GeoEntityRenderer::new(modelo, sprite).animations(arquivo)`.

### 5.2 Completo

```rust
let renderer = GeoEntityRenderer::defaulted("meumod", "dragao")
    .head_bone("head")                       // a cabeça segue o olhar
    .scale(1.5)                              // ou .scale_xy(largura, altura)
    .death_rotation(0.0)                     // não tomba ao morrer (padrão 90)
    .hurt_tint(true)                         // vermelho ao levar dano (padrão)
    .auto_glow()                             // brilha com dragao_glowmask.png
    .glow_layer("meumod:entity/dragao_olhos")// ou uma camada que brilha, com sprite próprio
    .layer("meumod:entity/dragao_sela")      // camada comum por cima
    .texture_for(|e| if e.living.as_ref().is_some_and(|l| l.is_baby) {
        "meumod:entity/dragao_filhote".into()
    } else {
        "meumod:entity/dragao".into()
    })
    .controller(AnimationController::new("movimento", 5, |s| { /* ... */ PlayState::Continue }))
    .controller(AnimationController::new("asas", 3, |s| s.loop_anim("animation.dragao.asas")));
let dragao = register_entity(event, "meumod:dragao", renderer);
// guarde `dragao` (um Arc) para disparar animações depois
```

### 5.3 Rotação e morte

O renderizador faz o `applyRotations` do GeckoLib: vira para onde o corpo olha, tomba ao morrer
(`death_rotation`), deita na cama e fica de cabeça para baixo (Dinnerbone).

---

## 6. Controladores e animações

```rust
AnimationController::new(nome, ticks_de_transição, |s: &mut AnimationState| -> PlayState { ... })
```

A função recebe um `AnimationState`:

| Campo ou método | O que é |
|---|---|
| `s.tick`, `s.partial_tick` | tempo da entidade em ticks |
| `s.limb_swing`, `s.limb_swing_amount`, `s.is_moving()` | o andar |
| `s.head_pitch`, `s.net_head_yaw` | o olhar |
| `s.entity` | o `EntityRenderState` (vida, pose, bebê, na água...) |
| `s.entity_id` | o id da entidade (0 em blocos e itens) |
| `s.player()` | os estados do jogador, num `PlayerAnimator` (seção 14.5) |
| `s.vars` | variáveis Molang (`query.*`, `variable.*`) |
| `s.current_animation()`, `s.controller_state()`, `s.has_animation_finished()` | estado do controlador |

E responde com uma das opções:

| Resposta | Efeito |
|---|---|
| `s.loop_anim("anim")` | toca em loop |
| `s.play_anim("anim")` | toca com o `loop` do JSON: uma vez se o JSON não pede `loop`, para sempre se pede |
| `s.play_once_anim("anim")` | toca uma vez e para, mesmo com `"loop": true` no JSON |
| `s.hold_anim("anim")` | toca uma vez e segura o último quadro |
| `s.set_and_continue(&RawAnimation::...)` | sequências |
| `PlayState::Stop` | não toca nada neste controlador |

### Sequências (`RawAnimation`)

```rust
let ataque = RawAnimation::begin()
    .then_play("animation.coisa.prepara")
    .then_wait(10)                               // 10 ticks parado
    .then_play_x_times("animation.coisa.golpe", 3)
    .then_loop("animation.coisa.idle");
AnimationController::new("acao", 4, move |s| s.set_and_continue(&ataque))
```

Também existem `RawAnimation::play(nome)`, `RawAnimation::looping(nome)`,
`then_play_once(nome)`, `then_play_and_hold(nome)` e `then(nome, Some(LoopType::...))`.

> **Cuidado: `then_play` e `play_anim` obedecem ao `loop` do JSON.** Como no GeckoLib
> (`thenPlay` usa `LoopType.DEFAULT`), uma animação exportada com `"loop": true` repete para
> sempre mesmo dentro de `then_play`, e um passo seguinte (`then_loop("idle")`) nunca chega. Se
> o seu código espera o fim dela (uma recarga, um ataque), use `then_play_once` /
> `play_once_anim`, ou tire o `loop` no Blockbench. Foi a causa de uma recarga infinita num mod
> de armas: a biblioteca estava fiel ao Java, mas a armadilha é fácil de cair.

### Opções do controlador

```rust
AnimationController::new("andar", 5, handler)
    .speed(1.5)                                       // velocidade da animação
    .override_easing(Easing::from_name("easeInOutSine")) // easing da transição
    .on_keyframe(|ev| { /* partículas e instruções (seção 9) */ })
```

### Padrão: controladores exclusivos

Para uma animação "especial" (spawn, ataque) pausar a "normal", faça a normal devolver
`PlayState::Stop` enquanto a especial toca. É o que o Boiled One de teste faz:

```rust
.controller(AnimationController::new("movement", 10, |s| {
    if tem_procedimento(s) { return PlayState::Stop; }
    s.loop_anim("animation.tbo.idle")
}))
.controller(AnimationController::new("procedure", 10, |s| { /* toca o procedimento */ }))
```

---

## 7. Animações disparadas (triggers)

São animações que você manda tocar na hora (um rugido, um golpe), em vez de a função do
controlador escolher.

```rust
let r = register_entity(event, "meumod:coisa", GeoEntityRenderer::defaulted("meumod", "coisa")
    .controller(AnimationController::triggers_only("acoes", 0)
        .triggerable("rugido", RawAnimation::play("animation.coisa.roar"))
        .triggerable("golpe", RawAnimation::play("animation.coisa.attack"))));

// no cliente, a qualquer momento:
r.trigger(id_da_entidade, Some("acoes"), "rugido");
r.stop_trigger(id_da_entidade, Some("acoes"));
```

- `triggers_only` cria um controlador que só toca o que for disparado.
- Num controlador normal, `.triggerable(...)` também funciona. A animação disparada tem
  prioridade enquanto toca. Com `.receive_triggered_animations()`, a função do controlador
  continua sendo chamada e decide se deixa.

---

## 8. Sincronização: o servidor manda, todos veem

É o equivalente aos pacotes `EntityAnimTriggerPacket` do GeckoLib, feitos com um attachment
sincronizado.

1. Registre (núcleo copiado; o mod-biblioteca já faz isso):
   `geckolib::sync::register(registrar, "meumod")` no hook `register`.
2. No **servidor**, dispare:

```rust
use crate::geckolib::{sync, Target};

// numa entidade:
let _ = sync::trigger(&mut *host, Target::Entity(id), Some("acoes"), "rugido");
// num jogador (anima com os PlayerAnimator, seção 14):
let _ = sync::trigger(&mut *host, Target::Player(uuid), None, "acenar");
// parar:
let _ = sync::stop(&mut *host, Target::Entity(id), Some("acoes"));
```

3. Cada cliente aplica o pedido em todos os renderizadores registrados com `register_entity`
   e em todos os `PlayerAnimator` que tenham essa animação como `triggerable`.

Detalhes:

- Os últimos 8 pedidos ficam guardados por entidade: vários no mesmo tick chegam todos.
- Um pedido feito antes de a entidade aparecer para um cliente não toca nele, como no Java.

---

## 9. Eventos de keyframe: som, partícula, instrução

Os keyframes de evento do Blockbench (`sound_effects`, `particle_effects`, `timeline`):

- **Sons** tocam sozinhos na posição da entidade (desligue com `.auto_sounds(false)`). Um som
  sem namespace (`"rugido"`) ganha o do modelo (`meumod:rugido`). Ele precisa existir no
  `sounds.json`.
- **Partículas** saem sozinhas (desde a 0.3.5) quando o nome do efeito foi ligado a uma
  partícula com `particles::register_effect`, no localizador do osso: seção 26.7. Desligue com
  `.auto_particles(false)`.
- **Instruções** (e partículas, se preferir tratar você) chegam a quem registrar
  `.on_keyframe(...)` no controlador:

```rust
static PENDENTES: Mutex<Vec<KeyframeEvent>> = Mutex::new(Vec::new());

AnimationController::new("acao", 0, handler).on_keyframe(|ev| {
    PENDENTES.lock().unwrap().push(ev.clone());
})

// depois, num tick do cliente (onde há `host`):
for ev in std::mem::take(&mut *PENDENTES.lock().unwrap()) {
    match &ev.data {
        EventData::Particle { effect, .. } => { /* host.add_particle(...) em ev.position */ }
        EventData::Instruction { text } => { /* sua lógica */ }
        EventData::Sound { .. } => {}
    }
}
```

> **Padrão importante:** a função de `on_keyframe` roda **durante o desenho**, sem `host`.
> Guarde o evento e trate num tick do cliente.

---

## 10. Ajustes de pose e Molang

### Mexer em ossos depois das animações (`setCustomAnimations`)

```rust
.custom_pose(|pose, info| {
    if let Some(asa) = pose.bone("asa_esquerda") {
        asa.rot[2] += (info.tick as f32 * 0.3).sin() * 10.0;   // graus
    }
    if let Some(chifre) = pose.bone("chifre") {
        chifre.hidden = true;                                // esconde os cubos
    }
})
```

Cada `BonePose` tem `rot` (graus, já com a rotação de repouso), `pos` (pixels), `scale`,
`hidden` e `hide_children`.

### Variáveis Molang

```rust
.molang(|entidade, vars| {
    let raiva = if entidade.living.as_ref().is_some_and(|l| l.has_red_overlay) { 1.0 } else { 0.0 };
    vars.set("variable.raiva", raiva);
})
```

No Blockbench, use `variable.raiva` (ou `v.raiva`) nos keyframes.

### O que o Molang suporta

- operadores `+ - * / % ^`, comparações, `&& || !`, `?:` e `??`;
- atribuição, várias instruções e `return`;
- `math.sin cos abs clamp lerp lerprotate min_angle random random_integer die_roll
  hermite_blend pow sqrt floor ceil round trunc mod pi` e outras;
- `query.`, `variable.`, `temp.` e `context.`, com os apelidos `q.`, `v.`, `t.` e `c.`.

Consultas preenchidas pelo renderizador de entidade: `anim_time`, `life_time`,
`head_x_rotation`, `head_y_rotation`, `body_y_rotation`, `is_moving`, `ground_speed`,
`limb_swing`, `limb_swing_amount`, `distance_from_camera`, `scale`, `is_baby`, `is_in_water`,
`is_alive`, `death_ticks`, `hurt_time`, `is_sleeping`, `is_sneaking`, `is_swimming`.
No jogador também existe `is_first_person`.

---

## 11. Camadas, textura por osso e coisas presas em ossos

### Camadas (`GeoRenderLayer`)

| Método | Equivale a |
|---|---|
| `.layer(sprite)` | uma camada comum por cima (sela, armadura pintada) |
| `.glow_layer(sprite)` | camada que brilha no escuro (`RenderType.eyes`) |
| `.auto_glow()` | `AutoGlowingGeoLayer`: usa `<textura>_glowmask` |

### Textura, cor e visibilidade por osso (`DynamicGeoEntityRenderer`)

```rust
.bone_style(|osso, entidade| match osso {
    "cristal" => Some(BoneStyle { tint: Some(0x55CCFF), ..Default::default() }),
    "armadura" => Some(BoneStyle { sprite: Some("meumod:entity/armadura_ouro".into()), ..Default::default() }),
    "capa" if entidade.living.as_ref().is_some_and(|l| l.is_baby) => Some(BoneStyle { hidden: true, ..Default::default() }),
    _ => None,
})
```

### Item ou bloco preso num osso (`BlockAndItemGeoLayer`)

```rust
.at_bone("mao_direita", |entidade, draw| {
    // a pilha já está no pivô do osso, animado
    draw.translate([0.0, -0.1, 0.0]);
    draw.rotate_about([1.0, 0.0, 0.0], -90.0, [0.0; 3]);
    let _ = draw.item(&espada(), ItemDisplayContext::ThirdPersonRightHand, None, 0);
})
```

Dentro dessa função vale qualquer desenho do `BlockEntityDrawContext`: `item`, `block`,
`quad`, `cube`. O Starling não informa o item na mão de um mob no desenho. Guarde-o você (num
attachment sincronizado, por exemplo) e leia-o ali.

---

## 12. Blocos

O bloco precisa de uma block entity (veja `concepts/parts/block-entity-types.md` na documentação
do Starling). O desenho dela fica com o `GeoBlockRenderer`:

```rust
use std::sync::LazyLock;
use crate::geckolib::{AnimationController, GeoBlockRenderer};

static MAQUINA: LazyLock<GeoBlockRenderer> = LazyLock::new(|| {
    GeoBlockRenderer::defaulted("meumod", "maquina")    // geo/block, animations/block, sprite block/
        .glow_layer("meumod:block/maquina_luzes")
        .controller(AnimationController::new("giro", 0, |s| s.loop_anim("animation.maquina.giro")))
});

fn block_entity_submit(&self, host: &dyn ClientHost, event: &mut BlockEntitySubmitEvent<'_>) {
    if event.block == "meumod:maquina" {
        MAQUINA.submit(host, event);
    }
}
```

- O modelo é centrado no bloco e gira pela propriedade `facing` do bloco, como no GeckoLib
  (desligue com `.rotate_by_facing(false)`).
- Há uma animação por posição de bloco. Dispare com `MAQUINA.trigger(pos, Some("giro"), "liga")`
  e mexa nas variáveis com `MAQUINA.with_animator(pos, |a| a.vars.set("variable.carga", 0.5))`.
- O relógio é o `animation_time` do Starling: para no pause.
- `.bone_style(|osso, pos| ...)` e `.at_bone("bandeja", |pos, draw| ...)` funcionam como nas
  entidades.

---

## 13. Itens

O Starling assa os itens **antes** de qualquer hook ler arquivos. Por isso o `.geo.json` do item
vai junto com o código (`include_str!`). As animações continuam na pasta `animations/`.

```rust
use crate::geckolib::{AnimationController, GeoItemRenderer, register_item};

fn register_special_model_renderer(&self, _: &RegistrationContext, event: &mut RegisterSpecialModelRendererEvent<'_>) {
    register_item(event, GeoItemRenderer::new(
        "meumod:espada",                                              // o "type" no JSON do item
        include_str!("../assets/meumod/geo/item/espada.geo.json"),
        "meumod:item/espada",                                         // sprite (atlas de itens)
    )
    .animations("meumod:animations/item/espada.animation.json")
    .controller(AnimationController::new("brilho", 0, |s| s.loop_anim("animation.espada.idle"))));
}
```

E o JSON do item em `assets/meumod/items/espada.json`:

```json
{
  "model": {
    "type": "minecraft:special",
    "base": "meumod:item/espada",
    "model": { "type": "meumod:espada" }
  }
}
```

O `base` é um modelo de item comum (`assets/meumod/models/item/espada.json`). Ele define as
posições na mão, no chão e no inventário (`display`). O campo opcional `"texture":
"meumod:item/outra"` no objeto `model` troca a textura.

Por padrão, todas as cópias do item na tela compartilham a mesma animação (para uma por cópia, veja a seção 24) (o `SingletonGeoAnimatable` do
GeckoLib). Dispare com `.trigger(Some("brilho"), "golpe")` no `Arc` devolvido por `register_item`.

---

## 14. O jogador: terceira e primeira pessoa

O GeckoLib do Java não anima o jogador. A RustGeckoLib leva a mesma proposta a ele: um
`.animation.json` do Blockbench, os mesmos controladores, transições, easing e Molang,
aplicados ao modelo do jogador do vanilla (a skin continua a dele) e às mãos em primeira pessoa.

### 14.1 Os ossos

Na animação, use ossos com estes nomes:

| Osso | O que mexe |
|---|---|
| `head` | cabeça (e chapéu) |
| `body` | tronco (e jaqueta) |
| `right_arm`, `left_arm` | braços (e mangas) |
| `right_leg`, `left_leg` | pernas (e calças) |
| `main_hand` | a mão principal **em primeira pessoa** (com o item) |
| `off_hand` | a mão secundária **em primeira pessoa** |
| `hat` | só a camada externa da cabeça (o chapéu da skin) |
| `jacket` | só a jaqueta |
| `right_sleeve`, `left_sleeve` | só as mangas |
| `right_pants`, `left_pants` | só as calças |

A armadura e o item na mão acompanham as partes do corpo. As camadas externas (`hat`, `jacket`,
mangas, calças, desde a 0.3.1) já seguem o osso pai; animá-las mexe **só** a camada, por cima
do movimento do pai (um chapéu que pula, uma jaqueta que balança). Se o jogador desligou a camada
nas opções de skin, ela continua invisível.

A **capa** não é um osso: o Starling a desenha fora do modelo que a animação edita.

Unidades: as do Blockbench (graus e pixels). Em primeira pessoa, a posição é em pixels com x
para a direita, y para cima e z para trás (para a câmera). A rotação é pitch, yaw e roll.

> **Dica:** no Blockbench, monte um modelo de animação com ossos chamados `head`, `body`,
> `right_arm`... nas posições do jogador (pivôs: cabeça e corpo em `[0, 24, 0]`, braços em
> `[±5, 22, 0]`, pernas em `[±1.9, 12, 0]`), anime e exporte só as animações.

### 14.2 Uma emote

`assets/meumod/animations/player/emotes.animation.json`:

```json
{
  "format_version": "1.8.0",
  "animations": {
    "animation.player.acenar": {
      "animation_length": 2.0,
      "bones": {
        "right_arm": {
          "rotation": {
            "0.0": [0, 0, 0],
            "0.25": [0, 0, 150],
            "0.5": [0, 0, 120],
            "0.75": [0, 0, 150],
            "1.0": [0, 0, 120],
            "2.0": [0, 0, 0]
          }
        },
        "main_hand": {
          "position": { "0.0": [0, 0, 0], "0.5": [0, 6, 0], "1.5": [0, 6, 0], "2.0": [0, 0, 0] },
          "rotation": { "0.0": [0, 0, 0], "0.5": [0, 0, -30], "1.5": [0, 0, -30], "2.0": [0, 0, 0] }
        }
      }
    }
  }
}
```

No código (cliente):

```rust
use std::sync::{Arc, OnceLock};
use crate::geckolib::{AnimationController, Blend, PlayerAnimator, RawAnimation, register_player};

static EMOTES: OnceLock<Arc<PlayerAnimator>> = OnceLock::new();

fn client_setup(&self, context: &mut dyn ClientSetupContext, _: &mut ClientSetupEvent) {
    geckolib::reload(&*context);
    let _ = EMOTES.set(register_player(
        PlayerAnimator::new("meumod:animations/player/emotes.animation.json")
            .blend(Blend::Replace)          // a emote manda no osso (padrão)
            .first_person(true)             // também mexe nas mãos em primeira pessoa (padrão)
            .controller(AnimationController::triggers_only("emote", 4)
                .triggerable("acenar", RawAnimation::play("animation.player.acenar"))),
    ));
}
```

Para tocar só no seu cliente:

```rust
if let (Some(e), Some(me)) = (EMOTES.get(), host.local_player()) {
    e.trigger(me.entity().id(), Some("emote"), "acenar");
}
```

Para todos verem, mande do **servidor** (seção 8):
`sync::trigger(&mut *host, Target::Player(uuid), Some("emote"), "acenar")`.

### 14.3 Animação contínua (não disparada)

Um controlador normal também funciona. Por exemplo, um "andar de zumbi" enquanto uma
variável está ligada:

```rust
PlayerAnimator::new("meumod:animations/player/estilos.animation.json")
    .blend(Blend::Additive)   // soma ao andar do vanilla
    .controller(AnimationController::new("estilo", 6, |s| {
        if s.vars.get("variable.zumbi") > 0.0 { s.loop_anim("animation.player.zumbi") } else { PlayState::Stop }
    }))
```

Mude a variável com `EMOTES.with_animator(id, |a| a.vars.set("variable.zumbi", 1.0))`.

### 14.4 Como mistura com o vanilla

- `Blend::Replace`: o osso animado vai para a pose de repouso mais a animação. O vanilla
  (andar, olhar, golpe) é ignorado nesse osso enquanto a animação toca. Ossos que a animação não
  mexe continuam com o vanilla.
- `Blend::Additive`: a animação soma por cima do vanilla.
- Desde a 0.3.5: `only_bones`/`skip_bones` escolhem os ossos, `weight` mistura com o vanilla e
  `priority` ordena vários animadores (seção 26.5). Em primeira pessoa, o giro é em volta do
  punho (seção 26.1).
- Quando a animação acaba, o osso volta ao vanilla aos poucos (`bone_reset_time`, 5 ticks).
- `hidden` num osso (via keyframe ou pose) o encolhe a zero. Em primeira pessoa, esconde a mão.
- Em primeira pessoa, a mão secundária vazia (que o vanilla não desenha) aparece com o braço
  quando a animação mexe em `off_hand`.

### 14.5 Estados do jogador para os controladores (0.3.1)

Um `PlayerAnimator` aceita quantos controladores você quiser, e cada um pode reagir ao que o
jogador está fazendo. Dentro do controlador, `s.player()` responde; no `.animation.json`, as
mesmas coisas são variáveis Molang.

| `s.player()` | Molang | O que é | De onde vem |
|---|---|---|---|
| `is_first_person()` | `query.is_first_person` | desenhando as mãos | cliente |
| `is_moving()` | `query.is_moving` | as pernas se mexem | cliente |
| `is_on_ground()` | `query.is_on_ground` | no chão | cliente |
| `is_in_air()` | `query.is_in_air` | fora do chão e sem montaria | cliente |
| `is_jumping()` | `query.is_jumping` | no ar e subindo | cliente |
| `is_falling()` | `query.is_falling` | no ar e descendo | cliente |
| `is_sprinting()` | `query.is_sprinting` | correndo | cliente |
| `is_sneaking()` | `query.is_sneaking` | agachado | cliente |
| `is_swimming()` | `query.is_swimming`¹ | nadando (pose de nado na água) | cliente |
| `is_crawling()` | `query.is_crawling` | rastejando (pose de nado fora d'água) | cliente |
| `is_in_water()` | `query.is_in_water` | dentro d'água | cliente |
| `is_gliding()` | `query.is_gliding` | voando de élitro | cliente |
| `is_sleeping()` | `query.is_sleeping` | dormindo | cliente |
| `is_spin_attacking()` | `query.is_spin_attacking` | girando com tridente (correnteza) | cliente |
| `is_riding()` | `query.is_riding` | montado (cavalo, barco, carrinho...) | cliente |
| `is_hurt()` | `query.is_hurt` | tomando dano (o vermelho do vanilla) | cliente |
| `is_dead()` | `query.is_dead`, `query.death_time` | morto, e há quantos ticks | cliente |
| `vertical_speed()` | `query.vertical_speed` | blocos/s, para cima positivo | cliente |
| `horizontal_speed()` | `query.horizontal_speed` | blocos/s no plano | cliente |
| `is_using_item()` | `query.is_using_item` | comendo, bebendo, puxando arco, levantando escudo... | **servidor** |
| `using_hand()` | `query.using_hand` (0 principal, 1 secundária, -1 nenhuma) | a mão do item em uso | **servidor** |
| `using_item()` | — | o id do item em uso (`minecraft:bow`) | **servidor** |
| `is_blocking()` | `query.is_blocking` | bloqueando com escudo | **servidor** |
| `is_swinging()` | `query.is_swinging` | no meio de um golpe de braço (6 ticks) | **servidor** |
| `swing_time()` | `query.swing_time` | ticks desde o último golpe | **servidor** |
| `swing_hand()` | `query.swing_hand` | a mão do último golpe | **servidor** |

¹ `query.is_swimming` é a pose de nado (vale também rastejando, como antes da 0.3.1);
`s.player().is_swimming()` exige estar na água.

**Cliente** vale para todos os jogadores à vista, sem nada a ligar. **Servidor**: o cliente do
Starling não sabe se outro jogador usa um item ou golpeia, então o servidor conta pelo
attachment `<mod>:player_state` (escrito só quando muda). O mod-biblioteca já liga; numa
cópia do núcleo, ligue `player_state::register`, `player_state::server_tick` e o hook
`player_arm_swing` (seção 2.1). Sem isso, esses estados ficam sempre falsos.

Exemplo: um animador com quatro controladores independentes, um por parte do corpo.

```rust
PlayerAnimator::new("meumod:animations/player/movimento.animation.json")
    .blend(Blend::Additive)
    // pernas: correr, pular, cair
    .controller(AnimationController::new("pernas", 4, |s| {
        let p = s.player();
        if p.is_riding() || p.is_gliding() {
            PlayState::Stop
        } else if p.is_jumping() {
            s.hold_anim("animation.player.pulo")
        } else if p.is_falling() && p.vertical_speed() < -8.0 {
            s.loop_anim("animation.player.queda")
        } else if p.is_sprinting() {
            s.loop_anim("animation.player.corrida")
        } else {
            PlayState::Stop
        }
    }))
    // braços: golpe e escudo
    .controller(AnimationController::new("bracos", 2, |s| {
        let p = s.player();
        if p.is_blocking() {
            s.loop_anim("animation.player.escudo")
        } else if p.is_swinging() {
            s.play_once_anim("animation.player.golpe")
        } else {
            PlayState::Stop
        }
    }))
    // item em uso: arco tem pose própria
    .controller(AnimationController::new("uso", 3, |s| {
        match s.player().using_item().as_deref() {
            Some("minecraft:bow") => s.loop_anim("animation.player.arco"),
            Some(_) => s.loop_anim("animation.player.usando"),
            None => PlayState::Stop,
        }
    }))
    // reações: dano
    .controller(AnimationController::new("reacao", 1, |s| {
        if s.player().is_hurt() { s.play_once_anim("animation.player.dor") } else { PlayState::Stop }
    }))
```

Dois controladores que mexem no mesmo osso somam (em `Additive`) ou o último ganha (em
`Replace`); divida as animações por osso para cada controlador ter o seu.

Com Molang, sem código: `"rotation": ["query.is_sprinting * -10", 0, 0]` inclina o corpo ao
correr.

De fora do controlador, `player_state::info(id_da_entidade)` devolve tudo de uma vez
(`PlayerInfo`).

---

## 15. Desenhar em qualquer lugar

As peças são públicas. Com qualquer `BlockEntityDrawContext` (um desenho de bloco, uma cena, um
`render_arm`):

```rust
let modelo = geckolib::model("meumod:geo/misc/totem.geo.json")?;          // Arc<GeoModel>
let anims = geckolib::animations("meumod:animations/misc/totem.animation.json");
// guarde um Animator por coisa animada
animator.update(&modelo, anims.as_deref(), geckolib::FrameInput { tick, ..Default::default() });
geckolib::draw_model(draw, &modelo, animator.pose(), "meumod:entity/totem", 0xFFFFFF);
```

`draw_model_with(..., &mut DrawHooks { style, at_bone })` dá textura por osso e desenho preso a
ossos, como nos renderizadores.

---

## 16. Padrões de uso recomendados

1. **Um renderizador por tipo, criado uma vez.** Registre no `register_entity_renderers` ou num
   `LazyLock`/`OnceLock`. Nunca crie renderizadores a cada quadro.
2. **Lógica no servidor, aparência no cliente.** O servidor decide *quando* (IA, ataques) e
   avisa por `sync::trigger` ou por um attachment seu. O cliente só escolhe a animação.
3. **Funções de controlador baratas e puras.** Elas rodam a cada quadro e por entidade. Nada de
   alocar, procurar no mundo ou travar locks demorados. Leia um mapa preenchido num tick.
4. **Estado compartilhado com `Mutex` e cópia rápida.** Os renderizadores não recebem `host`.
   Leia attachments num hook com `host` (`render_frame_pre`, `client_tick_post`) e guarde num
   `static Mutex<HashMap<id, ...>>`, como o Boiled One de teste faz.
5. **Use `loop_anim`/`play_anim`** em vez de montar um `RawAnimation` novo a cada quadro: eles
   não alocam quando a animação já é a atual.
6. **Nomes de animação iguais aos do Blockbench** (`animation.<modelo>.<nome>`). Um nome errado
   aparece uma vez no log: `[geckolib] animação não encontrada`.
7. **Transições curtas para ações, longas para estados.** Use de 0 a 3 ticks para golpes e de 5
   a 10 para parado ↔ andando.
8. **Exclusividade com `PlayState::Stop`** (seção 6), em vez de tentar "pausar" controladores.
9. **Eventos de keyframe → fila → tick** (seção 9).
10. **Texturas pequenas** (até 512×512 no celular) e poucos ossos por modelo: cada osso custa
    uma pilha de matrizes por quadro.
11. **Credite** o GeckoLib e a RustGeckoLib no `credits` do seu mod (seção 1).

---

## 17. Referência rápida da API

### Funções soltas

| Função | Uso |
|---|---|
| `reload(host)` | relê todos os modelos e animações |
| `client_tick(host)` | relógio, arquivos pendentes, sincronização e sons (todo tick do cliente) |
| `model(id)`, `animations(id)` | `Option<Arc<...>>` do cache |
| `register_entity(event, tipo, renderer)` | registra e devolve `Arc<GeoEntityRenderer>` |
| `register_item(event, renderer)` | registra e devolve `Arc<GeoItemRenderer>` |
| `register_player(animator)` | registra e devolve `Arc<PlayerAnimator>` |
| `draw_model(...)`, `draw_model_with(...)` | desenho livre |
| `register_armor(renderer)` | registra e devolve `Arc<GeoArmorRenderer>` |
| `armor::register`, `armor::server_tick`, `armor::sync_entity`, `armor::register_layers` | armaduras (seção 21) |
| `texture::set_render_type(sprite, tipo)` | tipo de render de qualquer sprite (seção 22) |
| `assign_stack_id(host, place)` | id por cópia de item, no servidor (seção 24) |
| `sync::register`, `sync::trigger`, `sync::stop` | rede (seção 8) |
| `player::living_model_posed`, `player::render_hand` | hooks do jogador |
| `player_state::register`, `player_state::server_tick`, `player_state::arm_swing` | estados do jogador que vêm do servidor (seção 14.5) |
| `player_state::info(entidade)` | `Option<PlayerInfo>`: o que o cliente sabe do jogador |
| `stats::snapshot()`, `stats::summary()` | contadores de desempenho do último segundo (seção 26.4) |
| `particles::register_effect`, `particles::emit`, `particles::register_animated`, `particles::register_providers` | partículas (seção 26.7) |
| `particles::locator_point`, `particles::bone_point`, `particles::to_world` | pontos de ossos e localizadores |
| `hand::around_pivot`, `hand::mirror`, `hand::ITEM_PIVOT`, `hand::ARM_PIVOT` | conta da mão em primeira pessoa (seção 26.1) |

### `GeoEntityRenderer`

`new`, `defaulted`, `animations`, `controller`, `head_bone`, `scale`, `scale_xy`,
`death_rotation`, `bone_reset_time`, `auto_sounds`, `auto_particles`, `lod`, `hurt_tint`, `render_type`, `layer`, `glow_layer`,
`auto_glow`, `bone_style`, `at_bone`, `custom_pose`, `molang`, `texture_for`, `look_for` (modelo, textura e brilho de uma vez), `billboard` (sempre de frente para quem
olha; chame `geckolib::frame(host)` no `render_frame_pre`). No `Arc`:
`trigger`, `stop_trigger`, `has_trigger`, `with_animator`.

### `GeoBlockRenderer`

`new`, `defaulted`, `animations`, `controller`, `glow_layer`, `render_type`, `rotate_by_facing`,
`static_geometry`, `bone_reset_time`, `bone_style`, `at_bone`, `submit`, `trigger`, `with_animator`.

### `GeoItemRenderer`

`new(tipo, texto_geo, sprite)`, `animations`, `controller`, `per_stack`, `render_type`, `trigger`,
`trigger_stack`, `with_animator(id_da_cópia, f)`.

### `GeoArmorRenderer`

`new`, `defaulted`, `animations`, `controller`, `items`, `on_entity`, `tint`, `glow_layer`,
`render_type`, `bone_reset_time`, `trigger(entidade, espaço, ...)`, `with_animator`.

### `PlayerAnimator`

`new(animações)`, `controller`, `blend`, `first_person`, `bone_reset_time`, `only_bones`,
`skip_bones`, `weight`, `priority`, `mirror_left_handed`, `on_swing`, `on_swing_with`,
`on_use_with`. No `Arc`: `trigger`, `stop_trigger`, `has_trigger`, `with_animator`, `set_weight`,
`current_animation`.

### `Lod`

`new`, `max_distance`, `animate_every`, `hide_bones`, `layers_until`; consultas `culls`,
`update_interval`, `draws_layers`, `apply` (seção 26.3).

### `ParticleEffect` e `ParticleAnimation`

`ParticleEffect::new(opções)`, `count`, `spread`, `velocity`, `velocity_spread`.
`ParticleAnimation::new()`, `lifetime`, `size`, `size_easing`, `colors`, `gravity`, `friction`,
`spin`, `sprite`, `physics`, `facing`; `size_at`, `color_at` (seção 26.7).

### `AnimationState` (dentro do controlador)

`tick`, `partial_tick`, `limb_swing`, `limb_swing_amount`, `head_pitch`, `net_head_yaw`, `entity`,
`entity_id`, `vars`, `is_moving()`, `player()`, `loop_anim`, `play_anim`, `play_once_anim`,
`hold_anim`, `set_animation`, `set_and_continue`, `is_current_animation`, `current_animation`,
`reset_current_animation`, `controller_state`, `has_animation_finished`, `controller_name`.

### `RawAnimation`

`begin`, `play`, `looping`, `then`, `then_play`, `then_play_once`, `then_loop`, `then_wait`,
`then_play_and_hold`, `then_play_x_times`.

### `AnimationController`

`new(nome, transição, função)`, `triggers_only(nome, transição)`, `triggerable(nome, raw)`,
`receive_triggered_animations()`, `speed(x)`, `override_easing(e)`, `on_keyframe(f)`.

### `Animator`

`update(modelo, arquivo, FrameInput)`, `pose()`, `edit(modelo)`, `trigger`, `stop_triggered`,
`controller(nome)`, `take_events()`, `vars`, `bone_reset_time`.

---

## 18. Problemas comuns

| Sintoma | Causa provável |
|---|---|
| Nada aparece | ID do modelo errado, ou `reload` não ligado (núcleo copiado sem os hooks da seção 2.1) |
| Modelo roxo e preto | sprite errado: confira `textures/entity/...` e o ID `meumod:entity/...` |
| Modelo parado | nome da animação diferente do arquivo (veja o log `[geckolib]`), ou o controlador devolve `Stop` |
| Animação treme ao trocar | transição 0. Aumente os ticks de transição |
| Som de keyframe não toca | o som não está no `sounds.json`, ou falta o namespace |
| Trigger do servidor não chega | falta `sync::register` no `register`, ou a animação não é `triggerable` no cliente |
| Jogador não anima | falta ligar `living_model_posed` e `render_hand` (núcleo copiado), ou os ossos não se chamam `right_arm` etc. |
| Item invisível | o `type` do JSON do item é diferente do registrado, ou falta o modelo `base` |
| Textura não carrega no celular | maior que 512×512 |
| Armadura não aparece | falta `armor::register` + `server_tick` + `register_layers` (núcleo copiado), ou o item não está em `.items(...)` |
| `render_type` sem efeito | PNG com mais de 8 bits por canal ou entrelaçado (veja o log `[geckolib] textura`) |
| Item `per_stack` anima tudo junto | falta `assign_stack_id` no `inventory_tick` do item |
| Animação "de uma vez" repete para sempre; o próximo passo da sequência nunca vem | o JSON tem `"loop": true` e o código usa `then_play`/`play_anim`. Use `then_play_once`/`play_once_anim` (seção 6) |
| Evento de keyframe no último quadro não dispara | versões antes da 0.3.1 (e o GeckoLib do Java) perdiam esse evento; atualize |
| `is_using_item`, `is_blocking`, `is_swinging` sempre falsos | núcleo copiado sem `player_state::register`, `server_tick` e o hook `player_arm_swing` |
| Animações antigas tocam quando uma entidade aparece | versões antes da 0.3.1 (corrigido no `sync`, seção 25) |

---

## 19. Diferenças em relação ao GeckoLib do Java

**Igual:** leitura e montagem dos modelos, controladores, transições, easing, Molang,
sequências, triggers, eventos de keyframe, camadas que brilham, renderizadores de entidade,
bloco e item, textura por osso, item ou bloco preso em osso e triggers pela rede.

**A mais:** animação do jogador em terceira e primeira pessoa, com os estados do jogador
para os controladores (seção 14.5) e as camadas da skin como ossos. Desde a 0.3.5: nível de
detalhe (`Lod`), contadores de desempenho, partículas animadas e keyframes de partícula soltos
sozinhos (o GeckoLib do Java deixa isso para o mod), golpe e uso disparados pelo cliente.

**Diferente:** o `.particle.json` do Bedrock/Snowstorm não é lido (o GeckoLib do Java também não
o lê; usa o mod Snowstorm/Bedrock Particles à parte).

**Desde a 0.3.0, também igual:** armadura animada (`GeoArmorRenderer`), substituir o modelo de
um mob do vanilla (`GeoReplacedEntityRenderer`), tipo de render, texturas animadas
(`AnimatableTexture`) e itens animados por cópia (`GeoItem.getOrAssignId`).

**Ainda não tem:**

- `item_display_transforms` do `.geo.json` (use o `display` do modelo `base` do item);
- armadura em mobs sem as partes `head`, `body`, `right_arm`... (o GeckoLib também exige um
  `HumanoidModel`);
- tingir a armadura pela cor do item (`dyed_color`): use `.tint(cor)`;
- animações de item e de armadura disparadas pelo servidor (as de entidade e de jogador vão
  pela rede; as de item e armadura são disparadas no cliente).

**Pequenas diferenças:**

- eventos de keyframe no último quadro exato da animação (ou pulados por um quadro lento)
  disparam antes de ela recomeçar ou acabar. No GeckoLib do Java, a animação volta ao começo
  antes de olhar os eventos, e esses se perdem. A mudança é de propósito (0.3.1): um evento
  `"fim"` no último quadro é o jeito natural de avisar que a animação acabou;
- `math.asin`, `acos` e `atan` devolvem graus, como na prévia do Blockbench;
- o `mirror` de um osso vale para os cubos dele, como no formato Bedrock;
- o `.geo.json` de item vem embutido no código (seção 13).

---

## 20. Histórico de versões

- **0.6.1 e 0.6.2** (2026-12-26): a armadura 3D acompanha o corpo do jogador (seção 27.8).
- **0.6.0** (2026-12-25; exemplos na seção 27). Nenhuma função saiu ou mudou de nome.
  - **desempenho:** as camadas de brilho e a pele só desenham as faces que têm algum pixel visível;
    `Lod::by_scale` (distâncias que crescem com o tamanho) e `Lod::smooth` (animação distante lisa);
  - **animação:** `only_bones` e `fade_out` no `AnimationController`, `stop_animation` (para uma só), e
    as disparadas em repetição aparecem para quem chega depois;
  - **corpo:** `aim` (o pescoço inteiro olha), `trail` (cauda com atraso), `lean` (inclina nas
    curvas) e `part_light` (luz por parte do corpo);
  - **camadas:** `Look.layers` e `Layer.region` (camadas por aparência, com a textura recortada);
  - **correção que muda o visual:** `head_bone` girava errado: descontava o giro do corpo duas vezes e com o
    sinal trocado. Quem compensou isso no modelo ou na animação precisa desfazer a compensação.

- **0.5.0** (2026-12-23, compatível com a 0.4.0): duas novidades no `GeoEntityRenderer`.
  - `look_for` escolhe modelo, textura e brilho de cada entidade (`Look`), para mobs com várias
    poses ou variantes;
  - `billboard(true)` deixa uma figura plana sempre de frente para quem olha. Chame
    `geckolib::frame(host)` no `render_frame_pre`.

- **0.4.0** (2026-12-05): migração para o Starling preview-2026.12.05 (`sunrise = 7a34d592…`).
  A 0.3.5 não compila na base nova; a 0.4.0 não roda na base antiga. Nenhuma função da
  biblioteca mudou: quem usa a RustGeckoLib só troca a cópia (ou a dependência) e o pin.
  - Attachments (`anim_trigger`, `armor`, estado do jogador): os codecs agora recebem
    `CodecContext`, e o de sincronização é `AttachmentSyncCodec` (base: `attachment-codecs-5085`).
  - Itens: `SpecialModelRenderer::extract_argument` recebe o `SpecialModelContext`
    (base: `special-model-extract-context`).
  - Estado do jogador: a velocidade vem de `EntityRef::delta_movement` (era `velocity`).
  - Mods que embutem a cópia (`src/geckolib/`) precisam também mudar os próprios attachments,
    renderizadores de item e leituras de velocidade, se tiverem.

- **0.3.5** (compatível com a 0.3.x; detalhes e exemplos na seção 26):
  - **correção:** em primeira pessoa, o giro e a escala da mão eram em volta da câmera (o item
    andava pela tela em vez de inclinar); agora são em volta do punho, com espelho para canhotos;
  - **otimização interna:** busca binária de keyframes, eixos constantes sem curva, cubos girados
    já no carregamento, Molang sem alocar nomes;
  - **novo (desempenho):** `Lod` (animar menos, esconder ossos, cortar camadas e entidades
    longe), `GeoBlockRenderer::static_geometry`, contadores `stats` e a opção "Mostrar
    desempenho";
  - **novo (jogador):** `only_bones`, `skip_bones`, `weight`, `set_weight`, `priority`,
    `current_animation`;
  - **novo (primeira pessoa):** `on_swing`, `on_swing_with`, `on_use_with`, `mirror_left_handed`,
    `query.swing_progress`, `query.is_use_held`;
  - **novo (partículas):** keyframes de partícula soltos sozinhos no localizador
    (`register_effect`, `auto_particles`, `emit`) e partículas animadas (`register_animated`);
  - tradução da opção nova em en_us, pt_br, es_es, es_mx e ru_ru.
- **0.3.1** (compatível com a 0.3.0; quem declarou `rustgeckolib = "^0.3"` recebe sozinho):
  - **correção:** eventos de keyframe no último quadro exato agora disparam (seção 19);
  - **correção:** o `sync` reaplicava até 8 animações disparadas antigas quando uma entidade
    entrava na visão de um cliente. Agora cada pedido leva o tempo de jogo, e só os recentes
    valem na primeira leitura (seção 25);
  - **novo:** `RawAnimation::then_play_once` e `AnimationState::play_once_anim`;
  - **novo:** estados do jogador para os controladores e o Molang: correr, pular, cair, montar,
    élitro, dormir, dano, item em uso, escudo, golpe... (`s.player()`, seção 14.5), com o
    attachment `<mod>:player_state` e o hook `player_arm_swing`;
  - **novo:** ossos `hat`, `jacket`, `right_sleeve`, `left_sleeve`, `right_pants`, `left_pants`
    no jogador;
  - **novo:** `AnimationState::entity_id`;
  - **documentação:** `then_play`/`play_anim` seguem o `loop` do JSON (antes, o README dizia
    "toca uma vez", o que estava errado);
  - `PLAYER_BONES` passou de 8 para 14 nomes (os 8 primeiros continuam nos mesmos índices).
- **0.3.0**:
  - armaduras animadas (`GeoArmorRenderer`), com a armadura dos jogadores sincronizada pelo
    servidor;
  - tipo de render (`RenderType::Solid`, `Cutout`, `Translucent`) com texturas dinâmicas;
  - texturas animadas com `.png.mcmeta` (`frametime`, `frames`, `interpolate`);
  - itens animados por cópia (`per_stack`, `assign_stack_id`);
  - documentação de como substituir o modelo de mobs do vanilla.
- **0.2.0**:
  - renderizador de bloco (`GeoBlockRenderer`) e de item (`GeoItemRenderer`);
  - textura, cor e visibilidade por osso (`bone_style`);
  - item ou bloco preso em osso (`at_bone`);
  - brilho automático (`auto_glow`);
  - sincronização de triggers pelo servidor (`sync`);
  - animação do jogador em terceira e primeira pessoa (`PlayerAnimator`);
  - licença MIT com os créditos do GeckoLib.
- **0.1.0**: núcleo (modelos, animações, controladores, easing, Molang, eventos) e
  `GeoEntityRenderer`.

---

## 21. Armaduras

O `GeoArmorRenderer` desenha uma armadura do Blockbench sobre jogadores (e mobs humanoides que
você pedir), seguindo o corpo do vanilla, com animações próprias.

### O modelo

No Blockbench, use o modelo *GeckoLib Armor* (*File → New → GeckoLib Animated Model →
Armor*). Ele traz os ossos que a biblioteca procura:

| Osso | Segue | Aparece quando o item está em |
|---|---|---|
| `armorHead` | cabeça | cabeça |
| `armorBody` | tronco | peito |
| `armorRightArm`, `armorLeftArm` | braços | peito |
| `armorRightLeg`, `armorLeftLeg` | pernas | pernas |
| `armorRightBoot`, `armorLeftBoot` | pernas | pés |

Ponha os cubos (e ossos filhos animados) dentro desses ossos. Os pivôs devem ficar onde o
modelo os cria (cabeça e corpo em `[0, 24, 0]`, braços em `[±5, 22, 0]`, pernas em
`[±1.9, 12, 0]`).

### A ligação

```rust
use crate::geckolib::{AnimationController, GeoArmorRenderer, register_armor};

// cliente, no register_entity_renderers (roda antes das camadas):
register_armor(
    GeoArmorRenderer::defaulted("meumod", "dragao")   // geo/armor, animations/armor, entity/armor
        .items(&["meumod:elmo_dragao", "meumod:peitoral_dragao", "meumod:calca_dragao", "meumod:botas_dragao"])
        .on_entity("minecraft:zombie")                // opcional: zumbis com essa armadura também
        .controller(AnimationController::new("brilho", 0, |s| s.loop_anim("animation.dragao.idle"))),
);
```

Os itens em si são itens de armadura comuns do Starling (com `equippable`). Não dê a eles um
modelo de equipamento do vanilla (`asset_id`), senão o vanilla desenha a armadura dele por baixo.

### Como a armadura chega aos clientes

Um cliente do Starling só lê o equipamento do próprio jogador. Por isso:

- o servidor, a cada 10 ticks, anota o que cada jogador veste no attachment `<mod>:armor`
  (`armor::server_tick`);
- para mobs, chame `geckolib::armor::sync_entity(host, id)` no servidor quando a armadura
  mudar (ao equipar, ao nascer);
- cada cliente lê o attachment e a camada desenha.

No núcleo copiado, ligue os hooks da seção 2.1 (`armor::register`, `server_tick` e
`register_entity_layers`). No mod-biblioteca, já está ligado.

---

## 22. Tipo de render e texturas animadas

### Texturas animadas

Ponha um `.png.mcmeta` ao lado do PNG, no formato do vanilla (o mesmo que o GeckoLib lê):

```json
{ "animation": { "frametime": 2, "interpolate": true, "frames": [0, 1, 2, { "index": 3, "time": 10 }] } }
```

O PNG é uma tira vertical de quadros do tamanho da textura do modelo. Com o atlas (o padrão), o
próprio Starling anima. Com um tipo de render, a biblioteca troca os quadros a cada tick
(e mistura com `interpolate`).

### Tipo de render

```rust
use crate::geckolib::RenderType;

GeoEntityRenderer::defaulted("meumod", "fantasma").render_type(RenderType::Translucent)
// também em GeoBlockRenderer, GeoItemRenderer e GeoArmorRenderer; para outro sprite:
geckolib::texture::set_render_type("meumod:entity/fantasma_aura", RenderType::Translucent);
```

| Tipo | Equivale a | Uso |
|---|---|---|
| (nenhum) | o atlas, recorte | o normal |
| `RenderType::Solid` | `entitySolid` | modelos opacos |
| `RenderType::Cutout` | `entityCutout` | recorte, com textura própria |
| `RenderType::Translucent` | `entityTranslucent` | vidro, fantasmas, gosma |

Como funciona: a biblioteca lê o PNG do pacote de recursos, decodifica (PNG de 8 bits por canal
ou com paleta, sem entrelaçamento), cria uma textura dinâmica do Starling e desenha os cubos com
ela. A textura fica pronta no primeiro tick do cliente; até lá, o modelo usa o atlas. Um F3+T
relê os PNG.

---

## 23. Substituir o modelo de um mob do vanilla

É o `GeoReplacedEntityRenderer` do GeckoLib. No Starling, um renderizador registrado para um
tipo do vanilla substitui o modelo e as camadas dele. Então basta o `register_entity` de sempre:

```rust
register_entity(event, "minecraft:creeper", GeoEntityRenderer::new(
    "meumod:geo/entity/creeper_novo.geo.json",
    "meumod:entity/creeper_novo",
)
.animations("meumod:animations/entity/creeper_novo.animation.json")
.controller(AnimationController::new("andar", 5, |s| {
    if s.is_moving() { s.loop_anim("animation.creeper.walk") } else { s.loop_anim("animation.creeper.idle") }
})));
```

A IA, o som e o comportamento continuam os do creeper; só o desenho muda. As camadas que mods
adicionam ao tipo (seção 21) continuam sendo desenhadas por cima.

---

## 24. Itens animados por cópia

Por padrão, todas as cópias de um item animam juntas. Para cada cópia animar sozinha (cada
jogador com a sua espada), como o `GeoItem` do GeckoLib:

```rust
// cliente
let espada = register_item(event, GeoItemRenderer::new("meumod:espada", include_str!("..."), "meumod:item/espada")
    .per_stack()
    .controller(AnimationController::triggers_only("golpe", 0)
        .triggerable("girar", RawAnimation::play("animation.espada.girar"))));

// servidor, no inventory_tick do item: dá um id à cópia (uma vez só)
fn inventory_tick(&self, host: &mut dyn ServerHost, event: &mut InventoryTickEvent<'_>) {
    geckolib::assign_stack_id(host, &event.place);
}
```

O id fica no `minecraft:custom_data` da pilha, na chave `rustgeckolib_id`. Dispare numa cópia
com `espada.trigger_stack(id, Some("golpe"), "girar")`; `espada.trigger(...)` dispara em todas.

---

## 25. Revisão de bugs (0.3.1)

Uma revisão do código comparando com o GeckoLib 4.9.6 do Java, feita depois que um mod de armas
(Scorched Guns) teve uma recarga em loop infinito. O que foi olhado e o que se achou:

### O caso que motivou a revisão

A recarga em loop **não era bug da biblioteca.** Duas coisas se juntaram no mod:

1. o mod tocava a recarga com `then_play`, e o JSON dela tinha `"loop": true`. Como no Java
   (`thenPlay` = `LoopType.DEFAULT`), a animação repetia para sempre. A biblioteca estava fiel,
   mas o README dizia que `play_anim` "toca uma vez", o que induzia ao erro. A documentação foi
   corrigida, e `then_play_once`/`play_once_anim` foram criados;
2. o mod esperava um evento de keyframe no último quadro para terminar a recarga. O GeckoLib do
   Java também perde esse evento. A biblioteca agora o dispara (um desvio do Java, documentado na
   seção 19).

### Bugs achados e corrigidos

| Onde | Problema | Correção |
|---|---|---|
| `controller.rs` | evento no último quadro exato (ou pulado num quadro lento) nunca disparava (igual ao Java) | dispara antes de recomeçar/acabar |
| `sync.rs` | uma entidade desenhada um quadro antes de o attachment chegar ao cliente fazia ele reaplicar os pedidos antigos guardados (até 8) | os pedidos levam o tempo de jogo; na primeira leitura só valem os de até 10 ticks |
| README, seção 6 | `play_anim` descrito como "toca uma vez e para" | descrição certa e `play_once_anim` |

### Conferido e igual ao Java

- curvas de easing (`EasingType`), incluindo `catmullrom`, `step` e as com argumento;
- localização do keyframe no tempo (`getCurrentKeyFrameLocation`);
- conversão das rotações: o Java converte constantes ao carregar e expressões ao amostrar; aqui
  é na amostragem para as duas, com o mesmo resultado;
- `loop` do JSON (`LoopType.fromJson`): `true`, `"loop"`, `"true"`, `"hold_on_last_frame"`; o resto
  toca uma vez;
- máquina de estados do controlador (`process`, `adjustTick`, transições, fila de
  `RawAnimation`, triggers);
- eventos adiantados pela transição (`adjustedTick + transitionLength`), como no Java;
- Molang: precedência, `??`, ternário sem `:` (vale 0), divisão por zero devolve o numerador
  (como o GeckoLib).

### Diferenças conhecidas, deixadas como estão

- curva `step` exatamente na fronteira de um degrau: o Java usa uma busca binária que, no
  instante exato `t` igual ao fim de um degrau, pode cair no degrau anterior. Aqui cai no
  seguinte. Só afeta aquele instante;
- `^` (potência) agrupa da esquerda para a direita (`2 ^ 3 ^ 2` = 64), e `-2 ^ 2` = 4.
  Evite contar com a ordem: use parênteses.

### Limites do Starling (não são bugs)

- a capa do jogador não pode ser animada (o Starling a desenha fora do modelo editável);
- de outro jogador, o cliente não sabe item em uso, escudo ou golpe: vêm do servidor pelo
  attachment `player_state` (seção 14.5), com o atraso da rede;
- `is_on_ground` de outro jogador é a cópia do cliente, não a do servidor.

### Ainda não testado em jogo

O que entrou na 0.3.1 (estados do jogador, ossos das camadas da skin, o tempo no `sync`) passou
pela compilação, mas ainda não foi visto rodando no jogo.

---

## 26. Novidades da 0.3.5

A 0.3.5 é compatível com a 0.3.x: nada foi removido nem mudou de nome, e quem declarou
`rustgeckolib = "^0.3"` recebe sozinho. Tudo abaixo é opcional; um mod que não usa nada novo
continua igual, só mais leve (26.2).

### 26.1 Correção: a mão em primeira pessoa girava em volta do olho

**Confirmado no código do Starling.** O `HandRender` (`translation`, `rotation`, `scale`) é
aplicado no espaço da **câmera**, antes da pose do vanilla (`hand_pose_matrix`). Até a 0.3.1, a
biblioteca somava ali o giro da animação, então o item girava em volta do olho do jogador. Um
giro de 30° movia o punho quase meio bloco na tela em vez de inclinar o item. Um giro grande
jogava o item para fora da tela.

Na 0.3.5 o giro e a escala de `main_hand`/`off_hand` acontecem **em volta do punho**: o mesmo
ponto onde o vanilla segura o item, ou onde põe o braço vazio. A biblioteca soma à translação a
diferença `pivô − R·S·pivô`. O teste `hand::erro_da_031_confirmado` mostra o erro antigo, e
`gira_em_volta_do_punho` mostra a correção.

O que muda para quem já tinha animações de primeira pessoa:

- **posição** (`position`): igual, em pixels, x para a direita, y para cima, z para trás;
- **rotação** (`rotation`): agora inclina o item no punho. Se você tinha aumentado os ângulos
  para compensar o erro, diminua;
- **canhotos:** a animação de `main_hand` é feita para a mão direita, e a de `off_hand` para a
  esquerda. Quando o jogador joga com a mão principal esquerda, a biblioteca espelha a animação:
  x, giro (y) e rolagem (z) trocam de sinal. Para desligar, use `.mirror_left_handed(false)`;
- **troca de item:** o pivô desce junto com a mão na animação de troca de item do vanilla.

Para quem desenha a mão por conta própria, há as funções em `geckolib::hand`:

```rust
use geckolib::hand;

// girar o item 40° para trás em volta do punho, na mão direita
let (t, r, s) = hand::around_pivot(hand::ITEM_PIVOT, [0.0; 3], [40.0, 0.0, 0.0], 1.0);
render.translation = [render.translation[0] + t[0], render.translation[1] + t[1], render.translation[2] + t[2]];
render.rotation = [render.rotation[0] + r[0], render.rotation[1] + r[1], render.rotation[2] + r[2]];
render.scale *= s;
```

`ITEM_PIVOT` e `ARM_PIVOT` são da mão direita. Na esquerda, troque o sinal de x.
`hand::mirror(pos, rot)` espelha uma pose.

### 26.2 Otimizações internas (automáticas)

Estas mudanças não mudam o resultado. Cada uma foi conferida por teste contra o caminho antigo.

| Onde | O que mudou | Ganho |
|---|---|---|
| `animation.rs` | o keyframe da vez é achado por busca binária (antes, varria a lista toda) | animações longas, com muitos keyframes |
| `animation.rs` / `controller.rs` | um eixo com todos os keyframes iguais e constantes vira um número só, sem curva nem Molang | ossos parados dentro de uma animação |
| `geo.rs` / `render.rs` / `item.rs` | cubos com `rotation` no `.geo.json` já saem do carregamento com os cantos girados; o desenho não gira cada cubo a cada quadro | modelos com muitos cubos inclinados |
| `molang.rs` | nomes de variável já normalizados (`query.x`, `variable.y`) não alocam texto novo a cada leitura | controladores com muito Molang |

Os testes ficam no próprio código: `busca_rapida_igual_a_linear`, `cubo_pre_girado_igual_a_pilha`
e `normalizado_igual`.

Um caso muda, de propósito. Num instante antes do começo da animação (tempo negativo), um eixo
constante devolvia `NaN` por causa de uma divisão por zero. Esse `NaN` podia sumir com o osso.
Agora devolve a constante.

### 26.3 Desempenho: nível de detalhe (`Lod`)

Uma entidade longe pode custar menos. Todos os ajustes são opcionais:

```rust
use geckolib::{GeoEntityRenderer, Lod};

geckolib::register_entity(event, golem_type, GeoEntityRenderer::defaulted("mymod", "golem")
    .lod(Lod::new()
        .animate_every(24.0, 2)                    // além de 24 blocos: anima 1 quadro em 2
        .animate_every(48.0, 4)                    // além de 48: 1 em 4
        .hide_bones(32.0, &["dedos", "enfeites"])  // além de 32: some com esses ossos (e filhos)
        .layers_until(40.0)                        // camadas (brilho etc.) só até 40 blocos
        .max_distance(96.0)));                     // além de 96: nem desenha
```

- `animate_every(alem_de, quadros)`: nos quadros pulados a pose anterior é reaproveitada. Os
  eventos de keyframe **não se perdem**: a próxima atualização dispara os que ficaram no meio.
  Pode chamar várias vezes, uma por faixa de distância.
- `hide_bones(alem_de, ossos)`: para detalhes pequenos que não se veem de longe.
- `layers_until(blocos)`: as camadas extras (`layer`, `glow_layer`, `auto_glow`) param de ser
  desenhadas além dessa distância.
- `max_distance(blocos)`: além dela, a entidade não é desenhada nem animada. Quando volta, a
  animação continua de onde parou.

Para renderizadores próprios (`draw_model`), o `Lod` também serve sozinho:
`lod.culls(d)`, `lod.update_interval(d)`, `lod.draws_layers(d)` e `lod.apply(modelo, &mut pose, d)`.

**Blocos que não se mexem:** `GeoBlockRenderer::static_geometry(true)` pede ao Starling para
guardar o desenho do bloco (`BlockEntityDrawContext::keep`). Ele só redesenha quando o estado do
bloco, a luz ou os pacotes de recursos mudam. Use **só** em blocos sem animação: uma animação
parada no primeiro quadro é o sinal de que a opção foi ligada num bloco animado.

```rust
GeoBlockRenderer::defaulted("mymod", "estatua").static_geometry(true)
```

### 26.4 Desempenho: medir (`stats`)

A biblioteca conta o que desenhou e animou no último segundo. Cada modelo desenhado custa um
incremento atômico, nada por face.

```rust
let s = geckolib::stats::snapshot();   // geckolib::Stats
if s.animation_ms > 4.0 {
    // animações custando mais de 4 ms por segundo: hora de um Lod
}
let linha = geckolib::stats::summary(); // uma linha pronta para log ou HUD
```

| Campo | O que é (por segundo) |
|---|---|
| `models` | modelos desenhados (entidade, bloco, camada, armadura...) |
| `quads` | faces enviadas ao Starling |
| `animation_updates` | atualizações de animação |
| `lod_skipped_updates` | atualizações puladas pelo `Lod` |
| `lod_culled` | entidades não desenhadas pela `max_distance` |
| `particles` | partículas de keyframe soltas |
| `animation_ms` | milissegundos gastos animando |

No mod-biblioteca, a opção **"Mostrar desempenho"** (Config do mod) mostra esses números no canto
da tela. Ela vem desligada. Use para medir no próprio celular, antes e depois de um ajuste.

### 26.5 Jogador: mais controle sobre o corpo

```rust
use geckolib::{PlayerAnimator, register_player};

let braços = register_player(PlayerAnimator::new("mymod:player/combate")
    .controller(AnimationController::triggers_only("golpes", 2)
        .triggerable("corte", RawAnimation::begin().then_play_once("animation.player.corte")))
    .only_bones(&["right_arm", "left_arm", "body", "main_hand"]) // as pernas continuam andando
    .weight(0.8)                                                 // 80% animação, 20% vanilla
    .priority(10));                                              // aplicado depois dos de prioridade menor
```

| Método | Para quê |
|---|---|
| `only_bones(&[...])` | só esses ossos são mexidos; os outros seguem o vanilla (andar, olhar) |
| `skip_bones(&[...])` | esses nunca são mexidos (ex.: `&["head"]` deixa a cabeça seguir o olhar) |
| `weight(0..1)` | quanto a animação manda; 0,5 mistura meio a meio com o vanilla |
| `set_weight(entidade, 0..1)` | peso só de um jogador, por cima do anterior (ex.: sumir com uma emote aos poucos) |
| `priority(n)` | com vários animadores (de mods diferentes), o de número maior é aplicado depois e vence no `Blend::Replace`; empate = ordem de registro |
| `current_animation(entidade, controlador)` | qual animação está tocando agora |

A máscara e o peso valem para o corpo, as camadas da skin e as mãos em primeira pessoa.

### 26.6 Primeira pessoa: golpe e uso disparados pelo cliente

O jeito do mod Punchy: o próprio cliente percebe o golpe pelo balanço do braço e dispara a
animação na hora, sem esperar o servidor.

```rust
// no Hooks::register: as chaves dos itens são resolvidas uma vez, aqui
let machado = registrar.item_key("minecraft:iron_axe");
let picareta = registrar.item_key("minecraft:iron_pickaxe");
let pao = registrar.item_key("minecraft:bread");

let maos = register_player(PlayerAnimator::new("mymod:player/ferramentas")
    .controller(AnimationController::triggers_only("acao", 0)
        .triggerable("chop", RawAnimation::begin().then_play_once("animation.player.chop"))
        .triggerable("mine", RawAnimation::begin().then_play_once("animation.player.mine"))
        .triggerable("eat", RawAnimation::begin().then_play_once("animation.player.eat")))
    // a cada golpe: escolhe pelo item na mão principal
    .on_swing_with("acao", move |item| {
        let k = item?.item();                  // mão vazia: nada (fica o vanilla)
        if k == machado { Some("chop".into()) }
        else if k == picareta { Some("mine".into()) }
        else { None }
    })
    // ao apertar o botão de usar e, segurando, de novo a cada 16 ticks
    .on_use_with("acao", 16, move |item| {
        item.filter(|s| s.item() == pao).map(|_| "eat".to_string())
    }));
```

- `on_swing(controlador, animação)`: a mesma animação em todo golpe;
  `on_swing_with(controlador, |item| ...)` escolhe pelo item. Devolver `None` deixa o vanilla.
- `on_use_with(controlador, a_cada_ticks, |item| ...)`: dispara ao apertar o botão de usar e,
  com `a_cada_ticks > 0`, repete enquanto ele fica apertado. Com `0`, dispara só ao apertar.
- O nome devolvido é o de um `triggerable` do controlador.
- Valem **só para o jogador local**. O golpe é detectado no desenho da mão, então só em
  primeira pessoa. Para a terceira pessoa e para os outros jogadores, use os estados que vêm do
  servidor (`s.player()`, `query.is_swinging`, seção 14.5).

Duas variáveis Molang novas, só do jogador local:

| Variável | Valor |
|---|---|
| `query.swing_progress` | o balanço do braço agora, de 0 a 1 (o mesmo que o vanilla usa) |
| `query.is_use_held` | 1 com o botão de usar apertado, mesmo sem item para usar |

`query.is_using_item` continua o de antes: o uso de verdade do item (comer, puxar o arco),
vindo do servidor.

Um exemplo de animação de mão em primeira pessoa, `assets/mymod/animations/player/ferramentas.animation.json`:

```json
{
  "format_version": "1.8.0",
  "animations": {
    "animation.player.chop": {
      "animation_length": 0.35,
      "bones": {
        "main_hand": {
          "rotation": {
            "0.0":  [0, 0, 0],
            "0.1":  { "post": [-50, 0, 10], "lerp_mode": "catmullrom" },
            "0.2":  [35, 0, -5],
            "0.35": [0, 0, 0]
          },
          "position": { "0.0": [0, 0, 0], "0.2": [0, -1.5, -1], "0.35": [0, 0, 0] }
        }
      }
    }
  }
}
```

Rotação positiva em x inclina a ponta do item para trás, em direção ao jogador. A posição é em
pixels (16 = 1 bloco).

### 26.7 Partículas de animação

Duas partes, que funcionam juntas ou separadas.

**1. Keyframes de partícula soltos sozinhos.** No Blockbench, o canal *Particle* grava um
efeito e um localizador. Até a 0.3.4, isso só chegava ao `on_keyframe`. Agora basta ligar o nome
do efeito a uma partícula:

```rust
use geckolib::particles::{self, ParticleEffect};
use mod_api::ParticleOptions;

// no Hooks::register: a chave da partícula é resolvida uma vez, aqui
let poof = registrar.particle_key("minecraft:poof");
particles::register_effect("mymod:poeira",
    ParticleEffect::new(ParticleOptions::simple(poof))
        .count(4)                          // por disparo (no máximo 256)
        .spread([0.2, 0.05, 0.2])          // ± blocos em cada eixo
        .velocity([0.0, 0.02, 0.0])        // blocos por tick
        .velocity_spread([0.03, 0.0, 0.03]));
```

No keyframe, o efeito pode vir como `poeira` (ganha o namespace do modelo) ou `mymod:poeira`.

| Quem anima | Onde a partícula sai |
|---|---|
| entidade (`GeoEntityRenderer`) | no localizador do keyframe (ou no pivô do osso com esse nome), com a pose animada, o giro do corpo e a escala; sem localizador, na posição da entidade |
| bloco (`GeoBlockRenderer`) | no localizador, girado pelo `facing` horizontal; sem localizador (ou com `facing` `up`/`down`), no centro do bloco |
| jogador (`PlayerAnimator`) | na posição do jogador, à altura do peito (o jogador não tem modelo `.geo`) |
| item | não solta (o item não tem posição no mundo) |

Para desligar numa entidade: `.auto_particles(false)`. Fora das animações:
`particles::emit("mymod:poeira", [x, y, z])`. Para um modelo desenhado por conta própria:
`particles::locator_point(modelo, pose, "nome")` dá o ponto no espaço do modelo, e
`particles::to_world(ponto, escala, giro_y, origem)` o leva ao mundo.

Limites: o ponto não segue o tombo da morte nem a pose de dormir. Cada tick solta no máximo 512
pedidos. Tudo roda no cliente, então cada jogador vê as próprias partículas, como no vanilla.

**2. Partículas animadas.** Um tipo de partícula próprio cujo tamanho, cor, giro e quadro do
sprite mudam ao longo da vida, sem escrever um `ParticleProvider`:

```rust
use geckolib::particles::{self, ParticleAnimation, ParticleEffect, SpriteMode};
use geckolib::Easing;

// Hooks::register (os dois lados: o tipo é um registro do jogo)
let faisca = particles::register_animated(registrar, "mymod:faisca",
    ParticleAnimation::new()
        .lifetime(10, 16)                                   // ticks, sorteado
        .size(0.12, 0.0)                                    // meia largura: começo, fim
        .size_easing(Easing::from_name("easeInQuad"))
        .colors(&[(0.0, [1.0, 0.9, 0.4, 1.0]),             // (momento da vida, RGBA)
                  (0.6, [1.0, 0.4, 0.1, 1.0]),
                  (1.0, [0.6, 0.1, 0.0, 0.0])])
        .gravity(0.4)
        .friction(0.92)
        .spin(-12.0, 12.0)                                  // graus por tick, sorteado
        .sprite(SpriteMode::Age));                          // Age | Loop{..} | Random | Fixed(n)

// e um efeito de keyframe que usa esse tipo
particles::register_effect("mymod:faisca",
    ParticleEffect::new(faisca.options(())).count(6).velocity_spread([0.08; 3]));
```

A textura fica em `assets/mymod/particles/faisca.json`, a lista de sprites como no vanilla:

```json
{ "textures": ["mymod:faisca_0", "mymod:faisca_1", "mymod:faisca_2"] }
```

e as imagens ficam em `assets/mymod/textures/particle/faisca_0.png`... (no máximo 512 px).

| `SpriteMode` | Quadro do sprite |
|---|---|
| `Age` | do primeiro ao último ao longo da vida (o vanilla) |
| `Loop { ticks_per_frame }` | em laço, um quadro a cada tantos ticks |
| `Random` | um quadro sorteado ao nascer |
| `Fixed(n)` | sempre o quadro `n` |

O mod-biblioteca liga os tipos ao desenho sozinho, pelo hook `register_particle_providers`. Numa
**cópia do núcleo** (sem depender do mod-biblioteca), chame você:

```rust
fn register_particle_providers(&self, _: &RegistrationContext, event: &mut RegisterParticleProvidersEvent<'_>) {
    geckolib::particles::register_providers(event);
}
```

O `geckolib::client_tick(host)` também precisa rodar todo tick, como antes: ele solta as
partículas pendentes.

O formato `.particle.json` do Bedrock/Snowstorm (emissores com curvas e Molang) **não** é lido.
Os efeitos são montados em Rust, como acima.

### 26.8 Para quem copiou o núcleo (`src/geckolib/`)

Para atualizar, substitua a pasta inteira. As ligações novas são:

- `client_tick` (já existia) agora também lê o botão de usar, solta partículas e fecha o
  segundo do `stats`. Não precisa de nada novo;
- `register_particle_providers` → `geckolib::particles::register_providers(event)`, só se usar
  `register_animated`.

---

## 27. Novidades da 0.6.0

### 27.1 Só as faces que aparecem

Automático, sem nada a chamar. A biblioteca lê o PNG de cada camada e pula as faces sem nenhum pixel visível. No
dragão que motivou a mudança, a camada dos olhos passou de 624 faces para 4. PNG animado (`.mcmeta`), entrelaçado ou
ilegível é desenhado inteiro, como antes; e a pele também, se o renderizador usa `bone_style` ou `at_bone`.

### 27.2 Animação disparada só em alguns ossos

```rust
.controller(AnimationController::triggers_only("corpo", 8).fade_out(8)
    .triggerable("voar", RawAnimation::looping("animation.dragao.fly")))
.controller(AnimationController::triggers_only("sopro", 8)
    .only_bones(&["pescoco"])      // ele e os filhos
    .fade_out(8)                   // volta aos poucos ao que os de baixo tocam
    .triggerable("soprar", RawAnimation::looping("animation.dragao.breath")))
```

Os dois tocam juntos. `sync::stop_animation(host, alvo, "soprar")` para só o sopro; `sync::stop(host, alvo, None)`, todos.

### 27.3 Quem chega depois

Uma disparada que repete (`looping`) ou segura o último quadro continua valendo até ser parada, e agora aparece também
para quem entra no mundo ou chega perto depois. As que tocam uma vez continuam só para quem estava lá.

### 27.4 Olhar, cauda e inclinação

```rust
.aim(Aim::new(&["pescoco1", "pescoco2", "cabeca"]).limits(70.0, 40.0))
.trail(Trail::new(&["cauda1", "cauda2", "cauda3"]).delay(8.0).max_angle(70.0))
.lean(Lean::new("corpo").roll(25.0).pitch(25.0).during(&["animation.dragao.fly"]))
```

Somam à pose da animação e dão o mesmo resultado em qualquer FPS. `aim` divide o giro entre os ossos; use-o no lugar de
`head_bone`, que troca a rotação de um osso só.

### 27.5 Distância

```rust
.lod(Lod::new()
    .by_scale()                    // um mob 4 vezes maior guarda os detalhes 4 vezes mais longe
    .animate_every(24.0, 2)
    .smooth())                     // anda aos poucos entre um quadro calculado e o seguinte
```

### 27.6 Luz por parte do corpo

`.part_light(true)`: cada face recebe a luz de onde está. Serve para modelos de vários blocos, em que a luz dos pés não
vale para o corpo todo. Custa uma leitura de luz por face; as faces que brilham não mudam.

### 27.7 Camadas por aparência e recortadas

`Look` tem `layers`, uma lista de `Layer` que só vale para aquela aparência (manchas, olhos fechados). Com
`region: Some([u0, v0, u1, v1])`, de 0 a 16, o PNG da camada é só aquele pedaço da textura do modelo, e as faces fora
dele não são desenhadas. Nos dragões que motivaram a mudança, as texturas caíram de cerca de 108 MB para 39 MB na
memória.

### 27.8 Correção das armaduras (0.6.1)

- A armadura acompanha o corpo do jogador: tamanho (o jogo encolhe o corpo para 93,75% e não aplica isso à camada),
  nadar, planar, dormir, cair morto e o giro do tridente. Planando, falta a inclinação lateral nas curvas.
- A textura precisa estar em `assets/<mod>/textures/entity/` (sprite `mymod:entity/armor/nome`). Fora dali o jogo não a
  carrega e a armadura fica invisível; a biblioteca agora avisa no registro (log).
