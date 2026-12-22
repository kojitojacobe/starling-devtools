// Gramática Tree-sitter dos contratos .target. Serve só para as cores e o esquema do arquivo no Zed: quem
// confere o contrato é core/script/contrato/leitor.py. Cada condição ocupa uma linha, por isso a quebra de
// linha faz parte da gramática; dentro de parênteses ela é livre.

const virgulas = (regra) => optional(seq(regra, repeat(seq(",", regra))));

module.exports = grammar({
  name: "starmod_target",
  extras: ($) => [/[ \t\r]/, $.comentario],
  word: ($) => $.nome,

  rules: {
    arquivo: ($) => repeat(choice($.contrato, "\n")),
    contrato: ($) => seq($.cabecalho, "\n", repeat(seq(optional($._linha), "\n")), "end"),
    cabecalho: ($) => seq(
      optional(seq(field("classe", $.nome), ".")), field("nome", $.nome),
      "(", virgulas(field("parametro", $.nome)), ")",
    ),

    _linha: ($) => choice($.com, $.quando, $.regra, $.exemplo),
    com: ($) => seq("with", $.valor, repeat(seq(",", $.valor))),
    valor: ($) => seq($._sufixo, "=", $._expr),
    quando: ($) => seq("when", $._expr),
    regra: ($) => choice(seq("always", choice($._expr, $.mandou)), $.mandou),
    mandou: ($) => seq(optional("never"), "calls", alias($._acao, $.metodo)),
    exemplo: ($) => seq($.entradas, choice(
      seq(choice("==", "~=", "<", ">", "<=", ">="), $._expr), seq("then", $._expr), $.mandou,
    )),
    entradas: ($) => $._argumentos,

    _argumentos: ($) => seq("(", virgulas(seq(repeat("\n"), $._expr, repeat("\n"))), ")"),
    _expr: ($) => choice($._sufixo, $.conta, $.numero, $.texto, $.verdadeiro, $.falso, $.nulo),
    _sufixo: ($) => choice($.nome, $.campo, $.metodo, $.chamada, $.parenteses),
    parenteses: ($) => seq("(", repeat("\n"), $._expr, repeat("\n"), ")"),
    campo: ($) => prec(10, seq($._sufixo, ".", field("campo", $.nome))),
    metodo: ($) => prec(10, seq(choice($._sufixo, $.texto), ":", field("nome", $.nome), $._argumentos)),
    _acao: ($) => seq($.nome, ":", field("nome", $.nome), optional($._argumentos)),
    chamada: ($) => prec(10, seq(field("funcao", choice($.nome, $.campo)), $._argumentos)),
    conta: ($) => choice(
      ...[["or", 1], ["and", 2], ["==", 3], ["~=", 3], ["<", 3], [">", 3], ["<=", 3], [">=", 3],
        ["+", 5], ["-", 5], ["*", 6], ["/", 6], ["//", 6], ["%", 6]]
        .map(([op, forca]) => prec.left(forca, seq($._expr, op, $._expr))),
      prec.right(4, seq($._expr, "..", $._expr)),
      prec.right(8, seq($._expr, "^", $._expr)),
      prec(7, seq(choice("not", "-", "#"), $._expr)),
    ),

    verdadeiro: () => "true",
    falso: () => "false",
    nulo: () => "nil",
    nome: () => /[A-Za-z_]\w*/,
    numero: () => /0[xX][0-9a-fA-F]+|\d+(\.\d+)?([eE][+-]?\d+)?|\.\d+/,
    texto: () => /"([^"\\\n]|\\.)*"|'([^'\\\n]|\\.)*'/,
    comentario: () => /--[^\n]*/,
  },
});
