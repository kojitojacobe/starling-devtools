//! Métodos de mundo e blocos (procurar, contar, bioma, estrutura, borda, fluidos, raios).
//! Copiado para o mod como `src/sm_mundo.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::ops::ControlFlow;

use mod_api::{BlockState, BlockUpdateFlags, Compound, EntityRef, Host, Identifier, JavaString, LevelRef, ServerHost, Tag};

use crate::sm_rt::{block_at, bloco, finite, matches_kind, pilha_na_mao, pt, v_len, v_sub, Ent, Pt, V3};

/// Máximo de blocos numa chamada que percorre uma área (o mesmo do comando /fill).
const LIMITE: i64 = 32768;

fn mundo(h: &dyn Host, e: Ent) -> Option<LevelRef> {
    e.and_then(|e| e.level(h))
}

/// O mundo da entidade e o bloco do ponto.
fn lugar(h: &dyn Host, e: Ent, p: Pt) -> Option<(LevelRef, [i32; 3])> {
    Some((mundo(h, e)?, bloco(pt(h, p)?)))
}

fn centro(b: [i32; 3]) -> V3 {
    [f64::from(b[0]) + 0.5, f64::from(b[1]) + 0.5, f64::from(b[2]) + 0.5]
}

fn avisar() -> BlockUpdateFlags {
    BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS
}

/// "minecraft:oak_log[axis=y]" -> "minecraft:oak_log".
fn so_id(estado: &str) -> &str {
    estado.split('[').next().unwrap_or("")
}

/// Os cantos da área em ordem, ou nada quando ela passa do limite.
fn area(a: [i32; 3], b: [i32; 3]) -> Option<([i32; 3], [i32; 3])> {
    let min = [a[0].min(b[0]), a[1].min(b[1]), a[2].min(b[2])];
    let max = [a[0].max(b[0]), a[1].max(b[1]), a[2].max(b[2])];
    let lado = |i: usize| i64::from(max[i]) - i64::from(min[i]) + 1;
    let total = lado(0).checked_mul(lado(1))?.checked_mul(lado(2))?;
    (total <= LIMITE).then_some((min, max))
}

fn percorrer((min, max): ([i32; 3], [i32; 3]), mut ver: impl FnMut([i32; 3])) {
    for y in min[1]..=max[1] {
        for z in min[2]..=max[2] {
            for x in min[0]..=max[0] {
                ver([x, y, z]);
            }
        }
    }
}

// ---- mundo

pub fn surface_y(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let Some((level, b)) = lugar(h, e, p) else { return 0.0 };
    let mut y = 0;
    let _ = level.visit_surface_heights(h, &[(b[0], b[2])], mod_api::Heightmap::MotionBlocking, &mut |_, alto| {
        y = alto.unwrap_or(0);
        ControlFlow::Break(())
    });
    f64::from(y)
}

pub fn min_y(h: &dyn Host, e: Ent) -> f64 {
    mundo(h, e).and_then(|l| l.height(h)).map_or(0.0, |(min, _)| f64::from(min))
}

pub fn max_y(h: &dyn Host, e: Ent) -> f64 {
    mundo(h, e).and_then(|l| l.height(h)).map_or(0.0, |(min, alto)| f64::from(min + alto - 1))
}

/// Texto, porque a semente não cabe inteira num número do script.
pub fn seed(h: &dyn Host, e: Ent) -> String {
    mundo(h, e).and_then(|l| l.seed(h)).map(|s| s.to_string()).unwrap_or_default()
}

pub fn is_loaded(h: &dyn Host, e: Ent, p: Pt) -> bool {
    lugar(h, e, p).is_some_and(|(l, b)| l.is_loaded(h, b))
}

pub fn is_village(h: &dyn Host, e: Ent, p: Pt) -> bool {
    lugar(h, e, p).is_some_and(|(l, b)| l.is_village(h, b).unwrap_or(false))
}

pub fn local_difficulty(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    lugar(h, e, p).and_then(|(l, b)| l.local_difficulty(h, b)).map_or(0.0, |d| f64::from(d.effective))
}

pub fn rain_level(h: &dyn Host, e: Ent) -> f64 {
    mundo(h, e).and_then(|l| l.weather(h)).map_or(0.0, |(chuva, _)| f64::from(chuva))
}

pub fn world_spawn(h: &dyn Host, e: Ent) -> V3 {
    mundo(h, e).and_then(|l| l.respawn_data(h)).map_or([0.0; 3], |d| {
        let b = d.position.pos();
        [f64::from(b.x) + 0.5, f64::from(b.y), f64::from(b.z) + 0.5]
    })
}

pub fn set_world_spawn(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    lugar(&*h, e, p).is_some_and(|(l, b)| l.set_respawn_data(h, b, 0.0, 0.0))
}

// ---- biomas e estruturas

/// Procura no gerador do mundo, como o /locate biome. Sem resultado: vec(0, 0, 0).
pub fn find_biome(h: &dyn Host, e: Ent, bioma: &str, raio: f64) -> V3 {
    let Some((l, b)) = e.and_then(|x| lugar(h, e, Pt::E(Some(x)))) else { return [0.0; 3] };
    let busca = mod_api::BiomeSearch::new(b, raio.clamp(0.0, 6400.0) as i32, 32, 64);
    l.find_closest_biome(h, bioma, busca).map_or([0.0; 3], |r| centro(r.position))
}

/// Procura no gerador do mundo, como o /locate structure. Sem resultado: vec(0, 0, 0).
pub fn find_structure(h: &dyn Host, e: Ent, estrutura: &str, raio: f64) -> V3 {
    let Some((l, b)) = e.and_then(|x| lugar(h, e, Pt::E(Some(x)))) else { return [0.0; 3] };
    let busca = mod_api::StructureSearch::new(b, raio.clamp(0.0, 100.0) as i32);
    l.find_nearest_structure(h, estrutura, busca).map_or([0.0; 3], |r| centro(r.position))
}

pub fn in_structure(h: &dyn Host, e: Ent, p: Pt, estrutura: &str) -> bool {
    lugar(h, e, p).and_then(|(l, b)| l.structures_at(h, b, estrutura)).is_some_and(|v| !v.is_empty())
}

pub fn biome_temperature(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, p) else { return 0.0 };
    let Some(bioma) = l.biome_at(h, b) else { return 0.0 };
    l.biome_properties(h, &bioma).map_or(0.0, |c| f64::from(c.temperature))
}

pub fn biome_has_tag(h: &dyn Host, e: Ent, p: Pt, tag: &str) -> bool {
    let Some((l, b)) = lugar(h, e, p) else { return false };
    let Some(bioma) = l.biome_at(h, b) else { return false };
    l.biome_in_tag(h, &bioma, tag.trim_start_matches('#')).unwrap_or(false)
}

pub fn set_biome(h: &mut dyn ServerHost, e: Ent, p: Pt, bioma: &str) -> bool {
    lugar(&*h, e, p).is_some_and(|(l, b)| l.set_biome(h, b, bioma))
}

pub fn place_feature(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) -> bool {
    lugar(&*h, e, p).is_some_and(|(l, b)| l.place_feature(h, id, b).unwrap_or(false))
}

pub fn place_structure(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    let fonte = mod_api::StructureTemplateSource::id(id);
    l.place_template(h, &fonte, b, b, mod_api::StructureRotation::None, mod_api::StructureMirror::None).is_ok()
}

// ---- borda do mundo

fn borda(h: &dyn Host, e: Ent) -> Option<[f64; 4]> {
    mundo(h, e).and_then(|l| l.world_border(h))
}

pub fn border_size(h: &dyn Host, e: Ent) -> f64 {
    borda(h, e).map_or(0.0, |b| b[2] - b[0])
}

pub fn border_center(h: &dyn Host, e: Ent) -> V3 {
    borda(h, e).map_or([0.0; 3], |b| [(b[0] + b[2]) / 2.0, 0.0, (b[1] + b[3]) / 2.0])
}

pub fn inside_border(h: &dyn Host, e: Ent, p: Pt) -> bool {
    match (borda(h, e), pt(h, p)) {
        (Some(b), Some(v)) => v[0] >= b[0] && v[2] >= b[1] && v[0] < b[2] && v[2] < b[3],
        _ => false,
    }
}

pub fn set_border_size(h: &mut dyn ServerHost, e: Ent, tamanho: f64, segundos: f64) -> bool {
    let Some(l) = mundo(&*h, e) else { return false };
    let ticks = (segundos.clamp(0.0, 1.0e7) * 20.0) as i64;
    tamanho >= 1.0 && l.set_world_border_size(h, tamanho.min(59_999_968.0), ticks)
}

pub fn set_border_center(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    match (mundo(&*h, e), pt(&*h, p)) {
        (Some(l), Some(v)) => l.set_world_border_center(h, [v[0], v[2]]),
        _ => false,
    }
}

pub fn set_border_damage(h: &mut dyn ServerHost, e: Ent, dano: f64, folga: f64) -> bool {
    let Some(l) = mundo(&*h, e) else { return false };
    dano >= 0.0 && folga >= 0.0 && l.set_world_border_damage(h, dano, folga)
}

// ---- um bloco

pub fn bone_meal(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    lugar(&*h, e, p).is_some_and(|(l, b)| l.bone_meal(h, b))
}

pub fn block_has_tag(h: &dyn Host, e: Ent, p: Pt, tag: &str) -> bool {
    let Some(estado) = lugar(h, e, p).and_then(|(l, b)| l.block_state(h, b)) else { return false };
    let Ok(id) = Identifier::parse(tag.trim_start_matches('#')) else { return false };
    h.tags().key(&id).and_then(|t| h.tags().block_in_tag(estado.block(), t.typed())).unwrap_or(false)
}

/// Solta o que o bloco daria com o item da mão, sem quebrar o bloco.
pub fn drop_block_loot(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    let ferramenta = pilha_na_mao(&*h, e, "main");
    l.drop_resources(h, b, ferramenta.as_ref(), e, false).is_ok()
}

/// O estado inteiro: "minecraft:oak_door[facing=east,half=lower,...]".
pub fn block_state(h: &dyn Host, e: Ent, p: Pt) -> String {
    let estado = lugar(h, e, p).and_then(|(l, b)| l.block_state(h, b));
    estado.and_then(|s| h.block_state_string(s)).map(|s| s.to_string()).unwrap_or_default()
}

pub fn is_sturdy(h: &dyn Host, e: Ent, p: Pt) -> bool {
    lugar(h, e, p)
        .and_then(|(l, b)| l.block_face_sturdy(h, b, mod_api::BlockFace::Up, mod_api::SupportType::Full))
        .unwrap_or(false)
}

/// Põe o bloco inteiro: porta com as duas metades, cama com a cabeceira, cerca ligada nas vizinhas.
pub fn place_block(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) -> bool {
    let (Some((l, b)), Some(estado)) = (lugar(&*h, e, p), h.block_state_id(id)) else { return false };
    l.place_block(h, b, estado, true).unwrap_or(false)
}

pub fn copy_block(h: &mut dyn ServerHost, e: Ent, de: Pt, para: Pt) -> bool {
    let (Some((l, a)), Some((_, b))) = (lugar(&*h, e, de), lugar(&*h, e, para)) else { return false };
    let Some(estado) = l.block_state(&*h, a) else { return false };
    l.set_block(h, b, estado, avisar()).unwrap_or(false)
}

pub fn random_tick_block(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    lugar(&*h, e, p).is_some_and(|(l, b)| l.block_random_tick(h, b))
}

pub fn schedule_tick(h: &mut dyn ServerHost, e: Ent, p: Pt, ticks: f64) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    let Some(estado) = l.block_state(&*h, b) else { return false };
    l.schedule_block_tick(h, b, estado.block(), ticks.clamp(1.0, 1.0e6) as i32, Default::default()).unwrap_or(false)
}

pub fn block_break_effect(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    l.block_state(&*h, b).is_some_and(|estado| l.block_break_effect(h, b, estado))
}

/// Rachadura de 1 a 10; 0 tira. O número de quem racha é fixo por bloco, então cada bloco tem a sua.
pub fn crack_block(h: &mut dyn ServerHost, e: Ent, p: Pt, fase: f64) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    let mistura = b[0].wrapping_mul(73_856_093) ^ b[1].wrapping_mul(19_349_663) ^ b[2].wrapping_mul(83_492_791);
    let quem = -1 - (mistura & 0x3fff_ffff);
    l.set_break_progress(h, quem, b, fase.clamp(0.0, 10.0) as i32 - 1)
}

// ---- áreas

pub fn count_blocks(h: &dyn Host, e: Ent, a: Pt, b: Pt, id: &str) -> f64 {
    let (Some((l, a)), Some((_, b))) = (lugar(h, e, a), lugar(h, e, b)) else { return 0.0 };
    let (Some(cantos), Some(alvo)) = (area(a, b), h.block_state_id(so_id(id))) else { return 0.0 };
    let mut n = 0u32;
    percorrer(cantos, |q| n += u32::from(l.block_state(h, q).is_some_and(|s| s.block() == alvo.block())));
    f64::from(n)
}

pub fn replace_blocks(h: &mut dyn ServerHost, e: Ent, a: Pt, b: Pt, de: &str, para: &str) -> f64 {
    let (Some((l, a)), Some((_, b))) = (lugar(&*h, e, a), lugar(&*h, e, b)) else { return 0.0 };
    let (Some(cantos), Some(velho), Some(novo)) = (area(a, b), h.block_state_id(so_id(de)), h.block_state_id(para))
    else {
        return 0.0;
    };
    // Primeiro acha todos, depois troca: um bloco trocado não entra de novo na conta.
    let mut achados = Vec::new();
    percorrer(cantos, |q| {
        if l.block_state(&*h, q).is_some_and(|s| s.block() == velho.block()) {
            achados.push(q);
        }
    });
    achados.into_iter().filter(|q| l.set_block(h, *q, novo, avisar()).unwrap_or(false)).count() as f64
}

/// O bloco mais perto desse tipo, até 16 blocos de distância. Sem resultado: vec(0, 0, 0).
pub fn find_block(h: &dyn Host, e: Ent, id: &str, raio: f64) -> V3 {
    let Some(meio) = e.and_then(|e| e.position(h)) else { return [0.0; 3] };
    let (Some(l), Some(alvo)) = (mundo(h, e), h.block_state_id(so_id(id))) else { return [0.0; 3] };
    let r = raio.clamp(0.0, 16.0) as i32;
    let c = bloco(meio);
    let mut melhor: Option<(f64, V3)> = None;
    percorrer(([c[0] - r, c[1] - r, c[2] - r], [c[0] + r, c[1] + r, c[2] + r]), |q| {
        let d = v_len(v_sub(centro(q), meio));
        if melhor.is_none_or(|(m, _)| d < m) && l.block_state(h, q).is_some_and(|s: BlockState| s.block() == alvo.block())
        {
            melhor = Some((d, centro(q)));
        }
    });
    melhor.map_or([0.0; 3], |(_, v)| v)
}

// ---- fluidos

fn no_grupo(h: &dyn Host, fluido: mod_api::FluidKey, tag: &str) -> bool {
    let Ok(id) = Identifier::parse(tag) else { return false };
    h.tags().key(&id).and_then(|t| h.tags().fluid_in_tag(fluido, t.typed())).unwrap_or(false)
}

pub fn fluid_at(h: &dyn Host, e: Ent, p: Pt) -> String {
    let Some(f) = lugar(h, e, p).and_then(|(l, b)| l.fluid_state(h, b)).filter(|f| f.amount > 0) else {
        return String::new();
    };
    for id in ["minecraft:water", "minecraft:lava"] {
        if no_grupo(h, f.fluid, id) {
            return id.to_string();
        }
    }
    crate::sm_rt::block_at(h, e, p)
}

pub fn fluid_amount(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    lugar(h, e, p).and_then(|(l, b)| l.fluid_state(h, b)).map_or(0.0, |f| f64::from(f.amount))
}

pub fn is_fluid_source(h: &dyn Host, e: Ent, p: Pt) -> bool {
    lugar(h, e, p).and_then(|(l, b)| l.fluid_state(h, b)).is_some_and(|f| f.amount > 0 && f.source)
}

pub fn fluid_flow(h: &dyn Host, e: Ent, p: Pt) -> V3 {
    lugar(h, e, p).and_then(|(l, b)| l.fluid_flow(h, b)).map_or([0.0; 3], |v| [v.x, v.y, v.z])
}

// ---- raios e espaço livre

pub fn clear_line(h: &dyn Host, e: Ent, a: Pt, b: Pt) -> bool {
    match (mundo(h, e), pt(h, a), pt(h, b)) {
        (Some(l), Some(a), Some(b)) => l.line_of_sight(h, a, b).unwrap_or(false),
        _ => false,
    }
}

/// Onde a linha de `a` até `b` bate no primeiro bloco; o próprio `b` quando não bate em nada.
pub fn ray_hit(h: &dyn Host, e: Ent, a: Pt, b: Pt) -> V3 {
    let (Some(a), Some(b)) = (pt(h, a), pt(h, b)) else { return [0.0; 3] };
    let Some(l) = mundo(h, e) else { return b };
    let modo = (mod_api::ClipBlock::Collider, mod_api::ClipFluid::None, mod_api::CollisionContext::Empty);
    match l.clip(h, a, b, modo.0, modo.1, modo.2) {
        Ok(mod_api::ClipOutcome::Hit(x)) => x.location,
        _ => b,
    }
}

pub fn has_space(h: &dyn Host, e: Ent, p: Pt, largura: f64, altura: f64) -> bool {
    let (Some(l), Some(v)) = (mundo(h, e), pt(h, p)) else { return false };
    let (r, a) = (largura.clamp(0.01, 32.0) / 2.0, altura.clamp(0.01, 32.0));
    // Uma folga mínima: encostar no chão ou na parede não conta como bater.
    let f = 1.0e-4;
    let caixa = [v[0] - r + f, v[1] + f, v[2] - r + f, v[0] + r - f, v[1] + a - f, v[2] + r - f];
    l.has_collisions(h, caixa).is_some_and(|bate| !bate)
}

// ---- entidades, loot e explosão num ponto

pub fn entities_at(h: &dyn Host, e: Ent, p: Pt, tipo: &str, raio: f64) -> Vec<EntityRef> {
    let (Some(l), Some(c)) = (mundo(h, e), pt(h, p)) else { return Vec::new() };
    let r = raio.clamp(0.0, 128.0);
    let mut achados: Vec<(f64, EntityRef)> = Vec::new();
    let _ = l.visit_entities_in(h, [c[0] - r, c[1] - r, c[2] - r], [c[0] + r, c[1] + r, c[2] + r], &mut |x| {
        if x.is_alive(h).unwrap_or(false) && matches_kind(h, x, tipo) {
            if let Some(q) = x.position(h) {
                let d = v_len(v_sub(c, q));
                if d <= r {
                    achados.push((d, x));
                }
            }
        }
        ControlFlow::Continue(())
    });
    achados.sort_by(|a, b| a.0.total_cmp(&b.0));
    achados.into_iter().map(|(_, x)| x).collect()
}

pub fn players(h: &mut dyn ServerHost) -> Vec<EntityRef> {
    h.players().server_players().into_iter().map(|p| p.entity()).collect()
}

pub fn player_count(h: &mut dyn ServerHost) -> f64 {
    h.players().server_players().len() as f64
}

pub fn explode_at(h: &mut dyn ServerHost, e: Ent, p: Pt, raio: f64, quebra: bool, fogo: bool) {
    let (Some(l), Some(v)) = (mundo(&*h, e), pt(&*h, p)) else { return };
    let modo = if quebra { mod_api::ExplosionInteraction::Mob } else { mod_api::ExplosionInteraction::None };
    let _ = l.explode(h, e, v, raio.clamp(0.0, 16.0) as f32, fogo, modo, Default::default());
}

/// Sorteia uma loot table e solta os itens no ponto. Devolve quantas pilhas caíram.
pub fn drop_loot_table(h: &mut dyn ServerHost, e: Ent, p: Pt, tabela: &str) -> f64 {
    let (Some(l), Some(v)) = (mundo(&*h, e), pt(&*h, p).and_then(finite)) else { return 0.0 };
    let Ok(Some(itens)) = l.roll_loot(h, tabela, v, None, None) else { return 0.0 };
    let mut n = 0;
    for item in itens {
        n += u32::from(matches!(l.spawn_item(h, v[0], v[1], v[2], item, 10), Ok(Some(_))));
    }
    f64::from(n)
}

/// As quatro linhas de um lado da placa.
fn lado_da_placa(texto: &str, cor: &str, brilha: bool) -> Tag {
    let mut linhas = texto.split('\n');
    let mensagens = (0..4).map(|_| Tag::String(JavaString::from(linhas.next().unwrap_or("")))).collect();
    let lado: Compound = [
        (JavaString::from("messages"), Tag::List(mensagens)),
        (JavaString::from("color"), Tag::String(JavaString::from(cor))),
        (JavaString::from("has_glowing_text"), Tag::Byte(i8::from(brilha))),
    ]
    .into_iter()
    .collect();
    Tag::Compound(lado)
}

/// Escreve nos dois lados da placa que está no ponto ("\n" troca de linha). true se havia uma placa.
pub fn set_sign_text(h: &mut dyn ServerHost, e: Ent, p: Pt, texto: &str, cor: &str, brilha: bool) -> bool {
    let Some((l, b)) = lugar(&*h, e, p) else { return false };
    if !block_at(&*h, e, p).ends_with("sign") {
        return false;
    }
    let Some(placa) = h.block_entity(l, b) else { return false };
    let dados: Compound = [
        (JavaString::from("front_text"), lado_da_placa(texto, cor, brilha)),
        (JavaString::from("back_text"), lado_da_placa(texto, cor, brilha)),
    ]
    .into_iter()
    .collect();
    placa.merge_data(h, dados).is_ok()
}
