//! Molang: as expressões dos keyframes (`"math.sin(query.anim_time * 90) * 10"`), no lugar do
//! `MathParser` do GeckoLib. Mesmos operadores e precedência do `Operator` dele (`^` é potência,
//! `/` e `%` por zero devolvem o primeiro valor, `==` com tolerância de 1e-5), as funções
//! `math.*` e variáveis `query.` / `variable.` / `temp.` / `context.` (com os apelidos `q.`,
//! `v.`, `t.`, `c.`). Nomes não diferenciam maiúsculas.
//!
//! Diferença do GeckoLib: `math.asin`, `math.acos` e `math.atan` devolvem graus, como o
//! Blockbench mostra na prévia (o GeckoLib 4 devolve radianos nessas três e graus no `atan2`).

use std::collections::HashMap;
use std::sync::Arc;
use std::sync::atomic::{AtomicU64, Ordering};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Op {
    Or,
    And,
    Eq,
    Ne,
    Lt,
    Le,
    Gt,
    Ge,
    Add,
    Sub,
    Mul,
    Div,
    Mod,
    Pow,
    /// `a ?? b`: `a`, ou `b` se `a` for uma variável que não existe.
    Coalesce,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Func {
    Abs,
    Acos,
    Asin,
    Atan,
    Atan2,
    Ceil,
    Clamp,
    Cos,
    DieRoll,
    DieRollInteger,
    Exp,
    Floor,
    HermiteBlend,
    Lerp,
    LerpRotate,
    Ln,
    Max,
    Min,
    MinAngle,
    Mod,
    Pi,
    Pow,
    Random,
    RandomInteger,
    Round,
    Sin,
    Sqrt,
    ToDeg,
    ToRad,
    Trunc,
    Sign,
}

impl Func {
    fn from_name(name: &str) -> Option<Func> {
        Some(match name {
            "math.abs" => Func::Abs,
            "math.acos" => Func::Acos,
            "math.asin" => Func::Asin,
            "math.atan" => Func::Atan,
            "math.atan2" => Func::Atan2,
            "math.ceil" => Func::Ceil,
            "math.clamp" => Func::Clamp,
            "math.cos" => Func::Cos,
            "math.die_roll" => Func::DieRoll,
            "math.die_roll_integer" => Func::DieRollInteger,
            "math.exp" => Func::Exp,
            "math.floor" => Func::Floor,
            "math.hermite_blend" => Func::HermiteBlend,
            "math.lerp" => Func::Lerp,
            "math.lerprotate" => Func::LerpRotate,
            "math.ln" => Func::Ln,
            "math.max" => Func::Max,
            "math.min" => Func::Min,
            "math.min_angle" => Func::MinAngle,
            "math.mod" => Func::Mod,
            "math.pi" => Func::Pi,
            "math.pow" => Func::Pow,
            "math.random" => Func::Random,
            "math.random_integer" => Func::RandomInteger,
            "math.round" => Func::Round,
            "math.sin" => Func::Sin,
            "math.sqrt" => Func::Sqrt,
            "math.to_deg" => Func::ToDeg,
            "math.to_rad" => Func::ToRad,
            "math.trunc" => Func::Trunc,
            "math.sign" => Func::Sign,
            _ => return None,
        })
    }

    fn random(self) -> bool {
        matches!(self, Func::Random | Func::RandomInteger | Func::DieRoll | Func::DieRollInteger)
    }
}

#[derive(Clone, Debug)]
pub enum Expr {
    Num(f64),
    Var(Arc<str>),
    Neg(Box<Expr>),
    Not(Box<Expr>),
    Bin(Op, Box<Expr>, Box<Expr>),
    Cond(Box<Expr>, Box<Expr>, Box<Expr>),
    Call(Func, Vec<Expr>),
    Assign(Arc<str>, Box<Expr>),
    /// Várias instruções `a; b; return c`: vale o `return` (ou a última).
    Block(Vec<Expr>, Option<usize>),
}

/// Valores das variáveis Molang de uma avaliação (uma entidade, um quadro).
#[derive(Clone, Debug, Default)]
pub struct Scope {
    vars: HashMap<Arc<str>, f64>,
}

impl Scope {
    pub fn new() -> Self {
        Self::default()
    }

    /// `name` com prefixo longo ou curto (`query.x`, `q.x`); maiúsculas não importam.
    ///
    /// 0.3.5: um nome já na forma longa e minúscula (`query.life_time`, o caso de todo quadro)
    /// não cria texto novo: só a primeira gravação aloca.
    pub fn set(&mut self, name: &str, value: f64) {
        let key = normalized(name);
        if let Some(v) = self.vars.get_mut(&*key) {
            *v = value;
        } else {
            self.vars.insert(key.into_owned().into(), value);
        }
    }

    pub fn get(&self, name: &str) -> f64 {
        self.vars.get(&*normalized(name)).copied().unwrap_or(0.0)
    }

    fn set_key(&mut self, key: &Arc<str>, value: f64) {
        if let Some(v) = self.vars.get_mut(key) {
            *v = value;
        } else {
            self.vars.insert(key.clone(), value);
        }
    }

    /// Apaga `temp.*` (o Bedrock zera as temporárias a cada expressão).
    pub fn clear_temps(&mut self) {
        self.vars.retain(|k, _| !k.starts_with("temp."));
    }
}

/// [`normalize`] sem alocar quando o nome já está normalizado.
fn normalized(name: &str) -> std::borrow::Cow<'_, str> {
    let pronto = !name.is_empty()
        && !name.starts_with(char::is_whitespace)
        && !name.ends_with(char::is_whitespace)
        && !name.bytes().any(|b| b.is_ascii_uppercase())
        && !["q.", "v.", "t.", "c."].iter().any(|p| name.starts_with(p));
    if pronto { std::borrow::Cow::Borrowed(name) } else { std::borrow::Cow::Owned(normalize(name)) }
}

fn normalize(name: &str) -> String {
    let lower = name.trim().to_ascii_lowercase();
    for (short, long) in [("q.", "query."), ("v.", "variable."), ("t.", "temp."), ("c.", "context.")] {
        if let Some(rest) = lower.strip_prefix(short) {
            return format!("{long}{rest}");
        }
    }
    lower
}

impl Expr {
    /// Sem variáveis nem sorteio: pode virar um número só ao carregar.
    pub fn is_const(&self) -> bool {
        match self {
            Expr::Num(_) => true,
            Expr::Var(_) | Expr::Assign(..) => false,
            Expr::Neg(a) | Expr::Not(a) => a.is_const(),
            Expr::Bin(_, a, b) => a.is_const() && b.is_const(),
            Expr::Cond(a, b, c) => a.is_const() && b.is_const() && c.is_const(),
            Expr::Call(f, args) => !f.random() && args.iter().all(Expr::is_const),
            Expr::Block(items, _) => items.iter().all(Expr::is_const),
        }
    }

    pub fn eval(&self, s: &mut Scope) -> f64 {
        match self {
            Expr::Num(n) => *n,
            Expr::Var(name) => s.vars.get(name).copied().unwrap_or(0.0),
            Expr::Neg(a) => -a.eval(s),
            Expr::Not(a) => f64::from(u8::from(a.eval(s) == 0.0)),
            Expr::Bin(Op::And, a, b) => f64::from(u8::from(a.eval(s) != 0.0 && b.eval(s) != 0.0)),
            Expr::Bin(Op::Or, a, b) => f64::from(u8::from(a.eval(s) != 0.0 || b.eval(s) != 0.0)),
            Expr::Bin(Op::Coalesce, a, b) => match &**a {
                Expr::Var(name) => match s.vars.get(name) {
                    Some(v) => *v,
                    None => b.eval(s),
                },
                other => other.eval(s),
            },
            Expr::Bin(op, a, b) => {
                let (x, y) = (a.eval(s), b.eval(s));
                binary(*op, x, y)
            }
            Expr::Cond(c, a, b) => {
                if c.eval(s) != 0.0 {
                    a.eval(s)
                } else {
                    b.eval(s)
                }
            }
            Expr::Call(f, args) => {
                let mut v = [0.0f64; 4];
                for (slot, a) in v.iter_mut().zip(args.iter()) {
                    *slot = a.eval(s);
                }
                call(*f, &v, args.len())
            }
            Expr::Assign(name, e) => {
                let v = e.eval(s);
                s.set_key(name, v);
                v
            }
            Expr::Block(items, ret) => {
                let mut last = 0.0;
                for (i, e) in items.iter().enumerate() {
                    last = e.eval(s);
                    if Some(i) == *ret {
                        break;
                    }
                }
                last
            }
        }
    }
}

fn binary(op: Op, a: f64, b: f64) -> f64 {
    let flag = |c: bool| f64::from(u8::from(c));
    match op {
        Op::Eq => flag((a - b).abs() < 1.0e-5),
        Op::Ne => flag((a - b).abs() >= 1.0e-5),
        Op::Lt => flag(a < b),
        Op::Le => flag(a <= b),
        Op::Gt => flag(a > b),
        Op::Ge => flag(a >= b),
        Op::Add => a + b,
        Op::Sub => a - b,
        Op::Mul => a * b,
        Op::Div => {
            if b == 0.0 {
                a
            } else {
                a / b
            }
        }
        Op::Mod => {
            if b == 0.0 {
                a
            } else {
                a % b
            }
        }
        Op::Pow => a.powf(b),
        Op::And | Op::Or | Op::Coalesce => unreachable!(),
    }
}

/// `Mth.wrapDegrees`.
pub fn wrap_degrees(v: f64) -> f64 {
    let mut r = v % 360.0;
    if r >= 180.0 {
        r -= 360.0;
    }
    if r < -180.0 {
        r += 360.0;
    }
    r
}

fn call(f: Func, v: &[f64; 4], n: usize) -> f64 {
    let deg = 180.0 / std::f64::consts::PI;
    match f {
        Func::Abs => v[0].abs(),
        Func::Acos => v[0].clamp(-1.0, 1.0).acos() * deg,
        Func::Asin => v[0].clamp(-1.0, 1.0).asin() * deg,
        Func::Atan => v[0].atan() * deg,
        Func::Atan2 => v[0].atan2(v[1]) * deg,
        Func::Ceil => v[0].ceil(),
        Func::Clamp => v[0].max(v[1]).min(v[2]),
        Func::Cos => (v[0] / deg).cos(),
        Func::Sin => (v[0] / deg).sin(),
        Func::DieRoll => {
            let (lo, hi) = (v[1].min(v[2]), v[1].max(v[2]));
            (0..v[0].floor().max(0.0) as i64).map(|_| lo + random() * (hi - lo)).sum()
        }
        Func::DieRollInteger => {
            let (lo, hi) = (v[1].floor().min(v[2].ceil()), v[1].floor().max(v[2].ceil()));
            (0..v[0].floor().max(0.0) as i64).map(|_| (lo + (random() * (hi - lo + 1.0)).floor()).min(hi)).sum()
        }
        Func::Exp => v[0].exp(),
        Func::Floor => v[0].floor(),
        Func::HermiteBlend => 3.0 * v[0] * v[0] - 2.0 * v[0] * v[0] * v[0],
        Func::Lerp => v[1] + (v[2] - v[1]) * v[0],
        Func::LerpRotate => v[1] + v[0] * wrap_degrees(v[2] - v[1]),
        Func::Ln => v[0].ln(),
        Func::Max => v[0].max(v[1]),
        Func::Min => v[0].min(v[1]),
        Func::MinAngle => wrap_degrees(v[0]),
        Func::Mod => {
            if v[1] == 0.0 {
                v[0]
            } else {
                v[0] % v[1]
            }
        }
        Func::Pi => std::f64::consts::PI,
        Func::Pow => v[0].powf(v[1]),
        Func::Random => {
            if n < 2 {
                random() * v[0]
            } else {
                let (lo, hi) = (v[0].min(v[1]), v[0].max(v[1]));
                lo + random() * (hi - lo)
            }
        }
        Func::RandomInteger => {
            let (lo, hi) = if n < 2 { (0.0, v[0].round()) } else { (v[0].round().min(v[1].round()), v[0].round().max(v[1].round())) };
            (lo + (random() * (hi - lo + 1.0)).floor()).min(hi)
        }
        Func::Round => (v[0] + 0.5).floor(),
        Func::Sqrt => v[0].sqrt(),
        Func::ToDeg => v[0] * deg,
        Func::ToRad => v[0] / deg,
        Func::Trunc => v[0].trunc(),
        Func::Sign => {
            if v[0] > 0.0 {
                1.0
            } else if v[0] < 0.0 {
                -1.0
            } else {
                0.0
            }
        }
    }
}

static RNG: AtomicU64 = AtomicU64::new(0x2545_F491_4F6C_DD1D);

/// Uniforme em [0, 1) (xorshift64*).
pub fn random() -> f64 {
    let mut x = RNG.load(Ordering::Relaxed);
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    RNG.store(x, Ordering::Relaxed);
    (x.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 53) as f64
}

// ------------------------------------------------------------------ leitura

#[derive(Clone, Debug, PartialEq)]
enum Tok {
    Num(f64),
    Name(String),
    Sym(&'static str),
}

const SYMBOLS: [&str; 24] = [
    "==", "!=", "<=", ">=", "&&", "||", "??", "->", "<", ">", "+", "-", "*", "/", "%", "^", "=", "!", "?", ":", ",", "(", ")",
    ";",
];

fn tokenize(src: &str) -> Result<Vec<Tok>, String> {
    let b = src.as_bytes();
    let mut out = Vec::new();
    let mut i = 0;
    while i < b.len() {
        let c = b[i];
        if c.is_ascii_whitespace() {
            i += 1;
        } else if c.is_ascii_digit() || (c == b'.' && b.get(i + 1).is_some_and(u8::is_ascii_digit)) {
            let start = i;
            while i < b.len() && (b[i].is_ascii_digit() || b[i] == b'.') {
                i += 1;
            }
            // sufixo `f` de float, que alguns exportadores deixam
            let text = &src[start..i];
            if i < b.len() && (b[i] == b'f' || b[i] == b'F') {
                i += 1;
            }
            out.push(Tok::Num(text.parse().map_err(|_| format!("número inválido '{text}'"))?));
        } else if c.is_ascii_alphabetic() || c == b'_' {
            let start = i;
            while i < b.len() && (b[i].is_ascii_alphanumeric() || b[i] == b'_' || b[i] == b'.') {
                i += 1;
            }
            out.push(Tok::Name(src[start..i].to_ascii_lowercase()));
        } else if c == b'{' || c == b'}' {
            // blocos de laço do Bedrock não são suportados; as chaves só agrupam
            out.push(Tok::Sym(if c == b'{' { "(" } else { ")" }));
            i += 1;
        } else if c == b'\'' {
            // texto: vira 0 (o GeckoLib também não compara textos)
            i += 1;
            while i < b.len() && b[i] != b'\'' {
                i += 1;
            }
            i += 1;
            out.push(Tok::Num(0.0));
        } else {
            let rest = &src[i..];
            let sym = SYMBOLS
                .iter()
                .find(|s| rest.starts_with(**s))
                .ok_or_else(|| format!("símbolo inesperado '{}'", c as char))?;
            out.push(Tok::Sym(sym));
            i += sym.len();
        }
    }
    Ok(out)
}

/// Lê uma expressão Molang. Constantes viram um número só.
pub fn parse(src: &str) -> Result<Expr, String> {
    let toks = tokenize(src)?;
    let mut p = P { t: toks, i: 0 };
    let e = p.statements()?;
    if p.i < p.t.len() {
        return Err(format!("sobrou '{:?}' em '{src}'", p.t[p.i]));
    }
    Ok(fold(e))
}

fn fold(e: Expr) -> Expr {
    if e.is_const() && !matches!(e, Expr::Num(_)) {
        Expr::Num(e.eval(&mut Scope::new()))
    } else {
        e
    }
}

struct P {
    t: Vec<Tok>,
    i: usize,
}

impl P {
    fn sym(&self, s: &str) -> bool {
        matches!(self.t.get(self.i), Some(Tok::Sym(x)) if *x == s)
    }

    fn eat(&mut self, s: &str) -> bool {
        if self.sym(s) {
            self.i += 1;
            true
        } else {
            false
        }
    }

    fn statements(&mut self) -> Result<Expr, String> {
        let mut items = Vec::new();
        let mut ret = None;
        loop {
            while self.eat(";") {}
            if self.i >= self.t.len() || self.sym(")") {
                break;
            }
            if matches!(self.t.get(self.i), Some(Tok::Name(n)) if n == "return") {
                self.i += 1;
                if ret.is_none() {
                    ret = Some(items.len());
                }
            }
            items.push(self.assign()?);
            if !self.eat(";") {
                break;
            }
        }
        match items.len() {
            0 => Ok(Expr::Num(0.0)),
            1 => Ok(items.pop().unwrap_or(Expr::Num(0.0))),
            _ => Ok(Expr::Block(items, ret)),
        }
    }

    fn assign(&mut self) -> Result<Expr, String> {
        let left = self.ternary()?;
        if self.eat("=") {
            let value = self.assign()?;
            return match left {
                Expr::Var(name) => Ok(Expr::Assign(name, Box::new(value))),
                _ => Err("atribuição a algo que não é variável".into()),
            };
        }
        Ok(left)
    }

    fn ternary(&mut self) -> Result<Expr, String> {
        let c = self.binary(0)?;
        if self.eat("?") {
            let a = self.ternary()?;
            // `a ? b` sem `:` vale 0 quando falso (Bedrock)
            let b = if self.eat(":") { self.ternary()? } else { Expr::Num(0.0) };
            return Ok(Expr::Cond(Box::new(c), Box::new(a), Box::new(b)));
        }
        Ok(c)
    }

    fn op_at(&self) -> Option<(Op, u8)> {
        let Some(Tok::Sym(s)) = self.t.get(self.i) else { return None };
        Some(match *s {
            "??" => (Op::Coalesce, 1),
            "||" => (Op::Or, 2),
            "&&" => (Op::And, 3),
            "==" => (Op::Eq, 4),
            "!=" => (Op::Ne, 4),
            "<" => (Op::Lt, 5),
            "<=" => (Op::Le, 5),
            ">" => (Op::Gt, 5),
            ">=" => (Op::Ge, 5),
            "+" => (Op::Add, 6),
            "-" => (Op::Sub, 6),
            "*" => (Op::Mul, 7),
            "/" => (Op::Div, 7),
            "%" => (Op::Mod, 7),
            "^" => (Op::Pow, 8),
            _ => return None,
        })
    }

    fn binary(&mut self, min: u8) -> Result<Expr, String> {
        let mut left = self.unary()?;
        while let Some((op, prec)) = self.op_at() {
            if prec < min.max(1) {
                break;
            }
            self.i += 1;
            let right = self.binary(prec + 1)?;
            left = Expr::Bin(op, Box::new(left), Box::new(right));
        }
        Ok(left)
    }

    fn unary(&mut self) -> Result<Expr, String> {
        if self.eat("-") {
            return Ok(Expr::Neg(Box::new(self.unary()?)));
        }
        if self.eat("+") {
            return self.unary();
        }
        if self.eat("!") {
            return Ok(Expr::Not(Box::new(self.unary()?)));
        }
        self.primary()
    }

    fn primary(&mut self) -> Result<Expr, String> {
        match self.t.get(self.i).cloned() {
            Some(Tok::Num(n)) => {
                self.i += 1;
                Ok(Expr::Num(n))
            }
            Some(Tok::Sym("(")) => {
                self.i += 1;
                let e = self.statements()?;
                if !self.eat(")") {
                    return Err("falta ')'".into());
                }
                Ok(e)
            }
            Some(Tok::Name(name)) => {
                self.i += 1;
                let mut args = Vec::new();
                let called = self.eat("(");
                if called {
                    while !self.eat(")") {
                        if self.i >= self.t.len() {
                            return Err(format!("falta ')' em {name}("));
                        }
                        args.push(self.assign()?);
                        self.eat(",");
                    }
                }
                match name.as_str() {
                    "true" => return Ok(Expr::Num(1.0)),
                    "false" => return Ok(Expr::Num(0.0)),
                    "math.e" => return Ok(Expr::Num(std::f64::consts::E)),
                    _ => {}
                }
                if let Some(f) = Func::from_name(&name) {
                    return Ok(Expr::Call(f, args));
                }
                // `query.x(args)` sem suporte a argumentos: lê a variável
                Ok(Expr::Var(normalize(&name).into()))
            }
            other => Err(format!("esperava valor, achei {other:?}")),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn ev(src: &str) -> f64 {
        parse(src).unwrap().eval(&mut Scope::new())
    }

    #[test]
    fn basics() {
        assert_eq!(ev("1 + 2 * 3"), 7.0);
        assert_eq!(ev("(1 + 2) * 3"), 9.0);
        assert_eq!(ev("2 ^ 3 * 2"), 16.0);
        assert_eq!(ev("-2 + 5"), 3.0);
        assert_eq!(ev("1 > 0 ? 10 : 20"), 10.0);
        assert_eq!(ev("4 / 0"), 4.0);
        assert!((ev("math.sin(90)") - 1.0).abs() < 1e-9);
        assert_eq!(ev("math.clamp(5, 0, 3)"), 3.0);
        assert_eq!(ev("v.a = 2; v.b = 3; return v.a * v.b;"), 6.0);
        assert_eq!(ev("math.pi"), std::f64::consts::PI);
        assert!(matches!(parse("2 * 3 + math.cos(0)").unwrap(), Expr::Num(n) if n == 7.0));
    }

    #[test]
    fn variables() {
        let e = parse("q.anim_time * 20").unwrap();
        let mut s = Scope::new();
        s.set("query.anim_time", 0.5);
        assert_eq!(e.eval(&mut s), 10.0);
        assert!(!e.is_const());
    }

    /// 0.3.5: o atalho sem alocação chega ao mesmo nome que `normalize`.
    #[test]
    fn normalizado_igual() {
        for n in ["query.life_time", "Query.X", "q.anim_time", " v.coisa ", "t.a", "c.item", "variable.ok", "math.pi", "", "Q.Y"] {
            assert_eq!(normalized(n), normalize(n), "{n:?}");
        }
    }
}
