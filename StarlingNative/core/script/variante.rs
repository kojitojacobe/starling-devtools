//! Variantes de aparência dos mobs ([visual.variants]): o script troca com :set_variant() e todos
//! os jogadores veem. O servidor guarda o nome no próprio mob (fica no save) e manda a quem está
//! perto; o desenho pergunta a `aparencia`. Copiado para o mod como `src/sm_variante.rs`.

use std::collections::HashMap;
use std::sync::{OnceLock, RwLock};

use mod_api::{
    AttachmentCodec, AttachmentDescriptor, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries,
    AttachmentSyncCodec, ClientHost, CodecContext, Compound, EntityRenderState, Holder, JavaString, Registrar, Tag,
};

use crate::geckolib::{Layer, Look};

struct Variante {
    mob: &'static str,
    nome: &'static str,
    /// `None`: o modelo do mob.
    modelo: Option<&'static str>,
    /// Mais de uma: tocam em sequência, `ticks` cada.
    texturas: &'static [&'static str],
    /// Vazio (não brilha), um só ou um para cada textura.
    brilhos: &'static [&'static str],
    /// [visual.layers]: (textura, brilha, o pedaço da textura inteira que ela cobre, em UV).
    camadas: &'static [Camada],
    ticks: f32,
}

const VARIANTES: &[Variante] = &[/*VARIANTES*/];

type Camada = (&'static str, bool, Option<[f32; 4]>);

/// As camadas com `options`: (mob, camada, opção, o desenho), na ordem em que são pintadas.
const OPCOES: &[(&str, &str, &str, Camada)] = &[/*OPCOES*/];

// ---- o que fica guardado no mob: "aparência|camada=opção|..." (aparência "" = a normal)

fn separar(guardado: &str) -> (&str, impl Iterator<Item = (&str, &str)>) {
    let mut partes = guardado.split('|');
    (partes.next().unwrap_or(""), partes.filter_map(|p| p.split_once('=')))
}

#[allow(dead_code)]
fn juntar<'a>(nome: &str, ligadas: impl Iterator<Item = (&'a str, &'a str)>) -> String {
    ligadas.fold(nome.to_string(), |s, (camada, opcao)| format!("{s}|{camada}={opcao}"))
}

static CHAVE: OnceLock<AttachmentKey<String>> = OnceLock::new();

fn escrever(nome: &str) -> Option<Compound> {
    (!nome.is_empty()).then(|| [("v".into(), Tag::String(JavaString::from(nome)))].into())
}

fn ler(c: &Compound, _: &CodecContext) -> Result<String, AttachmentError> {
    Ok(match c.get(&"v".into()) {
        Some(Tag::String(nome)) => nome.to_string_lossy(),
        _ => String::new(),
    })
}

pub fn register(registrar: &mut dyn Registrar) {
    let salvo = AttachmentCodec { encode: |nome: &String, _| Ok(escrever(nome)), decode: ler };
    // na rede o vazio também vai: sem ele, voltar ao normal não chegaria a quem está vendo
    let rede = AttachmentSyncCodec {
        encode: |nome: &String, _, _| Ok(Some([("v".into(), Tag::String(JavaString::from(nome.as_str())))].into())),
        decode: ler,
    };
    let tipo = AttachmentDescriptor::new("/*MOD*/:variant", String::new).serialize(salvo).sync(rede);
    match registrar.register_attachment_type(tipo) {
        Ok(chave) => {
            let _ = CHAVE.set(chave);
        }
        Err(e) => eprintln!("[/*MOD*/] variant recusado: {e:?}"),
    }
}
/*PONTES*/
// ---- jogo de quem vê

static VISTOS: RwLock<Option<HashMap<u32, String>>> = RwLock::new(None);

/// No tick do cliente: guarda o que chegou do servidor.
pub fn client_tick(host: &dyn ClientHost) {
    let Some(chave) = CHAVE.get() else { return };
    let Ok(todos) = host.query(chave) else { return };
    let mut novos = HashMap::new();
    let mut linhas = todos.iter();
    while let Ok(Some(linha)) = linhas.try_next() {
        let AttachmentHolder::Entity(e) = linha.holder else { continue };
        if let Ok(nome) = host.attachment_read_scope().and_then(|sc| linha.with_value(sc, String::clone))
            && !nome.is_empty()
        {
            novos.insert(e.id(), nome);
        }
    }
    *VISTOS.write().unwrap_or_else(|p| p.into_inner()) = Some(novos);
}

/// A aparência do mob neste quadro; `None` é a normal, de [visual].
pub fn aparencia(mob: &str, e: &EntityRenderState) -> Option<Look> {
    let vistos = VISTOS.read().unwrap_or_else(|p| p.into_inner());
    let (nome, ligadas) = separar(vistos.as_ref()?.get(&e.id)?);
    let ligadas: Vec<_> = ligadas.collect();
    let v = VARIANTES.iter().find(|v| v.mob == mob && v.nome == nome)?;
    let quadro = (e.age.max(0.0) / v.ticks) as usize % v.texturas.len();
    Some(Look {
        model: v.modelo.map(str::to_string),
        texture: v.texturas[quadro].to_string(),
        glow: v.brilhos.get(quadro).or(v.brilhos.last()).map(|s| s.to_string()),
        layers: v
            .camadas
            .iter()
            .chain(OPCOES.iter().filter(|o| o.0 == mob && ligadas.contains(&(o.1, o.2))).map(|o| &o.3))
            .map(|&(sprite, glow, region)| Layer { sprite: sprite.to_string(), glow, tint: 0xFFFFFF, region })
            .collect(),
    })
}
