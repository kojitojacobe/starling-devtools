//! Métodos de enfeites flutuantes, formas de partículas, avisos para todos e times.
//! Copiado para o mod como `src/sm_visual.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::f64::consts::TAU;
use core::ops::ControlFlow;

use mod_api::{DisplayRef, ParticleOptions, ServerHost, SoundSource, Text};

use crate::sm_rt::*;

fn enfeite(h: &dyn ServerHost, e: Ent) -> Option<DisplayRef> {
    e.and_then(|e| h.display(e))
}

/// Quantas partículas desenhar (no máximo 200 por chamada, para não pesar no celular).
fn pontos(n: f64) -> usize {
    n.clamp(1.0, 200.0) as usize
}

fn desenhar(h: &mut dyn ServerHost, e: Ent, id: &str, lugares: Vec<V3>) {
    for p in lugares {
        particles_at(h, e, id, Pt::V(p), 1.0, [0.0; 3]);
    }
}

/// Rotação em graus nos eixos x, y e z como quaternion [x, y, z, w].
fn giro(graus: V3) -> [f32; 4] {
    let [x, y, z] = graus.map(|g| (g * 0.5).to_radians());
    let ((sx, cx), (sy, cy), (sz, cz)) = (x.sin_cos(), y.sin_cos(), z.sin_cos());
    [
        sx * cy * cz + cx * sy * sz,
        cx * sy * cz - sx * cy * sz,
        cx * cy * sz + sx * sy * cz,
        cx * cy * cz - sx * sy * sz,
    ]
    .map(|v| v as f32)
}

/// Pontos nas 12 arestas da caixa, no máximo 200.
fn arestas(a: V3, b: V3, passo: f64) -> Vec<V3> {
    let mut saida = Vec::new();
    for eixo in 0..3 {
        let (u, w) = ((eixo + 1) % 3, (eixo + 2) % 3);
        let n = ((b[eixo] - a[eixo]).abs() / passo).ceil().clamp(1.0, 16.0) as i32;
        for (cu, cw) in [(a[u], a[w]), (b[u], a[w]), (a[u], b[w]), (b[u], b[w])] {
            for i in 0..=n {
                let mut p = [0.0; 3];
                p[eixo] = a[eixo] + (b[eixo] - a[eixo]) * f64::from(i) / f64::from(n);
                p[u] = cu;
                p[w] = cw;
                saida.push(p);
            }
        }
    }
    saida.truncate(204);
    saida
}

pub fn is_display(h: &mut dyn ServerHost, e: Ent) -> bool {
    enfeite(h, e).is_some()
}

pub fn set_display_background(h: &mut dyn ServerHost, e: Ent, cor: u32, opacidade: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_background(h, ((((opacidade.clamp(0.0, 1.0) * 255.0) as u32) << 24) | (cor & 0x00FF_FFFF)) as i32)
}

pub fn set_display_alignment(h: &mut dyn ServerHost, e: Ent, modo: &str) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    use mod_api::TextAlignment as A;
    d.set_alignment(h, match modo {
        "left" => A::Left,
        "right" => A::Right,
        _ => A::Center,
    })
}

pub fn set_display_light(h: &mut dyn ServerHost, e: Ent, luz: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    let l = luz.clamp(0.0, 15.0) as u8;
    d.set_brightness(h, Some((l, l)))
}

pub fn set_display_glow_color(h: &mut dyn ServerHost, e: Ent, cor: u32) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_glow_color_override(h, (cor & 0x00FF_FFFF) as i32)
}

pub fn set_display_line_width(h: &mut dyn ServerHost, e: Ent, pixels: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_line_width(h, pixels.clamp(1.0, 4000.0) as i32)
}

pub fn set_display_opacity(h: &mut dyn ServerHost, e: Ent, opacidade: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_text_opacity(h, ((opacidade.clamp(0.0, 1.0) * 255.0) as u8) as i8)
}

pub fn set_display_text_shadow(h: &mut dyn ServerHost, e: Ent, ligada: bool) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_text_shadow(h, ligada)
}

pub fn set_display_see_through(h: &mut dyn ServerHost, e: Ent, ligado: bool) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_see_through(h, ligado)
}

pub fn set_display_range(h: &mut dyn ServerHost, e: Ent, vezes: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_view_range(h, vezes.clamp(0.0, 64.0) as f32)
}

pub fn set_display_ground_shadow(h: &mut dyn ServerHost, e: Ent, raio: f64, forca: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_shadow_radius(h, raio.clamp(0.0, 64.0) as f32) && d.set_shadow_strength(h, forca.clamp(0.0, 1.0) as f32)
}

pub fn set_display_smooth(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_teleport_duration(h, ticks.clamp(0.0, 59.0) as i32)
}

pub fn set_display_offset(h: &mut dyn ServerHost, e: Ent, deslocamento: V3) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    let (Some(mut t), Some(v)) = (d.transformation(&*h), finite(deslocamento)) else { return false };
    t.translation = v.map(|x| x as f32);
    d.set_transformation(h, t)
}

pub fn set_display_tilt(h: &mut dyn ServerHost, e: Ent, graus: V3) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    let (Some(mut t), Some(v)) = (d.transformation(&*h), finite(graus)) else { return false };
    t.left_rotation = giro(v);
    d.set_transformation(h, t)
}

pub fn animate_display(h: &mut dyn ServerHost, e: Ent, tamanho: V3, deslocamento: V3, ticks: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    let (Some(mut t), Some(s), Some(v)) = (d.transformation(&*h), finite(tamanho), finite(deslocamento)) else { return false };
    t.scale = s.map(|x| x.clamp(-64.0, 64.0) as f32);
    t.translation = v.map(|x| x as f32);
    let _ = d.set_start_interpolation(h, 0);
    let _ = d.set_interpolation_duration(h, ticks.clamp(0.0, 72000.0) as i32);
    d.set_transformation(h, t)
}

pub fn set_display_block(h: &mut dyn ServerHost, e: Ent, bloco_id: &str) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    h.block_state_id(bloco_id).is_some_and(|s| d.set_block_state(h, s))
}

pub fn set_display_item(h: &mut dyn ServerHost, e: Ent, item: &str) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    let Some(s) = pilha(&*h, item, 1.0) else { return false };
    d.set_item(h, Some(s)).is_ok()
}

pub fn particle_line(h: &mut dyn ServerHost, e: Ent, particula: &str, ate: Pt, quantidade: f64) {
    let Some(b) = pt(&*h, ate) else { return };
    let a = eye_pos(&*h, e);
    let n = pontos(quantidade);
    desenhar(h, e, particula, (0..n).map(|i| v_add(a, v_mul(v_sub(b, a), i as f64 / (n - 1).max(1) as f64))).collect());
}

pub fn particle_ring(h: &mut dyn ServerHost, e: Ent, particula: &str, ponto: Pt, raio: f64, quantidade: f64) {
    let Some(c) = pt(&*h, ponto) else { return };
    let n = pontos(quantidade);
    desenhar(h, e, particula, (0..n).map(|i| {
        let g = i as f64 / n as f64 * TAU;
        [c[0] + g.cos() * raio, c[1], c[2] + g.sin() * raio]
    }).collect());
}

pub fn particle_sphere(h: &mut dyn ServerHost, e: Ent, particula: &str, ponto: Pt, raio: f64, quantidade: f64) {
    let Some(c) = pt(&*h, ponto) else { return };
    let n = pontos(quantidade);
    desenhar(h, e, particula, (0..n).map(|i| {
        let y = 1.0 - 2.0 * (i as f64 + 0.5) / n as f64;
        let (r, g) = ((1.0 - y * y).sqrt(), i as f64 * 2.399_963);
        [c[0] + g.cos() * r * raio, c[1] + y * raio, c[2] + g.sin() * r * raio]
    }).collect());
}

pub fn particle_spiral(h: &mut dyn ServerHost, e: Ent, particula: &str, ponto: Pt, raio: f64, altura: f64, voltas: f64, quantidade: f64) {
    let Some(c) = pt(&*h, ponto) else { return };
    let n = pontos(quantidade);
    desenhar(h, e, particula, (0..n).map(|i| {
        let k = i as f64 / n as f64;
        let g = k * TAU * voltas;
        [c[0] + g.cos() * raio, c[1] + k * altura, c[2] + g.sin() * raio]
    }).collect());
}

pub fn particle_box(h: &mut dyn ServerHost, e: Ent, particula: &str, de: Pt, ate: Pt, passo: f64) {
    let (Some(a), Some(b)) = (pt(&*h, de), pt(&*h, ate)) else { return };
    desenhar(h, e, particula, arestas(a, b, passo.clamp(0.1, 8.0)));
}

pub fn particle_burst(h: &mut dyn ServerHost, e: Ent, particula: &str, ponto: Pt, velocidade: f64, quantidade: f64) {
    let Some(c) = pt(&*h, ponto) else { return };
    let (Some(k), Some(l)) = (particle_key(particula), e.and_then(|e| e.level(&*h))) else { return };
    let _ = l.send_particles(h, &ParticleOptions::simple(k), None, c, [0.05; 3], velocidade.clamp(0.0, 10.0), pontos(quantidade) as i32);
}

pub fn broadcast_sound(h: &mut dyn ServerHost, e: Ent, som: &str, volume: f64, tom: f64) {
    let _ = e;
    for p in h.players().server_players() {
        let _ = p.play_sound(h, som, SoundSource::Master, volume as f32, tom as f32);
    }
}

pub fn sound_behind(h: &mut dyn ServerHost, e: Ent, som: &str, distancia: f64, volume: f64, tom: f64) {
    let g = (yaw(&*h, e) + 270.0).to_radians();
    let c = eye_pos(&*h, e);
    play_sound_at(h, e, Pt::V([c[0] + g.cos() * distancia, c[1], c[2] + g.sin() * distancia]), som, volume, tom);
}

pub fn broadcast_title(h: &mut dyn ServerHost, e: Ent, titulo: &str, subtitulo: &str, ticks: f64) {
    let _ = e;
    for p in h.players().server_players() {
        show_title(h, Some(p.entity()), titulo, subtitulo, ticks);
    }
}

pub fn broadcast_action_bar(h: &mut dyn ServerHost, e: Ent, texto: &str) {
    let _ = e;
    for p in h.players().server_players() {
        action_bar(h, Some(p.entity()), texto);
    }
}

pub fn set_team_prefix(h: &mut dyn ServerHost, e: Ent, time: &str, texto: &str) -> bool {
    let _ = e;
    h.team(time).is_some_and(|t| t.set_prefix(h, Text::literal(texto)).is_ok())
}

pub fn set_team_suffix(h: &mut dyn ServerHost, e: Ent, time: &str, texto: &str) -> bool {
    let _ = e;
    h.team(time).is_some_and(|t| t.set_suffix(h, Text::literal(texto)).is_ok())
}

pub fn set_friendly_fire(h: &mut dyn ServerHost, e: Ent, time: &str, ligado: bool) -> bool {
    let _ = e;
    h.team(time).is_some_and(|t| t.set_friendly_fire(h, ligado))
}

pub fn set_team_name_tags(h: &mut dyn ServerHost, e: Ent, time: &str, quem: &str) -> bool {
    let _ = e;
    use mod_api::TeamVisibility as V;
    let q = match quem {
        "never" => V::Never,
        "own_team" => V::HideForOtherTeams,
        "other_teams" => V::HideForOwnTeam,
        _ => V::Always,
    };
    h.team(time).is_some_and(|t| t.set_name_tag_visibility(h, q))
}

pub fn set_team_collision(h: &mut dyn ServerHost, e: Ent, time: &str, ligada: bool) -> bool {
    let _ = e;
    use mod_api::CollisionRule as C;
    h.team(time).is_some_and(|t| t.set_collision_rule(h, if ligada { C::Always } else { C::Never }))
}

pub fn team_size(h: &mut dyn ServerHost, e: Ent, time: &str) -> f64 {
    let _ = e;
    let mut n = 0u32;
    if let Some(t) = h.team(time) {
        let _ = t.visit_members(&*h, &mut |_| {
            n += 1;
            ControlFlow::Continue(())
        });
    }
    f64::from(n)
}

pub fn set_team_title(h: &mut dyn ServerHost, e: Ent, time: &str, texto: &str) -> bool {
    let _ = e;
    h.team(time).is_some_and(|t| t.set_display_name(h, Text::literal(texto)).is_ok())
}

pub fn set_team_see_invisible(h: &mut dyn ServerHost, e: Ent, time: &str, ligado: bool) -> bool {
    let _ = e;
    h.team(time).is_some_and(|t| t.set_see_friendly_invisibles(h, ligado))
}

pub fn set_team_death_messages(h: &mut dyn ServerHost, e: Ent, time: &str, quem: &str) -> bool {
    let _ = e;
    use mod_api::TeamVisibility as V;
    let q = match quem {
        "never" => V::Never,
        "own_team" => V::HideForOtherTeams,
        "other_teams" => V::HideForOwnTeam,
        _ => V::Always,
    };
    h.team(time).is_some_and(|t| t.set_death_message_visibility(h, q))
}

pub fn set_display_size(h: &mut dyn ServerHost, e: Ent, largura: f64, altura: f64) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    d.set_width(h, largura.clamp(0.0, 64.0) as f32) && d.set_height(h, altura.clamp(0.0, 64.0) as f32)
}

pub fn set_display_item_mode(h: &mut dyn ServerHost, e: Ent, modo: &str) -> bool {
    let Some(d) = enfeite(h, e) else { return false };
    use mod_api::ItemDisplayContext as I;
    let modo = match modo {
        "gui" => I::Gui,
        "head" => I::Head,
        "fixed" => I::Fixed,
        "first_person" => I::FirstPersonRightHand,
        "third_person" => I::ThirdPersonRightHand,
        _ => I::Ground,
    };
    d.set_item_context(h, modo)
}
