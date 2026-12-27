//! Arquivos carregados (o `GeckoLibCache`): todo `assets/<mod>/geo/**/*.geo.json` e
//! `assets/<mod>/animations/**/*.animation.json` dos pacotes de recursos ativos, guardados pelo
//! ID completo (`mymod:geo/entity/coisa.geo.json`).
//!
//! O carregamento precisa de um `host` com acesso a recursos: chame [`reload`] no
//! `client_setup` e no `client_resources_reloaded`. O mod-biblioteca `rustgeckolib` já faz isso;
//! numa cópia dentro do seu mod, faça você (ou chame [`client_tick`] no `client_tick_pre`,
//! que também carrega o que ainda faltar).

use super::animation::{self, AnimationFile};
use super::geo::{self, GeoModel};
use mod_api::prelude::ResourcesHost;
use mod_api::{Identifier, PackType};
use std::collections::{HashMap, HashSet};
use std::io::Read;
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Arc, Mutex, RwLock};

#[derive(Default)]
struct Store {
    models: HashMap<String, Arc<GeoModel>>,
    animations: HashMap<String, Arc<AnimationFile>>,
    /// Pedidos de arquivos fora de `geo/` e `animations/` (ou que ainda não existiam).
    wanted: HashSet<String>,
    errors: Vec<String>,
}

static STORE: RwLock<Option<Store>> = RwLock::new(None);
/// Algo pediu um arquivo que ainda não está carregado.
static PENDING: AtomicBool = AtomicBool::new(true);
static LOADED_ONCE: AtomicBool = AtomicBool::new(false);
/// Conta as recargas: muda quando os arquivos mudam.
static GENERATION: AtomicU64 = AtomicU64::new(0);
static MISSING: Mutex<Option<HashSet<String>>> = Mutex::new(None);

/// Modelo carregado com esse ID (`mymod:geo/entity/coisa.geo.json`). `None` enquanto não
/// carregou: o pedido fica guardado para a próxima carga.
pub fn model(id: &str) -> Option<Arc<GeoModel>> {
    lookup(id, |s| s.models.get(id).cloned())
}

/// Arquivo de animações com esse ID (`mymod:animations/entity/coisa.animation.json`).
pub fn animations(id: &str) -> Option<Arc<AnimationFile>> {
    lookup(id, |s| s.animations.get(id).cloned())
}

fn lookup<T>(id: &str, get: impl FnOnce(&Store) -> Option<T>) -> Option<T> {
    {
        let g = STORE.read().unwrap_or_else(|p| p.into_inner());
        if let Some(s) = g.as_ref() {
            if let Some(v) = get(s) {
                return Some(v);
            }
            // já procurado e não existe: não tenta de novo a cada quadro
            if s.wanted.contains(id) {
                return None;
            }
        }
    }
    want(id);
    None
}

fn want(id: &str) {
    let mut m = MISSING.lock().unwrap_or_else(|p| p.into_inner());
    let set = m.get_or_insert_with(HashSet::new);
    if set.insert(id.to_string()) {
        PENDING.store(true, Ordering::Relaxed);
    }
}

/// Número da carga atual (muda a cada [`reload`]).
pub fn generation() -> u64 {
    GENERATION.load(Ordering::Relaxed)
}

/// Erros da última carga (arquivo e motivo).
pub fn errors() -> Vec<String> {
    let g = STORE.read().unwrap_or_else(|p| p.into_inner());
    g.as_ref().map(|s| s.errors.clone()).unwrap_or_default()
}

fn open<H: ResourcesHost + ?Sized>(host: &H, id: &str) -> Result<Option<String>, String> {
    let ident = Identifier::parse(id).map_err(|e| format!("{e:?}"))?;
    match host.open_resource(PackType::ClientResources, &ident) {
        Ok(Some(mut r)) => {
            let mut text = String::new();
            r.read_to_string(&mut text).map_err(|e| e.to_string())?;
            Ok(Some(text))
        }
        Ok(None) => Ok(None),
        Err(e) => Err(format!("{e:?}")),
    }
}

fn load_one<H: ResourcesHost + ?Sized>(host: &H, id: &str, store: &mut Store) {
    let text = match open(host, id) {
        Ok(Some(t)) => t,
        Ok(None) => return,
        Err(e) => {
            store.errors.push(format!("{id}: {e}"));
            return;
        }
    };
    if id.ends_with(".animation.json") || id.contains(":animations/") {
        match animation::parse(&text) {
            Ok(f) => {
                for e in &f.errors {
                    store.errors.push(format!("{id}: {e}"));
                }
                store.animations.insert(id.to_string(), Arc::new(f));
            }
            Err(e) => store.errors.push(format!("{id}: {e}")),
        }
    } else {
        match geo::parse(&text) {
            Ok(m) => {
                store.models.insert(id.to_string(), Arc::new(m));
            }
            Err(e) => store.errors.push(format!("{id}: {e}")),
        }
    }
}

/// Lê de novo todos os modelos e animações. Chame no `client_setup` e no
/// `client_resources_reloaded` (o `host` desses hooks lê recursos).
pub fn reload<H: ResourcesHost + ?Sized>(host: &H) {
    super::texture::reload();
    super::faces::reload();
    let mut store = Store::default();
    let mut ids: Vec<Identifier> = host.list_resources(PackType::ClientResources, "geo", ".geo.json");
    ids.extend(host.list_resources(PackType::ClientResources, "animations", ".animation.json"));
    // arquivos pedidos fora das pastas padrão, e os pedidos de antes
    let extra: Vec<String> = {
        let m = MISSING.lock().unwrap_or_else(|p| p.into_inner());
        let old = STORE.read().unwrap_or_else(|p| p.into_inner());
        let mut v: Vec<String> = m.as_ref().map(|s| s.iter().cloned().collect()).unwrap_or_default();
        if let Some(o) = old.as_ref() {
            v.extend(o.wanted.iter().cloned());
        }
        v
    };
    for id in &ids {
        load_one(host, id.as_str(), &mut store);
    }
    for id in extra {
        if !store.models.contains_key(&id) && !store.animations.contains_key(&id) {
            load_one(host, &id, &mut store);
        }
        store.wanted.insert(id);
    }
    for e in &store.errors {
        eprintln!("[geckolib] {e}");
    }
    *STORE.write().unwrap_or_else(|p| p.into_inner()) = Some(store);
    if let Some(m) = MISSING.lock().unwrap_or_else(|p| p.into_inner()).as_mut() {
        m.clear();
    }
    PENDING.store(false, Ordering::Relaxed);
    LOADED_ONCE.store(true, Ordering::Relaxed);
    GENERATION.fetch_add(1, Ordering::Relaxed);
}

/// Carrega só o que foi pedido e ainda falta (barato quando não falta nada).
pub fn load_pending<H: ResourcesHost + ?Sized>(host: &H) {
    if !PENDING.load(Ordering::Relaxed) {
        return;
    }
    if !LOADED_ONCE.load(Ordering::Relaxed) {
        reload(host);
        return;
    }
    let missing: Vec<String> = MISSING.lock().unwrap_or_else(|p| p.into_inner()).as_mut().map(|s| s.drain().collect()).unwrap_or_default();
    PENDING.store(false, Ordering::Relaxed);
    if missing.is_empty() {
        return;
    }
    let mut g = STORE.write().unwrap_or_else(|p| p.into_inner());
    let store = g.get_or_insert_with(Store::default);
    for id in missing {
        load_one(host, &id, store);
        store.wanted.insert(id);
    }
    GENERATION.fetch_add(1, Ordering::Relaxed);
}
