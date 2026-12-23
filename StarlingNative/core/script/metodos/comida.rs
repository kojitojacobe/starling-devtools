//! Métodos de comida: o que cada item alimenta, a fome do jogador, comer, cozinhar, plantações e
//! blocos de cozinha. Copiado para o mod como `src/sm_comida.rs` só quando um script usa algum deles.
//! Os valores vêm dos componentes do item (`minecraft:food`, `minecraft:consumable`), então servem
//! também para as comidas dos outros mods.
#![allow(dead_code, clippy::all)]

use mod_api::{BlockState, BlockUpdateFlags, Host, Identifier, ItemKey, ItemStack, LevelRef, PlayerRef, ServerHost, Tag};

use crate::sm_rt::{self as rt, bloco, jogador, mao, pilha_na_mao, pt, Ent, Pt};

const AR: &str = "minecraft:air";
/// Fome cheia, como no jogo.
const CHEIO: i32 = 20;
/// Espaços do inventário (sem a armadura e a outra mão).
const ESPACOS: u32 = 36;

// ---- o que o item é

/// O que `minecraft:food` diz de um item.
#[derive(Clone, Copy)]
struct Comida {
    fome: f64,
    saturacao: f64,
    sempre: bool,
}

fn chave(h: &dyn Host, item: &str) -> Option<ItemKey> {
    h.item_key(&Identifier::parse(item).ok()?)
}

fn num(t: Option<&Tag>) -> Option<f64> {
    Some(match t? {
        Tag::Byte(v) => f64::from(*v),
        Tag::Short(v) => f64::from(*v),
        Tag::Int(v) => f64::from(*v),
        Tag::Long(v) => *v as f64,
        Tag::Float(v) => f64::from(f32::from_bits(*v)),
        Tag::Double(v) => f64::from_bits(*v),
        _ => return None,
    })
}

fn texto(t: Option<&Tag>) -> Option<String> {
    match t? {
        Tag::String(s) => Some(s.to_string_lossy()),
        _ => None,
    }
}

fn componente(h: &dyn Host, item: &str, nome: &str) -> Option<Tag> {
    h.item_default_component(chave(h, item)?, nome)
}

fn comida(h: &dyn Host, item: &str) -> Option<Comida> {
    let c = componente(h, item, "minecraft:food")?;
    Some(Comida {
        fome: num(c.get("nutrition")).unwrap_or(0.0),
        // f32 -> 2 casas: 7.2000003 do jogo vira 7.2 no script.
        saturacao: (num(c.get("saturation")).unwrap_or(0.0) * 100.0).round() / 100.0,
        sempre: num(c.get("can_always_eat")).unwrap_or(0.0) != 0.0,
    })
}

pub fn is_food(h: &dyn Host, _e: Ent, item: &str) -> bool {
    comida(h, item).is_some()
}

pub fn food_value(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    comida(h, item).map_or(0.0, |c| c.fome)
}

pub fn food_saturation(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    comida(h, item).map_or(0.0, |c| c.saturacao)
}

pub fn can_always_eat(h: &dyn Host, _e: Ent, item: &str) -> bool {
    comida(h, item).is_some_and(|c| c.sempre)
}

pub fn eat_seconds(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    componente(h, item, "minecraft:consumable").map_or(0.0, |c| num(c.get("consume_seconds")).unwrap_or(1.6))
}

pub fn food_remainder(h: &dyn Host, _e: Ent, item: &str) -> String {
    componente(h, item, "minecraft:use_remainder").and_then(|c| texto(c.get("id"))).unwrap_or_else(|| AR.to_string())
}

/// `efeito` aparece nos efeitos de consumir o item?
pub fn food_has_effect(h: &dyn Host, _e: Ent, item: &str, efeito: &str) -> bool {
    let Some(c) = componente(h, item, "minecraft:consumable") else { return false };
    let Some(Tag::List(partes)) = c.get("on_consume_effects") else { return false };
    partes.iter().filter(|p| texto(p.get("type")).as_deref() == Some("minecraft:apply_effects")).any(|p| {
        matches!(p.get("effects"), Some(Tag::List(l)) if l.iter().any(|x| texto(x.get("id")).as_deref() == Some(efeito)))
    })
}

pub fn is_drink(h: &dyn Host, _e: Ent, item: &str) -> bool {
    componente(h, item, "minecraft:consumable").and_then(|c| texto(c.get("animation"))).as_deref() == Some("drink")
}

fn na_tag(h: &dyn Host, item: &str, tag: &str) -> bool {
    let (Some(item), Ok(tag)) = (chave(h, item), Identifier::parse(tag)) else { return false };
    h.tags().key(&tag).is_some_and(|tag| h.tags().is_in_tag(item, tag.typed()).unwrap_or(false))
}

pub fn is_meat(h: &dyn Host, _e: Ent, item: &str) -> bool {
    na_tag(h, item, "minecraft:meat")
}

pub fn is_fish(h: &dyn Host, _e: Ent, item: &str) -> bool {
    na_tag(h, item, "minecraft:fishes")
}

pub fn is_animal_food(h: &dyn Host, _e: Ent, item: &str, animal: &str) -> bool {
    // Estes comem o mesmo que um parente e não têm lista própria.
    let animal = match animal {
        "minecraft:mooshroom" => "minecraft:cow",
        "minecraft:donkey" | "minecraft:mule" => "minecraft:horse",
        "minecraft:trader_llama" => "minecraft:llama",
        outro => outro,
    };
    na_tag(h, item, &format!("{animal}_food"))
}

pub fn eats(h: &dyn Host, e: Ent, item: &str) -> bool {
    is_animal_food(h, e, item, &rt::type_of(h, e))
}

// ---- cozinhar

/// O que uma receita de fogo faz com o item.
struct Cozido {
    item: String,
    ticks: f64,
    xp: f64,
}

fn cozinhar(h: &dyn Host, item: &str, fogos: &[&str]) -> Option<Cozido> {
    fogos.iter().find_map(|fogo| {
        h.recipes_of_type(fogo).iter().find_map(|r| {
            if !r.ingredients.iter().any(|i| i.items.contains(item)) {
                return None;
            }
            Some(Cozido {
                item: r.results.first()?.item().id(h)?.to_string(),
                ticks: f64::from(r.cooking_time.unwrap_or(0)),
                xp: (f64::from(r.experience.unwrap_or(0.0)) * 100.0).round() / 100.0,
            })
        })
    })
}

/// Só comida: o defumador primeiro, porque carvão e vidro não passam por ele.
fn assado(h: &dyn Host, item: &str) -> Option<Cozido> {
    cozinhar(h, item, &["minecraft:smoking", "minecraft:campfire_cooking"])
}

pub fn is_raw_food(h: &dyn Host, e: Ent, item: &str) -> bool {
    assado(h, item).is_some_and(|c| is_food(h, e, &c.item))
}

pub fn is_cooked_food(h: &dyn Host, e: Ent, item: &str) -> bool {
    is_food(h, e, item)
        && h.recipes_of_type("minecraft:smoking").iter().any(|r| r.results.iter().any(|s| s.item().id(h) == Some(item)))
}

pub fn cooked_item(h: &dyn Host, _e: Ent, item: &str) -> String {
    assado(h, item).map_or_else(|| AR.to_string(), |c| c.item)
}

pub fn cook_seconds(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    assado(h, item).map_or(0.0, |c| c.ticks / 20.0)
}

pub fn cook_xp(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    assado(h, item).map_or(0.0, |c| c.xp)
}

pub fn smelted_item(h: &dyn Host, _e: Ent, item: &str) -> String {
    cozinhar(h, item, &["minecraft:smelting"]).map_or_else(|| AR.to_string(), |c| c.item)
}

pub fn burn_seconds(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    chave(h, item).and_then(|k| h.item_burn_time(k)).map_or(0.0, |t| f64::from(t) / 20.0)
}

pub fn compost_chance(h: &dyn Host, _e: Ent, item: &str) -> f64 {
    chave(h, item).and_then(|k| h.item_compost_chance(k)).map_or(0.0, |c| (f64::from(c) * 100.0).round() / 100.0)
}

/// A mesma quantidade do item já assado, se couber numa pilha.
fn pilha_assada(h: &dyn Host, s: &ItemStack) -> Option<ItemStack> {
    let cozido = assado(h, s.item().id(h)?)?;
    rt::pilha(h, &cozido.item, f64::from(s.count()))
}

pub fn cook_held(h: &mut dyn ServerHost, e: Ent, m: &str) -> bool {
    let Some(l) = e.and_then(|e| h.living(e)) else { return false };
    let Some(nova) = pilha_na_mao(&*h, e, m).and_then(|s| pilha_assada(&*h, &s)) else { return false };
    matches!(l.set_hand_item(h, mao(m), Some(nova)), Ok(true))
}

pub fn cook_inventory(h: &mut dyn ServerHost, e: Ent) -> f64 {
    let Some(p) = jogador(&*h, e) else { return 0.0 };
    let mut total = 0.0;
    for (n, s) in inventario(&*h, p) {
        let Some(nova) = pilha_assada(&*h, &s) else { continue };
        if p.set_inventory_slot(h, n, Some(nova)).is_ok() {
            total += f64::from(s.count());
        }
    }
    total
}

// ---- fome do jogador

/// Fome, saturação e cansaço.
fn barra(h: &dyn Host, e: Ent) -> Option<(PlayerRef, mod_api::PlayerFood)> {
    let p = jogador(h, e)?;
    Some((p, p.food(h)?))
}

pub fn needs_food(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.needs_food(h)).unwrap_or(false)
}

pub fn can_eat(h: &dyn Host, e: Ent, item: &str) -> bool {
    let (Some(p), Some(c)) = (jogador(h, e), comida(h, item)) else { return false };
    p.can_eat(h, c.sempre).unwrap_or(false)
}

pub fn can_sprint(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.has_enough_food(h)).unwrap_or(false)
}

pub fn exhaustion(h: &dyn Host, e: Ent) -> f64 {
    barra(h, e).map_or(0.0, |(_, f)| f64::from(f.exhaustion))
}

pub fn set_exhaustion(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_exhaustion(h, n.clamp(0.0, 40.0) as f32);
    }
}

fn mudar_fome(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some((p, f)) = barra(&*h, e) {
        let nova = (f64::from(f.level) + n).clamp(0.0, f64::from(CHEIO));
        let _ = p.set_food_level(h, nova as i32);
        // A saturação nunca passa da fome, como no jogo.
        if f64::from(f.saturation) > nova {
            let _ = p.set_saturation(h, nova as f32);
        }
    }
}

pub fn add_food(h: &mut dyn ServerHost, e: Ent, n: f64) {
    mudar_fome(h, e, n.max(0.0));
}

pub fn remove_food(h: &mut dyn ServerHost, e: Ent, n: f64) {
    mudar_fome(h, e, -n.max(0.0));
}

pub fn add_saturation(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some((p, f)) = barra(&*h, e) {
        let _ = p.set_saturation(h, (f64::from(f.saturation) + n).clamp(0.0, f64::from(f.level.max(0))) as f32);
    }
}

pub fn fill_food(h: &mut dyn ServerHost, e: Ent) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_food_level(h, CHEIO);
        let _ = p.set_saturation(h, CHEIO as f32);
        let _ = p.set_exhaustion(h, 0.0);
    }
}

pub fn clear_food(h: &mut dyn ServerHost, e: Ent) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_saturation(h, 0.0);
        let _ = p.set_food_level(h, 0);
    }
}

pub fn missing_food(h: &dyn Host, e: Ent) -> f64 {
    barra(h, e).map_or(0.0, |(_, f)| f64::from((CHEIO - f.level).max(0)))
}

pub fn food_percent(h: &dyn Host, e: Ent) -> f64 {
    barra(h, e).map_or(0.0, |(_, f)| f64::from(f.level) * 100.0 / f64::from(CHEIO))
}

pub fn is_starving(h: &dyn Host, e: Ent) -> bool {
    barra(h, e).is_some_and(|(_, f)| f.level <= 0)
}

pub fn is_hungry(h: &dyn Host, e: Ent) -> bool {
    barra(h, e).is_some_and(|(_, f)| f.level <= 6)
}

// ---- comer

/// O item da mão, pelo id.
fn na_mao(h: &dyn Host, e: Ent, m: &str) -> String {
    pilha_na_mao(h, e, m).and_then(|s| s.item().id(h).map(str::to_string)).unwrap_or_else(|| AR.to_string())
}

pub fn holds_food(h: &dyn Host, e: Ent, m: &str) -> bool {
    is_food(h, e, &na_mao(h, e, m))
}

pub fn held_food_value(h: &dyn Host, e: Ent, m: &str) -> f64 {
    food_value(h, e, &na_mao(h, e, m))
}

pub fn eating_item(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| h.living(e))
        .and_then(|l| {
            let mao = l.used_item_hand(h)?;
            l.with_hand_item(h, mao, |s| s.item())?.id(h).map(str::to_string)
        })
        .filter(|item| is_food(h, e, item))
        .unwrap_or_else(|| AR.to_string())
}

pub fn is_eating(h: &dyn Host, e: Ent) -> bool {
    eating_item(h, e) != AR
}

pub fn eat_seconds_left(h: &dyn Host, e: Ent) -> f64 {
    if !is_eating(h, e) {
        return 0.0;
    }
    e.and_then(|e| h.living(e)).and_then(|l| l.item_use_remaining(h)).map_or(0.0, |t| f64::from(t) / 20.0)
}

/// Dá a fome, a saturação e os efeitos de uma comida, sem mexer no inventário.
pub fn eat(h: &mut dyn ServerHost, e: Ent, item: &str) -> bool {
    let (Some(c), Some((p, f)), Some(stack)) = (comida(&*h, item), barra(&*h, e), rt::pilha(&*h, item, 1.0)) else {
        return false;
    };
    let fome = (f64::from(f.level) + c.fome).clamp(0.0, f64::from(CHEIO));
    let _ = p.set_food_level(h, fome as i32);
    let _ = p.set_saturation(h, (f64::from(f.saturation) + c.saturacao).clamp(0.0, fome) as f32);
    let efeitos = match componente(&*h, item, "minecraft:consumable") {
        Some(t) => match t.get("on_consume_effects") {
            Some(Tag::List(l)) => l.len(),
            _ => 0,
        },
        None => 0,
    };
    if let Some(l) = e.and_then(|e| h.living(e)) {
        for i in 0..efeitos {
            let _ = l.apply_consume_effect(h, &stack, i);
        }
    }
    let som = if is_drink(&*h, e, item) { "minecraft:entity.generic.drink" } else { "minecraft:entity.generic.eat" };
    rt::play_sound(h, e, som, 0.6, 1.0);
    true
}

/// Come e devolve a tigela ou o frasco que sobra.
fn comer(h: &mut dyn ServerHost, e: Ent, item: &str) {
    if eat(h, e, item) {
        let sobra = food_remainder(&*h, e, item);
        if sobra != AR {
            rt::give(h, e, &sobra, 1.0);
        }
    }
}

pub fn eat_held(h: &mut dyn ServerHost, e: Ent, m: &str) -> bool {
    let item = na_mao(&*h, e, m);
    let (Some(l), Some(stack)) = (e.and_then(|e| h.living(e)), pilha_na_mao(&*h, e, m)) else { return false };
    if !can_eat(&*h, e, &item) || !matches!(l.set_hand_item(h, mao(m), stack.shrink(1)), Ok(true)) {
        return false;
    }
    comer(h, e, &item);
    true
}

// ---- comida no inventário

fn inventario(h: &dyn Host, p: PlayerRef) -> Vec<(u32, ItemStack)> {
    p.with_inventory(h, |v| {
        v.iter().filter(|(n, _)| *n < ESPACOS).filter_map(|(n, s)| s.project().map(|s| (n, s))).collect()
    })
    .unwrap_or_default()
}

/// (id, quantidade, o que alimenta) de cada pilha de comida.
fn comidas(h: &dyn Host, e: Ent) -> Vec<(String, f64, Comida)> {
    let Some(p) = jogador(h, e) else { return Vec::new() };
    inventario(h, p)
        .into_iter()
        .filter_map(|(_, s)| {
            let id = s.item().id(h)?.to_string();
            let c = comida(h, &id)?;
            Some((id, f64::from(s.count()), c))
        })
        .collect()
}

pub fn has_food(h: &dyn Host, e: Ent) -> bool {
    !comidas(h, e).is_empty()
}

pub fn count_food(h: &dyn Host, e: Ent) -> f64 {
    comidas(h, e).iter().map(|(_, n, _)| n).sum()
}

pub fn total_food_value(h: &dyn Host, e: Ent) -> f64 {
    comidas(h, e).iter().map(|(_, n, c)| n * c.fome).sum()
}

fn valor(c: &Comida) -> f64 {
    c.fome + c.saturacao
}

pub fn best_food(h: &dyn Host, e: Ent) -> String {
    comidas(h, e)
        .into_iter()
        .max_by(|a, b| valor(&a.2).total_cmp(&valor(&b.2)))
        .map_or_else(|| AR.to_string(), |(id, ..)| id)
}

pub fn weakest_food(h: &dyn Host, e: Ent) -> String {
    comidas(h, e)
        .into_iter()
        .min_by(|a, b| valor(&a.2).total_cmp(&valor(&b.2)))
        .map_or_else(|| AR.to_string(), |(id, ..)| id)
}

pub fn eat_from_inventory(h: &mut dyn ServerHost, e: Ent, item: &str) -> bool {
    if !can_eat(&*h, e, item) || !rt::take_item(h, e, item, 1.0) {
        return false;
    }
    comer(h, e, item);
    true
}

/// Efeitos que ninguém quer de uma comida escolhida sozinha.
const RUINS: [&str; 4] = ["minecraft:poison", "minecraft:hunger", "minecraft:nausea", "minecraft:wither"];

pub fn auto_eat(h: &mut dyn ServerHost, e: Ent) -> bool {
    let falta = missing_food(&*h, e);
    if falta <= 0.0 {
        return false;
    }
    // A que mais alimenta sem desperdício; se todas passam, a que passa menos. As de comer sempre
    // (maçã dourada) ficam guardadas.
    let mut opcoes: Vec<_> = comidas(&*h, e)
        .into_iter()
        .filter(|(id, _, c)| !c.sempre && !RUINS.iter().any(|r| food_has_effect(&*h, e, id, r)))
        .collect();
    opcoes.sort_by(|a, b| {
        let nota = |c: &Comida| if c.fome <= falta { (0, -c.fome) } else { (1, c.fome) };
        let (a, b) = (nota(&a.2), nota(&b.2));
        a.0.cmp(&b.0).then(a.1.total_cmp(&b.1))
    });
    opcoes.first().is_some_and(|(id, ..)| eat_from_inventory(h, e, id))
}

pub fn feed_nearby(h: &mut dyn ServerHost, e: Ent, raio: f64, n: f64) -> f64 {
    let perto = rt::nearby(&*h, e, "minecraft:player", raio);
    for alvo in &perto {
        add_food(h, Some(*alvo), n);
    }
    perto.len() as f64
}

// ---- plantações e blocos de cozinha

/// O mundo, o bloco e o texto do estado ("minecraft:wheat[age=3]").
fn lugar(h: &dyn Host, e: Ent, p: Pt) -> Option<(LevelRef, [i32; 3], String)> {
    let level = e?.level(h)?;
    let q = bloco(pt(h, p)?);
    let estado = h.block_state_string(level.block_state(h, q)?)?;
    Some((level, q, estado))
}

fn propriedade(estado: &str, nome: &str) -> Option<String> {
    let dentro = estado.split_once('[')?.1.trim_end_matches(']');
    dentro.split(',').find_map(|kv| kv.split_once('=').filter(|(k, _)| *k == nome).map(|(_, v)| v.to_string()))
}

fn numero(h: &dyn Host, e: Ent, p: Pt, nome: &str) -> Option<f64> {
    propriedade(&lugar(h, e, p)?.2, nome)?.parse().ok()
}

/// O mesmo estado com `nome` trocado; `None` se o bloco não aceita esse valor.
fn com(h: &dyn Host, estado: &str, nome: &str, valor: &str) -> Option<BlockState> {
    let atual = propriedade(estado, nome)?;
    let (id, resto) = estado.split_once('[')?;
    let resto = resto.trim_end_matches(']');
    let (velho, novo) = (format!("{nome}={atual}"), format!("{nome}={valor}"));
    let props: Vec<&str> = resto.split(',').map(|kv| if kv == velho { novo.as_str() } else { kv }).collect();
    h.block_state_id(&format!("{id}[{}]", props.join(",")))
}

fn trocar(h: &mut dyn ServerHost, e: Ent, p: Pt, nome: &str, valor: &str) -> bool {
    let Some((level, q, estado)) = lugar(&*h, e, p) else { return false };
    let Some(novo) = com(&*h, &estado, nome, valor) else { return false };
    level.set_block(h, q, novo, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS).unwrap_or(false)
}

fn id_do_bloco(estado: &str) -> &str {
    estado.split('[').next().unwrap_or(estado)
}

pub fn crop_age(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    numero(h, e, p, "age").unwrap_or(0.0)
}

pub fn crop_max_age(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let Some((_, _, estado)) = lugar(h, e, p) else { return 0.0 };
    (1..=25).take_while(|n| com(h, &estado, "age", &n.to_string()).is_some()).last().map_or(0.0, f64::from)
}

pub fn is_crop_mature(h: &dyn Host, e: Ent, p: Pt) -> bool {
    let ultima = crop_max_age(h, e, p);
    ultima > 0.0 && crop_age(h, e, p) >= ultima
}

pub fn grow_crop(h: &mut dyn ServerHost, e: Ent, p: Pt, n: f64) -> bool {
    let (ultima, atual) = (crop_max_age(&*h, e, p), crop_age(&*h, e, p));
    let nova = (atual + n.max(1.0).floor()).min(ultima);
    nova > atual && trocar(h, e, p, "age", &format!("{nova}"))
}

/// Colhe uma plantação madura e replanta: solta os itens e volta para a idade 0.
pub fn harvest_crop(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    if !is_crop_mature(&*h, e, p) {
        return false;
    }
    let Some((level, q, estado)) = lugar(&*h, e, p) else { return false };
    let Some(muda) = com(&*h, &estado, "age", "0") else { return false };
    if level.destroy_block(h, q, true, None, e, false).is_err() {
        return false;
    }
    level.set_block(h, q, muda, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS).unwrap_or(false)
}

pub fn cake_slices(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let Some((_, _, estado)) = lugar(h, e, p) else { return 0.0 };
    match propriedade(&estado, "bites").and_then(|b| b.parse::<f64>().ok()) {
        Some(mordidas) => 7.0 - mordidas,
        None if id_do_bloco(&estado).ends_with("candle_cake") => 7.0,
        None => 0.0,
    }
}

pub fn eat_cake(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let Some((p_, q)) = jogador(&*h, e).zip(lugar(&*h, e, p)) else { return false };
    let (level, pos, estado) = q;
    let Some(mordidas) = propriedade(&estado, "bites").and_then(|b| b.parse::<i32>().ok()) else { return false };
    if !p_.can_eat(&*h, false).unwrap_or(false) {
        return false;
    }
    let novo = if mordidas >= 6 {
        h.block_state_id(AR)
    } else {
        com(&*h, &estado, "bites", &(mordidas + 1).to_string())
    };
    let Some(novo) = novo else { return false };
    if !level.set_block(h, pos, novo, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS).unwrap_or(false) {
        return false;
    }
    // O mesmo de uma fatia do jogo: 2 de fome e 0,4 de saturação.
    let _ = p_.feed(h, 2, 0.1);
    rt::play_sound(h, e, "minecraft:entity.generic.eat", 0.6, 1.0);
    true
}

pub fn honey_level(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    numero(h, e, p, "honey_level").unwrap_or(0.0)
}

pub fn set_honey_level(h: &mut dyn ServerHost, e: Ent, p: Pt, n: f64) -> bool {
    trocar(h, e, p, "honey_level", &format!("{}", n.clamp(0.0, 5.0) as i32))
}

/// O nível de um bloco cujo id termina em `fim` (água e lava também têm "level").
fn nivel_de(h: &dyn Host, e: Ent, p: Pt, fim: &str) -> f64 {
    lugar(h, e, p)
        .filter(|(_, _, estado)| id_do_bloco(estado).ends_with(fim))
        .and_then(|(_, _, estado)| propriedade(&estado, "level")?.parse().ok())
        .unwrap_or(0.0)
}

pub fn compost_level(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    nivel_de(h, e, p, "composter")
}

pub fn cauldron_level(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    nivel_de(h, e, p, "cauldron")
}

pub fn is_lit(h: &dyn Host, e: Ent, p: Pt) -> bool {
    lugar(h, e, p).and_then(|(_, _, estado)| propriedade(&estado, "lit")).as_deref() == Some("true")
}

pub fn set_lit(h: &mut dyn ServerHost, e: Ent, p: Pt, aceso: bool) -> bool {
    trocar(h, e, p, "lit", if aceso { "true" } else { "false" })
}
