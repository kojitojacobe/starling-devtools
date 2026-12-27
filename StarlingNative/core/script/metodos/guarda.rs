//! O baú de um mob (:open_storage): uma tela com espaços de verdade, guardada no próprio mob.
//! Os espaços da tela são só um espelho: a cada mudança o servidor confere com o que o mob tem e
//! grava; se não bater, o toque inteiro é desfeito. Um jogador de cada vez.
//! Copiado para o mod como `src/sm_guarda.rs`.
#![allow(dead_code)]

use std::collections::HashMap;
use std::sync::{Arc, Mutex, MutexGuard, OnceLock, PoisonError};

use mod_api::{
    AttachmentDescriptor, AttachmentKey, ClientHost, EntityRef, Holder, HostTransaction, ItemPlace, ItemResource,
    ItemStack, MenuContainer, MenuRef, MenuScreen, MenuScreenLayout, MenuScreenOpen, MenuSlotChangedEvent, MenuSlotWrite,
    ModMenuOpen, Registrar, ScreenSlot, ServerHost, StackList, Text, ITEM_STACKS,
};

use crate::sm_rt::Ent;

const MENU: &str = "/*MOD*/:mob_storage_";

static CHAVE: OnceLock<AttachmentKey<StackList<ItemResource>>> = OnceLock::new();
/// O mob que cada jogador tem aberto.
static ABERTOS: Mutex<Option<HashMap<u128, u32>>> = Mutex::new(None);

fn abertos() -> MutexGuard<'static, Option<HashMap<u128, u32>>> {
    ABERTOS.lock().unwrap_or_else(PoisonError::into_inner)
}

pub(crate) fn register(registrar: &mut dyn Registrar) {
    match registrar.register_attachment_type(AttachmentDescriptor::new("/*MOD*/:mob_storage", StackList::new).serialize(ITEM_STACKS)) {
        Ok(chave) => {
            let _ = CHAVE.set(chave);
        }
        Err(e) => eprintln!("[/*MOD*/] mob_storage recusado: {e:?}"),
    }
    for linhas in 1..=6usize {
        let id = format!("{MENU}{linhas}");
        registrar.menu_part(&id, Guarda);
        if let Err(e) = registrar.register_menu_screen(&id, Arc::new(move |_: &dyn ClientHost, _: MenuScreenOpen<'_>| Some(tela(linhas)))) {
            eprintln!("[/*MOD*/] tela {id} recusada: {e}");
        }
    }
}

pub(crate) fn reset() {
    *abertos() = None;
}

pub(crate) fn fechou(player: u128) {
    if let Some(m) = abertos().as_mut() {
        m.remove(&player);
    }
}

fn itens(h: &mut dyn ServerHost, e: EntityRef) -> StackList<ItemResource> {
    CHAVE.get().and_then(|c| c.get_existing(h, Holder::Entity(e.id()), |l| l.cloned()).ok().flatten()).unwrap_or_default()
}

fn gravar(h: &mut dyn ServerHost, e: EntityRef, lista: StackList<ItemResource>) -> bool {
    let Some(c) = CHAVE.get() else { return false };
    if lista.is_empty() {
        c.remove(h, Holder::Entity(e.id())).is_ok()
    } else {
        c.set(h, Holder::Entity(e.id()), lista).is_ok()
    }
}

pub fn open_storage(h: &mut dyn ServerHost, e: Ent, jogador: Ent, linhas: f64, titulo: &str) -> bool {
    let (Some(mob), Some(uuid)) = (e, jogador.and_then(|j| j.uuid(h))) else { return false };
    let Some(player) = h.player(uuid) else { return false };
    // outro jogador está com ele aberto
    if abertos().as_ref().is_some_and(|m| m.iter().any(|(u, id)| *id == mob.id() && *u != uuid)) {
        return false;
    }
    let id = format!("{MENU}{}", (linhas as i64).clamp(1, 6));
    let Some(menu) = h.menu_keys().into_iter().find(|&k| k.id(&*h).is_some_and(|n| *n == *id)) else { return false };
    let titulo = if titulo.is_empty() { Text::translate("container.inventory", vec![]) } else { Text::translate(titulo.to_string(), vec![]) };
    if player.open_mod_menu(h, ModMenuOpen::new(menu, titulo)).is_err() {
        return false;
    }
    // depois de abrir: a tela antiga, ao fechar, tira o jogador da lista
    abertos().get_or_insert_with(HashMap::new).insert(uuid, mob.id());
    PENDENTE.with(|p| p.take()).into_iter().for_each(|(u, m)| {
        if u == uuid {
            preencher(h, u, m);
        }
    });
    true
}

std::thread_local! {
    /// A tela que abriu antes de `open_storage` saber de qual mob ela é.
    static PENDENTE: std::cell::Cell<Option<(u128, MenuRef)>> = const { std::cell::Cell::new(None) };
}

/// `player_container_open`: mostra nos espaços o que o mob guarda.
pub(crate) fn abriu(h: &mut dyn ServerHost, uuid: u128, tipo: &str, menu: Option<MenuRef>) {
    let (true, Some(menu)) = (tipo.starts_with(MENU), menu) else { return };
    let sabe = abertos().as_ref().is_some_and(|m| m.contains_key(&uuid));
    if sabe {
        preencher(h, uuid, menu);
    } else {
        PENDENTE.with(|p| p.set(Some((uuid, menu))));
    }
}

fn preencher(h: &mut dyn ServerHost, uuid: u128, menu: MenuRef) {
    let Some(mob) = abertos().as_ref().and_then(|m| m.get(&uuid).copied()).and_then(|id| h.entity(id)) else { return };
    let lista = itens(h, mob);
    let r = h.transaction(|h, tx| {
        for (&slot, (item, n)) in &lista {
            if !matches!((ItemPlace::MenuSlot { menu, slot }).insert(h, tx, item, *n), Ok(k) if k == *n) {
                return Err(());
            }
        }
        Ok(())
    });
    if r.is_err() {
        eprintln!("[/*MOD*/] o baú do mob não pôde ser mostrado");
    }
}

fn igual(tem: Option<&(ItemResource, u32)>, tela: &Option<ItemStack>) -> bool {
    match (tem, tela) {
        (None, None) => true,
        (Some((item, n)), Some(s)) => *n == s.count() && *item == ItemResource::of(s),
        _ => false,
    }
}

fn mudou(h: &mut dyn ServerHost, event: &MenuSlotChangedEvent<'_>) -> Result<(), &'static str> {
    let uuid = event.context.player.ok_or("sem jogador")?;
    let id = abertos().as_ref().and_then(|m| m.get(&uuid).copied()).ok_or("nenhum mob aberto")?;
    let mob = h.entity(id).filter(|e| e.is_alive(&*h).unwrap_or(false)).ok_or("o mob sumiu")?;
    let perto = match (mob.position(&*h), h.player(uuid).and_then(|p| p.entity().position(&*h))) {
        (Some(a), Some(b)) => (0..3).map(|i| (a[i] - b[i]).powi(2)).sum::<f64>() < 144.0,
        _ => false,
    };
    let mut lista = itens(h, mob);
    let mut mexeu = false;
    for c in event.changed.iter().filter(|c| c.container == MenuContainer::Main) {
        if igual(lista.get(&c.slot), &c.after) {
            continue; // a tela sendo preenchida ao abrir
        }
        if !igual(lista.get(&c.slot), &c.before) {
            return Err("a tela não mostrava o que o mob tem");
        }
        match &c.after {
            Some(s) => {
                lista.insert(c.slot, (ItemResource::of(s), s.count()));
            }
            None => {
                lista.remove(&c.slot);
            }
        }
        mexeu = true;
    }
    if !mexeu {
        return Ok(());
    }
    if !perto {
        return Err("o mob está longe");
    }
    if gravar(h, mob, lista) { Ok(()) } else { Err("não gravou") }
}

struct Guarda;

#[mod_api::sunrise_part]
impl mod_api::MenuPart for Guarda {
    fn menu_slot_changed(&self, host: &mut dyn ServerHost, event: &mut MenuSlotChangedEvent<'_>) {
        if let Err(e) = mudou(host, event) {
            eprintln!("[/*MOD*/] baú do mob, toque desfeito: {e}");
            // uma escrita inválida faz o jogo desfazer o toque inteiro
            event.outputs.push(MenuSlotWrite::new(MenuContainer::Player, 0, None));
        }
    }
}

pub fn storage_count(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.map_or(0.0, |e| itens(h, e).values().map(|(_, n)| f64::from(*n)).sum())
}

/// Solta tudo no chão e esvazia. Primeiro esvazia: um erro perde a tela, nunca duplica.
pub fn drop_storage(h: &mut dyn ServerHost, e: Ent) {
    let Some(mob) = e else { return };
    let lista = itens(h, mob);
    let (Some(level), Some(p)) = (mob.level(&*h), mob.position(&*h)) else { return };
    if lista.is_empty() || !gravar(h, mob, StackList::new()) {
        return;
    }
    for (item, mut n) in lista.into_values() {
        while n > 0 {
            let leva = n.min(64);
            n -= leva;
            if let Some(pilha) = item.to_stack(leva) {
                let _ = level.spawn_item(h, p[0], p[1] + 0.5, p[2], pilha, 10);
            }
        }
    }
}

fn tela(linhas: usize) -> MenuScreen {
    let lugar = |i: usize| [8.0 + 18.0 * (i % 9) as f32, 18.0 + 18.0 * (i / 9) as f32];
    let fim = 18.0 + 18.0 * linhas as f32;
    let slots = (0..linhas * 9).map(|i| Some(ScreenSlot { position: lugar(i), no_item_icon: None })).collect();
    let layout = MenuScreenLayout { width: 176.0, height: fim + 96.0, slots, inventory_x: 8.0, inventory_y: fim + 14.0, ..Default::default() };
    MenuScreen::new(layout).with_draw(move |_, frame, draw| {
        for i in 0..linhas * 9 {
            let [x, y] = [frame.origin[0] + lugar(i)[0] - 1.0, frame.origin[1] + lugar(i)[1] - 1.0];
            let _ = draw.fill([x, y, 18.0, 18.0], 0xFFFF_FFFF);
            let _ = draw.fill([x, y, 17.0, 17.0], 0xFF37_3737);
            let _ = draw.fill([x + 1.0, y + 1.0, 16.0, 16.0], 0xFF8B_8B8B);
        }
    })
}
