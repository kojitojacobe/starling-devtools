//! Métodos de jogador e de itens (experiência, alcance, estatísticas, conquistas, encantamentos).
//! Copiado para o mod como `src/sm_jogador.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use mod_api::{Host, Identifier, ItemStack, JavaString, ServerHost, Tag, Text};

use crate::sm_rt::{bloco, jogador, mao, pilha, pilha_na_mao, pt, Ent, Pt, V3};

// ---- fome, experiência e espera dos itens

pub fn feed(h: &mut dyn ServerHost, e: Ent, fome: f64, saturacao: f64) {
    if let (Some(p), true) = (jogador(&*h, e), saturacao.is_finite()) {
        let _ = p.feed(h, fome.clamp(0.0, 20.0) as i32, saturacao.clamp(0.0, 20.0) as f32);
    }
}

pub fn xp_to_next_level(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.xp_needed_for_next_level(h)).unwrap_or(0) as f64
}

pub fn give_levels(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.give_levels(h, n.clamp(-1.0e6, 1.0e6) as i32);
    }
}

pub fn set_xp_points(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_experience_points(h, n.clamp(0.0, 1.0e6) as i32);
    }
}

pub fn item_cooldown_left(h: &dyn Host, e: Ent, item: &str) -> f64 {
    jogador(h, e).and_then(|p| p.item_cooldown_percent(h, item)).unwrap_or(0.0) as f64
}

pub fn clear_item_cooldown(h: &mut dyn ServerHost, e: Ent, item: &str) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.remove_item_cooldown(h, item);
    }
}

// ---- combate e mineração

pub fn attack_charge(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.attack_strength_scale(h, 0.0)).unwrap_or(0.0) as f64
}

pub fn can_harm(h: &dyn Host, e: Ent, alvo: Ent) -> bool {
    match (jogador(h, e), jogador(h, alvo)) {
        (Some(a), Some(b)) => a.can_harm(h, b).unwrap_or(false),
        _ => false,
    }
}

pub fn can_reach(h: &dyn Host, e: Ent, alvo: Ent) -> bool {
    match (jogador(h, e), alvo) {
        (Some(p), Some(a)) => p.within_entity_reach(h, a, mod_api::EntityReach::Interact).unwrap_or(false),
        _ => false,
    }
}

/// O golpe inteiro do jogador: arma da mão, encantamentos, crítico e carga do ataque.
pub fn strike(h: &mut dyn ServerHost, e: Ent, alvo: Ent) -> bool {
    match (jogador(&*h, e), alvo) {
        (Some(p), Some(a)) if a.id() != p.entity().id() => p.attack(h, a).unwrap_or(false),
        _ => false,
    }
}

pub fn mine_block(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    match (jogador(&*h, e), pt(&*h, p)) {
        (Some(j), Some(v)) => j.destroy_block(h, bloco(v), false),
        _ => false,
    }
}

pub fn can_harvest(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let (Some(j), Some(v)) = (jogador(&*h, e), pt(&*h, p)) else { return false };
    let Some(level) = j.entity().level(&*h) else { return false };
    let Some(estado) = level.block_state(&*h, bloco(v)) else { return false };
    j.has_correct_tool_for_drops(h, level, bloco(v), estado).unwrap_or(false)
}

/// Só este jogador vê o bloco trocado; o mundo não muda.
pub fn show_fake_block(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) {
    let (Some(j), Some(v), Some(estado)) = (jogador(&*h, e), pt(&*h, p), h.block_state_id(id)) else { return };
    let _ = j.show_block(h, bloco(v), estado);
}

// ---- baú do Ender

pub fn open_ender_chest(h: &mut dyn ServerHost, e: Ent, titulo: &str) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    let titulo = if titulo.is_empty() {
        Text::translate("container.enderchest", Vec::new())
    } else {
        Text::literal(titulo)
    };
    p.open_ender_chest(h, titulo).unwrap_or(false)
}

/// Número do espaço no script (1 = o primeiro) para o do jogo (0 = o primeiro).
fn espaco(n: f64, total: u32) -> Option<u32> {
    (n >= 1.0 && n < f64::from(total) + 1.0).then(|| n as u32 - 1)
}

fn vazio(item: &str) -> bool {
    item.is_empty() || item == "minecraft:air"
}

pub fn ender_item(h: &dyn Host, e: Ent, n: f64) -> String {
    let alvo = espaco(n, 27);
    jogador(h, e)
        .and_then(|p| {
            p.with_ender_chest(h, |v| {
                v.iter().find(|(i, _)| Some(*i) == alvo).and_then(|(_, s)| s.item().id(h).map(str::to_string))
            })
        })
        .flatten()
        .unwrap_or_else(|| "minecraft:air".to_string())
}

pub fn set_ender_item(h: &mut dyn ServerHost, e: Ent, n: f64, item: &str, quantidade: f64) -> bool {
    let (Some(p), Some(slot)) = (jogador(&*h, e), espaco(n, 27)) else { return false };
    let stack = if vazio(item) { None } else { pilha(&*h, item, quantidade) };
    if stack.is_none() && !vazio(item) {
        return false;
    }
    p.set_ender_chest_slot(h, slot, stack).is_ok()
}

// ---- tela e som só para este jogador

pub fn set_tab_text(h: &mut dyn ServerHost, e: Ent, cima: &str, baixo: &str) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.tab_list(h, &Text::literal(cima), &Text::literal(baixo));
    }
}

pub fn play_private_sound(h: &mut dyn ServerHost, e: Ent, som: &str, volume: f64, tom: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.play_sound(h, som, mod_api::SoundSource::Players, volume as f32, tom as f32);
    }
}

/// Para o som no jogo do jogador. `som` vazio: qualquer um; `canal` vazio: de qualquer canal do volume.
pub fn stop_sound(h: &mut dyn ServerHost, e: Ent, som: &str, canal: &str) {
    use mod_api::SoundSource as S;
    let canal = match canal {
        "music" => Some(S::Music),
        "records" => Some(S::Records),
        "weather" => Some(S::Weather),
        "blocks" => Some(S::Blocks),
        "hostile" => Some(S::Hostile),
        "neutral" => Some(S::Neutral),
        "players" => Some(S::Players),
        "ambient" => Some(S::Ambient),
        "voice" => Some(S::Voice),
        _ => None,
    };
    if let Some(p) = jogador(&*h, e) {
        let _ = p.stop_sound(h, (!som.is_empty()).then_some(som), canal);
    }
}

/// Quem dorme se levanta ao lado da cama. true se estava dormindo.
pub fn wake_up(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).is_some_and(|l| l.stop_sleeping(h))
}

// ---- voo

pub fn fly_speed(h: &dyn Host, e: Ent) -> f64 {
    // f32 -> texto -> f64: 0.05 do jogo continua 0.05 no script, e não 0.05000000074505806.
    jogador(h, e).and_then(|p| p.abilities(h)).and_then(|a| a.fly_speed.to_string().parse().ok()).unwrap_or(0.0)
}

pub fn set_fly_speed(h: &mut dyn ServerHost, e: Ent, v: f64) {
    let Some(p) = jogador(&*h, e) else { return };
    let Some(mut a) = p.abilities(&*h) else { return };
    if v.is_finite() {
        a.fly_speed = v.clamp(0.0, 1.0) as f32;
        let _ = p.set_abilities(h, a);
    }
}

pub fn can_fly(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.may_fly(h)).unwrap_or(false)
}

// ---- estatísticas, conquistas e receitas

fn tipo_stat(tipo: &str) -> mod_api::StatType {
    use mod_api::StatType as S;
    match tipo {
        "mined" => S::Mined,
        "crafted" => S::Crafted,
        "used" => S::Used,
        "broken" => S::Broken,
        "picked_up" => S::PickedUp,
        "dropped" => S::Dropped,
        "killed" => S::Killed,
        "killed_by" => S::KilledBy,
        _ => S::Custom,
    }
}

pub fn stat(h: &dyn Host, e: Ent, tipo: &str, id: &str) -> f64 {
    jogador(h, e).and_then(|p| p.stat(h, tipo_stat(tipo), id)).unwrap_or(0) as f64
}

pub fn add_stat(h: &mut dyn ServerHost, e: Ent, tipo: &str, id: &str, n: f64) -> bool {
    jogador(&*h, e).is_some_and(|p| p.award_stat(h, tipo_stat(tipo), id, n.clamp(-1.0e9, 1.0e9) as i32))
}

pub fn has_advancement(h: &dyn Host, e: Ent, id: &str) -> bool {
    let (Some(p), Ok(id)) = (jogador(h, e), Identifier::parse(id)) else { return false };
    p.advancement_progress(h, &id).is_some_and(|a| a.done)
}

pub fn give_advancement(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    let (Some(p), Ok(id)) = (jogador(&*h, e), Identifier::parse(id)) else { return false };
    p.award_advancement(h, &id, None).unwrap_or(false)
}

pub fn remove_advancement(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    let (Some(p), Ok(id)) = (jogador(&*h, e), Identifier::parse(id)) else { return false };
    p.revoke_advancement(h, &id, None).unwrap_or(false)
}

pub fn knows_recipe(h: &dyn Host, e: Ent, id: &str) -> bool {
    jogador(h, e).and_then(|p| p.has_discovered_recipe(h, id)).unwrap_or(false)
}

pub fn give_recipe(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    jogador(&*h, e).and_then(|p| p.award_recipes(h, &[id])).unwrap_or(0) > 0
}

pub fn remove_recipe(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    jogador(&*h, e).and_then(|p| p.reset_recipes(h, &[id])).unwrap_or(0) > 0
}

// ---- conexão e servidor

pub fn language(h: &dyn Host, e: Ent) -> String {
    jogador(h, e).and_then(|p| p.language(h).map(str::to_string)).unwrap_or_default()
}

pub fn ping(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.latency(h).ok()).unwrap_or(0) as f64
}

pub fn permission_level(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.permission_level(h)).unwrap_or(0) as f64
}

pub fn set_nickname(h: &mut dyn ServerHost, e: Ent, nome: &str) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_nickname(h, (!nome.is_empty()).then_some(nome));
    }
}

/// Some para quem não é operador (nível 2 ou mais continua vendo).
pub fn set_vanished(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.hide(h, on.then_some(2));
    }
}

pub fn kick(h: &mut dyn ServerHost, e: Ent, motivo: &str) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.disconnect(h, Text::literal(motivo));
    }
}

// ---- morte e renascimento

fn lugar(g: &mod_api::GlobalPos) -> V3 {
    let b = g.pos();
    [f64::from(b.x) + 0.5, f64::from(b.y), f64::from(b.z) + 0.5]
}

pub fn last_death_pos(h: &dyn Host, e: Ent) -> V3 {
    jogador(h, e).and_then(|p| p.last_death_location(h)).map_or([0.0; 3], |g| lugar(&g))
}

pub fn last_death_dimension(h: &dyn Host, e: Ent) -> String {
    jogador(h, e).and_then(|p| p.last_death_location(h)).map(|g| g.dimension().to_string()).unwrap_or_default()
}

pub fn respawn_pos(h: &dyn Host, e: Ent) -> V3 {
    let Some(p) = jogador(h, e) else { return [0.0; 3] };
    if let Some(Some(c)) = p.respawn_config(h) {
        return lugar(&c.position);
    }
    p.entity().level(h).and_then(|l| l.respawn_data(h)).map_or([0.0; 3], |d| lugar(&d.position))
}

// ---- inventário

pub fn set_inventory_item(h: &mut dyn ServerHost, e: Ent, n: f64, item: &str, quantidade: f64) -> bool {
    let (Some(p), Some(slot)) = (jogador(&*h, e), espaco(n, 36)) else { return false };
    let stack = if vazio(item) { None } else { pilha(&*h, item, quantidade) };
    if stack.is_none() && !vazio(item) {
        return false;
    }
    p.set_inventory_slot(h, slot, stack).is_ok()
}

pub fn inventory_count(h: &dyn Host, e: Ent, n: f64) -> f64 {
    let alvo = espaco(n, 36);
    jogador(h, e)
        .and_then(|p| p.with_inventory(h, |v| v.iter().find(|(i, _)| Some(*i) == alvo).map(|(_, s)| s.count())))
        .flatten()
        .unwrap_or(0) as f64
}

pub fn empty_slots(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e)
        .and_then(|p| p.with_inventory(h, |v| 36 - v.iter().take_while(|(i, _)| *i < 36).count()))
        .unwrap_or(0) as f64
}

pub fn throw_item(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) -> bool {
    let (Some(p), Some(stack)) = (jogador(&*h, e), pilha(&*h, item, quantidade)) else { return false };
    matches!(p.drop_stack(h, stack, true), Ok(None))
}

// ---- item da mão: encantamentos, descrição, troca de mãos

const ENCANTOS: &str = "minecraft:enchantments";

fn com_minecraft(id: &str) -> String {
    if id.contains(':') { id.to_string() } else { format!("minecraft:{id}") }
}

fn encantos(stack: &ItemStack) -> mod_api::Compound {
    match stack.components().and_then(|c| c.as_nbt().get(&JavaString::from(ENCANTOS))) {
        Some(Tag::Compound(c)) => c.clone(),
        _ => mod_api::Compound::new(),
    }
}

fn componente(stack: &mut ItemStack, id: &str, valor: Tag) -> bool {
    let patch: mod_api::Compound = [(JavaString::from(id), valor)].into_iter().collect();
    stack.apply_components(&patch).is_ok()
}

fn guardar(h: &mut dyn ServerHost, e: Ent, stack: ItemStack) -> bool {
    let Some(l) = e.and_then(|e| h.living(e)) else { return false };
    l.set_hand_item(h, mao("main"), Some(stack)).unwrap_or(false)
}

pub fn held_enchantment(h: &dyn Host, e: Ent, id: &str) -> f64 {
    let Some(stack) = pilha_na_mao(h, e, "main") else { return 0.0 };
    match encantos(&stack).get(&JavaString::from(com_minecraft(id).as_str())) {
        Some(Tag::Int(n)) => f64::from(*n),
        Some(Tag::Byte(n)) => f64::from(*n),
        Some(Tag::Short(n)) => f64::from(*n),
        _ => 0.0,
    }
}

/// Põe, troca o nível ou tira (nível 0) um encantamento do item da mão, sem conferir se combina.
pub fn enchant_held(h: &mut dyn ServerHost, e: Ent, id: &str, nivel: f64) -> bool {
    let id = com_minecraft(id);
    let Some(mut stack) = pilha_na_mao(&*h, e, "main") else { return false };
    // Um id que não existe deixaria o item inválido no save.
    if !h.enchantments().iter().any(|x| x.id == id) {
        return false;
    }
    let mut todos = encantos(&stack);
    let chave = JavaString::from(id.as_str());
    let nivel = nivel.clamp(0.0, 255.0) as i32;
    if nivel == 0 {
        if todos.remove(&chave).is_none() {
            return false;
        }
    } else {
        todos.insert(chave, Tag::Int(nivel));
    }
    componente(&mut stack, ENCANTOS, Tag::Compound(todos)) && guardar(h, e, stack)
}

pub fn held_lore(h: &dyn Host, e: Ent) -> String {
    let Some(linhas) = pilha_na_mao(h, e, "main").and_then(|s| s.lore(h).ok()) else { return String::new() };
    linhas.iter().map(|t| h.text_string(t)).collect::<Vec<_>>().join("\n")
}

pub fn set_held_lore(h: &mut dyn ServerHost, e: Ent, texto: &str) -> bool {
    let Some(mut stack) = pilha_na_mao(&*h, e, "main") else { return false };
    let linhas: Vec<Text> =
        if texto.is_empty() { Vec::new() } else { texto.split('\n').take(256).map(Text::literal).collect() };
    stack.set_lore(&*h, &linhas).is_ok() && guardar(h, e, stack)
}

pub fn set_held_unbreakable(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    let Some(mut stack) = pilha_na_mao(&*h, e, "main") else { return false };
    // "!id" tira o componente, como em /item e nos arquivos do jogo.
    let id = if on { "minecraft:unbreakable" } else { "!minecraft:unbreakable" };
    componente(&mut stack, id, Tag::Compound(mod_api::Compound::new())) && guardar(h, e, stack)
}

pub fn swap_hands(h: &mut dyn ServerHost, e: Ent) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    // Mão ocupada por um item que o jogo não deixa copiar: não mexe, senão ele sumiria.
    for m in ["main", "off"] {
        if l.with_hand_item(&*h, mao(m), |_| ()).is_some() && pilha_na_mao(&*h, e, m).is_none() {
            return;
        }
    }
    let (a, b) = (pilha_na_mao(&*h, e, "main"), pilha_na_mao(&*h, e, "off"));
    if !matches!(l.set_hand_item(h, mao("main"), b), Ok(true)) {
        return;
    }
    // A outra mão não aceitou: devolve o primeiro item, para nada sumir nem duplicar.
    if !matches!(l.set_hand_item(h, mao("off"), a.clone()), Ok(true)) {
        let _ = l.set_hand_item(h, mao("main"), a);
    }
}

pub fn item_has_tag(h: &dyn Host, item: &str, tag: &str) -> bool {
    let (Ok(item), Ok(tag)) = (Identifier::parse(item), Identifier::parse(tag.trim_start_matches('#'))) else {
        return false;
    };
    let (Some(item), Some(tag)) = (h.item_key(&item), h.tags().key(&tag)) else { return false };
    h.tags().is_in_tag(item, tag.typed()).unwrap_or(false)
}
