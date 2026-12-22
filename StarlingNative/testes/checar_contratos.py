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
from core.script.contrato.avaliador import Avaliador, Pesado  # noqa: E402
from core.script.gerador.comum import Ctx, rust_str  # noqa: E402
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
function on_use(jogador: entity): boolean return true end
'''
EXTRAS = {"0x1F", "0x-5", "0xfffffffffffffffff", "--5", "+-3", "1e5", ".5", "5.", ".", "1e", "\u2003 7 \n", "1_0", "ß", "aΣ"}


def puras(runtime: str) -> str:
    """As funções de conta e de texto de runtime.rs, sem as que usam o jogo."""
    nomes = ("s_idx s_sub s_rep s_position s_number s_int fmt_num fmt_vec lua_mod v_add v_sub v_mul v_len v_norm "
             "obj_new obj_get obj_set").split()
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
                valores.append((f.name, caso, comparavel(av.chamar(f, list(caso)))))
            except Pesado:
                continue  # o contrato também desiste destas
            casos.append(caso)
            if len(casos) == (40 if f.name == "lacos" else 250):
                break
        esperado += valores
        linhas = "".join(f"        ({', '.join(map(rust_valor, x))},),\n" if len(x) == 1 else
                         f"        ({', '.join(map(rust_valor, x))}),\n" for x in casos)
        assinatura = ", ".join(RUST_TYPE[t] for t in tipos) + ("," if len(tipos) == 1 else "")
        args = ", ".join(f"x.{i}.clone()" for i in range(len(tipos)))
        chamadas.append(f"    let casos: Vec<({assinatura})> = vec![\n{linhas}    ];\n"
                        f"    for x in casos.iter() {{ println!(\"{{}}\", {nome}(&mut st, {args}).ver()); }}\n")
    if c.errors:
        print(*(f"{e.line}: {e.message}" for e in c.errors), sep="\n")
        return 1
    runtime = (RAIZ / "core/script/runtime.rs").read_text(encoding="utf-8")
    consts = "".join(f"const C_{n}: {'&str' if t == STR else RUST_TYPE[t]} = {lit};\n" for n, (t, lit) in c.consts.items())
    fonte = f'''#![allow(warnings)]
mod rt {{
use std::sync::{{Arc, Mutex}};
pub type V3 = [f64; 3];
#[derive(Clone, Copy)] pub struct E; impl E {{ pub fn id(&self) -> u32 {{ 0 }} }}
pub type Ent = Option<E>;
pub type Obj<T> = Arc<Mutex<T>>;
pub fn log(_: &str, _: &str) {{}}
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
