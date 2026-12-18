# Lua do starmod para quem sabe TypeScript

O Lua do starmod é um **subconjunto do Lua 5.4** traduzido para Rust na compilação.

| TypeScript | Lua (starmod) |
|---|---|
| `// comentário` | `-- comentário` |
| `let x = 1` | `local x = 1` |
| `if (a) { ... } else if (b) { ... } else { ... }` | `if a then ... elseif b then ... else ... end` |
| `a !== b` | `a ~= b` |
| `a && b`, `a \|\| b`, `!a` | `a and b`, `a or b`, `not a` |
| `"Oi " + nome` | `"Oi " .. nome` |
| `` `Vida: ${v}` `` | `"Vida: " .. v` ou `string.format("Vida: %d", v)` |
| `texto.length` | `#texto` ou `texto:len()` |
| `texto.toUpperCase()` | `texto:upper()` |
| `for (let i = 1; i <= 10; i++)` | `for i = 1, 10 do ... end` |
| `for (const e of lista)` | `for i, e in ipairs(lista) do ... end` |
| `while (c) { }` | `while c do ... end` |
| `function f(a) { return a }` | `function f(a) return a end` |
| `obj.metodo()` | `obj:metodo()` (dois pontos!) |
| `null` / `undefined` | `nil` (pouco usado aqui) |
| `Math.floor`, `Math.random()` | `math.floor`, `math.random()` |

Diferenças que pegam:
- Listas e textos começam no índice **1**, não 0.
- Não há `{ }` para blocos: tudo fecha com `end`.
- Cada variável tem um tipo fixo, decidido pelo primeiro valor (como TS inferindo o tipo).
- Não existem: globais soltas, tabelas fora do `vars`, `require`, funções anônimas, recursão,
  `a, b = 1, 2`. O compilador avisa com arquivo e linha.
- Em TS, `0` e `""` contam como falso num `if`; em Lua, não. No `if`, escreva a comparação
  inteira: `if vida > 0 then`, `if nome ~= "" then`.
