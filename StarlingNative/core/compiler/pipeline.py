"""Coordenação da validação e geração do formato declarativo StarlingNative.

O formato de entrada é descrito em README.md. Arquivos ou campos não suportados
são recusados antes de produzir saída.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import replace
from pathlib import Path, PurePosixPath
from typing import Any

from ..behaviors.blocks import compile_block
from ..behaviors.controls import DEFAULT_MODE, SERVER_STATES, Anim, ControlSpec, parse_control
from ..behaviors.armor import armor_sets
from ..behaviors.items import compile_item
from ..behaviors.trades import compile_trades
from ..behaviors import variants as _variants
from ..behaviors.mobs import _validate_mob
from ..behaviors.recipes import compile_recipe
from ..behaviors.spawn_rules import compile_spawn_rule
from ..behaviors.worldgen import compile_ore
from ..archive.reader import read_archive as _read_archive
from ..native import geckolib as _gecko_embed
from ..native.librs import MobRule, GeckoMob, NativeParts, armor_table, cargo_toml, lib_rs
from ..script import compile_script
from ..script.contrato import check_contracts
from ..vanilla import compile_vanilla
from ..func import compile_func
from ..forms import compile_form, module_source as form_module
from ..projectiles import check_projectiles, compile_projectile, module_source as projectile_module
from ..overlays import compile_overlay, module_source as overlay_module
from ..hud import compile_hud, module_source as hud_module, toast_module
from ..script.api import BLOCK_EVENTS, EFFECT_EVENTS, FORM_EVENTS, HUD_EVENTS, ITEM_EVENTS, PROJECTILE_EVENTS, func_events
from ..particles import compile_particle, forced_module
from ..effects import compile_effect
from ..damage_types import compile_damage_type
from ..conf import PATH as CONFIG_PATH, compile_config, module_source as config_module
from ..archive.writer import write_smod
from ..shaders import PACK_PATH, PASTA as SHADERS_PATH, compile_pack, compile_shaders, module_source as pack_module
from ..diagnostics import CompileError, Diagnostic
from .. import compat, starconfig as _starconfig
from ..validation.sound import conferir_sons
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml


ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
ALLOWED_ROOT = {"manifest.toml", "starconfig.toml", "assets", "behavior"}
ALLOWED_ASSET_DIRS = {"textures", "models", "animations", "sounds", "lang", "geo", "shaders", "shaderpack"}
ALLOWED_BEHAVIOR_DIRS = {"mobs", "blocks", "items", "controls", "recipes", "spawn_rules", "scripts", "vanilla",
                         "func", "overlays", "hud", "forms", "particles", "effects", "damage_types", "conf", "worldgen",
                         "trades", "projectiles"}
MAX_TEXTURE = 512
SUNRISE_PIN = "7a34d592d5da792abe8a003eaab564f2711a83fb"


def _validate_manifest(data: bytes, errors: list[Diagnostic]) -> dict[str, Any]:
    path = "manifest.toml"
    m = _parse_toml(data, path, errors)
    _expect_keys(m, {"format_version", "id", "name", "version", "description", "author", "authors", "uses_geckolib", "capabilities"}, path, errors)
    if m.get("format_version") != 1 or isinstance(m.get("format_version"), bool):
        errors.append(_diag(path, "format_version obrigatório e deve ser o inteiro 1"))
    addon_id = m.get("id")
    if not isinstance(addon_id, str) or not ID_RE.fullmatch(addon_id):
        errors.append(_diag(path, "id obrigatório; use 1–64 letras minúsculas, números ou underscore"))
    for key in ("name", "description"):
        if not isinstance(m.get(key), str) or not m[key].strip():
            errors.append(_diag(path, f"{key} obrigatório e não pode ser vazio"))
    if not isinstance(m.get("version"), str) or not SEMVER_RE.fullmatch(m["version"]):
        errors.append(_diag(path, "version obrigatório no formato semver, por exemplo 1.0.0"))
    if "author" not in m and "authors" not in m:
        errors.append(_diag(path, "informe author ou authors"))
    elif "author" in m and (not isinstance(m["author"], str) or not m["author"].strip()):
        errors.append(_diag(path, "author deve ser texto não vazio"))
    elif "authors" in m and (not isinstance(m["authors"], list) or not m["authors"] or not all(isinstance(x, str) and x.strip() for x in m["authors"])):
        errors.append(_diag(path, "authors deve ser uma lista não vazia de textos"))
    if not isinstance(m.get("uses_geckolib"), bool):
        errors.append(_diag(path, "uses_geckolib obrigatório e deve ser true ou false"))
    if m.get("capabilities"):
        errors.append(_diag(path, "capabilities não é mais usado: scripts em behavior/scripts/ não precisam "
                                  "ser declarados; apague a linha"))
    return m


def _validate_json_files(files: dict[str, bytes], errors: list[Diagnostic]) -> None:
    for path, data in files.items():
        if path.endswith(".json"):
            try:
                value = json.loads(data.decode("utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(f"número não finito {x}")))
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                errors.append(_diag(path, f"JSON inválido: {exc}"))
                continue
            if path.endswith(".geo.json"):
                geometries = value.get("minecraft:geometry") if isinstance(value, dict) else None
                if not isinstance(geometries, list) or not geometries:
                    errors.append(_diag(path, "modelo GeckoLib precisa ter uma lista 'minecraft:geometry' não vazia"))
                elif any(not isinstance(g, dict) or not isinstance(g.get("description"), dict) or not isinstance(g.get("bones"), list) for g in geometries):
                    errors.append(_diag(path, "cada geometria precisa conter 'description' e 'bones'"))
            elif path.endswith(".animation.json"):
                if not isinstance(value, dict) or not isinstance(value.get("animations"), dict):
                    errors.append(_diag(path, "arquivo GeckoLib precisa conter a tabela 'animations'"))


def _validate_files(files: dict[str, bytes], errors: list[Diagnostic]) -> None:
    for path, data in files.items():
        parts = PurePosixPath(path).parts
        if parts[0] not in ALLOWED_ROOT:
            errors.append(_diag(path, "caminho fora do formato; raiz aceita: manifest.toml, starconfig.toml, assets/ ou behavior/"))
            continue
        if path in ("manifest.toml", "starconfig.toml"):
            continue
        if parts[0] == "assets":
            if path == "assets/sounds.json":
                continue  # eventos de som no formato vanilla (validado em _sounds_json)
            if len(parts) < 3 or parts[1] not in ALLOWED_ASSET_DIRS:
                errors.append(_diag(path, f"asset deve estar em assets/<tipo>/; tipos: {', '.join(sorted(ALLOWED_ASSET_DIRS))}"))
            if path.endswith(".json"):
                continue
            if parts[-1].lower().endswith(".png"):
                if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
                    errors.append(_diag(path, "arquivo não é um PNG válido"))
                else:
                    w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
                    if not 0 < w <= MAX_TEXTURE or not 0 < h <= MAX_TEXTURE:
                        errors.append(_diag(path, f"textura {w}x{h}; dimensões permitidas: 1–{MAX_TEXTURE} em cada lado"))
            elif parts[1] == "textures":
                errors.append(_diag(path, "texturas precisam ser PNG"))
        elif parts[0] == "behavior":
            if len(parts) < 3 or parts[1] not in ALLOWED_BEHAVIOR_DIRS:
                errors.append(_diag(path, "behavior deve estar em mobs/, vanilla/, items/, blocks/, effects/, particles/, damage_types/, func/, forms/, overlays/, hud/, conf/, controls/, recipes/, spawn_rules/, worldgen/, trades/, projectiles/ ou scripts/" + (" (a pasta Inject/ virou scripts/)" if len(parts) > 1 and parts[1] == "Inject" else "")))
            elif parts[1] == "scripts":
                if path.endswith(".target"):
                    continue  # check_contracts
                if not path.endswith(".lua"):
                    errors.append(_diag(path, "behavior/scripts/ só aceita arquivos .lua e .target (contrato)"))
                elif not data.strip():
                    errors.append(_diag(path, "script Lua vazio"))
                elif len(data) > 1024 * 1024:
                    errors.append(_diag(path, "script Lua excede o limite de 1 MiB"))
                else:
                    try:
                        data.decode("utf-8")
                    except UnicodeDecodeError as exc:
                        errors.append(_diag(path, f"script Lua precisa estar em UTF-8: {exc}"))
                continue
            elif not path.endswith(".toml"):
                errors.append(_diag(path, f"definições em behavior/{parts[1]}/ precisam ser arquivos .toml"))


def _sunrise_manifest(m: dict[str, Any], has_registries: bool, has_native: bool, uses_gecko: bool) -> bytes:
    authors = m.get("authors", [m.get("author", "Unknown")])
    values = {
        "id": m["id"], "name": m["name"], "version": m["version"],
        "description": m["description"], "authors": authors,
    }
    if uses_gecko:
        values["credits"] = _gecko_embed.credits()
    lines = [f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in values.items()]
    lines += ['api = "0.2"', 'side = "both"']
    if has_registries:
        lines += ['capabilities = ["registries"]']
    if has_native:
        lines += ["", "[native]", 'game = "26.3"', f'sunrise = "{SUNRISE_PIN}"']
    return ("\n".join(lines) + "\n").encode()


def _asset_id(namespace: str, ref: str, folder: str, suffix: str, keep_suffix: bool) -> str:
    """`assets/geo/entity/x.geo.json` -> `ns:geo/entity/x.geo.json`; texturas perdem `textures/` e `.png`."""
    path = ref.removeprefix("assets/")
    if not keep_suffix:
        path = path.removeprefix(folder + "/").removesuffix(suffix)
    return f"{namespace}:{path}"


def _sounds_json(files: dict[str, bytes], ns: str, generated: dict[str, bytes], errors: list[Diagnostic]) -> None:
    """Eventos de som: o `assets/sounds.json` do starmod, ou um evento por arquivo de assets/sounds/
    (`assets/sounds/tbo/grito.ogg` vira `<mod>:tbo.grito`). Sem ele o jogo não acha os sons."""
    audio = sorted(p for p in files if p.startswith("assets/sounds/") and p.endswith(".ogg"))
    names = {f"{ns}:{PurePosixPath(p).relative_to('assets/sounds').with_suffix('')}" for p in audio}
    own = files.get("assets/sounds.json")
    if own is None:
        if audio:
            events = {str(PurePosixPath(p).relative_to("assets/sounds").with_suffix("")).replace("/", "."):
                      {"sounds": [{"name": f"{ns}:{PurePosixPath(p).relative_to('assets/sounds').with_suffix('')}"}]}
                      for p in audio}
            generated[f"assets/{ns}/sounds.json"] = (json.dumps(events, indent=2) + "\n").encode()
        return
    try:
        events = json.loads(own.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return  # já relatado pelo validador de JSON
    if not isinstance(events, dict):
        errors.append(_diag("assets/sounds.json", "a raiz precisa ser um objeto { \"evento\": { \"sounds\": [...] } }"))
        return
    for event, body in events.items():
        lista = body.get("sounds") if isinstance(body, dict) else None
        if not isinstance(lista, list):
            errors.append(_diag("assets/sounds.json", f"'{event}' precisa de \"sounds\": [...]"))
            continue
        for item in lista:
            nome = item.get("name") if isinstance(item, dict) else item
            tipo = item.get("type", "file") if isinstance(item, dict) else "file"
            if tipo == "file" and isinstance(nome, str) and nome.startswith(f"{ns}:") and nome not in names:
                errors.append(_diag("assets/sounds.json", f"'{event}': o arquivo do som {nome} não existe em "
                                                          "assets/sounds/"))


def _bone_names(data: bytes) -> set[str] | None:
    """Nomes dos ossos de um .geo.json (None se não der para ler)."""
    try:
        geo = json.loads(data.decode("utf-8"))
        return {b["name"] for g in geo.get("minecraft:geometry", []) for b in g.get("bones", [])
                if isinstance(b, dict) and isinstance(b.get("name"), str)}
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError, TypeError):
        return None


def compile_addon(source: str | Path, output: str | Path | None = None,
                  warnings: list[Diagnostic] | None = None, info: dict | None = None) -> Path:
    """Compila um starmod (.star) para .smod. Levanta CompileError em qualquer erro de validação.

    `warnings`: se passada, recebe avisos que não impedem a compilação (ex.: conflito com outros mods).
    `info`: se passado, recebe "config" (o starconfig.toml lido), "contratos" ([Resumo]) e, no sucesso, "pacote" (os arquivos do .smod).
    """
    if warnings is None:
        warnings = []
    source = Path(source)
    if source.suffix.lower() != ".star":
        raise CompileError([_diag(str(source), "o compilador só aceita starmods: o arquivo precisa ter a extensão "
                                               ".star (um zip com manifest.toml, behavior/ e assets/)")])
    files, errors = _read_archive(source)
    escrito = compat.modernizar(files, errors, warnings)
    try:
        return _compile(source, output, files, errors, warnings, info)
    except CompileError as exc:
        compat.como_escrito(exc.diagnostics, escrito)
        raise
    finally:
        compat.como_escrito(warnings, escrito)


def _compile(source: Path, output: str | Path | None, files: dict[str, bytes], errors: list[Diagnostic],
             warnings: list[Diagnostic], info: dict | None) -> Path:
    """`compile_addon` depois da leitura: `files` já está no formato de hoje."""
    config_compilador = _starconfig.ler(files, errors, warnings)
    if info is not None:
        info["config"] = config_compilador
    if "manifest.toml" not in files:
        errors.append(_diag("manifest.toml", "arquivo obrigatório ausente"))
    manifest = _validate_manifest(files.get("manifest.toml", b""), errors)
    _validate_files(files, errors)
    _validate_json_files(files, errors)
    conferir_sons(files, errors, warnings)
    generated: dict[str, bytes] = {}
    gecko_mobs: list[GeckoMob] = []
    mob_ids: set[str] = set()
    item_ids: set[str] = set()
    block_ids: set[str] = set()
    block_storage: dict[str, int] = {}  # id do bloco -> espaços
    block_features: dict[str, tuple] = {}  # id do bloco -> (gira, altura do assento ou None)
    spawn_egg_ids: set[str] = set()
    craftable_ids: set[str] = set()
    pending_recipes: list[tuple[str, bytes]] = []
    pending_spawn_rules: list[tuple[str, bytes]] = []
    pending_ores: list[tuple[str, bytes]] = []
    pending_trades: list[tuple[str, bytes]] = []
    pending_projectiles: list[tuple[str, bytes]] = []
    armor_pieces: list = []  # core.behaviors.armor.Piece
    pending_scripts: list[tuple[str, bytes]] = []
    vanilla_mobs: dict[str, object] = {}  # nome do arquivo -> VanillaMob
    vanilla_targets: dict[str, str] = {}  # target -> arquivo
    funcs: dict[str, object] = {}  # nome -> Func
    forms: dict[str, object] = {}  # nome -> Form
    overlays: dict[str, object] = {}  # nome -> core.overlays.Overlay
    uis: dict[str, object] = {}  # nome -> core.hud.Hud
    particle_ids: set[str] = set()
    forced_particles: dict[str, dict] = {}  # as de always_visible
    effects: dict[str, object] = {}  # nome -> Effect
    effect_lang: dict[str, str] = {}
    config_lang: dict[str, str] = {}  # textos do menu de opções (não trocam traduções do starmod)
    config = None  # core.conf.Config
    recipe_ids: set[str] = set()
    spawn_rule_ids: set[str] = set()
    ore_ids: set[str] = set()
    invulnerable_ids: list[str] = []
    strip_ai: list[tuple[str, bool, bool]] = []
    controls_by_mob: dict[str, ControlSpec] = {}
    mob_rules: list[MobRule] = []
    spectator_refs: list[tuple[str, str, str]] = []  # (arquivo, mob, filtro) da chave spectator_shader do mob
    for path, data in sorted(files.items()):
        if path.startswith("behavior/controls/") and path.endswith(".toml"):
            if not manifest.get("uses_geckolib"):
                errors.append(_diag(path, "controls requer uses_geckolib = true no manifest"))
            spec = parse_control(path, data, errors)
            if spec:
                if spec.mob in controls_by_mob:
                    errors.append(_diag(path, f"já existe um arquivo de controles para o mob '{spec.mob}'"))
                else:
                    controls_by_mob[spec.mob] = spec
    for path, data in sorted(files.items()):
        if path.startswith("behavior/mobs/") and path.endswith(".toml"):
            _validate_mob(path, data, manifest, files, generated, errors)
            mob = _parse_toml(data, path, [])
            visual = mob.get("visual", {})
            animations = mob.get("animations", {})
            if isinstance(visual, dict) and isinstance(animations, dict):
                candidate_id = mob.get("id")
                mob_id = candidate_id if isinstance(candidate_id, str) else Path(path).stem.lower()
                if mob_id in mob_ids:
                    errors.append(_diag(path, f"id de entidade duplicado: {mob_id}"))
                else:
                    mob_ids.add(mob_id)
                    if mob.get("spawn_egg") not in (None, False):
                        egg_id = f"{mob_id}_spawn_egg"
                        spawn_egg_ids.add(egg_id)
                        craftable_ids.add(egg_id)
                    if mob.get("invulnerable") is True:
                        invulnerable_ids.append(mob_id)
                    if isinstance(mob.get("spectator_shader"), str):
                        spectator_refs.append((path, mob_id, mob["spectator_shader"]))
                    rule = MobRule(f"{manifest.get('id', 'invalid')}:{mob_id}")
                    size = mob.get("size")
                    if isinstance(size, list) and len(size) in (2, 3) and all(
                            isinstance(v, (int, float)) and not isinstance(v, bool) for v in size):
                        w, h = float(size[0]), float(size[1])
                        rule.size = (w, h, float(size[2]) if len(size) == 3 else round(h * 0.85, 4))
                    rule.persistent = mob.get("persistent") is True
                    rule.no_convert = mob.get("convert") is False
                    if isinstance(mob.get("immune"), list):
                        rule.immune = [v for v in mob["immune"] if isinstance(v, str)]
                    if rule.size or rule.persistent or rule.no_convert or rule.immune:
                        mob_rules.append(rule)
                    ai = mob.get("ai", {})
                    if isinstance(ai, dict) and (ai.get("vanilla_goals") is False or ai.get("vanilla_targets") is False):
                        strip_ai.append((f"{manifest.get('id', 'invalid')}:{mob_id}",
                                         ai.get("vanilla_goals") is False, ai.get("vanilla_targets") is False))
                    if all(isinstance(visual.get(k), str) for k in ("model", "texture", "animation")) and all(isinstance(animations.get(k), str) for k in ("idle", "walk")):
                        control = controls_by_mob.get(mob_id)
                        if control:
                            selected = dict(control.states)
                        else:
                            # Sem arquivo de controles: idle/walk e os estados opcionais declarados em [animations].
                            default_states = {"idle": "idle", "moving": "walk", "dead": "death", "hurt": "hurt",
                                              "in_water": "water", "baby": "baby"}
                            selected = {state: Anim(alias, DEFAULT_MODE.get(state, "loop"))
                                        for state, alias in default_states.items() if alias in animations}
                        where = control.path if control else path
                        for table, items in (("when", selected), ("triggers", control.triggers if control else {})):
                            for name, a in items.items():
                                if not isinstance(animations.get(a.alias), str):
                                    errors.append(_diag(where, f"[{table}].{name} aponta para [animations].{a.alias}, "
                                                               f"mas essa animação não foi declarada em {path}"))
                        resolve = lambda items: {k: (animations[a.alias], a.mode) for k, a in items.items()  # noqa: E731
                                                 if isinstance(animations.get(a.alias), str)}
                        state_animations = resolve(selected)
                        if {"idle", "moving"}.issubset(state_animations):
                            ns = manifest.get("id", "invalid")
                            extra = {}
                            if control:
                                extra = dict(speed=control.speed, easing=control.easing,
                                             run_threshold=control.run_threshold, order=control.order,
                                             triggers=resolve(control.triggers),
                                             trigger_transition=control.trigger_transition,
                                             head_bone=control.head_bone, death_rotation=control.death_rotation,
                                             keyframe_sounds=control.keyframe_sounds, hurt_tint=control.hurt_tint)
                                if control.head_bone and visual["model"] in files:
                                    bones = _bone_names(files[visual["model"]])
                                    if bones is not None and control.head_bone not in bones:
                                        errors.append(_diag(control.path, f"[render].head_bone: o osso "
                                                                          f"'{control.head_bone}' não existe no modelo"))
                            gecko_mobs.append(GeckoMob(
                                entity_id=f"{ns}:{mob_id}",
                                model=_asset_id(ns, visual["model"], "geo", ".geo.json", True),
                                texture=_asset_id(ns, visual["texture"], "textures", ".png", False),
                                animation=_asset_id(ns, visual["animation"], "animations", ".animation.json", True),
                                states=state_animations,
                                controller=control.controller if control else "locomotion",
                                transition_ticks=control.transition_ticks if control else 5,
                                glow=(_asset_id(ns, visual["glow"], "textures", ".png", False)
                                      if isinstance(visual.get("glow"), str) else None),
                                billboard=visual.get("billboard") is True,
                                variants=[replace(
                                    v, textures=[_asset_id(ns, p, "textures", ".png", False) for p in v.textures],
                                    glows=[_asset_id(ns, p, "textures", ".png", False) for p in v.glows],
                                    model=_asset_id(ns, v.model, "geo", ".geo.json", True) if v.model else None)
                                    for v in _variants.read(visual, path, files, [], _diag)],
                                **extra,
                            ))
        elif path.startswith("behavior/items/") and path.endswith(".toml"):
            item_id = compile_item(path, data, manifest.get("id", "invalid"), files, generated, errors, _diag,
                                   armor_pieces)
            if item_id in item_ids: errors.append(_diag(path, f"id de item duplicado: {item_id}"))
            elif item_id:
                item_ids.add(item_id)
                craftable_ids.add(item_id)
        elif path.startswith("behavior/blocks/") and path.endswith(".toml"):
            block_id = compile_block(path, data, manifest.get("id", "invalid"), files, generated, errors, _diag, block_features,
                                     block_storage)
            if block_id in block_ids: errors.append(_diag(path, f"id de bloco duplicado: {block_id}"))
            elif block_id:
                block_ids.add(block_id)
                block = _parse_toml(data, path, [])
                if block.get("item", True) is True:
                    craftable_ids.add(block_id)
        elif path.startswith("behavior/recipes/") and path.endswith(".toml"):
            pending_recipes.append((path, data))
        elif path.startswith("behavior/spawn_rules/") and path.endswith(".toml"):
            pending_spawn_rules.append((path, data))
        elif path.startswith("behavior/trades/") and path.endswith(".toml"):
            pending_trades.append((path, data))
        elif path.startswith("behavior/projectiles/") and path.endswith(".toml"):
            pending_projectiles.append((path, data))
        elif path.startswith("behavior/worldgen/") and path.endswith(".toml"):
            pending_ores.append((path, data))
        elif path.startswith("behavior/vanilla/") and path.endswith(".toml"):
            vm = compile_vanilla(path, data, files, generated, errors, warnings)
            if vm:
                if vm.target in vanilla_targets:
                    errors.append(_diag(path, f"{vm.target} já é modificado em {vanilla_targets[vm.target]}; "
                                              "junte tudo num arquivo só"))
                else:
                    vanilla_targets[vm.target] = path
                    vanilla_mobs[vm.stem] = vm
                    if vm.strip_goals or vm.strip_targets:
                        strip_ai.append((vm.target, vm.strip_goals, vm.strip_targets))
        elif path.startswith("behavior/func/") and path.endswith(".toml"):
            fn = compile_func(path, data, files, errors)
            if fn:
                funcs[fn.name] = fn
        elif path.startswith("behavior/particles/") and path.endswith(".toml"):
            pid = compile_particle(path, data, manifest.get("id", "invalid"), files, generated, errors, forced_particles)
            if pid:
                particle_ids.add(pid)
        elif path.startswith("behavior/damage_types/") and path.endswith(".toml"):
            compile_damage_type(path, data, manifest.get("id", "invalid"), generated, effect_lang, errors)
        elif path.startswith("behavior/effects/") and path.endswith(".toml"):
            eff = compile_effect(path, data, manifest.get("id", "invalid"), files, generated, effect_lang, errors, warnings)
            if eff:
                effects[eff.name] = eff
        elif path.startswith("behavior/conf/") and path.endswith(".toml"):
            config = compile_config(path, data, manifest.get("id", "invalid"), config_lang, errors)
        elif path.startswith("behavior/hud/") and path.endswith(".toml"):
            ui = compile_hud(path, data, manifest.get("id", "invalid"), files, errors)
            if ui:
                uis[ui.name] = ui
        elif path.startswith("behavior/forms/") and path.endswith(".toml"):
            menu = compile_form(path, data, errors)
            if menu:
                forms[menu.name] = menu
        elif path.startswith("behavior/overlays/") and path.endswith(".toml"):
            overlay = compile_overlay(path, data, manifest.get("id", "invalid"), files, errors)
            if overlay:
                overlays[overlay.name] = overlay
        elif path.startswith("behavior/scripts/") and path.endswith(".lua"):
            pending_scripts.append((path, data))
        elif path.startswith((SHADERS_PATH, PACK_PATH)):
            pass  # compile_shaders e compile_pack, logo abaixo
        elif path.startswith("assets/"):
            generated[f"assets/{manifest.get('id', 'invalid')}/{path.removeprefix('assets/')}"] = data
    projectiles = []  # core.projectiles.Projectile, na ordem do índice
    for path, data in pending_projectiles:
        projectile = compile_projectile(path, data, manifest.get("id", "invalid"), item_ids,
                                        item_ids | block_ids | spawn_egg_ids, particle_ids, files, generated,
                                        effect_lang, errors)
        if projectile:
            projectiles.append(projectile)
    check_projectiles(projectiles, mob_ids, errors)
    _sounds_json(files, manifest.get("id", "invalid"), generated, errors)
    shader_names = compile_shaders(files, manifest.get("id", "invalid"), generated, errors, warnings)
    pack_files = compile_pack(files, manifest.get("id", "invalid"), generated, errors, warnings)
    spectator_shaders = []  # [(entidade, efeito)]
    for path, mob_id, filtro in spectator_refs:
        efeito = filtro
        if not filtro.startswith("minecraft:"):
            if filtro not in shader_names:
                errors.append(_diag(path, f"spectator_shader: filtro '{filtro}' não existe em assets/shaders/ "
                                          f"(filtros: {', '.join(shader_names) or 'nenhum'})"))
            efeito = f"{manifest.get('id', 'invalid')}:{filtro}"
        spectator_shaders.append((f"{manifest.get('id', 'invalid')}:{mob_id}", efeito))
    for egg_id in sorted(spawn_egg_ids & (item_ids | block_ids)):
        errors.append(_diag("behavior/mobs", f"ovo de spawn '{egg_id}' colide com item ou bloco declarado"))
    for path, data in pending_recipes:
        recipe = compile_recipe(path, data, manifest.get("id", "invalid"), generated, errors)
        if recipe:
            recipe_id, result, ingredients = recipe
            if recipe_id in recipe_ids:
                errors.append(_diag(path, f"id de receita duplicado: {recipe_id}"))
            else:
                recipe_ids.add(recipe_id)
            result_namespace, result_id = result.split(":", 1)
            if result_namespace == manifest.get("id") and result_id not in craftable_ids:
                errors.append(_diag(path, f"result aponta para item StarlingNative inexistente: '{result}'"))
            for ingredient in ingredients:
                ingredient_namespace, ingredient_id = ingredient.split(":", 1)
                if ingredient_namespace == manifest.get("id") and ingredient_id not in craftable_ids:
                    errors.append(_diag(path, f"ingrediente aponta para item StarlingNative inexistente: '{ingredient}'"))
    for loot_path, loot_data in generated.items():
        if not loot_path.startswith((f"data/{manifest.get('id', 'invalid')}/loot_table/entities/",
                                     f"data/{manifest.get('id', 'invalid')}/loot_table/blocks/")):
            continue
        try:
            loot = json.loads(loot_data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        for pool in loot.get("pools", []) if isinstance(loot, dict) else []:
            for entry in pool.get("entries", []) if isinstance(pool, dict) else []:
                item = entry.get("name") if isinstance(entry, dict) else None
                if isinstance(item, str) and ":" in item:
                    item_namespace, item_id = item.split(":", 1)
                    if item_namespace == manifest.get("id") and item_id not in craftable_ids:
                        errors.append(_diag(loot_path, f"loot aponta para item StarlingNative inexistente: '{item}'"))
    for path, data in pending_spawn_rules:
        compiled = compile_spawn_rule(path, data, manifest.get("id", "invalid"), errors)
        if compiled:
            rule_id, mob_ids_referenced, modifier = compiled
            if rule_id in spawn_rule_ids:
                errors.append(_diag(path, f"id de regra de spawn duplicado: {rule_id}"))
            else:
                spawn_rule_ids.add(rule_id)
            for mob_id in mob_ids_referenced:
                mob_namespace, entity_id = mob_id.split(":", 1)
                if mob_namespace == manifest.get("id") and entity_id not in mob_ids:
                    errors.append(_diag(path, f"mob aponta para entidade StarlingNative inexistente: '{mob_id}'"))
            generated[f"data/{manifest.get('id', 'invalid')}/neoforge/biome_modifier/{rule_id}.json"] = modifier
    for path, data in pending_trades:
        compile_trades(path, data, manifest.get("id", "invalid"), item_ids | block_ids | spawn_egg_ids, generated, errors)
    conjuntos = armor_sets(armor_pieces, errors)
    for path, data in pending_ores:
        ore = compile_ore(path, data, manifest.get("id", "invalid"), block_ids, errors)
        if ore:
            ore_id, ore_files = ore
            if ore_id in ore_ids:
                errors.append(_diag(path, f"id de minério duplicado: {ore_id}"))
            elif f"ore_{ore_id}" in spawn_rule_ids:
                errors.append(_diag(path, f"o id ore_{ore_id} já é de uma regra de spawn; mude um dos dois"))
            ore_ids.add(ore_id)
            generated.update(ore_files)
    scripts = []  # mobs (novos e vanilla)
    item_scripts = []
    block_scripts = []
    func_scripts = []  # [(Func, ScriptResult)]
    effect_scripts = []  # [(Effect, ScriptResult)]
    for eff in effects.values():
        own = eff.particle.split(":", 1)[0] == manifest.get("id")
        if eff.particle and own and eff.particle not in particle_ids:
            errors.append(_diag(f"behavior/effects/{eff.name}.toml",
                                f"particle '{eff.particle}' não existe em behavior/particles/"))
    teclas = [(f"{fn.name}_{i}", tecla, nome) for fn in (funcs[n] for n in sorted(funcs)) for i, (tecla, nome) in enumerate(fn.keys)]
    if len(teclas) > 64:
        errors.append(_diag("behavior/func", "um mod aceita até 64 gatilhos key"))
    config_lang = {**config_lang, **{f"key.{manifest.get('id', 'invalid')}.{i}": nome for i, _t, nome in teclas}}
    if effect_lang or config_lang:
        lang_path = f"assets/{manifest.get('id', 'invalid')}/lang/en_us.json"
        try:
            lang_values = json.loads(generated.get(lang_path, b"{}").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            lang_values = {}
        if isinstance(lang_values, dict):
            lang_values.update(effect_lang)
            for key, text in config_lang.items():
                lang_values.setdefault(key, text)
            generated[lang_path] = (json.dumps(lang_values, indent=2, ensure_ascii=False) + "\n").encode()
    namespace = manifest.get("id", "invalid")
    func_sigs = {name: fn.arg_types for name, fn in funcs.items()}
    overlay_names = sorted(overlays)
    form_list = [forms[n] for n in sorted(forms)]
    projectile_names = [p.name for p in projectiles]
    projectile_scripts: list = []  # [(índice do projétil, ScriptResult)]
    form_scripts: list = []  # [(índice do menu, ScriptResult)]
    ui_list = [uis[n] for n in sorted(uis)]
    ui_scripts: dict[int, str] = {}  # índice do HUD -> módulo Rust do on_draw
    gui_textures = {}  # PNGs de assets/textures/gui/ para screen:image()
    for p, d in files.items():
        if p.startswith("assets/textures/gui/") and p.endswith(".png") and len(d) >= 24:
            sprite = f"{namespace}:{PurePosixPath(p).relative_to('assets/textures').with_suffix('')}"
            gui_textures[p] = (sprite, int.from_bytes(d[16:20], "big"), int.from_bytes(d[20:24], "big"))
    anim_names = sorted({n for m in gecko_mobs for n in m.triggers})
    variant_names = sorted({v.name for m in gecko_mobs for v in m.variants})
    by_script: dict[str, list] = {}
    for fn in funcs.values():
        by_script.setdefault(fn.script, []).append(fn)

    libs_usadas: set[str] = set()
    compilados: dict[str, object] = {}  # script -> ScriptResult (None se deu erro)

    def run_compile(path, data, mob_id, kind=None, **kw):
        try:
            source_text = data.decode("utf-8")
        except UnicodeDecodeError:
            return None  # já relatado em _validate_files
        result, script_errors = compile_script(path, source_text, namespace, mob_id, kind,
                                               funcs=func_sigs, overlays=overlay_names, anims=anim_names,
                                               config=config, shaders=shader_names, starcfg=config_compilador, uis=ui_list, files=files, forms=form_list, projectiles=projectile_names,
                                               variants=variant_names,
                                               **kw)
        for e in script_errors:
            # O erro de um módulo aparece uma vez, no arquivo dele, mesmo que vários scripts o usem.
            erro = _diag(f"{getattr(e.line, 'arquivo', path)}:{e.line}:{e.col}", e.message)
            if erro not in errors:
                errors.append(erro)
        if result:
            libs_usadas.update(result.lib_files)
        compilados.setdefault(path, result)
        return result

    package_ui_scripts: list = []  # scripts de HUD (rodam no cliente; fora de all_results)
    for path, data in pending_scripts:
        parts = PurePosixPath(path).parts
        stem = PurePosixPath(path).stem
        if path in by_script:
            for fn in by_script[path]:
                result = run_compile(path, data, fn.name, fn.name, events=func_events(fn.arg_types),
                                     script_type="func")
                if result:
                    func_scripts.append((fn, result))
            continue
        if parts[2] == "lib":
            # Módulo do require: não vai sozinho para o mod; aqui só se confere (e o contrato usa).
            run_compile(path, data, stem, events={}, script_type="lib")
            continue
        if len(parts) == 4 and parts[2] == "vanilla":
            vm = vanilla_mobs.get(stem)
            if vm is None:
                errors.append(_diag(path, f"o nome do script deve ser o de um arquivo de behavior/vanilla/: "
                                          f"'{stem}.toml' não existe"))
                continue
            result = run_compile(path, data, f"vanilla_{stem}", vm.target)
            if result:
                scripts.append(result)
            continue
        if len(parts) == 4 and parts[2] == "hud":
            donos = [i for i, u in enumerate(ui_list) if u.script == path]
            if not donos:
                errors.append(_diag(path, "nenhum HUD de behavior/hud/ aponta para este script "
                                          "(ponha script = \"" + path.removeprefix("behavior/") + "\" no TOML dele)"))
                continue
            for i in donos:
                result = run_compile(path, data, ui_list[i].name, events=HUD_EVENTS, script_type="hud",
                                     ui=ui_list[i], gui_textures=gui_textures)
                if result:
                    ui_scripts[i] = result.module
                    package_ui_scripts.append(result)
            continue
        if len(parts) == 4 and parts[2] == "forms":
            if stem not in forms:
                if f"behavior/forms/{stem}.toml" not in files:
                    errors.append(_diag(path, f"o nome do script deve ser o de um menu de behavior/forms/: "
                                              f"'{stem}' não existe"))
                continue
            result = run_compile(path, data, stem, stem, events=FORM_EVENTS, script_type="form", ui=forms[stem])
            if result:
                form_scripts.append((form_list.index(forms[stem]), result))
            continue
        if len(parts) == 4 and parts[2] == "projectiles":
            if stem not in projectile_names:
                if f"behavior/projectiles/{stem}.toml" not in files:
                    errors.append(_diag(path, f"o nome do script deve ser o de um projétil de behavior/projectiles/: "
                                              f"'{stem}' não existe"))
                continue
            result = run_compile(path, data, stem, events=PROJECTILE_EVENTS, script_type="projectile")
            if result:
                projectile_scripts.append((projectile_names.index(stem), result))
            continue
        if len(parts) == 4 and parts[2] == "effects":
            eff = effects.get(stem)
            if eff is None:
                errors.append(_diag(path, f"o nome do script deve ser o de um efeito de behavior/effects/: "
                                          f"'{stem}' não existe"))
                continue
            result = run_compile(path, data, stem, eff.id, events=EFFECT_EVENTS, script_type="effect")
            if result:
                result.keys.effects.add(eff.id)
                effect_scripts.append((eff, result))
            continue
        if len(parts) == 5 and parts[2] == "items" and parts[3] == "vanilla":
            # Script de um item vanilla: behavior/scripts/items/vanilla/<id>.lua vale para minecraft:<id>.
            if not re.fullmatch(r"[a-z0-9_]+", stem):
                errors.append(_diag(path, "o nome do script de item vanilla é o id do item sem \"minecraft:\", "
                                          "ex.: filled_map.lua"))
                continue
            result = run_compile(path, data, f"vanilla_{stem}", f"minecraft:{stem}", events=ITEM_EVENTS,
                                 script_type="item")
            if result:
                item_scripts.append(result)
            continue
        if len(parts) == 4 and parts[2] == "items":
            if stem not in item_ids:
                errors.append(_diag(path, f"o nome do script deve ser o id de um item de behavior/items/: "
                                          f"'{stem}' não existe"))
                continue
            result = run_compile(path, data, stem, f"{namespace}:{stem}", events=ITEM_EVENTS, script_type="item")
            if result:
                item_scripts.append(result)
            continue
        if len(parts) == 4 and parts[2] == "blocks":
            if stem not in block_ids:
                errors.append(_diag(path, f"o nome do script deve ser o id de um bloco de behavior/blocks/: "
                                          f"'{stem}' não existe"))
                continue
            result = run_compile(path, data, stem, f"{namespace}:{stem}", events=BLOCK_EVENTS, script_type="block")
            if result:
                block_scripts.append(result)
            continue
        if len(parts) != 4 or parts[2] != "mobs":
            errors.append(_diag(path, "script fora do lugar: mobs em scripts/mobs/, mobs vanilla em "
                                      "scripts/vanilla/, itens em scripts/items/, blocos em scripts/blocks/, "
                                      "efeitos em scripts/effects/, HUDs em scripts/hud/, menus em scripts/forms/, projéteis em scripts/projectiles/, módulos do require em scripts/lib/; outros só se um "
                                      "behavior/func/*.toml apontar para ele"))
            continue
        if stem not in mob_ids:
            errors.append(_diag(path, f"o nome do script deve ser o id de um mob de behavior/mobs/: '{stem}' não existe"))
            continue
        result = run_compile(path, data, stem)
        if result:
            scripts.append(result)
    for path, _ in pending_scripts:
        if PurePosixPath(path).parts[2] == "lib" and path not in libs_usadas and not errors:
            warnings.append(_diag(path, "nenhum script pede este módulo com require; ele não faz nada no mod"))
    contratos = check_contracts(files, compilados, config_compilador, errors, warnings)
    if info is not None:
        info["contratos"] = contratos
    for fn in funcs.values():
        if fn.script not in dict(pending_scripts):
            errors.append(_diag(fn.path, f"o script {fn.script} não está no .star"))
    all_results = scripts + item_scripts + block_scripts + [r for _, r in func_scripts] + [r for _, r in effect_scripts] + [r for _, r in form_scripts] + [r for _, r in projectile_scripts]
    uses_projectile = any(r.uses_projectile for r in all_results)
    for p in projectiles:
        if p.own_item and not uses_projectile:
            warnings.append(_diag(p.path, "nenhum script chama :shoot(); este projétil não aparece no jogo"))
    uses_form = any(r.uses_form for r in all_results)
    for menu in form_list:
        if menu.buttons and f"behavior/scripts/forms/{menu.name}.lua" not in files:
            errors.append(_diag(menu.path, f"o menu tem botões, mas falta o script "
                                           f"behavior/scripts/forms/{menu.name}.lua com on_submit(player, button, values)"))
    if form_list and not uses_form:
        warnings.append(_diag("behavior/forms", "menus declarados, mas nenhum script chama :show_form(); "
                                                "eles não aparecem no jogo"))
    uses_overlay = any(r.uses_overlay for r in all_results)
    if config and not any("crate::sm_conf::" in r.source for r in all_results):
        warnings.append(_diag(CONFIG_PATH, "nenhum script lê config(); as opções aparecem no menu, mas não mudam nada"))
    if overlays and not uses_overlay:
        warnings.append(_diag("behavior/overlays", "overlays declarados, mas nenhum script chama :show_overlay(); "
                                                   "eles não aparecem no jogo"))
    if craftable_ids:
        namespace = manifest.get("id", "invalid")
        tab_title_key = f"itemGroup.{namespace}.simplemod_items"
        tab = {
            "title": tab_title_key,
            "icon": f"{namespace}:{sorted(craftable_ids)[0]}",
            "items": [f"{namespace}:{item_id}" for item_id in sorted(craftable_ids)],
        }
        generated[f"data/{namespace}/sunrise/creative_tab/simplemod_items.json"] = (
            json.dumps(tab, indent=2, ensure_ascii=False) + "\n"
        ).encode()
        lang_path = f"assets/{namespace}/lang/en_us.json"
        try:
            lang = json.loads(generated.get(lang_path, b"{}").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(_diag(lang_path, f"JSON de idioma inválido: {exc}"))
            lang = {}
        if not isinstance(lang, dict):
            errors.append(_diag(lang_path, "raiz do idioma precisa ser objeto"))
            lang = {}
        lang[tab_title_key] = f"{manifest.get('name', 'StarlingNative')} — Itens"
        generated[lang_path] = (json.dumps(lang, indent=2, ensure_ascii=False) + "\n").encode()
    gecko_ids = {m.entity_id.split(":", 1)[1] for m in gecko_mobs}
    for mob_id, control in controls_by_mob.items():
        if mob_id not in mob_ids:
            errors.append(_diag(control.path, f"controle aponta para mob inexistente: '{mob_id}'"))
        elif mob_id not in gecko_ids:
            errors.append(_diag(control.path, f"o mob '{mob_id}' não tem visual GeckoLib ([visual] com model, texture "
                                              "e animation, e [animations] idle e walk); controls não teria efeito"))
    if anim_names and not any(r.uses_anim for r in all_results):
        warnings.append(_diag("behavior/controls", "gatilhos declarados em [triggers], mas nenhum script chama "
                                                   ":play_animation(); eles nunca tocam"))
    if variant_names and not any(r.uses_variant for r in all_results):
        warnings.append(_diag("behavior/mobs", "há variantes em [visual.variants], mas nenhum script chama "
                                               ":set_variant(); elas nunca aparecem"))
    # O Starling junta os usos do mod numa árvore só (/boiled spawn e /boiled reset convivem em
    # funções diferentes); as mesmas palavras em duas funções, porém, disputariam o mesmo nó.
    command_owner: dict[str, str] = {}
    for fn in funcs.values():
        for c in fn.commands:
            words = " ".join(c.words.split())
            if words in command_owner and command_owner[words] != fn.path:
                errors.append(_diag(fn.path, f"o comando /{words} já é declarado em {command_owner[words]}"))
            command_owner.setdefault(words, fn.path)
    if errors:
        raise CompileError(errors)
    has_registries = bool(mob_ids or item_ids or block_ids or spawn_rule_ids or ore_ids or effects or projectiles)
    native = NativeParts(
        mod_id=manifest["id"],
        gecko=gecko_mobs,
        invulnerable=[f"{manifest['id']}:{m}" for m in invulnerable_ids],
        scripts=scripts,
        strip_ai=strip_ai,
        vanilla=list(vanilla_mobs.values()),
        items=item_scripts,
        blocks=block_scripts,
        funcs=func_scripts,
        overlays=[overlays[n] for n in overlay_names],
        uses_overlay=uses_overlay,
        uis=ui_list,
        forms=form_list if form_scripts or uses_form else [],
        form_scripts=form_scripts,
        projectiles=projectiles if projectile_scripts or uses_projectile or any(p.extras for p in projectiles) else [],
        projectile_scripts=projectile_scripts,
        ui_scripts=ui_scripts,
        uses_ui=any(r.uses_ui for r in all_results),
        modules=set().union(*(r.modules for r in all_results)),
        armor_bonus=any(c.bonus for c in conjuntos),
        uses_boss=any(r.uses_boss for r in all_results),
        block_features=block_features,
        block_storage=block_storage,
        uses_seat=any(r.uses_seat for r in all_results),
        uses_toast=any(r.uses_toast for r in all_results),
        uses_anim=any(r.uses_anim for r in all_results),
        mob_rules=mob_rules,
        spectator_shaders=spectator_shaders,
        shader_levels={n: v for n, v in shader_names.items() if v},
        uses_pack=bool(pack_files),
        effects=list(effects.values()),
        effect_scripts=effect_scripts,
        uses_effect_color=any(r.uses_effect_color for r in all_results),
        uses_photo=any(r.uses_photo for r in all_results) or any("on_screenshot" in r.events for r in item_scripts),
        uses_photo_view=any(r.uses_photo_view for r in all_results),
        config=config,
        forced_particles=bool(forced_particles),
    )
    package = {
        "sunrise-mod.toml": _sunrise_manifest(manifest, has_registries, native.needed, bool(gecko_mobs)),
        **generated,
    }
    if native.needed:
        package["Cargo.toml"] = cargo_toml(manifest["id"], manifest["version"]).encode()
        package["src/lib.rs"] = lib_rs(native).encode()
        if all_results or package_ui_scripts:
            package["src/sm_rt.rs"] = (Path(__file__).resolve().parents[1] / "script" / "runtime.rs").read_bytes()
            for script in all_results:
                package[f"src/{script.module}.rs"] = script.source.encode()
        if forced_particles:
            fonte = (Path(__file__).resolve().parents[1] / "script" / "particula.rs").read_text(encoding="utf-8")
            package["src/sm_particula.rs"] = forced_module(forced_particles, fonte).encode()
        if config:
            package["src/sm_conf.rs"] = config_module(config, manifest["id"]).encode()
        if native.uses_toast:
            package["src/sm_aviso.rs"] = toast_module(manifest["id"]).encode()
        for nome in sorted(native.modules):
            fonte = (Path(__file__).resolve().parents[1] / "script" / "metodos" / f"{nome}.rs").read_text(encoding="utf-8")
            if nome == "armadura":
                fonte = fonte.replace("/*CONJUNTOS*/", armor_table(conjuntos))
            package[f"src/sm_{nome}.rs"] = fonte.encode()
        if pack_files:
            package["src/sm_pack.rs"] = pack_module(manifest["id"], pack_files, generated).encode()
        if native.forms:
            package["src/sm_form.rs"] = form_module(form_list, manifest["id"]).encode()
        if native.projectiles:
            package["src/sm_projetil.rs"] = projectile_module(projectiles, manifest["id"], projectile_scripts,
                                                               bool(all_results)).encode()
        if any(f.keys for f, _ in native.funcs):
            fonte = (Path(__file__).resolve().parents[1] / "script" / "tecla.rs").read_text(encoding="utf-8")
            lista = ", ".join(f'("{i}", "key.keyboard.{t}", "key.{manifest["id"]}.{i}")' for i, t, _n in teclas)
            package["src/sm_tecla.rs"] = fonte.replace("/*MOD*/", manifest["id"]).replace("/*TECLAS*/", lista).encode()
        if native.server_states:
            fonte = (Path(__file__).resolve().parents[1] / "script" / "estado.rs").read_text(encoding="utf-8")
            package["src/sm_estado.rs"] = (
                fonte.replace("/*MOD*/", manifest["id"]).replace("/*QUANTOS*/", str(len(SERVER_STATES)))
                .replace("/*ESTADOS*/", ", ".join(f'"{n}"' for n in SERVER_STATES))).encode()
        if native.variants:
            package["src/sm_variante.rs"] = _variants.module(gecko_mobs, manifest["id"], bool(all_results)).encode()
        if native.uses_boss:
            package["src/sm_boss.rs"] = (Path(__file__).resolve().parents[1] / "script" / "boss.rs").read_bytes()
        if native.uses_bloco:
            seats = ", ".join(f'("{manifest.get("id")}:{i}", {a!r}_f64)' for i, a in sorted(native.seats.items()))
            fonte = (Path(__file__).resolve().parents[1] / "script" / "bloco.rs").read_text(encoding="utf-8")
            if not native.uses_seat:  # sem :sit/:is_seated nos scripts não há sm_rt para a ponte
                fonte = fonte.split("// ---- Pontes para os scripts")[0]
            package["src/sm_bloco.rs"] = fonte.replace("/*SEATS*/", seats).encode()
        if native.uses_photo:
            package["src/sm_foto.rs"] = (Path(__file__).resolve().parents[1] / "script" / "foto.rs").read_bytes()
        if ui_list:
            package["src/sm_ui.rs"] = hud_module(ui_list, manifest["id"], ui_scripts).encode()
            for script in package_ui_scripts:
                package[f"src/{script.module}.rs"] = script.source.encode()
        if uses_overlay:
            package["src/sm_tela.rs"] = overlay_module([overlays[n] for n in overlay_names], manifest["id"]).encode()
        if gecko_mobs:
            package.update(_gecko_embed.embedded_files())
    if info is not None:
        info["pacote"] = package
    output = Path(output) if output else source.with_suffix(".smod")
    return write_smod(package, output)
