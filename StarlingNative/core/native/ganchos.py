"""Ganchos da 2.0.0: liga cada gatilho ou evento novo ao hook do Starling.

- EVENTO: gatilhos de função que rodam pela fila (core/script/metodos/evento.rs).
- ESTADO: gatilhos de função comparados a cada tick do jogador.
- MOB, ITEM e BLOCO: eventos de script que rodam na hora, dentro do hook.

Vários recursos podem usar o mesmo hook. Por isso nada aqui escreve o método direto: `inserir` junta
as linhas no método que já existe ou cria um com a assinatura de core/native/assinaturas.py.
"""
from __future__ import annotations

import json
import re

from .assinaturas import ASSINATURAS

SERVIDOR = "&mut dyn ServerHost"
JOGADOR = '"minecraft:player"'


# ---------------------------------------------------------------- gatilhos pela fila
# gatilho -> (hook, condição, quem, posição, id, valor[, uma vez por tick]).
#   quem:  "J:x" uuid | "E:x" entidade (só roda se for jogador) | "?x" Option<PlayerRef>
#          "A" quem está agindo | "P:mundo" o mais perto da posição | "PE:x" o mais perto da entidade
#          "T:mundo" todos do mundo
#   mundo: "" não informado | "n:x" &str | "d:x" LevelDimension | "l:x" LevelRef
#   posição: "" | "b:x" [i32; 3] | "p:x" BlockPos | "v:x" [f64; 3]
#   id:    "" | "s:x" &str | "b:x" BlockState | "i:x" pilha de item | "e:x" EffectKey | "o:x" Option<ItemKey>
ACTING = "A"
EVENTO = {
    # ---- lote 1: o jogador
    "attack": ("attack_entity", "", ACTING, "v:event.pos", "s:event.kind", ""),
    "interact_entity": ("entity_interact_specific", "", ACTING, "", "s:event.kind", ""),
    "critical": ("critical_hit", "event.critical", ACTING, "", "s:event.target_kind", "event.damage_multiplier"),
    "sweep": ("sweep_attack", "event.sweeping", ACTING, "", "s:event.target", ""),
    "hit_block": ("left_click_block", "", ACTING, "b:event.pos", "b:event.state", ""),
    "use_block": ("right_click_block", "event.click.hand == mod_api::Hand::Main", ACTING, "b:event.click.pos",
                  "s:sm_rt::block_at(&**h, Some(p.entity()), sm_rt::Pt::V(sm_rt::centro(event.click.pos)))", ""),
    "break_block": ("player_destroyed_block", "", ACTING, "b:event.pos", "b:event.state", ""),
    "place_block": ("entity_place", "", "E?:event.placer.map(|e| e.id())", "p:event.pos", "b:event.state", ""),
    "shoot": ("arrow_loose", "", ACTING, "", "i:event.stack", "event.charge"),
    "bucket_fill": ("fill_bucket", "", ACTING, "b:event.pos", "", ""),
    "bonemeal": ("bonemeal", "", "J?:event.player", "p:event.pos", "b:event.state", ""),
    "trample": ("farmland_trample", "", "E:event.entity.id()", "p:event.pos", "b:event.state", "event.fall_distance"),
    "smelt": ("item_smelted", "", "J:event.player.uuid()", "", "i:event.stack", "event.amount_removed"),
    "item_used_up": ("player_destroy_item", "", "J:event.player", "", "i:event.original", "event.original.count()"),
    "use_start": ("living_entity_use_item_start", "", "E?:event.entity.map(|i| i as u32)", "", "i:event.stack", "event.duration"),
    "use_release": ("living_entity_use_item_stop", "", "E?:event.entity.map(|i| i as u32)", "", "i:event.stack", "event.duration"),
    "consume": ("living_entity_use_item_finish", "", "E?:event.entity.map(|i| i as u32)", "", "i:event.stack", ""),
    "trade_done": ("trade_with_villager", "", ACTING, "", "i:event.offer.result", "event.offer.result.count()"),
    "stop_spectating": ("player_stop_spectating_entity", "", "J:event.player", "", "", ""),
    "ender_pearl": ("ender_pearl_teleport", "", "E:event.owner.id()", "v:*event.target", "", "event.damage"),
    "chorus_teleport": ("item_consumption_teleport", "", "U:event.consumer.id()", "v:event.from", "i:event.consumed", ""),
    "use_portal": ("entity_travel_to_dimension", 'event.cause != "teleport"', "E:event.entity.id()", "", "s:event.cause", ""),
    "death_respawn": ("player_clone", "event.was_death", "J:event.player", "", "", ""),
    "end_return": ("player_clone", "!event.was_death", "J:event.player", "", "", ""),
    "bed_missing": ("player_respawn_position", "event.missing_respawn_block", "J:event.player.uuid()", "", "", ""),
    "inventory_change": ("player_inventory_changed", "", "J:event.player", "", "", ""),
    "stat": ("player_stat_award", "", "J:event.player", "", "s:event.stat", "event.value"),
    "see_entity": ("player_start_tracking", "", "J:event.player", "", "s:event.kind", ""),
    "lose_entity": ("player_stop_tracking", "", "J:event.player", "", "s:event.kind", ""),
    "anvil_prepare": ("anvil_update", "", "J:event.player", "b:event.pos", "", ""),
    "craft_prepare": ("prepare_item_craft", "", "J:event.player", "", "", ""),
    "enchant_prepare": ("prepare_item_enchant", "", "J:event.player", "b:event.pos", "", "event.costs[2]"),
    "run_command": ("player_command", "", "J:event.player", "", "s:event.command", ""),
    "ring_bell": ("bell_ring", "", "J?:event.player", "p:event.pos", "", ""),
    "play_note": ("note_block_play", "", "J?:event.player", "p:event.pos", "", "event.note"),
    "ignite_block": ("block_ignite", "", "J?:event.player", "p:event.pos", "s:event.cause", ""),
    "cauldron": ("cauldron_level_changed", "", "J?:event.player", "p:event.pos", "s:event.reason", "event.to_level"),
    "mount": ("entity_mount", f"event.kind == {JOGADOR} && event.mounting", "E:event.entity", "", "s:event.vehicle_kind", ""),
    "dismount": ("entity_mount", f"event.kind == {JOGADOR} && !event.mounting", "E:event.entity", "", "s:event.vehicle_kind", ""),
    "projectile_hit": ("projectile_impact", "", "E:event.owner", "v:event.at", "s:event.entity_kind", ""),
    "heal": ("living_heal", "", "E:event.entity", "", "", "event.amount"),
    "fall": ("living_fall", f"event.kind == {JOGADOR}", "E:event.entity", "", "", "event.distance"),
    "jump": ("living_jump", f"event.kind == {JOGADOR}", "E:event.entity", "", "", ""),
    "hurt": ("living_damage_post", f"event.kind == {JOGADOR}", "E:event.entity as u32", "", "s:event.source.damage_type",
             "event.container.health_damage()"),
    "deal_damage": ("living_damage_post", "event.source.causing > 0 && event.source.causing != event.entity",
                    "E:event.source.causing as u32", "", "s:event.kind", "event.container.health_damage()"),
    "shield_block": ("living_shield_block", f"event.kind == {JOGADOR} && event.block.blocked", "E:event.entity as u32", "",
                     "s:event.source.damage_type", "event.block.blocked_damage"),
    "totem": ("living_use_totem", f"event.kind == {JOGADOR}", "E:event.entity as u32", "", "i:event.stack", ""),
    "death": ("living_death_post", "", "J?:event.player", "", "s:event.damage_type", ""),
    "equip": ("living_equipment_change", "", "E:event.entity.id()", "", "?i:event.to", ""),
    "effect_add": ("mob_effect_added", "", "E:event.entity.id()", "", "e:event.new_effect.id",
                   "event.new_effect.amplifier + 1"),
    "effect_end": ("mob_effect_expired", "", "E:event.entity.id()", "", "e:event.effect", "event.amplifier + 1"),
    # ---- lote 2: o mundo
    "block_burn": ("block_burn", "", "P:d:event.dimension", "p:event.pos", "", ""),
    "leaves_decay": ("leaves_decay", "", "P:d:event.dimension", "p:event.pos", "", ""),
    "block_fade": ("block_fade", "", "P:d:event.dimension", "p:event.pos", "b:event.from", ""),
    "block_form": ("block_form", "", "P:d:event.dimension", "p:event.pos", "b:event.to", ""),
    "tree_grow": ("block_grow_feature", "event.feature.is_some()", "P:d:event.dimension", "p:event.pos",
                  "s:event.feature.as_deref().unwrap_or(\"\")", ""),
    "crop_grow": ("crop_grow_post", "", "P:d:event.dimension", "p:event.pos", "b:event.state", ""),
    "sponge": ("sponge_absorb", "", "P:d:event.dimension", "p:event.pos", "", ""),
    "piston": ("piston_post", "", "P:d:event.dimension", "p:event.piston", "", "event.push.len()"),
    "hopper_pickup": ("hopper_pickup_item", "", "P:d:event.dimension", "p:event.pos", "s:event.item", "event.count"),
    "portal_light": ("portal_spawn", "", "P:d:event.dimension", "p:event.pos", "", ""),
    "anvil_damage": ("anvil_damaged", "", "P:n:event.dimension", "b:event.pos", "s:event.to", ""),
    "beacon_on": ("beacon_state_change", "event.active", "P:n:event.dimension", "b:event.pos", "", ""),
    "beacon_off": ("beacon_state_change", "!event.active", "P:n:event.dimension", "b:event.pos", "", ""),
    "campfire_start": ("campfire_start", "", "P:", "b:event.pos", "s:event.item", ""),
    "block_cook": ("block_cook", "", "P:", "b:event.pos", "s:event.result", ""),
    "furnace_start": ("furnace_start_smelt", "", "P:", "b:event.pos", "s:event.item", ""),
    "furnace_smelt": ("furnace_smelt", "", "P:", "b:event.pos", "s:event.result", ""),
    "brewing_start": ("brewing_start", "", "P:", "b:event.pos", "s:event.ingredient", ""),
    "compost": ("compost_item", "", "P:", "b:event.pos", "s:event.item", ""),
    "crafter_craft": ("crafter_craft", "", "P:", "b:event.pos", "s:event.recipe", ""),
    "dispense_armor": ("block_dispense_armor", "", "P:n:event.dimension", "b:event.pos", "s:event.item", ""),
    "dispenser_shear": ("block_shear_entity", "", "P:n:event.dimension", "b:event.pos", "s:event.kind", ""),
    "creeper_charged": ("creeper_power", "", "PE:event.entity", "", "", ""),
    "crystal_destroyed": ("end_crystal_destroyed", "", "P:l:event.level", "p:event.pos", "", ""),
    "dragon_respawn": ("dragon_respawn_stage", "matches!(event.stage, mod_api::DragonRespawnStage::Start)", "T:l:event.level", "", "", ""),
    "mob_break_door": ("entity_break_door", "", "PE:event.entity", "b:event.pos", "s:event.kind", ""),
    "mob_change_block": ("entity_change_block", "", "PE:event.entity", "b:event.pos", "s:event.kind", ""),
    "exp_bottle": ("exp_bottle", "", "P:", "v:event.pos", "", "event.experience"),
    "explosion": ("explosion_prime", "", "P:", "v:event.center", "", "event.radius"),
    "firework": ("firework_explode", "", "P:", "v:event.pos", "", "event.bursts"),
    "item_despawn": ("item_expire", "", "PE:event.item.entity().id()", "", "o:event.item.with_stack(&*host, |s| s.item())", ""),
    "potion_splash": ("potion_splash", "", "P:", "v:event.pos", "s:event.item", ""),
    "raid_wave": ("raid_spawn_wave", "", "P:", "b:event.pos", "", "event.wave"),
    "raid_start": ("raid_state_change", 'event.state == "triggered"', "P:", "b:event.pos", "", ""),
    "raid_victory": ("raid_state_change", 'event.state == "victory"', "P:", "b:event.pos", "", ""),
    "raid_loss": ("raid_state_change", 'event.state == "loss"', "P:", "b:event.pos", "", ""),
    "sculk_bloom": ("sculk_bloom", "", "P:n:event.dimension", "b:event.pos", "", ""),
    "target_hit": ("target_hit", "", "P:n:event.dimension", "b:event.pos", "", "event.strength"),
    "vault_state": ("vault_change_state", "", "P:n:event.dimension", "b:event.pos", "s:event.state", ""),
    "vehicle_create": ("vehicle_create", "", "P:", "v:event.pos", "s:event.kind", ""),
    "vehicle_destroy": ("vehicle_destroy", "", "P:", "v:event.pos", "s:event.kind", ""),
    "wind_burst": ("wind_burst", "", "P:n:event.dimension", "v:event.center", "", ""),
    "mob_convert": ("living_conversion_post", "", "PE:event.converted", "", "s:event.converted_kind", ""),
    "weather_change": ("weather_change", "", "T:", "",
                       's:if event.thundering { "thunder" } else if event.raining { "rain" } else { "clear" }', ""),
    "time_skip": ("time_skip", "", "T:n:event.dimension", "", "s:event.cause", "event.to"),
    "night_skip": ("sleep_finished_time", "", "T:n:event.dimension", "", "", "event.new_time"),
    "difficulty_change": ("difficulty_changed", "", "T:", "", "s:event.to", ""),
    "game_rule_change": ("game_rule_changed", "", "T:", "", "s:event.rule",
                         "match event.value { mod_api::GameRuleValue::Bool(b) => i32::from(b), mod_api::GameRuleValue::Int(n) => n, _ => 0 }"),
    "spawn_change": ("spawn_change", "", "T:n:event.dimension", "b:event.pos", "", ""),
    "chunk_generate": ("chunk_load", "event.new", "P:n:event.dimension",
                       "v:[f64::from(event.chunk[0] * 16 + 8), 64.0, f64::from(event.chunk[1] * 16 + 8)]", "", ""),
}

# Lote 4 (metade): estados do jogador, comparados no server_tick (evento.rs::ler conhece cada nome).
ESTADO = ("sneak", "unsneak", "sprint_stop", "fly_stop", "swim", "swim_stop", "enter_water", "leave_water",
          "enter_lava", "leave_lava", "glide", "glide_stop", "catch_fire", "extinguish", "climb", "land",
          "raise_shield", "low_health", "full_health", "hungry", "rained_on", "day_start", "night_start",
          "biome_change", "chunk_change")


def _mundo(m: str) -> str:
    if not m:
        return "sm_evento::Mundo::Qualquer"
    tipo, x = m.split(":", 1)
    return {"n": f"sm_evento::Mundo::Nome({x}.to_string())", "d": f"sm_evento::Mundo::Fixo({x})",
            "l": f"sm_evento::Mundo::Nivel({x})"}[tipo]


def _pos(p: str) -> str:
    if not p:
        return "None"
    tipo, x = p.split(":", 1)
    return {"b": f"Some(sm_rt::centro({x}))", "p": f"Some(sm_rt::centro([{x}.x, {x}.y, {x}.z]))",
            "v": f"Some({x})"}[tipo]


def _nome(n: str) -> str:
    if not n:
        return "sm_evento::Nome::Vazio"
    tipo, x = n.split(":", 1)
    return {"s": f"sm_evento::Nome::Texto(({x}).to_string())" if " " in x else f"sm_evento::Nome::Texto({x}.to_string())",
            "b": f"sm_evento::Nome::Bloco({x})", "i": f"sm_evento::Nome::Item({x}.item())",
            "e": f"sm_evento::Nome::Efeito({x})",
            "o": f"{x}.map_or(sm_evento::Nome::Vazio, sm_evento::Nome::Item)",
            "?i": f"{x}.as_ref().map_or(sm_evento::Nome::Vazio, |s| sm_evento::Nome::Item(s.item()))"}[tipo]


def linhas_gatilho(gatilho: str, indice: int) -> str:
    """As linhas do hook que anotam o gatilho na fila."""
    hook, cond, quem, pos, nome, valor = EVENTO[gatilho]
    host = ASSINATURAS[hook][0]
    valor = f"({valor}) as f64" if valor else "0.0"
    resto = f"{_pos(pos)}, {_nome(nome)}, {valor}"
    conds = [cond] if cond else []
    if quem == ACTING:
        q = "sm_evento::Quem::Jogador(p.uuid())"
        if host.startswith("HostSide"):
            conds = ["let HostSide::Server(h) = &host", "let Some(p) = h.players().acting_player()", *conds]
        else:
            conds = ["let Some(p) = host.players().acting_player()", *conds]
    else:
        if host.startswith("HostSide"):
            conds.insert(0, "matches!(host, HostSide::Server(_))")
        elif "LoopContext" in host:
            conds.insert(0, "matches!(host.side(), mod_api::LoopSide::Server)")
        tipo, x = quem.split(":", 1)
        if tipo.endswith("?"):
            conds.append(f"let Some(quem) = {x}")
            x = "quem"
        q = {"J": f"sm_evento::Quem::Jogador({x})", "E": f"sm_evento::Quem::Entidade({x})", "U": x,
             "PE": x}.get(tipo.rstrip("?"))
        if tipo == "P":
            q = f"sm_evento::Quem::Perto({_mundo(x)}, {_pos(pos)[5:-1]})"
        elif tipo == "T":
            q = f"sm_evento::Quem::Todos({_mundo(x)})"
        if tipo == "PE":
            return _bloco(gatilho, conds, f"sm_evento::anotar_perto_de(&*host, {indice}, {x}, {resto});")
        if tipo == "U":
            corpo = f"sm_evento::anotar_uma_vez({indice}, {x}, {resto});"
            return _bloco(gatilho, conds, corpo)
    return _bloco(gatilho, conds, f"sm_evento::anotar({indice}, {q}, {resto});")


def _bloco(nome: str, conds: list, corpo: str) -> str:
    topo = f"        // gatilho {nome}\n"
    if not conds:
        return f"{topo}        {corpo}"
    return f"{topo}        if {' && '.join(conds)} {{\n            {corpo}\n        }}"


# ---------------------------------------------------------------- eventos de mob (lote 3)
# evento -> (hook, id da entidade (u32), argumentos em Rust, o que fazer com a resposta `r`[, condição]).
CANCELA = "if r == Some(false) {\n                return Flow::Cancel;\n            }"
J = "host.player({}).map(|p| p.entity())"
AGINDO = "host.players().acting_player().map(|p| p.entity())"


def _b(p: str) -> str:
    return f"sm_rt::centro({p})"


def _bp(p: str) -> str:
    return f"sm_rt::centro([{p}.x, {p}.y, {p}.z])"


def _bl(s: str) -> str:
    return f"&sm_rt::state_id(&*host, {s})"


def _ef(k: str) -> str:
    return f'{k}.id(&*host).unwrap_or("").to_string().as_str()'


MOB = {
    "on_tamed": ("entity_tame", "event.entity", ("event.owner.and_then(|id| " + J.format("id") + ")",), ""),
    "on_break_door": ("entity_break_door", "event.entity", (_b("event.pos"),), ""),
    "on_change_block": ("entity_change_block", "event.entity", (_b("event.pos"), "event.from", "event.to"), ""),
    "on_destroy_block": ("living_destroy_block", "event.entity", (_b("event.pos"), _bl("event.state")), CANCELA),
    "on_drop_item": ("entity_drop_item", "event.entity", ("event.item", "f64::from(event.count)"), ""),
    "on_enter_hive": ("entity_enter_block", "event.entity", (_b("event.pos"),), ""),
    "on_unleash": ("entity_unleash", "event.entity", (), ""),
    "on_portal": ("entity_portal", "event.entity", (_b("event.pos"),), ""),
    "on_travel": ("entity_travel_to_dimension", "event.entity.id()", ("event.dimension", "event.cause"), CANCELA),
    "on_convert": ("living_conversion_pre", "event.entity", ("event.outcome",), CANCELA),
    "on_converted": ("living_conversion_post", "event.entity", ("host.entity(event.converted)",), ""),
    "on_split": ("mob_split", "event.parent", ("f64::from(event.size)", "event.children.len() as f64"), CANCELA),
    "on_loot": ("living_drops", "event.entity", ("host.entity(event.source.causing.max(0) as u32)",), CANCELA),
    "on_equipment_drop": ("get_equipment_drop_chance", "event.entity",
                          ("&sm_rt::stack_id(&*host, event.stack)", "f64::from(event.chance)"),
                          "if let Some(c) = r {\n                event.chance = c as f32;\n            }"),
    "on_shear": ("player_shear_entity", "event.entity_id as u32", (J.format("event.player"),), CANCELA),
    "on_dispenser_shear": ("block_shear_entity", "event.entity", (_b("event.pos"),), ""),
    "on_love": ("entity_enter_love_mode", "event.entity", ("event.player.and_then(|id| " + J.format("id") + ")",), ""),
    "on_effect": ("mob_effect_added", "event.entity.id()",
                  (_ef("event.new_effect.id"), "f64::from(event.new_effect.amplifier) + 1.0"), ""),
    "on_effect_check": ("mob_effect_applicable", "event.entity.id()", (_ef("event.effect"),),
                        "if r == Some(false) {\n                return Some(mod_api::EffectApplicable::Deny);\n            }"),
    "on_effect_removed": ("mob_effect_remove", "event.entity.id()", (_ef("event.effect"),), CANCELA),
    "on_charged": ("creeper_power", "event.entity", (), ""),
    "on_ignite": ("creeper_ignite", "event.entity", (J.format("event.player"),), ""),
    "on_pick": ("player_pick_item", "event.entity_id as u32", (J.format("event.player"),), CANCELA, "event.from_entity"),
    "on_named": ("player_name_entity", "event.entity_id", (J.format("event.player"), "event.entity_name"), ""),
    "on_age_lock": ("player_toggle_entity_age_lock", "event.entity_id", (J.format("event.player"), "event.locked"), ""),
    "on_spectate": ("player_start_spectating_entity", "event.entity_id as u32", (J.format("event.player"),), ""),
    "on_stop_spectate": ("player_stop_spectating_entity", "event.entity_id as u32", (J.format("event.player"),), ""),
    "on_seen": ("player_start_tracking", "event.entity", (J.format("event.player"),), ""),
    "on_unseen": ("player_stop_tracking", "event.entity", (J.format("event.player"),), ""),
    "on_explosion_push": ("explosion_knockback", "event.entity.unwrap_or(0)", ("event.center",),
                          "if let Some(m) = r {\n                for v in event.knockback_velocity.iter_mut() {\n"
                          "                    *v *= m;\n                }\n            }", "event.entity.is_some()"),
    "on_player_attack": ("attack_entity", "event.entity as u32", (AGINDO,), CANCELA),
    "on_trample": ("farmland_trample", "event.entity.id()", (_bp("event.pos"),), CANCELA),
    "on_place_block": ("entity_place", "event.placer.map_or(0, |e| e.id())", (_bp("event.pos"), _bl("event.state")), CANCELA,
                       "event.placer.is_some()"),
    "on_shot_hit": ("projectile_impact", "event.owner", ("event.entity.and_then(|id| host.entity(id))", "event.kind"),
                    CANCELA),
    "on_trade": ("trade_with_villager", "event.merchant", (AGINDO,), ""),
    "on_try_change_block": ("entity_change_block_pre", "event.entity.unwrap_or(0)",
                            (_b("event.pos"), _bl("event.from"), _bl("event.to")), CANCELA, "event.entity.is_some()"),
    "on_looting": ("enchanted_entity_loot", "event.entity.id()", ("event.attacker", "f64::from(event.level)"),
                   "if let Some(n) = r {\n                event.level = n.max(0.0) as u32;\n            }",
                   'event.enchantment.to_string() == "minecraft:looting"'),
    "on_breathe": ("living_breathe", "event.entity.id()", ("event.can_breathe",),
                   "if let Some(b) = r {\n                event.can_breathe = b;\n            }"),
}
# Hooks sem mundo: o evento só tem as contas e o estado do script.
MOB_LEVE = {
    "on_damaged": ("living_damage_post", "event.entity as u32",
                   ("f64::from(event.container.health_damage())", "event.source.damage_type"), ""),
    "on_damage_dealt": ("living_damage_post", "event.source.causing as u32",
                        ("Some(event.entity as u32)", "f64::from(event.container.health_damage())"), "",
                        "event.source.causing > 0"),
    "on_shield": ("living_shield_block", "event.entity as u32", ("f64::from(event.damage)",),
                  "if let Some(b) = r {\n                event.block.blocked = b;\n"
                  "                event.block.blocked_damage = if b { event.damage } else { 0.0 };\n            }"),
    "on_jump": ("living_jump", "event.entity", (), ""),
    "on_jump_power": ("living_jump_power", "event.entity", ("f64::from(event.power)",),
                      "if let Some(v) = r {\n                event.power = v as f32;\n            }"),
    "on_walk_speed": ("living_speed", "event.entity", ("f64::from(event.speed)",),
                      "if let Some(v) = r {\n                event.speed = v as f32;\n            }"),
    "on_fly_speed": ("living_flying_speed", "event.entity", ("f64::from(event.speed)",),
                     "if let Some(v) = r {\n                event.speed = v as f32;\n            }"),
    "on_visibility": ("living_visibility", "event.entity.id()", ("event.visibility",),
                      "if let Some(v) = r {\n                event.visibility = v;\n            }"),
    "on_griefing": ("entity_mob_griefing", "event.entity.id()", ("event.can_grief",),
                    "if let Some(b) = r {\n                event.can_grief = b;\n            }"),
    "on_ender_teleport": ("ender_entity_teleport", "event.entity", ("*event.target",), CANCELA),
    "on_effect_expired": ("mob_effect_expired", "event.entity.id()",
                          ('event.effect.id(host).unwrap_or("").to_string().as_str()',), CANCELA),
    "on_despawn": ("mob_despawn", "event.mob.entity().id()", (),
                   "if r == Some(false) {\n                *event.result = mod_api::Despawn::Deny;\n            }"),
    "on_invulnerable": ("entity_invulnerability_check", "event.entity as u32",
                        ("event.source.damage_type", "event.invulnerable"),
                        "if let Some(b) = r {\n                event.invulnerable = b;\n            }"),
}
MOB_LEVE.update({
    "on_stared": ("enderman_anger", "event.enderman.id()", ("Some(event.player.entity().id())",), CANCELA),
    "on_sound": ("play_level_sound_at_entity", "event.entity.id()", ("&event.sound.to_string()", "f64::from(event.volume)"),
                 "if let Some(v) = r {\n                if v <= 0.0 {\n                    return Flow::Cancel;\n"
                 "                }\n                event.volume = v as f32;\n            }"),
})
# Estados do mob, comparados no server_tick (evento.rs::estados_mob): evento -> estado.
MOB_ESTADO = {f"on_{e}": e for e in ("enter_water", "leave_water", "enter_lava", "catch_fire", "extinguish", "land",
                                     "low_health", "full_health", "day_start", "night_start", "rained_on")}
# on_explosion é o único que escolhe numa lista: tem molde próprio em _explosao.
MOB_EXPLOSAO = "on_explosion"


def _guarda(host: str) -> list[str]:
    if "LoopContext" in host:
        return ["matches!(host.side(), mod_api::LoopSide::Server)"]
    if host.startswith("HostSide"):
        return ["matches!(host, HostSide::Server(_))"]
    if host.startswith("LevelSide"):
        return ["matches!(host, LevelSide::Server(_))"]
    return []


def _explosao(scripts: list) -> str:
    donos = " | ".join(f"Some({i})" for i, s in enumerate(scripts) if MOB_EXPLOSAO in s.events)
    arms = "\n".join(f"                Some({i}) => {s.module}::on_explosion(host, e, event.center),"
                     for i, s in enumerate(scripts) if MOB_EXPLOSAO in s.events)
    return (f"        // evento {MOB_EXPLOSAO}\n"
            "        let atingidos: Vec<_> = event.entities.iter().copied()\n"
            f"            .filter(|e| matches!(sm_rt::kind_of(e.id()), {donos})).collect();\n"
            "        for e in atingidos {\n            let r = match sm_rt::kind_of(e.id()) {\n"
            f"{arms}\n                _ => None,\n            }};\n"
            "            if r == Some(false) {\n                event.entities.retain(|x| x.id() != e.id());\n            }\n        }")


def linhas_mob(evento: str, scripts: list) -> str:
    """As linhas do hook que chamam o evento no script do mob dono da entidade."""
    if evento == MOB_EXPLOSAO:
        return _explosao(scripts)
    leve = evento in MOB_LEVE
    hook, quem, args, acao, *cond = (MOB_LEVE if leve else MOB)[evento]
    conds = _guarda(ASSINATURAS[hook][0]) + list(cond)
    donos = [(i, s) for i, s in enumerate(scripts) if evento in s.events]
    indices = " | ".join(str(i) for i, _ in donos)
    if len(donos) > 1:
        indices = f"({indices})"
    conds.append(f"let Some(dono @ {indices}) = sm_rt::kind_of({quem})")
    if not leve:
        conds.append(f"let Some(e) = host.entity({quem})")
    lets = "".join(f"            let a{n} = {a};\n" for n, a in enumerate(args)
                   if "host" in a and not a.startswith("&") and not a.endswith(".as_str()"))
    usa = []
    for n, a in enumerate(args):
        if a.startswith("&"):
            lets += f"            let a{n} = {a[1:]};\n"
            usa.append(f"&a{n}")
        elif a.endswith(".as_str()"):
            lets += f"            let a{n} = {a[:-len('.as_str()')]};\n"
            usa.append(f"&a{n}")
        else:
            usa.append(f"a{n}" if "host" in a else a)
    base = [quem] if leve else ["host", "e"]
    arms = "\n".join(f"                {i} => {s.module}::{evento}({', '.join(base + usa)})," for i, s in donos)
    vazio = "None" if acao else "{}"
    chama = f"{'let r = ' if acao else ''}match dono {{\n{arms}\n                _ => {vazio},\n            }}{';' if acao else ''}"
    return (f"        // evento {evento}\n        if {' && '.join(conds)} {{\n"
            f"{lets}            {chama}\n" + (f"            {acao}\n" if acao else "") + "        }")


# ---------------------------------------------------------------- eventos de item e de bloco (lote 4)
# evento -> (hook, jogador (Option<EntityRef>), id do item ou bloco (String), argumentos, resposta[, condição]).
UUID = J.format("event.player")
MAO = "sm_rt::held_item(&*host, Some(e))"
E_JOGADOR = ".filter(|e| sm_rt::is_player(&*host, Some(*e)))"
JOGADOR_DO_EVENTO = "Some(event.entity.entity())" + E_JOGADOR
ATIRADOR = "host.entity(event.owner)" + E_JOGADOR
MUDOU_ITEM = "event.from.as_ref().map(|v| v.item()) != event.to.as_ref().map(|v| v.item())"


def _da_pilha(p: str) -> str:
    return f"{p}.as_ref().and_then(|v| v.item().id(&*host).map(str::to_string)).unwrap_or_default()"


ITEM = {
    "on_click_block": ("left_click_block", AGINDO, MAO, (_b("event.pos"), _bl("event.state")), CANCELA),
    "on_broke_block": ("player_destroyed_block", AGINDO, MAO, (_b("event.pos"), _bl("event.state")), ""),
    "on_interact": ("entity_interact_specific", AGINDO, MAO, ("host.entity(event.entity as u32)",), CANCELA),
    "on_kill": ("living_death_post", "event.credited_player.and_then(|id| " + J.format("id") + ")", MAO,
                ("host.entity(event.entity)", "event.kind"), ""),
    "on_sweep": ("sweep_attack", AGINDO, MAO, ("event.target",),
                 "if r == Some(false) {\n                event.sweeping = false;\n            }", "event.sweeping"),
    "on_enchant": ("enchant_item", UUID, "sm_rt::stack_id(&*host, event.item)", ("f64::from(event.levels)",), ""),
    "on_smith": ("player_item_smithed", UUID, "sm_rt::stack_id(&*host, event.result)", (), ""),
    "on_mend": ("player_item_mend", UUID, "event.item.to_string()", ("f64::from(event.repair)",), ""),
    "on_cooldown": ("player_item_cooldown", UUID, "event.item.to_string()", ("f64::from(event.ticks)",), CANCELA),
    "on_swing": ("player_attack_cooldown_reset", UUID, MAO, (), ""),
    "on_deselect": ("player_switch_hotbar_slot_pre", UUID, MAO, ("f64::from(event.new_slot + 1)",), CANCELA),
    "on_swap": ("player_swap_hands", UUID, MAO, (), CANCELA),
    "on_shoot": ("arrow_loose", AGINDO, "sm_rt::stack_id(&*host, event.stack)", ("f64::from(event.charge)",),
                 "if let Some(c) = r {\n                event.charge = c as i32;\n            }"),
    "on_shear": ("player_shear_entity", UUID, MAO, ("host.entity(event.entity_id as u32)",), CANCELA),
    "on_frame": ("player_item_frame_change", UUID, "event.item.to_string()", ("event.action",), ""),
    "on_equip": ("living_equipment_change", JOGADOR_DO_EVENTO, _da_pilha("event.to"), ("sm_rt::nome_encaixe(event.slot)",), "",
                 MUDOU_ITEM),
    "on_unequip": ("living_equipment_change", JOGADOR_DO_EVENTO, _da_pilha("event.from"),
                   ("sm_rt::nome_encaixe(event.slot)",), "", MUDOU_ITEM),
    "on_cast": ("player_fish", UUID, MAO, (), CANCELA, "event.state == 0"),
    "on_bite": ("player_fish", UUID, MAO, (), CANCELA, "event.state == 1"),
    "on_fish": ("player_fish", UUID, MAO, (), CANCELA, "event.state == 2"),
    "on_fill": ("fill_bucket", AGINDO, "sm_rt::stack_id(&*host, event.stack)", (_b("event.pos"),), CANCELA),
    "on_nock": ("arrow_nock", UUID, "sm_rt::stack_id(&*host, event.bow)", ("event.has_ammo",), CANCELA),
    "on_brew": ("player_brewed_potion", UUID, "sm_rt::stack_id(&*host, event.stack)", (), ""),
    "on_riptide": ("player_riptide", UUID, MAO, (), ""),
    "on_shot_hit": ("projectile_impact", ATIRADOR, MAO, ("event.entity.and_then(|id| host.entity(id))", "event.kind"),
                    CANCELA),
}
# O que o jogador veste ou leva na outra mão, a cada tick: evento -> encaixes.
VESTIDO = {"on_wear": ["head", "chest", "legs", "feet"], "on_offhand": ["off"]}
LUGAR = "sm_rt::block_at(&*host, Some(e), sm_rt::Pt::V({}))"
BLOCO = {
    "on_click": ("left_click_block", AGINDO, _bl("event.state")[1:], (_b("event.pos"),), CANCELA),
    "on_destroyed": ("player_destroyed_block", AGINDO, _bl("event.state")[1:], (_b("event.pos"),), ""),
    "on_bonemeal": ("bonemeal", "event.player.and_then(|id| " + J.format("id") + ")", _bl("event.state")[1:],
                    (_bp("event.pos"),), CANCELA),
    "on_stop_dig": ("block_damage_abort", UUID, LUGAR.format(_b("event.pos")), (_b("event.pos"),), ""),
    "on_pick": ("player_pick_item", UUID, LUGAR.format(_b("event.pos")), (_b("event.pos"),), CANCELA, "!event.from_entity"),
    "on_open": ("inventory_block_start", UUID, LUGAR.format(_b("event.pos")), (_b("event.pos"),), CANCELA),
    "on_close": ("player_container_close", "Some(event.player.entity())", LUGAR.format(_b("pos")), (_b("pos"),), "",
                 "let Some(pos) = event.pos"),
    "on_shot": ("projectile_impact", ATIRADOR, LUGAR.format(_b("event.block")), (_b("event.block"), "event.kind"), CANCELA,
                "event.entity.is_none()"),
}
# on_explode escolhe na lista de blocos da explosão: molde próprio em _bloco_explosao.
BLOCO_EXPLOSAO = "on_explode"
# Pés do jogador (evento.rs::passos), no server_tick.
PASSOS = {"on_step": "Pisou", "on_leave": "Saiu", "on_stand": "Parado", "on_land": "Caiu",
          "on_sneak": "Agachou", "on_jump": "Pulou", "on_enter": "Entrou", "on_inside": "Dentro", "on_exit": "SaiuDeDentro"}


def _bloco_explosao(blocos: list) -> str:
    arms = "\n".join(f"                    {s.module}::KIND => {s.module}::on_explode(host, e, centro),"
                     for s in blocos if BLOCO_EXPLOSAO in s.events)
    return (f"        // evento {BLOCO_EXPLOSAO}\n"
            "        let mundo = sm_evento::Mundo::Nome(event.dimension.to_string());\n"
            "        if let Some(e) = sm_evento::mais_perto(&*host, &mundo, event.center) {\n"
            "            for pos in event.blocks.clone() {\n"
            "                let centro = sm_rt::centro(pos);\n"
            "                let r = match sm_rt::block_at(&*host, Some(e), sm_rt::Pt::V(centro)).as_str() {\n"
            f"{arms}\n                    _ => None,\n                }};\n"
            "                if r == Some(false) {\n                    event.blocks.retain(|b| *b != pos);\n                }\n"
            "            }\n        }")


# ---------------------------------------------------------------- eventos de efeito
# evento -> (hook, quem tem o efeito (Option<EntityRef>), argumentos, resposta[, condição]). {ID} é o id do efeito.
NAO_MORRE = ("if r == Some(false) {\n                if sm_rt::health(&*host, Some(e)) <= 0.0 {\n"
             "                    sm_rt::set_health(host, Some(e), 1.0);\n                }\n"
             "                return Flow::Cancel;\n            }")
EFEITO = {
    "on_death": ("living_death", "host.entity(event.entity)", ("event.source.damage_type",), NAO_MORRE),
    "on_kill": ("living_death_post", "host.entity(event.attacker)", ("host.entity(event.entity)", "event.kind"), ""),
    "on_hit": ("attack_entity", AGINDO, ("host.entity(event.entity as u32)",), CANCELA),
    "on_break": ("break_block", AGINDO, (_b("event.pos"), _bl("event.state")), CANCELA),
    "on_projectile": ("projectile_impact", "event.entity.and_then(|id| host.entity(id))", ("event.kind",), CANCELA),
    "on_lightning": ("entity_struck_by_lightning", "Some(event.entity)", (), CANCELA),
    "on_mount": ("entity_mount", "host.entity(event.entity)", ("host.entity(event.vehicle)",), CANCELA, "event.mounting"),
    "on_effect_check": ("mob_effect_applicable", "Some(event.entity.entity())", (_ef("event.effect"),),
                        "if r == Some(false) {\n                return Some(mod_api::EffectApplicable::Deny);\n            }",
                        "sm_rt::effect_key({ID}) != Some(event.effect)"),
    "on_cleanse": ("mob_effect_remove", "Some(event.entity.entity())", (), CANCELA,
                   "sm_rt::effect_key({ID}) == Some(event.effect)"),
    "on_breathe": ("living_breathe", "Some(event.entity.entity())", ("event.can_breathe",),
                   "if let Some(b) = r {\n                event.can_breathe = b;\n            }"),
}
# Hooks sem mundo: evento -> (hook, id (u32), argumentos, resposta[, condição]).
NOVO_DANO = ("if let Some(d) = r {\n                if d <= 0.0 {\n                    return Flow::Cancel;\n                }\n"
             "                let _ = event.container.set_new_damage(d as f32);\n            }")
DANO = "f64::from(event.container.new_damage())"
EFEITO_LEVE = {
    "on_hurt": ("living_incoming_damage", "event.entity as u32", (DANO, "event.source.damage_type"), NOVO_DANO),
    "on_attack": ("living_incoming_damage", "event.source.causing as u32", ("Some(event.entity as u32)", DANO), NOVO_DANO,
                  "event.source.causing > 0"),
    "on_heal": ("living_heal", "event.entity", ("f64::from(event.amount)",),
                "if let Some(c) = r {\n                if c <= 0.0 {\n                    return Flow::Cancel;\n"
                "                }\n                event.amount = c as f32;\n            }"),
    "on_jump_power": MOB_LEVE["on_jump_power"],
    "on_walk_speed": MOB_LEVE["on_walk_speed"],
}


def linhas_efeito(evento: str, efeitos: list) -> str:
    """As linhas do hook que chamam o evento no script de cada efeito que a entidade tem."""
    leve = evento in EFEITO_LEVE
    hook, quem, args, acao, *cond = (EFEITO_LEVE if leve else EFEITO)[evento]
    saida = []
    for i, (ef, s) in enumerate(efeitos):
        if evento not in s.events:
            continue
        nome = json.dumps(ef.id)
        conds = _guarda(ASSINATURAS[hook][0]) + [c.replace("{ID}", nome) for c in cond]
        if leve:
            conds.append(f"let Some(nivel) = sm_rt::tracked_level({i}, {quem})")
            base = [quem, "nivel"]
        else:
            conds += [f"let Some(e) = {quem}", f"let nivel = sm_rt::effect_level(&*host, Some(e), {nome})", "nivel > 0.0"]
            base = ["host", "e", "nivel"]
        antes, usa = _argumentos(args, "            ")
        chama = f"{'let r = ' if acao else ''}{s.module}::{evento}({', '.join(base + usa)});"
        saida.append(f"        // evento {evento} ({ef.id})\n        if {' && '.join(conds)} {{\n{antes}            {chama}\n"
                     + (f"            {acao}\n" if acao else "") + "        }")
    return "\n".join(saida)


def _argumentos(args: tuple, p: str) -> tuple[str, list[str]]:
    """Argumentos que precisam do host ou de um texto montado viram `let` antes da chamada."""
    antes, usa = "", []
    for n, a in enumerate(args):
        texto = a.endswith(".as_str()")
        if a.startswith("&") or texto:
            antes += f"{p}let a{n} = {a[:-len('.as_str()')] if texto else a[1:]};\n"
            usa.append(f"&a{n}")
        elif "host" in a:
            antes += f"{p}let a{n} = {a};\n"
            usa.append(f"a{n}")
        else:
            usa.append(a)
    return antes, usa


def linhas_item(evento: str, scripts: list, tabela: dict) -> str:
    """As linhas do hook que chamam o evento no script do item (ITEM) ou do bloco (BLOCO)."""
    hook, quem, alvo, args, acao, *cond = tabela[evento]
    lados = ASSINATURAS[hook][0].startswith("HostSide")
    conds = (["let HostSide::Server(host) = &mut host"] if lados else []) + list(cond)
    p = "                " if lados else "            "
    lets = f"{p[4:]}if let Some(e) = {quem} {{\n{p}let id = {alvo};\n"
    corpo = ""
    for s in [s for s in scripts if evento in s.events]:
        antes, usa = _argumentos(args, f"{p}    ")
        chama = f"{s.module}::{evento}({', '.join(['host', 'e'] + usa)});"
        corpo += (f"{p}if id == {s.module}::KIND {{\n{antes}{p}    {'let r = ' if acao else ''}{chama}\n"
                  + (f"{p}    {acao}\n" if acao else "") + f"{p}}}\n")
    dentro = lets + corpo + f"{p[4:]}}}"
    if not conds:
        return f"        // evento {evento}\n{dentro}"
    desce = "            let host = &mut **host;\n" if lados else ""
    return f"        // evento {evento}\n        if {' && '.join(conds)} {{\n{desce}{dentro}\n        }}"


def linhas_passos(blocos: list) -> str:
    """server_tick: chama on_step/on_leave/on_stand/on_land dos blocos."""
    arms = "\n".join(
        f"                (sm_evento::Passo::{passo}, {s.module}::KIND) => {s.module}::{ev}(host, e, centro),"
        for ev, passo in PASSOS.items() for s in blocos if ev in s.events)
    return ("        for (passo, e, centro, id) in sm_evento::passos(&*host) {\n"
            f"            match (passo, id.as_str()) {{\n{arms}\n                _ => {{}}\n            }}\n        }}")


def linhas_vestido(itens: list) -> str:
    """server_tick: chama on_wear e on_offhand dos itens que cada jogador veste ou leva na outra mão."""
    encaixes = [x for ev, lista in VESTIDO.items() if any(ev in s.events for s in itens) for x in lista]
    arms = "\n".join(
        f"                    ({json.dumps(x)}, {s.module}::KIND) => {s.module}::{ev}(host, e{', encaixe' if ev == 'on_wear' else ''}),"
        for ev, lista in VESTIDO.items() for s in itens if ev in s.events for x in lista)
    return ("        let jogadores: Vec<_> = host.players().server_players().into_iter().map(|p| p.entity()).collect();\n"
            "        for e in jogadores {\n"
            f"            for encaixe in {json.dumps(encaixes)} {{\n"
            "                let id = sm_rt::equipment(&*host, Some(e), encaixe);\n"
            f"                match (encaixe, id.as_str()) {{\n{arms}\n                    _ => {{}}\n"
            "                }\n            }\n        }")


def linhas_estados_mob(scripts: list) -> str:
    """server_tick: chama on_enter_water, on_land... dos mobs cujo estado mudou."""
    usa = [(i, s, ev, estado) for ev, estado in MOB_ESTADO.items() for i, s in enumerate(scripts) if ev in s.events]
    lista = ", ".join(f"({i}, {json.dumps(estado)})" for i, _, _, estado in usa)
    arms = "\n".join(f"                ({i}, {json.dumps(estado)}) => {s.module}::{ev}(host, e)," for i, s, ev, estado in usa)
    return (f"        for (e, dono, estado) in sm_evento::estados_mob(&*host, &[{lista}]) {{\n"
            f"            match (dono, estado) {{\n{arms}\n                _ => {{}}\n            }}\n        }}")


# ---------------------------------------------------------------- montagem dos métodos
def _fim(retorno: str) -> str:
    return {"": "", "Flow": "        Flow::Continue\n"}.get(retorno, "        None\n")


def inserir(methods: list, imports: set, hook: str, linhas: list[str]) -> None:
    """Põe as linhas no começo do método `hook`; cria o método se ninguém o escreveu ainda."""
    host, evento, retorno = ASSINATURAS[hook]
    corpo = "\n".join(linhas) + "\n"
    imports |= {n for n in re.findall(r"\b[A-Z]\w+", f"{host} {evento} {retorno}") if n != "Option"}
    if "HostSide::" in corpo:
        imports.add("HostSide")
    if "Flow::" in corpo:
        imports.add("Flow")
    usa_host = re.search(r"\bhost\b", corpo) is not None
    mudo = "mut " if "&mut host" in corpo else ""
    for i, m in enumerate(methods):
        cabeca = re.search(rf"    fn {hook}\(&self, (?P<h>\w+): (?P<resto>[^{{]*?), (?P<e>\w+): (?P<fim>&mut {hook_evento(evento)}[^{{]*)\{{\n", m)
        if cabeca is None:
            continue
        h = f"{mudo}host" if usa_host else cabeca["h"]
        nova = f"    fn {hook}(&self, {h}: {cabeca['resto']}, event: {cabeca['fim']}{{\n"
        methods[i] = m[:cabeca.start()] + nova + corpo + m[cabeca.end():]
        return
    if any(f"fn {hook}(" in m for m in methods):
        raise AssertionError(f"o método {hook} existe com uma assinatura que inserir() não reconhece")
    seta = f" -> {retorno}" if retorno else ""
    methods.append(f"    fn {hook}(&self, {mudo + 'host' if usa_host else '_'}: {host}, event: &mut {evento}){seta} {{\n"
                   f"{corpo}{_fim(retorno)}    }}")


def hook_evento(evento: str) -> str:
    return re.escape(evento.split("<")[0])


def linhas_dos_hooks(parts, scripts: list) -> dict[str, list[str]]:
    """Hook -> linhas de tudo o que o mod usa (gatilhos pela fila e eventos de mob, bloco e item)."""
    por_hook: dict[str, list[str]] = {}
    for i, t in enumerate(usados(parts)):
        if t in EVENTO:
            por_hook.setdefault(EVENTO[t][0], []).append(linhas_gatilho(t, i))
    mobs = {**MOB, **MOB_LEVE, MOB_EXPLOSAO: ("explosion_detonate",)}
    for ev in mobs:
        if any(ev in s.events for s in scripts):
            por_hook.setdefault(mobs[ev][0], []).append(linhas_mob(ev, scripts))
    for lista, tabela in ((parts.blocks, BLOCO), (parts.items, ITEM)):
        for ev in tabela:
            if any(ev in s.events for s in lista):
                por_hook.setdefault(tabela[ev][0], []).append(linhas_item(ev, lista, tabela))
    if any(BLOCO_EXPLOSAO in s.events for s in parts.blocks):
        por_hook.setdefault("explosion_detonate", []).append(_bloco_explosao(parts.blocks))
    for ev, linha in {**EFEITO, **EFEITO_LEVE}.items():
        if any(ev in s.events for _, s in parts.effect_scripts):
            por_hook.setdefault(linha[0], []).append(linhas_efeito(ev, parts.effect_scripts))
    return por_hook


def usados(parts) -> list[str]:
    """Os gatilhos da fila que o mod usa; a posição na lista é o número de cada um no Rust."""
    return [t for t in (*EVENTO, *ESTADO) if any(t in f.player_triggers for f, _ in parts.funcs)]


def linhas_do_tick(parts, scripts: list) -> list[str]:
    """server_tick: pisar em blocos, itens vestidos, estados e, por último, a fila."""
    linhas = []
    if any(ev in s.events for s in parts.blocks for ev in PASSOS):
        linhas.append(linhas_passos(parts.blocks))
    if any(ev in s.events for s in parts.items for ev in VESTIDO):
        linhas.append(linhas_vestido(parts.items))
    if any(ev in s.events for s in scripts for ev in MOB_ESTADO):
        linhas.append(linhas_estados_mob(scripts))
    estados = [f"({i}, {json.dumps(t)})" for i, t in enumerate(usados(parts)) if t in ESTADO]
    if estados:
        linhas.append(f"        sm_evento::estados(&*host, &[{', '.join(estados)}]);")
    if usados(parts):
        linhas.append("        sm_evento::rodar(host, despachar_evento);")
    return linhas


def despachante(parts, defaults) -> str:
    """A função que roda as funções de cada gatilho da fila."""
    arms = "\n".join(
        f"        {i} => {{ // {t}\n"
        + "\n".join(f"            {s.module}::run(host, Some(e){defaults(f)});"
                    for f, s in parts.funcs if t in f.player_triggers)
        + "\n        }" for i, t in enumerate(usados(parts)))
    return ("/// Os gatilhos da fila (sm_evento): roda as funções de cada um para um jogador.\n"
            "fn despachar_evento(host: &mut dyn ServerHost, gatilho: usize, e: EntityRef) {\n"
            f"    match gatilho {{\n{arms}\n        _ => {{}}\n    }}\n}}")


def usa_evento(parts, scripts: list) -> bool:
    """O mod precisa do src/sm_evento.rs? (gatilhos pela fila, pisar em bloco, explosão, estados de mob)"""
    return (bool(usados(parts))
            or any(ev in s.events for s in scripts for ev in MOB_ESTADO)
            or any(ev in s.events for s in parts.blocks for ev in (*PASSOS, BLOCO_EXPLOSAO)))
