// Native View: leitura do .star (um zip) e do TOML dos starmods.
var NV = globalThis.NV || (globalThis.NV = {});

NV.star = (function () {
  "use strict";

  var decoder = new TextDecoder("utf-8");

  function text(bytes) {
    return decoder.decode(bytes);
  }

  // ------------------------------------------------------------------ zip

  async function inflateRaw(bytes) {
    var stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate-raw"));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  /** Lê o zip inteiro: caminho -> bytes. Pastas são ignoradas. */
  async function readZip(buf) {
    var data = new Uint8Array(buf);
    var view = new DataView(buf);
    // O fim do diretório central (assinatura 0x06054b50) fica nos últimos 22 + 65535 bytes.
    var eocd = -1;
    for (var i = data.length - 22; i >= Math.max(0, data.length - 22 - 65535); i--) {
      if (view.getUint32(i, true) === 0x06054b50) {
        eocd = i;
        break;
      }
    }
    if (eocd < 0) throw new Error("não é um arquivo .star (zip)");
    var count = view.getUint16(eocd + 10, true);
    var offset = view.getUint32(eocd + 16, true);
    var files = new Map();
    for (var n = 0; n < count; n++) {
      if (view.getUint32(offset, true) !== 0x02014b50) throw new Error("não é um arquivo .star (zip)");
      var method = view.getUint16(offset + 10, true);
      var size = view.getUint32(offset + 20, true);
      var nameLen = view.getUint16(offset + 28, true);
      var extraLen = view.getUint16(offset + 30, true);
      var commentLen = view.getUint16(offset + 32, true);
      var local = view.getUint32(offset + 42, true);
      var name = text(data.subarray(offset + 46, offset + 46 + nameLen)).replace(/\\/g, "/");
      offset += 46 + nameLen + extraLen + commentLen;
      if (name.endsWith("/")) continue;
      var start = local + 30 + view.getUint16(local + 26, true) + view.getUint16(local + 28, true);
      var raw = data.subarray(start, start + size);
      if (method === 0) files.set(name, raw.slice());
      else if (method === 8) files.set(name, await inflateRaw(raw));
      else throw new Error("compressão não suportada em " + name);
    }
    return files;
  }

  // ------------------------------------------------------------------ TOML
  // Só o que os starmods usam: tabelas, [[tabelas]], textos, números, booleanos,
  // listas e tabelas inline. Sem datas e sem textos de várias linhas.

  function Parser(src, line) {
    this.s = src;
    this.i = 0;
    this.line = line;
  }

  Parser.prototype.fail = function (msg) {
    throw new Error("TOML, linha " + this.line + ": " + msg);
  };
  Parser.prototype.ws = function () {
    while (this.i < this.s.length && /[ \t]/.test(this.s[this.i])) this.i++;
  };
  Parser.prototype.ws_nl = function () {
    // dentro de listas e tabelas inline: espaços, quebras e comentários
    for (;;) {
      this.ws();
      var c = this.s[this.i];
      if (c === "\n") {
        this.i++;
        this.line++;
      } else if (c === "#") {
        while (this.i < this.s.length && this.s[this.i] !== "\n") this.i++;
      } else return;
    }
  };
  Parser.prototype.key = function () {
    this.ws();
    var parts = [];
    for (;;) {
      this.ws();
      var c = this.s[this.i];
      if (c === '"' || c === "'") parts.push(this.string());
      else {
        var m = /^[A-Za-z0-9_-]+/.exec(this.s.slice(this.i));
        if (!m) this.fail("esperava um nome de chave");
        parts.push(m[0]);
        this.i += m[0].length;
      }
      this.ws();
      if (this.s[this.i] === ".") this.i++;
      else return parts;
    }
  };
  Parser.prototype.string = function () {
    var q = this.s[this.i++];
    var out = "";
    while (this.i < this.s.length) {
      var c = this.s[this.i++];
      if (c === q) return out;
      if (c === "\n") break;
      if (c === "\\" && q === '"') {
        var e = this.s[this.i++];
        var map = { n: "\n", t: "\t", r: "\r", '"': '"', "\\": "\\" };
        if (e === "u") {
          out += String.fromCharCode(parseInt(this.s.substr(this.i, 4), 16));
          this.i += 4;
        } else if (e in map) out += map[e];
        else this.fail("escape inválido \\" + e);
      } else out += c;
    }
    this.fail("texto sem fechar aspas");
  };
  Parser.prototype.value = function () {
    this.ws();
    var c = this.s[this.i];
    if (c === undefined || c === "\n" || c === "#") this.fail("falta o valor");
    if (c === '"' || c === "'") return this.string();
    if (c === "[") {
      this.i++;
      var list = [];
      for (;;) {
        this.ws_nl();
        if (this.s[this.i] === "]") {
          this.i++;
          return list;
        }
        list.push(this.value());
        this.ws_nl();
        if (this.s[this.i] === ",") this.i++;
        else if (this.s[this.i] !== "]") this.fail("esperava , ou ] na lista");
      }
    }
    if (c === "{") {
      this.i++;
      var obj = {};
      this.ws();
      if (this.s[this.i] === "}") {
        this.i++;
        return obj;
      }
      for (;;) {
        var k = this.key();
        this.ws();
        if (this.s[this.i] !== "=") this.fail("esperava =");
        this.i++;
        setPath(obj, k, this.value(), this);
        this.ws();
        if (this.s[this.i] === ",") this.i++;
        else if (this.s[this.i] === "}") {
          this.i++;
          return obj;
        } else this.fail("esperava , ou } na tabela");
      }
    }
    var m = /^(true|false|[+-]?(?:inf|nan)|[+-]?[0-9_]+(?:\.[0-9_]+)?(?:[eE][+-]?[0-9_]+)?|0x[0-9A-Fa-f_]+)/
      .exec(this.s.slice(this.i));
    if (!m) this.fail("valor desconhecido");
    this.i += m[0].length;
    var v = m[0];
    if (v === "true") return true;
    if (v === "false") return false;
    if (/inf/.test(v)) return v[0] === "-" ? -Infinity : Infinity;
    if (/nan/.test(v)) return NaN;
    return Number(v.replace(/_/g, ""));
  };

  function setPath(root, parts, value, p) {
    var t = root;
    for (var i = 0; i < parts.length - 1; i++) {
      if (t[parts[i]] === undefined) t[parts[i]] = {};
      t = t[parts[i]];
      if (Array.isArray(t)) t = t[t.length - 1];
      if (typeof t !== "object" || t === null) p.fail("chave repetida: " + parts.join("."));
    }
    var last = parts[parts.length - 1];
    if (Object.prototype.hasOwnProperty.call(t, last)) p.fail("chave repetida: " + parts.join("."));
    t[last] = value;
  }

  function tableAt(root, parts, array, p) {
    var t = root;
    for (var i = 0; i < parts.length; i++) {
      var k = parts[i];
      var isLast = i === parts.length - 1;
      if (isLast && array) {
        if (t[k] === undefined) t[k] = [];
        if (!Array.isArray(t[k])) p.fail("[[" + parts.join(".") + "]] já é outra coisa");
        var fresh = {};
        t[k].push(fresh);
        return fresh;
      }
      if (t[k] === undefined) t[k] = {};
      t = t[k];
      if (Array.isArray(t)) t = t[t.length - 1];
      if (typeof t !== "object" || t === null) p.fail("[" + parts.join(".") + "] já é um valor");
    }
    return t;
  }

  function parseToml(src) {
    var root = {};
    var current = root;
    var p = new Parser(src.replace(/\r\n?/g, "\n"), 1);
    while (p.i < p.s.length) {
      p.ws();
      var c = p.s[p.i];
      if (c === "\n") {
        p.i++;
        p.line++;
        continue;
      }
      if (c === "#" || c === undefined) {
        while (p.i < p.s.length && p.s[p.i] !== "\n") p.i++;
        continue;
      }
      if (c === "[") {
        var array = p.s[p.i + 1] === "[";
        p.i += array ? 2 : 1;
        var parts = p.key();
        if (p.s.substr(p.i, array ? 2 : 1) !== (array ? "]]" : "]")) p.fail("cabeçalho de tabela sem fechar");
        p.i += array ? 2 : 1;
        current = tableAt(root, parts, array, p);
      } else {
        var k = p.key();
        p.ws();
        if (p.s[p.i] !== "=") p.fail("esperava =");
        p.i++;
        setPath(current, k, p.value(), p);
      }
      p.ws();
      if (p.s[p.i] === "#") while (p.i < p.s.length && p.s[p.i] !== "\n") p.i++;
      if (p.i < p.s.length && p.s[p.i] !== "\n") p.fail("sobrou texto depois do valor");
    }
    return root;
  }

  return { readZip: readZip, parseToml: parseToml, text: text };
})();

if (typeof module === "object") module.exports = NV.star;
