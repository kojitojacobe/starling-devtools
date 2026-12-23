"""Compara o avaliador dos contratos (.target) com o Rust que o compilador gera.

    python3 testes/checar_contratos.py

Os contratos rodam em Python (core/script/contrato/avaliador.py); no jogo, a mesma função roda em
Rust. Aqui as funções abaixo rodam dos dois lados com centenas de entradas, e qualquer resultado
diferente (até no último bit do número) é um erro. Precisa do rustc. Rode ao mudar `runtime.rs`,
`gerador/` ou o avaliador.
"""
from __future__ import annotations

import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.script import compile_script  # noqa: E402
from core.script.api import ITEM_EVENTS, RUST_TYPE, STR  # noqa: E402
from core.script.contrato import entradas  # noqa: E402
from core.script.contrato.avaliador import Avaliador, Lista, Pesado, copia  # noqa: E402
from core.script.gerador.comum import Ctx, rust_str  # noqa: E402
from core.script.gerador.listas import e_lista  # noqa: E402
from core.starconfig import StarConfig  # noqa: E402

LUA = r'''
local K: number = 7
local NOME: string = "çã{x}"

class Conta
  saldo: number = 10
  nome: string = "a"
  p: vec = vec(1, 2, 3)
  dono: entity = nil
  function init(self, s: number)
    self.saldo = self.saldo + s
  end
  function tirar(self, v: number): boolean
    if self.saldo < v then return false end
    self.saldo = self.saldo - v
    self.nome = self.nome .. "!"
    return true
  end
  function nada(self): number
    if self.saldo > 5 then return self.saldo end
  end
end

local function soma(a: number, b: number): number return a + b * K - a / b end
local function divs(a: number, b: number): number return a // b end
local function resto(a: number, b: number): number return a % b end
local function pot(a: number, b: number): number return a ^ b end
local function junta(a: number, b: number): string return a .. "|" .. b .. NOME .. tostring(a < b) end
local function arred(a: number): string
  return math.floor(a) .. " " .. math.ceil(a) .. " " .. math.abs(a) .. " " .. math.sqrt(a) .. " " .. math.log(a)
end
local function trig(a: number, b: number): number
  return math.sin(a) + math.cos(b) * math.tan(a) + math.atan(a) - math.atan(a, b)
end
local function expo(a: number): number return math.exp(a) end
local function mm(a: number, b: number): number return math.min(a, b, 3) - math.max(a, b / 0, K) end
local function inv(a: number): number return 1 / math.ceil(a) + 1 / math.floor(a) end
local function logica(a: boolean, b: boolean, n: number): string
  return tostring(a and b) .. tostring(a or b) .. tostring(not a) .. tostring(a and n) .. tostring(n or a) .. tostring(b or n)
end
local function nils(a: boolean): string
  local e: entity = nil
  local f: entity = e or nil
  return tostring(e and nil) .. tostring(nil or e) .. tostring(f == nil) .. tostring(e and a) .. tostring(e) .. tostring(e or a)
end
local function lua_or(a: number, b: number): number return (a or b) + (a and b) end
local function lacos(n: number, passo: number): number
  local t: number = 0
  for i = n, 10, passo do
    if i > 8 then break end
    t = t + i
  end
  local k: number = 0
  while k < 5 do
    k = k + 1
    if k == 3 then t = t * 2 end
  end
  repeat
    local fim: number = k
    k = k - 1
  until fim < 2
  do local t: number = 5 k = k + t end
  return t * 100 + k
end
local function cedo(n: number): number
  for i = 1, 5 do
    for j = 1, 5 do
      if i * j > n then return i * 10 + j end
    end
  end
  return -1
end
local function vetor(a: vec, b: vec, k: number): vec
  local c: vec = a + b * k - (-a) / k
  c.x = c.y + c.z
  return c
end
local function vtexto(a: vec, b: vec): string
  return tostring(a) .. tostring(a == b) .. tostring(a:length()) .. tostring((a - b):normalize())
end
local function textos(s: string, t: string): string
  return s:upper() .. s:lower() .. s:reverse() .. #s .. s:len() .. s:trim() .. "|" .. s:gsub("a", t) .. s:replace(t, "-")
end
local function buscas(s: string, t: string): string
  return tostring(s:contains(t)) .. tostring(s:starts_with(t)) .. tostring(s:ends_with(t)) .. tostring(s < t) .. s:position(t) .. s:position(t, 2)
end
local function corte(s: string, i: number, j: number): string return s:sub(i, j) .. "|" .. s:sub(i) end
local function rep(s: string, n: number): string return s:rep(n % 9, ",") .. s:rep(-n % 4) end
local function num(s: string): string return tostring(s:is_number()) .. tonumber(s) end
local function num2(n: number, s: string): number return tonumber(n .. s) + tonumber(" " .. n .. " ") end
local function fmt(a: number, s: string): string
  return string.format("%d %5d %-5d| %05d %f %.2f %8.1f %-8.1f| %08.2f %x %X %4x %s %6s %-6s| %.2s %% {}", a, a, a, a, a, a, a, a, a, a, a, a, a, s, s, s)
end
local function objetos(a: number, b: number): string
  local c: Conta = Conta.new(a)
  local d: Conta = c
  local ok: boolean = d:tirar(b)
  c.p = c.p * 2
  c.p = vec(c.p.x, a, b)
  return tostring(ok) .. c.saldo .. c.nome .. tostring(c == d) .. tostring(c.p) .. tostring(c.dono) .. c:nada() .. tostring(c)
end
local function faltou(a: number): string
  if a > 0 then return "ok" end
end
local function mundo_nao(a: number): number print(a) return a end
local NUMS: {number} = {3, 1, 2}
local function l_ler(t: {number}, i: number): string
  local r: string = tostring(t[i]) .. tostring(t[i] == nil) .. (t[i] or 9) .. #t
  if t[i] then r = r .. "tem" end
  if not t[i + 1] then r = r .. "fim" end
  return r .. tostring(t[1] and i > 1) .. tostring(t)
end
local function l_mudar(t: {number}, i: number, v: number): string
  t[i] = v
  table.insert(t, i, v + 1)
  table.insert(t, v)
  t[#t + 1] = i
  local r: number = table.remove(t, i)
  local u: number = table.remove(t)
  table.remove(t, 2)
  return table.concat(t, ";") .. "|" .. r .. "|" .. u
end
local function l_ordem(t: {number}, s: {string}): string
  table.sort(t)
  table.sort(s)
  return table.concat(t, ",") .. table.concat(s)
end
local function l_mesma(t: {number}): string
  local u: {number} = t
  local c: {number} = NUMS
  table.insert(u, 1)
  table.sort(c)
  return #t .. tostring(t == u) .. tostring(t == NUMS) .. table.concat(c) .. table.concat(NUMS)
end
local function l_andar(t: {number}): number
  local s: number = 0
  for i, v in ipairs(t) do
    if v > 5 then table.remove(t, i) end
    if i == 4 then break end
    s = s * 2 + v
  end
  while table.remove(t) ~= nil do s = s + 1 end
  return s + #t
end
local function l_bool(t: {boolean}, i: number): string
  local a: boolean = t[i] or false
  local b: boolean = t[i] and t[i + 1]
  return tostring(a) .. tostring(b) .. tostring(t[i] == nil) .. tostring(t[i])
end
local function l_dentro(t: {{number}}, i: number): string
  table.insert(t, {i})
  local g: {{number}} = {{1, 2}, {}}
  table.insert(g[2], i)
  return #t .. t[1][1] .. g[2][1] .. #t[i]
end
local function l_objetos(n: number): string
  local t: {Conta} = {}
  table.insert(t, Conta.new(n))
  t[1].saldo = t[1].saldo + 1
  local m: Conta = t[1]
  m.saldo = m.saldo * 2
  return t[1].saldo .. t[2].nome .. tostring(t[1] == m)
end
local function dobro(x: number): number return x * 2 end
local function f_num(t: {number}, k: number): string
  local d: {number} = t:map(function(x: number, i: number): number return x * k + i end):map(dobro)
  local p: {number} = d:filter(function(x) return x > k end)
  local a: number = t:reduce(function(s, x, i) return s * 2 + x * i end, k)
  local q: {string} = t:map(function(x) return "n" .. x end)
  return table.concat(d, ",") .. "|" .. table.concat(p, ",") .. "|" .. a .. "|" .. table.concat(q) .. t:sum()
end
local function f_achar(t: {number}, k: number): string
  local a: number = t:find(function(x) return x > k end) or -1
  local r: string = a .. "|" .. (t:min() or 0) .. "|" .. (t:max() or 0) .. "|" .. t:max()
  if t:find(function(x) return x == k end) == nil then r = r .. "nada" end
  if t:min() then r = r .. "tem" end
  return r .. tostring(t:some(function(x) return x < k end)) .. tostring(t:every(function(x) return x < k end))
end
local function f_ordem(t: {number}, i: number, j: number): string
  local a: {number} = t:sort_by(function(x) return -x end)
  local b: {number} = t:sort_by(function(x) return x % 3 end)
  return table.concat(a, ",") .. "|" .. table.concat(b, ",") .. "|" .. table.concat(t:sub(i, j), ",") .. "|" ..
    table.concat(t:sub(i):reverse(), ",") .. "|" .. t:position(i) .. tostring(t:contains(j)) .. #t:copy() .. #t:shuffle()
end
local function f_texto(t: {string}, s: string): string
  local a: {string} = t:sort_by(function(x) return x:lower() end)
  return table.concat(a, ",") .. t:position(s) .. tostring(t:contains(s)) .. t:reduce(function(a, x) return a .. #x end, s)
end
local function f_fora(t: {number}): number
  local n: number = 0
  local m: {boolean} = t:map(function(x)
    n = n + x
    if x > 1 then table.insert(t, x) return true end
    return false
  end)
  local g: {{number}} = t:map(function(x) return {x, x + 1} end)
  return n + #m * 100 + #t + g:reduce(function(s, l) return s + l:sum() end, 0)
end
local function f_curto(x: number): boolean
  return {1, 2, x}:map(function(a) if a > 1 then return a > 2 end end):every(function(b) return b end)
end
function on_use(jogador: entity): boolean return true end
'''
EXTRAS = {"0x1F", "0x-5", "0xfffffffffffffffff", "--5", "+-3", "1e5", ".5", "5.", ".", "1e", "\u2003 7 \n", "1_0", "ß", "aΣ"}


def puras(runtime: str) -> str:
    """As funções de conta e de texto de runtime.rs, sem as que usam o jogo."""
    nomes = ("s_idx s_sub s_rep s_position s_number s_int fmt_num fmt_vec lua_mod v_add v_sub v_mul v_len v_norm "
             "obj_new obj_get obj_set lista lista_len lista_pos lista_opt lista_ler lista_aviso lista_mudar lista_por "
             "lista_tirar_opt lista_tirar lista_ordenar lista_juntar lista_itens lista_map "
             "lista_filtrar lista_reduzir lista_achar lista_algum lista_todos lista_por_chave lista_posicao lista_pedaco "
             "lista_copiar lista_inverter lista_embaralhar lista_soma lista_extremo rand_int").split()
    return "\n".join(re.search(rf"^(pub )?fn {n}\b.*?^}}\n", runtime, re.M | re.S)[0] for n in nomes)


def comparavel(v) -> str:
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, float):
        return "nan" if v != v else struct.pack(">d", v).hex()
    if isinstance(v, tuple):
        return " ".join(map(comparavel, v))
    return v.encode().hex()


def rust_valor(v) -> str:
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, Lista):
        return "rt::lista(vec![" + ", ".join(map(rust_valor, v)) + "])"
    if isinstance(v, tuple):
        return "[" + ", ".join(map(rust_valor, v)) + "]"
    return f"{v!r}_f64" if isinstance(v, float) else f"String::from({rust_str(v)})"


def main() -> int:
    r, erros = compile_script("t.lua", LUA, "m", "t", events=ITEM_EVENTS, script_type="item",
                              starcfg=StarConfig(lua="5.4-unbreakable"))
    if r is None:
        for e in erros:
            print(f"{e.line}:{e.col}: {e.message}")
        return 1
    c = r.compiler
    c.helpers.clear()
    c.helper_sources.clear()
    av = Avaliador(c)
    chamadas, esperado = [], []
    for f in c.functions.values():
        if f.name in c.events:
            continue
        tipos = c.declared_types(f)
        nome, ret = c.helper(f, tipos, f, Ctx(False, None, False))
        achados = entradas.literais(f.body, set()) | (EXTRAS if STR in tipos else set())
        casos, valores = [], []
        for caso in entradas.gerar([t.name for t in f.param_types], achados, 1):
            av.comecar(0)
            try:
                valores.append((f.name, caso, comparavel(av.chamar(f, [copia(v) for v in caso]))))
            except Pesado:
                continue  # o contrato também desiste destas
            casos.append(caso)
            if len(casos) == (40 if f.name == "lacos" else 250):
                break
        esperado += valores
        linhas = "".join(f"        ({', '.join(map(rust_valor, x))},),\n" if len(x) == 1 else
                         f"        ({', '.join(map(rust_valor, x))}),\n" for x in casos)
        assinatura = ", ".join(c.rt(t) for t in tipos) + ("," if len(tipos) == 1 else "")
        args = ", ".join(f"x.{i}.clone()" for i in range(len(tipos)))
        chamadas.append(f"    let casos: Vec<({assinatura})> = vec![\n{linhas}    ];\n"
                        f"    for x in casos.iter() {{ println!(\"{{}}\", {nome}(&mut st, {args}).ver()); }}\n")
    if c.errors:
        print(*(f"{e.line}: {e.message}" for e in c.errors), sep="\n")
        return 1
    runtime = (RAIZ / "core/script/runtime.rs").read_text(encoding="utf-8")
    consts = "".join(f"fn c_{n}() -> {c.rt(t)} {{ {lit} }}\n" if e_lista(t) else
                     f"const C_{n}: {'&str' if t == STR else RUST_TYPE[t]} = {lit};\n" for n, (t, lit) in c.consts.items())
    fonte = f'''#![allow(warnings)]
mod rt {{
use std::sync::{{Arc, Mutex}};
pub type V3 = [f64; 3];
#[derive(Clone, Copy)] pub struct E; impl E {{ pub fn id(&self) -> u32 {{ 0 }} }}
pub type Ent = Option<E>;
pub type Obj<T> = Arc<Mutex<T>>;
pub type Lista<T> = Obj<Vec<T>>;
pub fn log(_: &str, _: &str) {{}}
pub fn rand01() -> f64 {{ 0.5 }}
{puras(runtime)}
}}
const MOD_ID: &str = "m";
pub struct St;
{consts}{chr(10).join(c.class_structs())}
{chr(10).join(c.helper_sources)}
trait Ver {{ fn ver(&self) -> String; }}
impl Ver for f64 {{ fn ver(&self) -> String {{ if self.is_nan() {{ "nan".into() }} else {{ format!("{{:016x}}", self.to_bits()) }} }} }}
impl Ver for bool {{ fn ver(&self) -> String {{ self.to_string() }} }}
impl Ver for [f64; 3] {{ fn ver(&self) -> String {{ self.iter().map(|v| v.ver()).collect::<Vec<_>>().join(" ") }} }}
impl Ver for String {{ fn ver(&self) -> String {{ self.bytes().map(|b| format!("{{b:02x}}")).collect() }} }}
fn main() {{
    let mut st = St;
{"".join(chamadas)}}}
'''
    with tempfile.TemporaryDirectory() as tmp:
        rs = Path(tmp) / "t.rs"
        rs.write_text(fonte, encoding="utf-8")
        p = subprocess.run(["rustc", "--edition=2021", "-o", f"{tmp}/t", str(rs)], capture_output=True, text=True)
        if p.returncode:
            print(p.stderr[-4000:])
            return 1
        saida = subprocess.run([f"{tmp}/t"], capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
    diferentes = [(n, caso, py, rs) for (n, caso, py), rs in zip(esperado, saida, strict=True) if py != rs]
    por_funcao: dict[str, list] = {}
    for n, *resto in diferentes:
        por_funcao.setdefault(n, []).append(resto)
    for n, lista in por_funcao.items():
        caso, py, rs = lista[0]
        print(f"DIFERENTE {n}{caso} ({len(lista)} casos)\n  contrato: {_ler(py)}\n  jogo:     {_ler(rs)}")
    print(f"{len(esperado)} chamadas de {len(chamadas)} funções; {len(diferentes)} diferença(s)")
    return 1 if diferentes else 0


def _ler(v: str) -> str:
    try:
        if re.fullmatch(r"[0-9a-f]{16}", v):
            return repr(struct.unpack(">d", bytes.fromhex(v))[0])
        return repr(bytes.fromhex(v).decode())
    except ValueError:
        return v


if __name__ == "__main__":
    raise SystemExit(main())
