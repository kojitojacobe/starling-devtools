(comentario) @comment
(texto) @string
(numero) @number
[(verdadeiro) (falso)] @boolean
(nulo) @constant.builtin

(nome) @variable
((nome) @variable.special (#any-of? @variable.special "result" "self"))
((nome) @function.builtin (#any-of? @function.builtin "entity" "vec" "config" "tostring" "tonumber" "math"))
(campo campo: (nome) @property)
(metodo nome: (nome) @function.method)
(chamada funcao: (nome) @function)

(cabecalho classe: (nome) @type)
(cabecalho nome: (nome) @function)
(cabecalho parametro: (nome) @variable.parameter)

["with" "when" "always" "never" "calls" "then" "end" "and" "or" "not"] @keyword
["==" "~=" "<" ">" "<=" ">=" "=" "+" "-" "*" "/" "//" "%" "^" ".." "#"] @operator
["(" ")"] @punctuation.bracket
["," "." ":"] @punctuation.delimiter
