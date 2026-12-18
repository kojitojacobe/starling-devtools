"""Gera Documentacao/API a partir do código do Starling: só comentários oficiais e assinaturas.

Uso: python3 -I gerar_api_docs.py <fonte_starling> <pasta_out_gerada> <saida>
  <fonte_starling>    pasta com crates/sunrise-mod-vocab (código-fonte do Starling)
  <pasta_out_gerada>  pasta OUT_DIR do build de sunrise-mod-vocab (target/debug/build/sunrise-mod-vocab-*/out),
                      criada ao compilar qualquer mod nativo contra o SDK (cargo check)
  <saida>             ex.: DevTools/Documentacao/API (apague a antiga antes)
Atualize ORIGEM abaixo ao trocar de versão do Starling.
"""
import re
import sys
from pathlib import Path



def strip_fn_bodies(src: str) -> str:
    """Troca o corpo `{...}` de toda fn por `;`, respeitando strings, chars e comentários."""
    out = []
    i, n = 0, len(src)
    pending_fn = False  # vimos `fn` e ainda não chegou `{` ou `;`
    paren = 0
    while i < n:
        c = src[i]
        # comentários
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(src[i:j]); i = j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(src[i:j]); i = j; continue
        # palavra fn
        if src.startswith("fn", i) and (i == 0 or not (src[i-1].isalnum() or src[i-1] == "_")) \
                and i + 2 < n and not (src[i+2].isalnum() or src[i+2] == "_"):
            pending_fn = True; paren = 0
            out.append("fn"); i += 2; continue
        if pending_fn:
            if c in "(<[":
                paren += 1
            elif c in ")>]":
                if not (c == ">" and i > 0 and src[i-1] == "-"):
                    paren -= 1
            elif c == ";" and paren <= 0:
                pending_fn = False
            elif c == "{" and paren <= 0:
                j = skip_block(src, i)
                out.append(";")
                i = j; pending_fn = False; continue
        out.append(c); i += 1
    return "".join(out)


def skip_block(src: str, i: int) -> int:
    """i aponta para `{`; devolve o índice depois do `}` correspondente."""
    depth, n = 0, len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); i = n if j < 0 else j + 2; continue
        m = re.match(r'(b|c)?r(#*)"', src[i:i+8])
        if m and (i == 0 or not (src[i-1].isalnum() or src[i-1] == "_")):
            end = '"' + m.group(2)
            j = src.find(end, i + m.end()); i = n if j < 0 else j + len(end); continue
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            i = j + 1; continue
        if c == "'":
            m = re.match(r"'(\\(x..|u\{[0-9a-fA-F]+\}|.)|[^\\'])'", src[i:i+12])
            if m:
                i += m.end(); continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def items(text: str):
    """Divide o texto (já sem corpos de fn) em itens de topo: (doc+attrs, cabeçalho, corpo|None)."""
    lines = text.split("\n")
    res, buf, i = [], [], 0
    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if not s:
            buf = [] if not buf or not buf[-1].strip().startswith("///") else buf
            i += 1; continue
        so_atributo = s.startswith("#[") and re.fullmatch(r"#\[.*\]", s) is not None
        if (s.startswith(("///", "//")) or so_atributo) and not s.startswith("//!"):
            buf.append(l); i += 1; continue
        if s.startswith("//!"):
            i += 1; continue
        # junta até achar `{` ou `;` no nível 0
        chunk = [l]; depth = l.count("{") - l.count("}")
        while depth == 0 and not re.search(r"[;{}]\s*$", chunk[-1].strip() or ";") and i + 1 < len(lines):
            i += 1; chunk.append(lines[i]); depth += lines[i].count("{") - lines[i].count("}")
        while depth > 0 and i + 1 < len(lines):
            i += 1; chunk.append(lines[i]); depth += lines[i].count("{") - lines[i].count("}")
        res.append((buf, chunk))
        buf = []; i += 1
    return res


def hidden(attrs) -> bool:
    a = " ".join(attrs)
    return "doc(hidden)" in a or "cfg(test)" in a or "#[cfg(any(test" in a


def clean_doc(attrs):
    return [x for x in attrs if x.strip().startswith("///")]

if len(sys.argv) != 4:
    sys.exit(__doc__)
GEN = Path(sys.argv[2])
SRC = Path(sys.argv[1])
VOCAB = SRC / "crates/sunrise-mod-vocab/src"
API = SRC / "crates/sunrise-mod-api/src"
OUT = Path(sys.argv[3])
ORIGEM = "Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3)"

def undoc(lines):
    return "\n".join(re.sub(r"^\s*/// ?", "", x) for x in lines)

def compact(sig: str) -> str:
    s = re.sub(r"\s+", " ", sig).strip()
    s = re.sub(r"\s*([(),:<>\[\];&])\s*", r"\1", s)
    s = s.replace(",", ", ").replace(":", ": ").replace(": : ", "::").replace(":: ", "::")
    s = re.sub(r"(\w)->", r"\1 ->", s).replace(")->", ") ->").replace("->", "-> ").replace("->  ", "-> ")
    s = s.replace("&mut", "&mut ").replace("&mut  ", "&mut ").replace("&'a", "&'a ").replace("&'a  ", "&'a ")
    # só a palavra `dyn` inteira (antes quebrava `update_dynamic_texture` em `update_dyn amic_texture`)
    s = s.replace("& 'a", "&'a")
    s = re.sub(r"\bdyn\b\s*", "dyn ", s)
    s = re.sub(r"\bimpl(\w)", r"impl \1", s)
    s = re.sub(r"\bwhere(\w)", r" where \1", s)
    return s

def write(rel, header, body):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"{header}\n\n> Extraído de: {ORIGEM}. Só comentários oficiais e assinaturas; os corpos foram removidos.\n\n{body}", encoding="utf-8")

# ---------------------------------------------------------------- Hooks
gen = (GEN / "mod_api_generated.rs").read_text()
glines = gen.split("\n")
start = next(i for i, l in enumerate(glines) if l.startswith("pub trait Hooks"))
end = next(i for i in range(start, len(glines)) if glines[i] == "}")
trait = strip_fn_bodies("\n".join(glines[start + 1:end]))
hooks = []
for attrs, chunk in items(trait):
    sig = compact(" ".join(chunk))
    m = re.match(r"fn (\w+)", sig)
    if not m or hidden(attrs):
        continue
    hooks.append((m.group(1), clean_doc(attrs), sig))

events = {}
_i = 0
while _i < len(glines):
    _m = re.match(r"pub struct (\w+)(<[^>]*>)? \{$", glines[_i])
    if _m and _m.group(1).endswith(("Event", "Answer", "Query")):
        _k = _i + 1
        while _k < len(glines) and glines[_k] != "}":
            _k += 1
        events[_m.group(1)] = ("", "\n".join(glines[_i + 1:_k]))
        _i = _k
    _i += 1

REGRAS = [
    ("07-Cliente-e-Render", r"^(client_|render_|screen_|gui_|camera_|compute_|mouse_|key_|input_|music|sound_|play_|toast|tooltip|window|shader|texture|model_|frame|framerate|highlight|held_|hotbar|register_(.*(render|model|gui|key|particle|client|texture|shader|sprite|tint|layer|atlas|color|debug|pipeline|tooltip|skull|spectator|preset|dimension_transition|fluid_model|item_extension|item_model|select|range))|resolve_player_skin|living_model_posed|humanoid|arm_|get_arm_pose|submit_|world_drawn|world_view|draw_|emissive|visuals|standalone|substitute|customize_|create_skull|section_|movement_input|interaction_key|animate_tick|add_hit|add_destroy|add_section|add_client|biome_colors|block_highlight|block_render|block_entity_submit|block_entity_render|calculate_player_turn|entity_outline|extract_block|flip_frame|gather_effect|hand_drawn|item_decorations|item_bar|map_decorations|muffle|open_chat|panel|prepare_render|recipe_book_ghost|recipes_received|should_display|should_hide|should_cause_reequip|state_at_viewpoint|use_animation|viewed_level|weak_changes|world_views|living_visibility)"),
    ("04-Jogador", r"^(player_|can_player_sleep|sleep|pickup_xp|right_click|left_click|use_item|chat_|server_chat|tab_complete|respawn_position|teleport_command|spread_players|permissions_changed|whitelist|broadcast_message|item_picked_up|item_toss|item_crafted|item_smelted|item_fished|arrow_|attack_entity|critical_hit|sweep_attack|bucket|fill_bucket|bonemeal|entity_interact|trade_|creative_slot)"),
    ("03-Seres-Vivos", r"^(living_|hurt_enemy|armor_hurt|damage_item|mob_effect|on_effect_added|should_apply_effect|effect_|consume_effect|can_eat)"),
    ("02-Entidades", r"^(entity_|entities_|mob_|animal_|baby_|finalize_spawn|creeper_|ender|lightning|projectile|vehicle_|minecart|raid_|native_village|explosion_|tnt_|xp_|experience_|exp_|item_spawn|item_expire|general_entity|custom_spawners|native_potential|spawn_|create_spawn|can_entity|gaze|end_crystal|dragon_|firework|wind_burst|target_hit|item_after_vertical|on_entity_item_update|baby|potion_splash|player_bots)"),
    ("05-Blocos-Mundo-e-Fluidos", r"^(block_|break_block|can_|is_|on_|should_|fluid_|rail_|piston_|neighbor_|crop_|leaves_|bell_|note_|sculk|sponge|farmland|fence|fire_|ignited|light_|map_color|may_place|moisture|must_survive|perform_bonemeal|place_liquid|placement_|random_tick|remove_block|rotate|mirror|set_placed_by|smoke|state_for|step_on|tick_block|tool_modified|alter_ground|adjacent_|affect_|analog_|beacon_|bounce_|collision_|connects_|contained_|create_fluid|destroy_progress|empty_contents|explosion_resistance|falling_tick|friction|has_analog|level_|chunk_|world_|weather|time_skip|tick_|portal_|vault_|spawner_|section_visibility|makes_|stateful_|hanging_|pre_remove|vanilla_game_event|biome)"),
    ("06-Itens-Menus-e-Receitas", r"^(item_|items|anvil_|recipe_|furnace_|brewing_|potion_|enchant|apply_enchant|get_enchantment|supports_enchant|loot_|menu_|inventory_|container_|contents_|hopper_|crafting_|crafter_|prepare_|grindstone_|compost|clone_item|dispense|campfire|ingredient|modify_default|default_components|component_types|data_map|can_fit|can_grindstone|can_place_item|can_take_item|is_combine|is_piglin|is_primary|use_duration|on_stop_using|on_use_tick|release_using|on_item_use|xp_repair|creator_mod_id|block_clone_item|build_creative)"),
    ("01-Ciclo-Registro-e-Servidor", r"^(server_|register|game_|data|tags_|add_|refresh_|difficulty|console_|setting_|mod_|command|configuration|world_save|world_seed|level_save|tick_target|framerate|items$|blocks$)"),
]

def categoria(nome):
    for pasta, rx in REGRAS:
        if re.match(rx, nome):
            return pasta
    return "08-Outros"

grupos = {}
for nome, doc, sig in hooks:
    grupos.setdefault(categoria(nome), []).append((nome, doc, sig))

INTRO_HOOKS = """Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`."""

def render_hook(nome, doc, sig):
    s = [f"### `{nome}`\n", undoc(doc).strip(), "", "```rust", sig.rstrip(";") + ";"]
    m = re.search(r"event: &mut (\w+)", sig)
    if m and m.group(1) in events:
        edoc, fields = events[m.group(1)]
        fl = [f for f in fields.split("\n") if f.strip()]
        s += ["", f"pub struct {m.group(1)} {{", *["    " + f for f in fl], "}"]
    s += ["```", ""]
    return "\n".join(s)

MAX = 90_000
indice = []
for pasta, lista in sorted(grupos.items()):
    lista.sort()
    partes, atual = [], []
    tam = 0
    for h in lista:
        t = render_hook(*h)
        if atual and tam + len(t) > MAX:
            partes.append(atual); atual, tam = [], 0
        atual.append((h[0], t)); tam += len(t)
    partes.append(atual)
    for k, parte in enumerate(partes, 1):
        nomearq = f"hooks-{k}.md" if len(partes) > 1 else "hooks.md"
        nomes = ", ".join(f"`{n}`" for n, _ in parte)
        write(f"Hooks/{pasta}/{nomearq}", f"# Hooks: {pasta[3:].replace('-', ' ')}"
              + (f" (parte {k}/{len(partes)})" if len(partes) > 1 else ""),
              INTRO_HOOKS + "\n\nNeste arquivo: " + nomes + "\n\n" + "\n".join(t for _, t in parte))
    indice.append((pasta, [n for n, _, _ in lista]))

# ---------------------------------------------------------------- Handles
def pub_methods_from_impl(chunk_text, only_pub=True):
    if "{" not in chunk_text or "}" not in chunk_text:
        return []
    corpo = chunk_text[chunk_text.index("{") + 1: chunk_text.rindex("}")]
    res = []
    for attrs, ch in items(corpo):
        if hidden(attrs):
            continue
        sig = compact(" ".join(ch))
        if not re.match(r"(pub )?(const )?(unsafe )?fn ", sig):
            continue
        if only_pub and not sig.startswith("pub "):
            continue
        res.append((re.search(r"fn (\w+)", sig).group(1), clean_doc(attrs), sig))
    return res

handles = {}
host_txt = strip_fn_bodies((GEN / "mod_api_generated_host.rs").read_text())
for attrs, chunk in items(host_txt):
    head = chunk[0]
    m = re.match(r"impl (\w+) \{", head)
    if m and not hidden(attrs):
        handles.setdefault(m.group(1), []).extend(pub_methods_from_impl("\n".join(chunk)))

tipos_doc = {}
def scan_vocab(path: Path):
    txt = strip_fn_bodies(path.read_text())
    for attrs, chunk in items(txt):
        head = " ".join(chunk[:2])
        if hidden(attrs):
            continue
        m = re.match(r"\s*impl(?:<[^>]*>)? (\w+)(?:<[^>]*>)? \{", chunk[0])
        if m and m.group(1).endswith("Ref"):
            handles.setdefault(m.group(1), []).extend(pub_methods_from_impl("\n".join(chunk)))
        m2 = re.match(r"\s*pub (?:struct|enum) (\w+Ref)\b", chunk[0])
        if m2:
            tipos_doc[m2.group(1)] = undoc(clean_doc(attrs))

for f in sorted(VOCAB.rglob("*.rs")):
    if "test" in f.name or "testing" in f.parts or "__private" in str(f):
        continue
    scan_vocab(f)

def render_metodos(lista):
    vistos, out = set(), []
    for nome, doc, sig in sorted(lista, key=lambda x: x[0]):
        if (nome, sig) in vistos:
            continue
        vistos.add((nome, sig))
        out.append(f"### `{nome}`\n\n{undoc(doc).strip()}\n\n```rust\n{sig.rstrip(';')};\n```\n")
    return out

INTRO_HANDLES = """Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem."""

for tipo, lista in sorted(handles.items()):
    metodos = render_metodos(lista)
    if not metodos:
        continue
    cab = (tipos_doc.get(tipo, "") + "\n\n" if tipos_doc.get(tipo) else "") + INTRO_HANDLES
    partes, atual, tam = [], [], 0
    for t in metodos:
        if atual and tam + len(t) > MAX:
            partes.append(atual); atual, tam = [], 0
        atual.append(t); tam += len(t)
    partes.append(atual)
    for k, parte in enumerate(partes, 1):
        nomes = ", ".join(re.match(r"### `(\w+)`", t).group(1) for t in parte)
        sufixo = f"-{k}" if len(partes) > 1 else ""
        write(f"Handles/{tipo}{sufixo}.md", f"# `{tipo}`" + (f" (parte {k}/{len(partes)})" if len(partes) > 1 else ""),
              cab + "\n\nMétodos neste arquivo: " + nomes + "\n\n" + "\n".join(parte))

# ---------------------------------------------------------------- Host (serviços)
def trait_api(path: Path, filtro):
    txt = strip_fn_bodies(path.read_text())
    out = []
    for attrs, chunk in items(txt):
        m = re.match(r"\s*pub trait (\w+)", chunk[0])
        if not m or hidden(attrs) or not filtro(m.group(1)):
            continue
        corpo = "\n".join(chunk)
        metodos = []
        for a2, ch in items(corpo[corpo.index("{") + 1: corpo.rindex("}")]):
            if hidden(a2):
                continue
            sig = compact(" ".join(ch))
            if re.match(r"fn ", sig):
                metodos.append((re.search(r"fn (\w+)", sig).group(1), clean_doc(a2), sig))
        if metodos:
            out.append((m.group(1), undoc(clean_doc(attrs)), metodos))
    return out

def eh_host(n):
    return "Backend" not in n

INTRO_HOST = """Como ler: estes são os métodos chamados direto no host do hook (`host.metodo(...)`), por área.
`*Host` vale nos dois lados (leitura), `*ServerHost` só com `&mut dyn ServerHost`, `*ClientHost` só no
cliente. Métodos de um objeto específico ficam nos handles (pasta `Handles/`)."""

blocos = []
for f in sorted((VOCAB / "host").glob("*.rs")):
    for nome, doc, metodos in trait_api(f, eh_host):
        b = [f"## `{nome}` ({f.stem})\n", doc.strip(), ""]
        b += render_metodos(metodos)
        blocos.append((f.stem, "\n".join(b)))
partes, atual, tam = [], [], 0
for area, t in blocos:
    if atual and tam + len(t) > MAX:
        partes.append(atual); atual, tam = [], 0
    atual.append((area, t)); tam += len(t)
partes.append(atual)
for k, parte in enumerate(partes, 1):
    areas = sorted({a for a, _ in parte})
    write(f"Host/host-{k}.md", f"# Métodos do host (parte {k}/{len(partes)}): {areas[0]} … {areas[-1]}",
          INTRO_HOST + "\n\nÁreas neste arquivo: " + ", ".join(areas) + "\n\n" + "\n".join(t for _, t in parte))

# ---------------------------------------------------------------- Tipos e Registro
def api_de_arquivo(path: Path):
    """Itens públicos de um arquivo: structs/enums inteiros (sem impls privados) e fns/métodos pub."""
    txt = strip_fn_bodies(path.read_text())
    out = []
    for attrs, chunk in items(txt):
        if hidden(attrs):
            continue
        head = chunk[0].strip()
        doc = undoc(clean_doc(attrs)).strip()
        if re.match(r"pub (struct|enum|type|const|trait)\b", head):
            corpo = "\n".join(chunk)
            if head.startswith("pub trait"):
                ms = []
                if "{" in corpo:
                    for a2, ch in items(corpo[corpo.index("{") + 1: corpo.rindex("}")]):
                        if hidden(a2):
                            continue
                        s2 = compact(" ".join(ch))
                        if s2.startswith(("fn ", "type ", "const ")):
                            d2 = "\n".join("    " + x.strip() for x in clean_doc(a2))
                            ms.append((d2 + "\n" if d2 else "") + "    " + s2.rstrip(";") + ";")
                corpo = head.split("{")[0].strip() + " {\n" + "\n".join(ms) + "\n}"
            else:
                corpo = "\n".join(l for l in chunk if not l.strip().startswith("//") or l.strip().startswith("///"))
            out.append(f"{doc}\n\n```rust\n{corpo}\n```\n" if doc else f"```rust\n{corpo}\n```\n")
        elif re.match(r"pub (const )?fn ", head):
            out.append(f"{doc}\n\n```rust\n{compact(' '.join(chunk)).rstrip(';')};\n```\n")
        elif re.match(r"impl(?:<[^>]*>)? \w+", head) and " for " not in head:
            ms = pub_methods_from_impl("\n".join(chunk))
            if ms:
                tipo = re.match(r"impl(?:<[^>]*>)? (\w+)", head).group(1)
                out.append(f"#### Métodos de `{tipo}`\n\n" + "\n".join(
                    f"- {undoc(d).strip().split(chr(10))[0] if d else ''}\n  ```rust\n  {s.rstrip(';')};\n  ```" for _, d, s in ms))
    return "\n".join(out)

def grupo_de_arquivos(pasta_saida, titulo, arquivos, intro):
    for f in arquivos:
        corpo = api_de_arquivo(f)
        if len(corpo.strip()) < 200:
            continue
        rel = f.relative_to(SRC)
        nome = f.parent.name + "-" + f.stem if f.stem in ("mod", "types") else f.stem
        while len(corpo) > MAX:
            corte = corpo.rfind("\n```\n", 0, MAX) + 5
            write(f"{pasta_saida}/{nome}.md", f"# {titulo}: `{nome}`", intro + f"\n\nFonte: `{rel}`\n\n" + corpo[:corte])
            corpo = corpo[corte:]; nome += "+"
        write(f"{pasta_saida}/{nome}.md", f"# {titulo}: `{nome}`", intro + f"\n\nFonte: `{rel}`\n\n" + corpo)

TIPOS = ["text/mod.rs", "command/types.rs", "item/item_stack.rs", "item/types.rs", "entity/types.rs",
         "world/types.rs", "game.rs", "host.rs",
         # render em primeira pessoa e tipos do cliente (HandRender, HandDrawContext...): faltavam no teste do Punchy
         "client/first_person.rs", "client/types.rs"]
grupo_de_arquivos("Tipos", "Tipos", [VOCAB / t for t in TIPOS if (VOCAB / t).is_file()],
                  "Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).")
grupo_de_arquivos("Registro", "Registro", [f for f in sorted((VOCAB / "parts").glob("*.rs")) if "test" not in f.name],
                  "API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, "
                  "partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.")

# ---------------------------------------------------------------- Parts (comportamento por objeto)
for m in re.finditer(r"^pub trait (\w+Part)\b[^{]*\{\n(.*?)^\}", gen, re.M | re.S):
    nome, corpo = m.group(1), strip_fn_bodies(m.group(2))
    ms = []
    for a2, ch in items(corpo):
        if hidden(a2):
            continue
        sig = compact(" ".join(ch))
        if sig.startswith("fn "):
            ms.append((re.search(r"fn (\w+)", sig).group(1), clean_doc(a2), sig))
    metodos = render_metodos(ms)
    partes, atual, tam = [], [], 0
    for t in metodos:
        if atual and tam + len(t) > MAX:
            partes.append(atual); atual, tam = [], 0
        atual.append(t); tam += len(t)
    partes.append(atual)
    for k, parte in enumerate(partes, 1):
        sufixo = f"-{k}" if len(partes) > 1 else ""
        write(f"Parts/{nome}{sufixo}.md", f"# `{nome}`" + (f" (parte {k}/{len(partes)})" if len(partes) > 1 else ""),
              "Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). "
              "Implemente os métodos que precisar; os outros mantêm o comportamento padrão.\n\n" + "\n".join(parte))

# ---------------------------------------------------------------- Índice de nomes exportados
def itens_topo(path: Path):
    """Nomes `pub` de topo de um arquivo Rust (structs, enums, traits, tipos, fns, consts, macros)."""
    out, ant = set(), ""
    for l in path.read_text().split("\n"):
        m = re.match(r"pub (?:const |unsafe |async )*(?:struct|enum|trait|type|fn|const|static|mod|union) (\w+)", l)
        if m and "doc(hidden)" not in ant:
            out.add(m.group(1))
        m = re.match(r"macro_rules! (\w+)", l)
        if m and "macro_export" in ant:
            out.add(m.group(1))
        if l.strip():
            ant = l
    return out

exp = (GEN / "mod_api_exports_root.rs").read_text()
nomes = set()
for linha in exp.split("\n"):
    m = re.search(r"pub use (.*?) ;\s*$", linha)
    if not m:
        continue
    caminho = m.group(1)
    if caminho.endswith(":: *"):  # glob: todos os itens pub do módulo
        mod = caminho.replace("crate ::", "").replace(" ", "").removesuffix("::*").split("::")
        if mod == ["generated"]:
            arq = GEN / "mod_api_generated.rs"
        else:
            arq = VOCAB.joinpath(*mod[:-1], mod[-1] + ".rs")
            if not arq.is_file():
                arq = VOCAB.joinpath(*mod, "mod.rs")
        if arq.is_file():
            nomes |= itens_topo(arq)
        continue
    corpo = caminho.split("{", 1)[1].rsplit("}", 1)[0] if "{" in caminho else caminho.rsplit("::", 1)[-1]
    for parte in corpo.split(","):
        parte = parte.strip()
        if not parte or parte == "self":
            continue
        nomes.add(parte.split(" as ")[-1].strip().rsplit("::", 1)[-1].strip())
nomes |= itens_topo(VOCAB / "lib.rs") | itens_topo(API / "lib.rs")
nomes = sorted(n for n in nomes if re.fullmatch(r"\w+", n))
write("nomes-exportados.md", "# Nomes que `mod_api` exporta",
      f"Tudo o que dá para importar com `use mod_api::{{...}}` ({len(nomes)} nomes): os `pub use` explícitos e os\n"
      "módulos reexportados por inteiro (`pub use ...::*`, inclusive os tipos de evento gerados).\n"
      "Além destes, `mod_api::prelude` (`use mod_api::prelude::*;`) traz os traits de área dos hosts\n"
      "(`ResourcesHost`, `PlayersClientHost`…), para usar como limite em funções genéricas (`H: ResourcesHost`).\n"
      "Um nome fora desta lista não é importável de `mod_api` nesta versão. Para saber o que o nome é,\n"
      "procure-o em `Hooks/`, `Handles/`, `Host/`, `Parts/`, `Registro/` ou `Tipos/`.\n\n"
      + ", ".join(f"`{n}`" for n in nomes) + "\n")

for pasta, nomes_h in indice:
    print(pasta, len(nomes_h))
print("handles:", len(handles))

# ---------------------------------------------------------------- Índice de máquina (Tools/compilar.py)
# Todas as fns e campos públicos da API, inclusive os que os .md não detalham. Não é documentação:
# serve para o compilador da DevTools não acusar erro falso e dizer em que tipo/arquivo um nome mora.
import json as _json

idx_metodos, idx_campos = {}, {}

def _indexa(txt: str, rel: str):
    for attrs, chunk in items(txt):
        if hidden(attrs):
            continue
        cab = " ".join(x.strip() for x in chunk[:3])
        corpo = "\n".join(chunk)
        m = re.match(r"(?:pub(?:\([^)]*\))? )?mod (\w+)\s*\{", cab)
        if m and "{" in corpo:
            _indexa(corpo[corpo.index("{") + 1: corpo.rindex("}")], rel)
            continue
        m = re.match(r"(?:unsafe )?impl(?:<.*?>)?\s+(?:(?:[\w:]+)(?:<.*?>)?\s+for\s+)?(?:dyn\s+)?([\w:]+)", cab)
        m_tr = re.match(r"pub (?:unsafe )?trait (\w+)", cab)
        if (m and cab.startswith(("impl", "unsafe impl"))) or m_tr:
            dono = (m_tr.group(1) if m_tr else m.group(1).rsplit("::", 1)[-1])
            de_trait = bool(m_tr) or " for " in cab.split("{")[0]
            for nome, _, _ in pub_methods_from_impl(corpo, only_pub=not de_trait):
                idx_metodos.setdefault(nome, set()).add(f"{dono}@{rel}")
            continue
        m = re.match(r"pub (?:const )?(?:unsafe )?(?:async )?fn (\w+)", cab)
        if m:
            idx_metodos.setdefault(m.group(1), set()).add(f"(fn)@{rel}")
            continue
        m = re.match(r"pub struct (\w+)", cab)
        if m and "{" in corpo:
            campos = re.findall(r"^\s*pub (?:\(crate\) )?(\w+)\s*:", corpo[corpo.index("{") + 1:], re.M)
            if campos:
                idx_campos.setdefault(m.group(1), set()).update(campos)

for f in sorted(VOCAB.rglob("*.rs")):
    if "test" in f.name or "testing" in f.parts or "__private" in str(f):
        continue
    _indexa(strip_fn_bodies(f.read_text()), str(f.relative_to(VOCAB)))
for g in ("mod_api_generated_host.rs", "mod_api_generated.rs"):
    if (GEN / g).is_file():
        _indexa(strip_fn_bodies((GEN / g).read_text()), "(gerado)")
p = OUT / "indice-api.json"
p.write_text(_json.dumps({"origem": ORIGEM,
                          "metodos": {k: sorted(v) for k, v in sorted(idx_metodos.items())},
                          "campos": {k: sorted(v) for k, v in sorted(idx_campos.items())}},
                         ensure_ascii=False, separators=(",", ":")))
print("indice-api.json:", len(idx_metodos), "fns,", len(idx_campos), "structs,", p.stat().st_size // 1024, "KiB")

# ---------------------------------------------------------------- Conteúdo por dados (data/<id>/sunrise/*.json)
# O formato JSON de blocos, itens, abas, efeitos e menus vem das structs serde do leitor de
# pacotes (`sunrise-mod-package/src/content.rs`). Só a parte das declarações (até `Content`):
# o resto do arquivo é a leitura do pacote. Os atributos `#[serde(...)]` dizem o nome no JSON,
# o padrão e se chaves desconhecidas são recusadas (`deny_unknown_fields`).
PKG = SRC / "crates/sunrise-mod-package/src/content.rs"
if PKG.is_file():
    txt = PKG.read_text()
    corte = txt.find("\npub struct Content {")
    blocos = []
    for attrs, chunk in items(strip_fn_bodies(txt[:corte] if corte > 0 else txt)):
        if hidden(attrs):
            continue
        cab = chunk[0].strip()
        if not re.match(r"pub (struct|enum) ", cab):
            continue
        doc = undoc(clean_doc(attrs)).strip()
        serde = [x.strip() for x in attrs if x.strip().startswith("#[serde")]
        linhas = [l for l in chunk if not l.strip().startswith("//") or l.strip().startswith("///")]
        bloco = "\n".join(serde + linhas)
        blocos.append((f"{doc}\n\n" if doc else "") + f"```rust\n{bloco}\n```\n")
    corpo = "\n".join(blocos)
    intro = ("Formato dos arquivos `data/<id>/sunrise/<tipo>/<nome>.json` (block, item, creative_tab, mob_effect, "
             "menu, fluid...): as structs que o jogo usa para ler cada um. Campo da struct = chave do JSON "
             "(salvo `#[serde(rename...)]`); `Option`/`#[serde(default)]` = opcional; `deny_unknown_fields` = "
             "chave desconhecida recusa o arquivo. Regras e exemplos: `Conteudo/README.md`.")
    k = 1
    while corpo:
        parte = corpo
        if len(corpo) > MAX:
            c = corpo.rfind("\n```\n", 0, MAX) + 5
            parte, corpo = corpo[:c], corpo[c:]
        else:
            corpo = ""
        write(f"Conteudo/declaracoes-{k}.md", f"# Conteúdo por dados: declarações (parte {k})",
              intro + "\n\nFonte: `crates/sunrise-mod-package/src/content.rs`\n\n" + parte)
        k += 1
    print("Conteudo:", k - 1, "arquivos")
