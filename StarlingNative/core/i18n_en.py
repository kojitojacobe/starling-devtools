"""Mensagens do compilador em inglês (gerado por ferramentas/i18n_extrair.py; edite à mão as traduções).

Cada chave é o modelo da mensagem em português, como está no código, com {} no lugar dos valores.
"""

EN = {
    "'#' precisa de lista ou texto, não {}":
        "'#' needs a list or text, not {}",
    "'-' precisa de número ou vec, não {}":
        "'-' needs a number or vec, not {}",
    "'..' junta texto e número; para {} use tostring()":
        "'..' joins text and numbers; for {} use tostring()",
    "'.vars' só existe no próprio mob (o 1º parâmetro do evento)":
        "'.vars' only exists on the mob itself (the event's 1st parameter)",
    "'break' fora de um laço":
        "'break' outside a loop",
    "'math' e 'string' sozinhos não são valores; use math.floor(x), string.upper(t), ...":
        "'math' and 'string' alone are not values; use math.floor(x), string.upper(t), ...",
    "'return' precisa ser o último comando do bloco":
        "'return' must be the last statement of the block",
    "'vars' declarado duas vezes":
        "'vars' declared twice",
    "'{}' começou com nil, então só guarda entidade (não {})":
        "'{}' started as nil, so it only holds an entity (not {})",
    "'{}' de :{}() não aceita {}; valores: {}":
        "'{}' of :{}() does not accept {}; values: {}",
    "'{}' de :{}() precisa de uma cor; {} é {}":
        "'{}' of :{}() needs a color; {} is {}",
    '\'{}\' de :{}() precisa ser "main" (mão principal) ou "off" (mão secundária), escrito direto entre aspas':
        '\'{}\' of :{}() must be "main" (main hand) or "off" (off hand), written directly in quotes',
    "'{}' de :{}() precisa ser entidade ou vec, não {}":
        "'{}' of :{}() must be an entity or vec, not {}",
    "'{}' de :{}() precisa ser o nome do gatilho entre aspas":
        "'{}' of :{}() must be the trigger name in quotes",
    "'{}' de :{}() precisa ser um texto escrito direto, entre aspas":
        "'{}' of :{}() must be text written directly, in quotes",
    '\'{}\' de :{}() precisa ser uma cor entre aspas, ex.: "#FF0000"':
        '\'{}\' of :{}() must be a color in quotes, e.g. "#FF0000"',
    "'{}' de :{}() precisa ser {}, não {}":
        "'{}' of :{}() must be {}, not {}",
    "'{}' deve ser uma opção [{}.{}] com type e default (o único texto solto num grupo é title)":
        "'{}' must be an option [{}.{}] with type and default (the only loose text in a group is title)",
    "'{}' guarda {}; não dá para pôr {}":
        "'{}' holds {}; you cannot put {} in it",
    "'{}' já guarda {}":
        "'{}' already holds {}",
    "'{}' não funciona entre {} e {}":
        "'{}' does not work between {} and {}",
    "'{}' não é opção de {} ({}); a comparação seria sempre falsa":
        "'{}' is not an option of {} ({}); the comparison would always be false",
    "'{}' não é suportado":
        "'{}' is not supported",
    '\'{}\' precisa de "sounds": [...]':
        '\'{}\' needs "sounds": [...]',
    "'{}' precisa de dois números (veio {} e {})":
        "'{}' needs two numbers (got {} and {})",
    "'{}' recebe {} argumento(s), não {}":
        "'{}' takes {} argument(s), not {}",
    "'{}' é o próprio mob; não dá para trocar":
        "'{}' is the mob itself; it cannot be replaced",
    "'{}' é um evento: quem chama é o jogo":
        "'{}' is an event: the game is the one that calls it",
    "'{}' é uma constante":
        "'{}' is a constant",
    "'{}' é uma função do StarlingNative; escolha outro nome":
        "'{}' is a StarlingNative function; pick another name",
    "'{}' é uma variável, não uma função":
        "'{}' is a variable, not a function",
    "'{}': o arquivo do som {} não existe em assets/sounds/":
        "'{}': the sound file {} does not exist in assets/sounds/",
    "'{}.{}' não existe; use {}:{}() para métodos ou {}.vars.{} para variáveis":
        "'{}.{}' does not exist; use {}:{}() for methods or {}.vars.{} for variables",
    ':age() não recebe argumentos':
        ':age() takes no arguments',
    ':{}() não recebe argumentos':
        ':{}() takes no arguments',
    ':{}() precisa do mundo, e este evento roda sem acesso a ele; guarde o que precisar em mob.vars e faça no on_tick':
        ':{}() needs the world, and this event runs without access to it; store what you need in mob.vars and do it in on_tick',
    ':{}() recebe até {} argumento(s): {}':
        ':{}() takes up to {} argument(s): {}',
    ':{}() recebe {} argumento(s), veio {}':
        ':{}() takes {} argument(s), got {}',
    ':{}() só vale no próprio mob (o 1º parâmetro do evento)':
        ":{}() only works on the mob itself (the event's 1st parameter)",
    ":{}(): '{}' precisa ser {}, não {}":
        ":{}(): '{}' must be {}, not {}",
    'JSON de idioma inválido: {}':
        'invalid language JSON: {}',
    'JSON inválido: {}':
        'invalid JSON: {}',
    'TOML inválido: {}':
        'invalid TOML: {}',
    'ZIP descompactado excede o limite de {} MiB':
        'uncompressed ZIP exceeds the {} MiB limit',
    'ZIP inválido: {}':
        'invalid ZIP: {}',
    '[[drops.items]] deve ser uma lista de tabelas':
        '[[drops.items]] must be a list of tables',
    '[ai] precisa ser uma tabela':
        '[ai] must be a table',
    'always_visible deve ser true ou false':
        'always_visible must be true or false',
    '[ai].{} deve ser true ou false':
        '[ai].{} must be true or false',
    '[animations] precisa ser uma tabela':
        '[animations] must be a table',
    "[animations].{} '{}' não existe em {}":
        "[animations].{} '{}' does not exist in {}",
    '[animations].{} obrigatório; informe o id GeckoLib que será tocado':
        '[animations].{} is required; give the GeckoLib id that will be played',
    "[animations]: nome '{}' inválido; use letras minúsculas, números e underscore":
        "[animations]: invalid name '{}'; use lowercase letters, numbers and underscore",
    '[attributes] precisa ser uma tabela':
        '[attributes] must be a table',
    '[drops] mode = "replace" troca a loot table de {}; se outro mod também trocar, vale a do último carregado. Use mode = "add" para somar sem conflito':
        '[drops] mode = "replace" replaces the loot table of {}; if another mod also replaces it, the last one loaded wins. Use mode = "add" to add without conflict',
    '[drops] precisa ser uma tabela com mode e [[drops.items]]':
        '[drops] must be a table with mode and [[drops.items]]',
    '[drops].mode deve ser "add" (soma aos drops vanilla) ou "replace" (troca)':
        '[drops].mode must be "add" (adds to vanilla drops) or "replace" (replaces them)',
    'allowed_in_peaceful deve ser booleano':
        'allowed_in_peaceful must be a boolean',
    'id obrigatório; use letras minúsculas, números e underscore':
        'id is required; use lowercase letters, numbers and underscore',
    'immune deve ser uma lista de tipos de dano, ex.: ["minecraft:fall"]':
        'immune must be a list of damage types, e.g. ["minecraft:fall"]',
    'invulnerable deve ser booleano':
        'invulnerable must be a boolean',
    'name deve ser texto não vazio':
        'name must be non-empty text',
    "seats deve ser uma lista de 1 a 8 lugares [lado, altura, frente], em blocos a partir dos pés (até 32), ex.: [[0, 1.2, 0.3]]": "seats must be a list of 1 to 8 places [side, height, front], in blocks from the feet (up to 32), e.g.: [[0, 1.2, 0.3]]",
    'size deve ser [largura, altura] ou [largura, altura, olhos], em blocos (maior que 0, até 64)':
        'size must be [width, height] or [width, height, eyes], in blocks (greater than 0, up to 64)',
    'spawn_egg deve ser true, false ou a tabela [spawn_egg]':
        'spawn_egg must be true, false or the table [spawn_egg]',
    'tags deve ser uma lista de ids namespace:caminho':
        'tags must be a list of namespace:path ids',
    'tags não pode repetir ids':
        'tags cannot repeat ids',
    '{} deve ser número finito e não negativo':
        '{} must be a finite, non-negative number',
    '{} deve ser true ou false':
        '{} must be true or false',
    'script aponta para arquivo inexistente: {}':
        'script points to a missing file: {}',
    'script precisa estar em behavior/scripts/ (ex.: scripts/func/x.lua)':
        'script must be in behavior/scripts/ (e.g. scripts/func/x.lua)',
    '[ingredients] declara símbolos não usados em pattern: {}':
        '[ingredients] declares symbols not used in pattern: {}',
    '[render] precisa ser uma tabela':
        '[render] must be a table',
    '[render].death_rotation deve ser um número de 0 a 360 (graus)':
        '[render].death_rotation must be a number from 0 to 360 (degrees)',
    '[render].head_bone deve ser o nome de um osso do modelo':
        '[render].head_bone must be the name of a bone of the model',
    "'{}' de :{}() precisa ser um destes, entre aspas: {}":
        "'{}' of :{}() must be one of these, in quotes: {}",
    ':play_animation(), :stop_animation() e :render_stat() são dos modelos do Blockbench; defina uses_geckolib = true':
        ':play_animation(), :stop_animation() and :render_stat() belong to Blockbench models; set uses_geckolib = true',
    '[render.lean].during aponta para [animations].{}, mas essa animação não foi declarada em {}':
        '[render.lean].during points to [animations].{}, but that animation was not declared in {}',
    '[render.{}] precisa ser uma tabela':
        '[render.{}] must be a table',
    '[render].part_light deve ser true ou false':
        '[render].part_light must be true or false',
    'bone é obrigatório: o osso do corpo, que leva os outros junto':
        'bone is required: the body bone, which carries the others',
    'bones deve ser uma lista de 1 a {} ossos do modelo, sem repetir':
        'bones must be a list of 1 to {} bones of the model, without repeats',
    'distance é obrigatória':
        'distance is required',
    'during deve ser uma lista de chaves de [animations] do mob':
        "during must be a list of keys of the mob's [animations]",
    'escreva cada cauda como [[render.trail]], com colchetes duplos':
        'write each tail as [[render.trail]], with double brackets',
    'every deve ser um inteiro de 2 a 20 (anima 1 quadro a cada tantos)':
        'every must be an integer from 2 to 20 (animates 1 frame out of that many)',
    'use head_bone (um osso só) ou [render.look] (vários), não os dois':
        'use head_bone (a single bone) or [render.look] (several), not both',
    '{} é uma lista de tabelas, cada uma com {}':
        '{} is a list of tables, each with {}',
    "{}: o osso '{}' não existe no modelo":
        "{}: the bone '{}' does not exist in the model",
    '[render].{} deve ser true ou false':
        '[render].{} must be true or false',
    'anchor deve ser um de: {}':
        'anchor must be one of: {}',
    'image aponta para arquivo inexistente: {}':
        'image points to a missing file: {}',
    'image deve ser um PNG em assets/textures/gui/':
        'image must be a PNG in assets/textures/gui/',
    'image deve ser um PNG ou uma lista de linhas, todas com o mesmo número de pedaços':
        'image must be a PNG or a list of rows, all with the same number of pieces',
    'os pedaços de image devem ter todos o mesmo tamanho':
        'all pieces of image must have the same size',
    'frames não vale com image em pedaços':
        'frames cannot be used with an image cut into pieces',
    'layer deve ser inteiro':
        'layer must be an integer',
    'layout deve ser fill, fit ou fixed':
        'layout must be fill, fit or fixed',
    'sound deve ser um id namespace:caminho':
        'sound must be a namespace:path id',
    '{} deve ser [x, y]':
        '{} must be [x, y]',
    '{} deve ser {} >= {}':
        '{} must be {} >= {}',
    '[sounds] precisa ser uma tabela':
        '[sounds] must be a table',
    "[sounds].{} deve ser 'none' ou um id namespace:caminho":
        "[sounds].{} must be 'none' or a namespace:path id",
    '[triggers] precisa ser uma tabela nome = animação':
        '[triggers] must be a table name = animation',
    'existing deve ser true ou false':
        'existing must be true or false',
    'target deve ser o id de um mob vanilla, ex.: "minecraft:zombie"':
        'target must be the id of a vanilla mob, e.g. "minecraft:zombie"',
    '[visual] precisa ser uma tabela':
        '[visual] must be a table',
    '[visual] precisa ser uma tabela com texture e replaces':
        '[visual] must be a table with texture and replaces',
    '[visual] troca a textura vanilla {}.png; um resource pack ou outro mod que troque a mesma textura pode passar por cima':
        '[visual] replaces the vanilla texture {}.png; a resource pack or another mod that replaces the same texture may override it',
    '[visual] usa arquivos geo; defina uses_geckolib = true ou remova [visual] para herdar o visual da entidade base':
        '[visual] uses geo files; set uses_geckolib = true or remove [visual] to inherit the visual of the base entity',
    '[visual].glow deve apontar para um PNG existente em assets/textures/ (as partes que brilham no escuro)':
        '[visual].glow must point to an existing PNG in assets/textures/ (the parts that glow in the dark)',
    '[visual].replaces deve ser o caminho da textura vanilla sem .png, ex.: "entity/zombie/zombie"':
        '[visual].replaces must be the path of the vanilla texture without .png, e.g. "entity/zombie/zombie"',
    '[visual].texture aponta para arquivo inexistente: {}':
        '[visual].texture points to a missing file: {}',
    '[visual].texture deve ser um PNG em assets/textures/ do .star':
        '[visual].texture must be a PNG in assets/textures/ of the .star',
    '[visual].{} aponta para arquivo inexistente: {}':
        '[visual].{} points to a missing file: {}',
    '[visual].{} deve apontar para assets/{}/ e terminar em {}':
        '[visual].{} must point to assets/{}/ and end in {}',
    '[visual].{} obrigatório quando [visual] é declarado':
        '[visual].{} is required when [visual] is declared',
    '[when] precisa declarar idle e moving; os outros estados são opcionais':
        '[when] must declare idle and moving; the other states are optional',
    '[when] precisa ser uma tabela TOML':
        '[when] must be a TOML table',
    '[{}].{} aponta para [animations].{}, mas essa animação não foi declarada em {}':
        '[{}].{} points to [animations].{}, but that animation was not declared in {}',
    'a fonte de dano tem só .damage_type e .attacker':
        'the damage source only has .damage_type and .attacker',
    'a função já devolve {}; aqui devolve {}':
        'the function already returns {}; here it returns {}',
    'a imagem tem {} px de altura, que não divide em {} quadros iguais':
        'the image is {} px tall, which does not split into {} equal frames',
    'a raiz precisa ser objeto':
        'the root must be an object',
    'a raiz precisa ser um objeto { "evento": { "sounds": [...] } }':
        'the root must be an object { "event": { "sounds": [...] } }',
    'a raiz precisa ser uma tabela TOML':
        'the root must be a TOML table',
    'amount deve ser um número':
        'amount must be a number',
    'anchor, size e offset só valem com layout = "fixed"':
        'anchor, size and offset only apply with layout = "fixed"',
    'animation deve ser um de: {}':
        'animation must be one of: {}',
    'animation deve ser uma chave de [animations] do mob':
        "animation must be a key of the mob's [animations]",
    'args deve ser uma lista [{ name = ..., type = ... }]':
        'args must be a list [{ name = ..., type = ... }]',
    'args[{}] precisa de name (minúsculas) e type: {}':
        'args[{}] needs name (lowercase) and type: {}',
    'argumento sem valor':
        'argument without a value',
    'argumento {}: esperado {}, veio {}':
        'argument {}: expected {}, got {}',
    "arquivo GeckoLib precisa conter a tabela 'animations'":
        "GeckoLib file must contain the 'animations' table",
    'arquivo duplicado no ZIP':
        'duplicate file in the ZIP',
    'arquivo excede 64 MiB':
        'file exceeds 64 MiB',
    'arquivo executável não é permitido no addon':
        'executable files are not allowed in the addon',
    'arquivo não é um PNG válido':
        'file is not a valid PNG',
    'arquivo obrigatório ausente':
        'required file missing',
    'arquivo vazio; declare pelo menos um grupo, ex.: [geral.ligado]':
        'empty file; declare at least one group, e.g. [general.enabled]',
    'as opções do mod ficam num arquivo só: {}':
        'the mod options live in a single file: {}',
    'asset deve estar dentro de assets/: {}':
        'asset must be inside assets/: {}',
    'asset deve estar em assets/<tipo>/; tipos: {}':
        'asset must be in assets/<type>/; types: {}',
    'atribuição múltipla (a, b = ...) não é suportada':
        'multiple assignment (a, b = ...) is not supported',
    'atributo {} deve ser número finito':
        'attribute {} must be a finite number',
    'atributo {} deve ser número finito e não negativo':
        'attribute {} must be a finite, non-negative number',
    'atributo {} não pode ser negativo':
        'attribute {} cannot be negative',
    'attribute deve ser um id, ex.: "minecraft:movement_speed"':
        'attribute must be an id, e.g. "minecraft:movement_speed"',
    'author deve ser texto não vazio':
        'author must be non-empty text',
    'authors deve ser uma lista não vazia de textos':
        'authors must be a non-empty list of texts',
    'barra invertida no fim do arquivo':
        'backslash at the end of the file',
    'behavior/scripts/ só aceita arquivos .lua e .target (contrato)':
        'behavior/scripts/ only accepts .lua and .target (contract) files',
    'biomes obrigatório; use ids/tags, lista não vazia ou seletor neoforge:any/or/and/not':
        'biomes is required; use ids/tags, a non-empty list or a neoforge:any/or/and/not selector',
    'cabeçalho de executável não é permitido':
        'executable headers are not allowed',
    'cada chave de [ingredients] deve ser um único caractere diferente de espaço':
        'each key of [ingredients] must be a single character other than space',
    "cada geometria precisa conter 'description' e 'bones'":
        "each geometry must contain 'description' and 'bones'",
    'cada valor de tags deve ser um id namespace:caminho válido':
        'each value of tags must be a valid namespace:path id',
    'call("{}") recebe a entidade e até {} argumento(s)':
        'call("{}") takes the entity and up to {} argument(s)',
    'call("{}"): argumento {} precisa ser {}, não {}':
        'call("{}"): argument {} must be {}, not {}',
    'call("{}", jogador): faltou a entidade (pode ser nil)':
        'call("{}", player): the entity is missing (it can be nil)',
    'call() precisa do mundo, e este evento roda sem acesso a ele':
        'call() needs the world, and this event runs without access to it',
    'call(): o 2º argumento precisa ser uma entidade, não {}':
        'call(): the 2nd argument must be an entity, not {}',
    'caminho de asset inválido: {}':
        'invalid asset path: {}',
    'caminho fora do formato; raiz aceita: manifest.toml, starconfig.toml, assets/ ou behavior/':
        'path outside the format; accepted at the root: manifest.toml, starconfig.toml, assets/ or behavior/',
    'caminho inseguro dentro do ZIP':
        'unsafe path inside the ZIP',
    "campo desconhecido '{}'":
        "unknown field '{}'",
    'capabilities não é mais usado: scripts em behavior/scripts/ não precisam ser declarados; apague a linha':
        'capabilities is no longer used: scripts in behavior/scripts/ do not need to be declared; delete the line',
    'caractere inesperado: {}':
        'unexpected character: {}',
    'category deve ser beneficial, harmful ou neutral':
        'category must be beneficial, harmful or neutral',
    'category inválida; opções: {}':
        'invalid category; options: {}',
    'chance deve ser um número de 0 a 1':
        'chance must be a number from 0 to 1',
    "colide por maiúsculas/minúsculas com '{}'":
        "collides by upper/lower case with '{}'",
    'color obrigatório, no formato "#RRGGBB"':
        'color is required, in the format "#RRGGBB"',
    'comando inválido: esperado atribuição ou chamada de função':
        'invalid statement: expected an assignment or a function call',
    'comando não suportado':
        'unsupported statement',
    'command deve ser o nome do comando, sem barra (ex.: "chuva")':
        'command must be the command name, without a slash (e.g. "rain")',
    'comparação entre {} e {} é sempre falsa no Lua; confira o script':
        'comparing {} and {} is always false in Lua; check the script',
    'config(): o starmod não tem behavior/conf/config.toml':
        'config(): the starmod has no behavior/conf/config.toml',
    "constante '{}' declarada duas vezes":
        "constant '{}' declared twice",
    "controle aponta para mob inexistente: '{}'":
        "control points to a missing mob: '{}'",
    'controller deve conter letras minúsculas, números ou underscore ("acoes" é o dos gatilhos)':
        'controller must contain lowercase letters, numbers or underscore ("acoes" is the triggers one)',
    'controls requer uses_geckolib = true no manifest':
        'controls requires uses_geckolib = true in the manifest',
    'cooking_time deve ser um inteiro positivo':
        'cooking_time must be a positive integer',
    'count deve ser um inteiro entre 1 e 64':
        'count must be an integer between 1 and 64',
    'death_message obrigatório e precisa ter %1$s (o nome de quem morreu)':
        'death_message is required and must contain %1$s (the name of who died)',
    'death_message_player precisa ter %1$s (e %2$s para o atacante)':
        'death_message_player must contain %1$s (and %2$s for the attacker)',
    'declare pelo menos um [[trigger]] ({})':
        'declare at least one [[trigger]] ({})',
    "declare uma variável por 'local'":
        "declare one variable per 'local'",
    'default de um toggle é true ou false':
        'the default of a toggle is true or false',
    'default de uma cor é "#RRGGBB", ex.: "#FF2020"':
        'the default of a color is "#RRGGBB", e.g. "#FF2020"',
    'default deve ser um número entre min e max ({} a {})':
        'default must be a number between min and max ({} to {})',
    'default deve ser uma das options: {}':
        'default must be one of the options: {}',
    'default obrigatório (o valor antes de o jogador mexer)':
        'default is required (the value before the player changes it)',
    'definições em behavior/{}/ precisam ser arquivos .toml':
        'definitions in behavior/{}/ must be .toml files',
    'drops deve ser uma lista de tabelas [[drops]]':
        'drops must be a list of [[drops]] tables',
    'drops[{}] deve ser uma tabela':
        'drops[{}] must be a table',
    'drops[{}].chance deve ser número entre 0 e 1':
        'drops[{}].chance must be a number between 0 and 1',
    'drops[{}].item deve ser um id namespace:caminho':
        'drops[{}].item must be a namespace:path id',
    'drops[{}].max_count deve ser inteiro entre min_count e 2147483647':
        'drops[{}].max_count must be an integer between min_count and 2147483647',
    'drops[{}].min_count deve ser inteiro entre 0 e 2147483647':
        'drops[{}].min_count must be an integer between 0 and 2147483647',
    "dê um valor inicial a '{}' (use nil para guardar uma entidade depois)":
        "give '{}' an initial value (use nil to store an entity later)",
    'easing desconhecido; use linear, step, catmullrom ou easeIn/easeOut/easeInOut + Sine, Quad, Cubic, Quart, Quint, Expo, Circ, Back, Elastic, Bounce':
        'unknown easing; use linear, step, catmullrom or easeIn/easeOut/easeInOut + Sine, Quad, Cubic, Quart, Quint, Expo, Circ, Back, Elastic, Bounce',
    'effects deve ser um de: {}':
        'effects must be one of: {}',
    'entity_types obrigatório; use ids/tags ou seletor neoforge:any/or/and/not':
        'entity_types is required; use ids/tags or a neoforge:any/or/and/not selector',
    'erro ao reler o .smod recém-gerado':
        'error re-reading the freshly generated .smod',
    'escape não suportado: \\{}':
        'unsupported escape: \\{}',
    'esperado {}, encontrado {}':
        'expected {}, found {}',
    'esperado(s) {} argumento(s), veio {}':
        'expected {} argument(s), got {}',
    'esta chamada não devolve valor':
        'this call does not return a value',
    'esta entidade só tem o id aqui; guarde em mob.vars e use no on_tick':
        'this entity only has its id here; store it in mob.vars and use it in on_tick',
    "estado desconhecido '{}'; aceitos: {}":
        "unknown state '{}'; accepted: {}",
    'este evento devolve {}, não {}':
        'this event returns {}, not {}',
    'este evento não devolve valor':
        'this event does not return a value',
    "evento desconhecido '{}'; eventos deste script: {}":
        "unknown event '{}'; events of this script: {}",
    'every deve ser um inteiro de ticks >= 1 (20 = 1 segundo)':
        'every must be an integer number of ticks >= 1 (20 = 1 second)',
    'exhaustion deve ser um número >= 0':
        'exhaustion must be a number >= 0',
    'experience deve ser um número finito não negativo':
        'experience must be a finite, non-negative number',
    'expressão esperada, encontrado {}':
        'expression expected, found {}',
    'expressão não suportada':
        'unsupported expression',
    'extensão de executável não é permitida':
        'executable extensions are not allowed',
    "faltou o argumento '{}': {}":
        "missing argument '{}': {}",
    'find devolve nil quando não acha, e o starmod não tem número opcional; use texto:contains(parte) para testar ou texto:position(parte) (0 se não achar)':
        'find returns nil when nothing is found, and the starmod has no optional number; use text:contains(part) to test or text:position(part) (0 if not found)',
    'format_version obrigatório e deve ser o inteiro 1':
        'format_version is required and must be the integer 1',
    'frame_ticks deve ser inteiro de 1 a 200':
        'frame_ticks must be an integer from 1 to 200',
    'frame_ticks só vale com animation = "loop"':
        'frame_ticks only applies with animation = "loop"',
    "função '{}' declarada duas vezes":
        "function '{}' declared twice",
    "função '{}' não existe em behavior/func/ (funções: {})":
        "function '{}' does not exist in behavior/func/ (functions: {})",
    "função desconhecida '{}'{}":
        "unknown function '{}'{}",
    'funções anônimas não são suportadas; declare a função no topo do arquivo':
        'anonymous functions are not supported; declare the function at the top of the file',
    "funções com '.' ou ':' no nome não são suportadas; use um nome simples":
        "functions with '.' or ':' in the name are not supported; use a simple name",
    'funções locais só no topo do arquivo':
        'local functions only at the top of the file',
    'funções só no topo do arquivo':
        'functions only at the top of the file',
    "gatilho '{}': use letras minúsculas, números e underscore":
        "trigger '{}': use lowercase letters, numbers and underscore",
    "gatilho de animação '{}' não existe em [triggers] de behavior/controls/ (gatilhos: {})":
        "animation trigger '{}' does not exist in [triggers] of behavior/controls/ (triggers: {})",
    'gatilhos declarados em [triggers], mas nenhum script chama :play_animation(); eles nunca tocam':
        'triggers declared in [triggers], but no script calls :play_animation(); they never play',
    "gsub do starmod troca texto literal, sem padrões do Lua, e '{}' tem {}, que no Lua seriam padrão; use :replace(de, para) para trocar literalmente":
        "the starmod's gsub replaces literal text, without Lua patterns, and '{}' has {}, which would be a pattern in Lua; use :replace(from, to) to replace literally",
    'icon deve apontar para um PNG existente, ex.: assets/textures/mob_effect/x.png':
        'icon must point to an existing PNG, e.g. assets/textures/mob_effect/x.png',
    'id de bloco duplicado: {}':
        'duplicate block id: {}',
    'id de entidade duplicado: {}':
        'duplicate entity id: {}',
    'id de item duplicado: {}':
        'duplicate item id: {}',
    'id de receita duplicado: {}':
        'duplicate recipe id: {}',
    'id de regra de spawn duplicado: {}':
        'duplicate spawn rule id: {}',
    'id deve conter letras minúsculas, números ou underscore (até 64 caracteres)':
        'id must contain lowercase letters, numbers or underscore (up to 64 characters)',
    'id inválido {}; use namespace:nome, ex.: minecraft:smoke':
        'invalid id {}; use namespace:name, e.g. minecraft:smoke',
    'id obrigatório; use 1–64 letras minúsculas, números ou underscore':
        'id is required; use 1-64 lowercase letters, numbers or underscore',
    'informe author ou authors':
        'give author or authors',
    "ingrediente '{}' deve ser um id completo, como 'minecraft:emerald'":
        "ingredient '{}' must be a full id, like 'minecraft:emerald'",
    "ingrediente aponta para item StarlingNative inexistente: '{}'":
        "ingredient points to a missing StarlingNative item: '{}'",
    "ingredients[{}] deve ser um id completo, como 'minecraft:emerald'":
        "ingredients[{}] must be a full id, like 'minecraft:emerald'",
    'ipairs precisa de uma lista (como mob:nearby(...)), não {}':
        'ipairs needs a list (like mob:nearby(...)), not {}',
    "ipairs só dentro de 'for i, v in ipairs(lista) do'":
        "ipairs only inside 'for i, v in ipairs(list) do'",
    'item deve ser um id namespace:nome':
        'item must be a namespace:name id',
    "já existe um arquivo de controles para o mob '{}'":
        "there is already a controls file for the mob '{}'",
    'label deve ser um texto':
        'label must be text',
    "loot aponta para item StarlingNative inexistente: '{}'":
        "loot points to a missing StarlingNative item: '{}'",
    'math.{} não existe':
        'math.{} does not exist',
    'math.{} não existe (constantes: {})':
        'math.{} does not exist (constants: {})',
    'math.{} precisa de 2 ou mais números':
        'math.{} needs 2 or more numbers',
    "mob aponta para entidade StarlingNative inexistente: '{}'":
        "mob points to a missing StarlingNative entity: '{}'",
    'mob obrigatório; informe o id do mob em letras minúsculas, números ou underscore':
        'mob is required; give the mob id in lowercase letters, numbers or underscore',
    'mob.vars.{} guarda entidade, não {}':
        'mob.vars.{} holds an entity, not {}',
    'mob.vars.{} guarda {}, não {}':
        'mob.vars.{} holds {}, not {}',
    "mob.vars.{} não foi declarado em 'vars = {...}' no topo (declaradas: {})":
        "mob.vars.{} was not declared in 'vars = {...}' at the top (declared: {})",
    'mode deve ser um de: {}':
        'mode must be one of: {}',
    "modelo GeckoLib precisa ter uma lista 'minecraft:geometry' não vazia":
        "GeckoLib model must have a non-empty 'minecraft:geometry' list",
    'modifiers deve ser uma lista [[modifiers]]':
        'modifiers must be a list [[modifiers]]',
    'name deve ser texto não vazio':
        'name must be non-empty text',
    'nenhum script lê config(); as opções aparecem no menu, mas não mudam nada':
        'no script reads config(); the options show up in the menu but change nothing',
    'neste evento (sem acesso ao mundo) o mob só serve para mob.vars, mob:cooldown() e mob:age(); guarde o que precisar em mob.vars e use no on_tick':
        'in this event (no access to the world) the mob only serves for mob.vars, mob:cooldown() and mob:age(); store what you need in mob.vars and use it in on_tick',
    'neste evento a entidade não está disponível':
        'the entity is not available in this event',
    "no topo do arquivo só valem: 'vars = {...}', 'local NOME = valor' e funções (encontrado {})":
        "at the top of the file only these are valid: 'vars = {...}', 'local NAME = value' and functions (found {})",
    'nome da opção: letras minúsculas, números e underscore (até 30)':
        'option name: lowercase letters, numbers and underscore (up to 30)',
    'nome de grupo: letras minúsculas, números e underscore (até 30)':
        'group name: lowercase letters, numbers and underscore (up to 30)',
    'não dá para comparar {}':
        'cannot compare {}',
    'não dá para converter {} em texto':
        'cannot convert {} to text',
    'não dá para devolver a fonte de dano; devolva fonte.damage_type ou fonte.attacker':
        'cannot return the damage source; return source.damage_type or source.attacker',
    'não foi possível adicionar nome do mob: {}':
        'could not add the mob name: {}',
    'não foi possível adicionar nome do ovo: {}':
        'could not add the egg name: {}',
    'não foi possível ler do ZIP: {}':
        'could not read from the ZIP: {}',
    'não passe nil direto para uma função; passe uma variável':
        'do not pass nil directly to a function; pass a variable',
    'número fora do intervalo':
        'number out of range',
    'número malformado: {}':
        'malformed number: {}',
    'número não finito {}':
        'non-finite number {}',
    'o comando /{} já é declarado em {}':
        'the command /{} is already declared in {}',
    'o compilador só aceita starmods: o arquivo precisa ter a extensão .star (um zip com manifest.toml, behavior/ e assets/)':
        'the compiler only accepts starmods: the file must have the .star extension (a zip with manifest.toml, behavior/ and assets/)',
    "o evento {} não pode ser 'local function'":
        "the event {} cannot be 'local function'",
    "o for genérico só aceita 'for i, v in ipairs(lista) do'":
        "the generic for only accepts 'for i, v in ipairs(list) do'",
    'o for numérico precisa de números':
        'the numeric for needs numbers',
    'o grupo não tem opções; declare [{}.<nome>] com type e default':
        'the group has no options; declare [{}.<name>] with type and default',
    "o mob '{}' não tem visual GeckoLib ([visual] com model, texture e animation, e [animations] idle e walk); controls não teria efeito":
        "the mob '{}' has no GeckoLib visual ([visual] with model, texture and animation, and [animations] idle and walk); controls would have no effect",
    'o nome do arquivo da função deve usar letras minúsculas, números e underscore':
        'the function file name must use lowercase letters, numbers and underscore',
    'o nome do arquivo da partícula deve usar letras minúsculas, números e underscore':
        'the particle file name must use lowercase letters, numbers and underscore',
    "o nome do arquivo deve corresponder ao id declarado em 'mob'":
        "the file name must match the id declared in 'mob'",
    'o nome do arquivo deve usar letras minúsculas, números e underscore':
        'the file name must use lowercase letters, numbers and underscore',
    'o nome do arquivo do efeito deve usar letras minúsculas, números e underscore':
        'the effect file name must use lowercase letters, numbers and underscore',
    'o nome do arquivo do tipo de dano deve usar letras minúsculas, números e underscore':
        'the damage type file name must use lowercase letters, numbers and underscore',
    'o nome do script de item vanilla é o id do item sem "minecraft:", ex.: filled_map.lua':
        'the name of a vanilla item script is the item id without "minecraft:", e.g. filled_map.lua',
    "o nome do script deve ser o de um arquivo de behavior/vanilla/: '{}.toml' não existe":
        "the script name must be that of a file in behavior/vanilla/: '{}.toml' does not exist",
    "o nome do script deve ser o de um efeito de behavior/effects/: '{}' não existe":
        "the script name must be that of an effect in behavior/effects/: '{}' does not exist",
    "o nome do script deve ser o id de um bloco de behavior/blocks/: '{}' não existe":
        "the script name must be the id of a block in behavior/blocks/: '{}' does not exist",
    "o nome do script deve ser o id de um item de behavior/items/: '{}' não existe":
        "the script name must be the id of an item in behavior/items/: '{}' does not exist",
    "o nome do script deve ser o id de um mob de behavior/mobs/: '{}' não existe":
        "the script name must be the id of a mob in behavior/mobs/: '{}' does not exist",
    'o renderer do Starling não informa ao GeckoLib quando o mob ataca; use um gatilho ([triggers]) e toque com mob:play_animation() no on_attack':
        'the Starling renderer does not tell GeckoLib when the mob attacks; use a trigger ([triggers]) and play it with mob:play_animation() in on_attack',
    "o script de uma função precisa de 'function run(jogador)'":
        "a function script needs 'function run(player)'",
    'o script {} não está no .star':
        'the script {} is not in the .star',
    'o ícone de efeito vanilla é 18x18; outro tamanho é esticado':
        'the vanilla effect icon is 18x18; other sizes are stretched',
    'operation deve ser um de: {}':
        'operation must be one of: {}',
    'operation inválida; opções: {}':
        'invalid operation; options: {}',
    'option_labels deve ter {} textos, na ordem de options':
        'option_labels must have {} texts, in the order of options',
    'options tem nomes repetidos':
        'options has repeated names',
    'options: lista com 2 ou mais nomes em minúsculas, ex.: ["facil", "dificil"] (o texto do menu vai em option_labels)':
        'options: a list with 2 or more lowercase names, e.g. ["easy", "hard"] (the menu text goes in option_labels)',
    "opção '{}' não existe em behavior/conf/config.toml (opções: {})":
        "option '{}' does not exist in behavior/conf/config.toml (options: {})",
    'order deve ser uma lista de estados':
        'order must be a list of states',
    'order precisa listar todos os estados de [when] (faltam: {})':
        'order must list every state of [when] (missing: {})',
    'order tem estados repetidos':
        'order has repeated states',
    'order: estados inválidos {} (idle é o que sobra, fica fora)':
        'order: invalid states {} (idle is the leftover, it stays out)',
    "ovo de spawn '{}' colide com item ou bloco declarado":
        "spawn egg '{}' collides with a declared item or block",
    "particle '{}' não existe em behavior/particles/":
        "particle '{}' does not exist in behavior/particles/",
    'particle deve ser um id de partícula, ex.: "meumod:sangue"':
        'particle must be a particle id, e.g. "mymod:blood"',
    'particle_color deve ser uma cor "#RRGGBB"':
        'particle_color must be a color "#RRGGBB"',
    'pattern deve ter de 1 a 3 linhas, cada uma com 1 a 3 caracteres':
        'pattern must have 1 to 3 lines, each with 1 to 3 characters',
    'pattern e ingredients não se aplicam a receitas de ferraria; use template, base e addition':
        'pattern and ingredients do not apply to smithing recipes; use template, base and addition',
    'pattern não se aplica a receitas de forno':
        'pattern does not apply to furnace recipes',
    'pattern só pode ser usado em receitas shaped':
        'pattern can only be used in shaped recipes',
    'pattern usa símbolos sem ingrediente: {}':
        'pattern uses symbols without an ingredient: {}',
    'permission deve ser de 0 (todos) a 4':
        'permission must be from 0 (everyone) to 4',
    'precisa ser uma tabela':
        'must be a table',
    'raiz do idioma precisa ser objeto':
        'the language root must be an object',
    'range precisa de min e max numéricos, com min < max':
        'range needs numeric min and max, with min < max',
    'receita de forno exige ingredients = "namespace:item" ou "#namespace:tag"':
        'a furnace recipe requires ingredients = "namespace:item" or "#namespace:tag"',
    'receita shaped precisa de [ingredients] com símbolos e ids de item':
        'a shaped recipe needs [ingredients] with symbols and item ids',
    'receita shapeless precisa de 1 a 9 ids em ingredients = [...]':
        'a shapeless recipe needs 1 to 9 ids in ingredients = [...]',
    "recursão ('{}' chamando a si mesma) não é suportada":
        "recursion ('{}' calling itself) is not supported",
    'referência de asset obrigatória e deve ser um caminho relativo':
        'asset reference is required and must be a relative path',
    "result aponta para item StarlingNative inexistente: '{}'":
        "result points to a missing StarlingNative item: '{}'",
    'result não pode ser minecraft:air':
        'result cannot be minecraft:air',
    "result obrigatório; use um id completo, como 'meu_addon:minha_espada'":
        "result is required; use a full id, like 'my_addon:my_sword'",
    'return com vários valores não é suportado':
        'return with several values is not supported',
    'run_threshold deve ser um número entre 0 e 1 (quanto as pernas mexem)':
        'run_threshold must be a number between 0 and 1 (how much the legs move)',
    'scaling deve ser um de: {}':
        'scaling must be one of: {}',
    'script Lua excede o limite de 1 MiB':
        'Lua script exceeds the 1 MiB limit',
    'script Lua precisa estar em UTF-8: {}':
        'Lua script must be UTF-8: {}',
    'script Lua vazio':
        'empty Lua script',
    "sem icon: o efeito aparece com a textura de 'faltando' no HUD":
        "no icon: the effect shows the 'missing' texture in the HUD",
    'show_when deve ser "grupo.opcao == nome", ex.: "spawn.modo == dificil"':
        'show_when must be "group.option == name", e.g. "spawn.mode == hard"',
    "show_when: '{}' não é opção de {} ({})":
        "show_when: '{}' is not an option of {} ({})",
    "show_when: '{}' precisa ser um choice declarado antes desta opção":
        "show_when: '{}' must be a choice declared before this option",
    "show_when: '{}' é um {}; só um choice controla o menu":
        "show_when: '{}' is a {}; only a choice controls the menu",
    'spawners deve ser uma lista TOML [[spawners]] não vazia':
        'spawners must be a non-empty TOML list [[spawners]]',
    'spawners[{}] deve ser uma tabela':
        'spawners[{}] must be a table',
    'spawners[{}].min_count não pode ser maior que max_count':
        'spawners[{}].min_count cannot be greater than max_count',
    'spawners[{}].mob deve ser um id local ou namespace:caminho':
        'spawners[{}].mob must be a local id or namespace:path',
    'spawners[{}].{} deve ser inteiro entre 1 e {}':
        'spawners[{}].{} must be an integer between 1 and {}',
    'speed deve ser um número maior que 0 e até 10 (1 = normal)':
        'speed must be a number greater than 0 and up to 10 (1 = normal)',
    'step deve ser > 0 e no máximo max - min ({})':
        'step must be > 0 and at most max - min ({})',
    'string.format precisa do formato escrito direto, ex.: string.format("%d/%d", a, b)':
        'string.format needs the format written directly, e.g. string.format("%d/%d", a, b)',
    'string.format: %{} não é suportado (use %s %d %i %f %x %X %%)':
        'string.format: %{} is not supported (use %s %d %i %f %x %X %%)',
    'string.format: %{} precisa de número, não {}':
        'string.format: %{} needs a number, not {}',
    'string.format: o formato pede mais valores do que os {} passados':
        'string.format: the format asks for more values than the {} given',
    'string.format: {} valor(es) sobrando para o formato':
        'string.format: {} value(s) left over for the format',
    'string.{} não existe no starmod (padrões do Lua não são suportados); funções de texto: {}':
        'string.{} does not exist in the starmod (Lua patterns are not supported); text functions: {}',
    'string.{}() precisa do texto como 1º argumento':
        'string.{}() needs the text as the 1st argument',
    'string.{}: o 1º argumento precisa ser texto, não {}':
        'string.{}: the 1st argument must be text, not {}',
    'symlink não é permitido':
        'symlinks are not allowed',
    'só dá para atribuir a uma variável ou campo':
        'you can only assign to a variable or field',
    'só dá para atribuir a variáveis locais, a mob.vars.nome e a v.x/v.y/v.z':
        'you can only assign to local variables, to mob.vars.name and to v.x/v.y/v.z',
    "só dá para chamar funções pelo nome (ou métodos com ':')":
        "functions can only be called by name (or methods with ':')",
    'texto não tem :{}() (tem {})':
        'text has no :{}() (it has {})',
    'texto sem aspas de fechamento':
        'text without a closing quote',
    'textura inexistente: {}':
        'missing texture: {}',
    'textura inválida {}: use PNGs em assets/textures/particle/':
        'invalid texture {}: use PNGs in assets/textures/particle/',
    'textura {}x{}; dimensões permitidas: 1–{} em cada lado':
        'texture {}x{}; allowed sizes: 1-{} on each side',
    'a textura animada precisa do PNG de mesmo nome ao lado':
        'the animated texture needs the PNG of the same name next to it',
    'animação inválida; ex.: {"animation": {"frametime": 4, "frames": [0, 1, 2]}}, com quadros que existem no PNG':
        'invalid animation; e.g. {"animation": {"frametime": 4, "frames": [0, 1, 2]}}, with frames that exist in the PNG',
    'texturas precisam ser PNG':
        'textures must be PNG',
    'texture aponta para arquivo inexistente: {}':
        'texture points to a missing file: {}',
    'texture deve apontar para um PNG em assets/textures/, ex.: assets/textures/item/meu_ovo.png':
        'texture must point to a PNG in assets/textures/, e.g. assets/textures/item/my_egg.png',
    'textures deve ser uma lista de PNGs em assets/textures/particle/':
        'textures must be a list of PNGs in assets/textures/particle/',
    'ticks de :cooldown() precisa ser número':
        'the ticks of :cooldown() must be a number',
    'title deve ser um texto':
        'title must be text',
    'todas as linhas de pattern precisam ter a mesma largura':
        'every line of pattern must have the same width',
    'todos os comandos com args de uma função precisam ter os mesmos tipos de argumento (eles viram os parâmetros do run)':
        'every command with args of a function must have the same argument types (they become the parameters of run)',
    'tooltip deve ser um texto':
        'tooltip must be text',
    'type deve ser um de: {}':
        'type must be one of: {}',
    'type obrigatório: {}':
        'type is required: {}',
    'type obrigatório; use shaped, shapeless, smithing, smelting, blasting, smoking ou campfire':
        'type is required; use shaped, shapeless, smithing, smelting, blasting, smoking or campfire',
    'um argumento do tipo text (o resto da linha) precisa ser o último':
        'an argument of type text (the rest of the line) must be the last one',
    'uma função não pode chamar a si mesma':
        'a function cannot call itself',
    'use call("nome_da_funcao", jogador), com o nome entre aspas':
        'use call("function_name", player), with the name in quotes',
    'use config("grupo.nome"), com o nome da opção entre aspas':
        'use config("group.name"), with the option name in quotes',
    'use mob:cooldown("nome", ticks), com o nome entre aspas':
        'use mob:cooldown("name", ticks), with the name in quotes',
    'use o nome de uma animação de [animations] ou { animation = ..., mode = ... }':
        'use the name of an animation from [animations] or { animation = ..., mode = ... }',
    'use particle OU particle_color, não os dois':
        'use particle OR particle_color, not both',
    'use texture OU as cores (base_color/spot_color), não os dois':
        'use texture OR the colors (base_color/spot_color), not both',
    'use {}.vars.nome (a tabela vars inteira não é um valor)':
        'use {}.vars.name (the whole vars table is not a value)',
    'uses_geckolib = true requer [visual] com textura, modelo e animação':
        'uses_geckolib = true requires [visual] with texture, model and animation',
    'uses_geckolib obrigatório e deve ser true ou false':
        'uses_geckolib is required and must be true or false',
    "variável '{}' não declarada; use 'local {} = ...' (variáveis globais não existem; para guardar entre ticks use mob.vars)":
        "variable '{}' not declared; use 'local {} = ...' (global variables do not exist; to keep values between ticks use mob.vars)",
    "variável desconhecida '{}'{}":
        "unknown variable '{}'{}",
    'vars precisa ser uma tabela: vars = { nome = valor, ... }':
        'vars must be a table: vars = { name = value, ... }',
    'vars.{} declarado duas vezes':
        'vars.{} declared twice',
    'vec não tem :{}() (tem {}; e .x .y .z)':
        'vec has no :{}() (it has {}; and .x .y .z)',
    'version obrigatório no formato semver, por exemplo 1.0.0':
        'version is required in semver format, for example 1.0.0',
    '{} deve ser número finito não negativo':
        '{} must be a finite, non-negative number',
    '{} deve ser um inteiro entre 0 e 200':
        '{} must be an integer between 0 and 200',
    '{} deve ser uma cor no formato "#RRGGBB"':
        '{} must be a color in the format "#RRGGBB"',
    '{} deve ser uma lista de {} números de {} a {}':
        '{} must be a list of {} numbers from {} to {}',
    '{} deve ser {} de {} a {}':
        '{} must be {} from {} to {}',
    '{} já é modificado em {}; junte tudo num arquivo só':
        '{} is already modified in {}; put everything in a single file',
    "{} longo sem fechamento '{}'":
        "long {} without closing '{}'",
    '{} não tem métodos':
        '{} has no methods',
    "{} não tem o campo '{}'":
        "{} has no field '{}'",
    '{} obrigatório e não pode ser vazio':
        '{} is required and cannot be empty',
    '{} obrigatório; use um id de item ou tag completo':
        '{} is required; use a full item or tag id',
    '{} precisa ser um grupo: [{}] com opções [{}.<nome>]':
        '{} must be a group: [{}] with options [{}.<name>]',
    '{} recebe no máximo {} parâmetro(s)':
        '{} takes at most {} parameter(s)',
    '{} repetido: um modificador por atributo':
        '{} repeated: one modifier per attribute',
    '{}.{} é número':
        '{}.{} is a number',
    'índice só vale em lista com número: lista[1]':
        'index only works on a list with a number: list[1]',
    '{} deve ser "pt" (português) ou "en" (inglês)':
        '{} must be "pt" (Portuguese) or "en" (English)',
    '{} deve ser true ou false':
        '{} must be true or false',
    '{} e {} são a mesma opção: deixe só {}':
        '{} and {} are the same option: keep only {}',
    '{} mudou de nome: use {} (o nome antigo ainda funciona)':
        '{} was renamed: use {} (the old name still works)',
    'lua deve ser "5.4" ou "5.4-unbreakable"':
        'lua must be "5.4" or "5.4-unbreakable"',
    'base deve ser um template vivo aceito pelo Starling: {}':
        'base must be a living template accepted by Starling: {}',
    'goto não é suportado':
        'goto is not supported',
    'método desconhecido :{}(){}':
        'unknown method :{}(){}',
    '[potion] precisa ser uma tabela com color e effects':
        '[potion] must be a table with color and effects',
    '[potion].color deve ser uma cor "#RRGGBB"':
        '[potion].color must be a color "#RRGGBB"',
    '[potion].effects deve ser uma lista [{ effect = ..., seconds = ..., level = ... }]':
        '[potion].effects must be a list [{ effect = ..., seconds = ..., level = ... }]',
    'attack_damage deve ser um número finito maior que 0 e até 2048':
        'attack_damage must be a finite number greater than 0 and up to 2048',
    'attack_damage requer attack_speed para este template; o componente de modificadores substitui os modificadores do template':
        'attack_damage requires attack_speed for this template; the modifiers component replaces the template modifiers',
    'attack_speed deve ser um número finito entre -1024 e 1024':
        'attack_speed must be a finite number between -1024 and 1024',
    'attack_speed só pode ser usado junto com attack_damage':
        'attack_speed can only be used together with attack_damage',
    'cada [[drops]] é uma tabela com item, weight e count':
        'each [[drops]] is a table with item, weight and count',
    "campo desconhecido '{}' (use item, weight, count)":
        "unknown field '{}' (use item, weight, count)",
    "campo desconhecido em [potion]: '{}'":
        "unknown field in [potion]: '{}'",
    "campo desconhecido em {}: '{}'":
        "unknown field in {}: '{}'",
    "componente '{}' contém valor não JSON ou número não finito":
        "component '{}' contains a non-JSON value or a non-finite number",
    'componente inválido: {}; use namespace:id ou !namespace:id':
        'invalid component: {}; use namespace:id or !namespace:id',
    'components deve ser uma tabela de componentes JSON':
        'components must be a table of JSON components',
    "components não pode sobrescrever o campo gerado '{}'":
        "components cannot overwrite the generated field '{}'",
    'count deve ficar entre 0 e 64, com mínimo <= máximo':
        'count must be between 0 and 64, with minimum <= maximum',
    'count deve ser um inteiro ou [mínimo, máximo]':
        'count must be an integer or [minimum, maximum]',
    'drop_rolls deve ser inteiro entre 1 e 64':
        'drop_rolls must be an integer between 1 and 64',
    'drop_rolls só vale com [[drops]] (o sorteio)':
        'drop_rolls only applies with [[drops]] (the draw)',
    'drops = "self" precisa de item = true (não há item para soltar)':
        'drops = "self" needs item = true (there is no item to drop)',
    'drops deve ser "self", "none" ou uma lista [[drops]] com item, weight e count':
        'drops must be "self", "none" or a list [[drops]] with item, weight and count',
    'hardness deve ser -1 (inquebrável) ou não negativo':
        'hardness must be -1 (unbreakable) or non-negative',
    'id deve conter letras minúsculas, números ou underscore':
        'id must contain lowercase letters, numbers or underscore',
    'item deve ser booleano':
        'item must be a boolean',
    'item deve ser um id, ex.: "minecraft:diamond" ou "{}:rubi"':
        'item must be an id, e.g. "minecraft:diamond" or "{}:ruby"',
    'light deve estar entre 0 e 15':
        'light must be between 0 and 15',
    'map_color deve estar entre 0 e 61':
        'map_color must be between 0 and 61',
    'max_damage deve ser inteiro positivo':
        'max_damage must be a positive integer',
    'a tag {} não existe no Starling; as tags comuns usam c:, ex.: #c:slime_balls':
        'the tag {} does not exist in Starling; common tags use c:, e.g. #c:slime_balls',
    "components: use o campo {} no lugar de '{}'; assim o Starling recusa o mod inteiro":
        "components: use the {} field instead of '{}'; written this way, Starling refuses the whole mod",
    'max_stack_size deve ser um inteiro entre 1 e 99':
        'max_stack_size must be an integer between 1 and 99',
    'model deve apontar para um JSON em assets/models/block/, ex.: assets/models/block/tripe.json':
        'model must point to a JSON in assets/models/block/, e.g. assets/models/block/tripod.json',
    'model deve apontar para um JSON em assets/models/item/, ex.: assets/models/item/camera.json':
        'model must point to a JSON in assets/models/item/, e.g. assets/models/item/camera.json',
    'model não existe: {}':
        'model does not exist: {}',
    'o modelo precisa de elements (os cubos) ou de um parent do Minecraft':
        'the model needs elements (the cubes) or a Minecraft parent',
    'o modelo precisa ser um objeto JSON':
        'the model must be a JSON object',
    'parent só pode ser um modelo do Minecraft (ex.: minecraft:block/cube_all)':
        'parent can only be a Minecraft model (e.g. minecraft:block/cube_all)',
    'parent só pode ser um modelo do Minecraft (ex.: minecraft:item/handheld); junte as partes num modelo só':
        'parent can only be a Minecraft model (e.g. minecraft:item/handheld); merge the parts into a single model',
    'rarity deve ser common, uncommon, rare ou epic':
        'rarity must be common, uncommon, rare or epic',
    "remoção de componente '{}' deve usar uma tabela vazia":
        "removing component '{}' must use an empty table",
    'sounds deve ser um id de bloco vanilla minecraft:nome':
        'sounds must be a vanilla block id minecraft:name',
    'template obrigatório e deve apontar para um bloco vanilla minecraft:nome':
        'template is required and must point to a vanilla block minecraft:name',
    'template obrigatório e deve apontar para um item vanilla minecraft:nome':
        'template is required and must point to a vanilla item minecraft:name',
    "textura '{}' = '{}': use '{}<caminho>' (o PNG em assets/textures/block/)":
        "texture '{}' = '{}': use '{}<path>' (the PNG in assets/textures/block/)",
    "textura '{}' = '{}': use '{}<caminho>' (o PNG em assets/textures/item/)":
        "texture '{}' = '{}': use '{}<path>' (the PNG in assets/textures/item/)",
    "textura '{}' aponta para {}, que não existe":
        "texture '{}' points to {}, which does not exist",
    'texture deve apontar para um PNG existente em assets/textures/block/':
        'texture must point to an existing PNG in assets/textures/block/',
    'texture deve apontar para um PNG existente em assets/textures/item/':
        'texture must point to an existing PNG in assets/textures/item/',
    'textures precisa ser um objeto':
        'textures must be an object',
    'use texture (cubo) ou model (modelo 3D), não os dois':
        'use texture (cube) or model (3D model), not both',
    'weight deve ser inteiro >= 1 (chance relativa às outras opções)':
        'weight must be an integer >= 1 (chance relative to the other options)',
    '{} deve ser finito':
        '{} must be finite',
    '{} deve ser finito entre {} e {}':
        '{} must be finite between {} and {}',
    '{} deve ser não negativo':
        '{} must be non-negative',
    '{} inválido; opções: {}':
        'invalid {}; options: {}',
    '{} precisa ser uma tabela':
        '{} must be a table',
    '{} tem tipo inválido':
        '{} has an invalid type',
    '{}.effect deve ser um id, ex.: "minecraft:speed" ou "meumod:paralisia"':
        '{}.effect must be an id, e.g. "minecraft:speed" or "mymod:paralysis"',
    '{}.level deve ser inteiro de 1 a 256 (1 = nível I)':
        '{}.level must be an integer from 1 to 256 (1 = level I)',
    '{}.seconds deve ser um número de segundos maior que 0':
        '{}.seconds must be a number of seconds greater than 0',
    'assets/shaders/ só aceita filtros de tela .fsh, sem subpastas':
        'assets/shaders/ only accepts .fsh screen filters, without subfolders',
    'o nome do arquivo do filtro deve usar letras minúsculas, números e underscore':
        'the filter file name must use lowercase letters, numbers and underscore',
    'o filtro precisa estar em UTF-8: {}':
        'the filter must be UTF-8: {}',
    "o filtro precisa de 'void main()', que escreve a cor em fragColor":
        "the filter needs 'void main()', which writes the color to fragColor",
    "com #version próprio, declare 'uniform sampler2D InSampler;' (a imagem do jogo)":
        "with your own #version, declare 'uniform sampler2D InSampler;' (the game image)",
    "filtro '{}' não existe em assets/shaders/ (filtros: {})":
        "filter '{}' does not exist in assets/shaders/ (filters: {})",
    "'{}' de :{}() precisa ser o nome do filtro entre aspas":
        "'{}' of :{}() must be the filter name in quotes",
    # Lua 5.4 Unbreakable (2026-12-18)
    '\'class\' só existe no Lua 5.4 Unbreakable: ponha lua = "5.4-unbreakable" no starconfig.toml':
        '\'class\' only exists in Lua 5.4 Unbreakable: set lua = "5.4-unbreakable" in starconfig.toml',
    "'nil' não é um tipo; uma função que não devolve nada fica sem ': tipo'":
        "'nil' is not a type; a function that returns nothing has no ': type'",
    "'{}' de '{}' é {}, não {}":
        "'{}' of '{}' is {}, not {}",
    "'{}' foi declarado {}, mas o valor é entity":
        "'{}' was declared {}, but the value is entity",
    "'{}' foi declarado {}, mas o valor é {}":
        "'{}' was declared {}, but the value is {}",
    "'{}' precisa de tipo no Lua 5.4 Unbreakable: local {}: number = ...":
        "'{}' needs a type in Lua 5.4 Unbreakable: local {}: number = ...",
    "'{}' é {} e não aceita nil (só entity aceita)":
        "'{}' is {} and does not accept nil (only entity does)",
    'a fonte de dano não vai para variáveis; use fonte.damage_type ou fonte.attacker':
        'the damage source does not go into variables; use source.damage_type or source.attacker',
    'a função devolve {} (declarado), não {}':
        'the function returns {} (declared), not {}',
    'a função não declara o tipo de retorno; escreva function nome(...): {}':
        'the function does not declare a return type; write function name(...): {}',
    "campo '{}' precisa de tipo: {}: number = 0":
        "field '{}' needs a type: {}: number = 0",
    "campo '{}' repetido em {}":
        "field '{}' repeated in {}",
    "dentro de 'class' só valem campos (nome: tipo = valor) e métodos (function)":
        "inside 'class' only fields (name: type = value) and methods (function) are allowed",
    "esperado 'end' fechando a classe {}":
        "expected 'end' closing class {}",
    "funções com '.' ou ':' no nome não são suportadas; use um nome simples (métodos ficam dentro de 'class Nome ... end')":
        "functions with '.' or ':' in the name are not supported; use a simple name (methods go inside 'class Name ... end')",
    'init não devolve valor':
        'init does not return a value',
    'init roda sozinho em {}.new(...); não chame direto':
        'init runs by itself in {}.new(...); do not call it directly',
    "método '{}' repetido ou reservado em {}":
        "method '{}' repeated or reserved in {}",
    "no topo do arquivo só valem: 'vars = {...}', 'local NOME = valor', funções e classes (encontrado {})":
        "at the top of the file only 'vars = {...}', 'local NAME = value', functions and classes are allowed (found {})",
    "nome de classe inválido ou repetido: '{}'":
        "invalid or repeated class name: '{}'",
    'não dá para devolver a fonte de dano':
        'the damage source cannot be returned',
    'o 1º parâmetro de um método é self: function {}(self, ...)':
        "a method's 1st parameter is self: function {}(self, ...)",
    "o parâmetro '{}' de '{}' precisa de tipo no Lua 5.4 Unbreakable (ex.: {}: number)":
        "parameter '{}' of '{}' needs a type in Lua 5.4 Unbreakable (e.g. {}: number)",
    "o parâmetro '{}' de {} precisa de tipo: {}: {}":
        "parameter '{}' of {} needs a type: {}: {}",
    "o parâmetro '{}' de {} é {}, não {}":
        "parameter '{}' of {} is {}, not {}",
    'o valor inicial de {} precisa ser {}.new()':
        'the initial value of {} must be {}.new()',
    'self não leva tipo (já é a própria classe)':
        'self takes no type (it is already the class itself)',
    'só dá para atribuir a variáveis locais, a mob.vars.nome, a v.x/v.y/v.z e a campos de objeto (obj.campo)':
        'you can only assign to local variables, mob.vars.name, v.x/v.y/v.z and object fields (obj.field)',
    'tipo \': ...\' só existe no Lua 5.4 Unbreakable: ponha lua = "5.4-unbreakable" no starconfig.toml':
        'type \': ...\' only exists in Lua 5.4 Unbreakable: set lua = "5.4-unbreakable" in starconfig.toml',
    "tipo desconhecido '{}' em {} (tipos: {})":
        "unknown type '{}' in {} (types: {})",
    'vars.{} precisa de tipo no Lua 5.4 Unbreakable (ex.: {}: number = 0)':
        'vars.{} needs a type in Lua 5.4 Unbreakable (e.g. {}: number = 0)',
    '{} devolve {}, não {}':
        '{} returns {}, not {}',
    '{} devolve {}: escreva function {}(...): {}':
        '{} returns {}: write function {}(...): {}',
    '{} foi declarado {}, mas o valor é {}':
        '{} was declared {}, but the value is {}',
    "{} não devolve valor; tire o ': {}'":
        "{} does not return a value; remove the ': {}'",
    '{} não pode guardar uma classe':
        '{} cannot hold a class',
    '{} não pode ser do tipo {}':
        '{} cannot be of type {}',
    "{} não tem o campo '{}'{} (campos: {})":
        "{} has no field '{}'{} (fields: {})",
    '{} não tem o método :{}(){} (métodos: {})':
        '{} has no method :{}(){} (methods: {})',
    '{} precisa de tipo no Lua 5.4 Unbreakable (ex.: nome: number = 0)':
        '{} needs a type in Lua 5.4 Unbreakable (e.g. name: number = 0)',
    '{}.new() não recebe argumentos ({} não tem function init(self, ...))':
        '{}.new() takes no arguments ({} has no function init(self, ...))',
    '{}.new() precisa de argumentos (init), então não serve de valor inicial; crie o objeto num evento':
        '{}.new() needs arguments (init), so it cannot be an initial value; create the object in an event',
    '{}.{} guarda entity, não {}':
        '{}.{} holds entity, not {}',
    '{}.{} guarda {}, não {}':
        '{}.{} holds {}, not {}',
    '{}.{}() não existe; crie objetos com {}.new(...)':
        '{}.{}() does not exist; create objects with {}.new(...)',
    '{}.{}: da classe só se usa {}.new(...)':
        '{}.{}: from the class itself only {}.new(...) is used',
    "'{}' de :{}() precisa ser uma chave do [data] entre aspas":
        "'{}' of :{}() must be a [data] key in quotes",
    "'{}' guarda número; item precisa de um texto com o id do item":
        "'{}' holds a number; item needs a text with the item id",
    "'{}' guarda texto; aqui precisa de número":
        "'{}' holds text; a number is needed here",
    "'{}' guarda texto; use :set_hud_text()":
        "'{}' holds text; use :set_hud_text()",
    "'{}' guarda número; use :set_hud_value()":
        "'{}' holds a number; use :set_hud_value()",
    "'{}' não foi declarado em [data] (chaves: {})":
        "'{}' was not declared in [data] (keys: {})",
    '[[controls.controls]] são os controles dentro do panel':
        '[[controls.controls]] are the controls inside the panel',
    '[[controls]] é uma lista de tabelas':
        '[[controls]] is a list of tables',
    '[data] deve ser uma tabela de chave = valor inicial':
        '[data] must be a table of key = initial value',
    'anchor {} não existe; âncoras: {}':
        'anchor {} does not exist; anchors: {}',
    'bar precisa de size = [largura, altura]':
        'bar needs size = [width, height]',
    'bar precisa de value = "data.<chave>" ou "player.<campo>" (de 0 até max)':
        'bar needs value = "data.<key>" or "player.<field>" (from 0 to max)',
    'cada [[controls]] é uma tabela':
        'each [[controls]] is a table',
    'camada {} não existe; camadas: {}':
        'layer {} does not exist; layers: {}',
    'chave {}: use letras minúsculas, números e underscore':
        'key {}: use lowercase letters, numbers and underscore',
    'hide deve ser uma lista, ex.: ["food_level"]':
        'hide must be a list, e.g. ["food_level"]',
    'item precisa de item = "minecraft:diamond" ou "data.<chave>" (texto com o id)':
        'item needs item = "minecraft:diamond" or "data.<key>" (text with the id)',
    'label precisa de text = "..." (valores entre chaves: {data.x}, {player.health})':
        'label needs text = "..." (values in braces: {data.x}, {player.health})',
    'layer deve ser um número inteiro':
        'layer must be a whole number',
    'max deve ser um número maior que 0 ou data.<chave>/player.<campo>':
        'max must be a number above 0 or data.<key>/player.<field>',
    'panel precisa de size = [largura, altura]':
        'panel needs size = [width, height]',
    'player.{} não existe; campos: {}':
        'player.{} does not exist; fields: {}',
    'scale deve ser um número de 0 a 8':
        'scale must be a number from 0 to 8',
    'script aponta para arquivo inexistente: behavior/{}':
        'script points to a missing file: behavior/{}',
    'script deve ser "scripts/hud/<nome>.lua" (dentro de behavior/)':
        'script must be "scripts/hud/<name>.lua" (inside behavior/)',
    'shadow deve ser true ou false':
        'shadow must be true or false',
    'texture deve ser um PNG em assets/textures/gui/':
        'texture must be a PNG in assets/textures/gui/',
    'visible deve ser data.<chave> ou player.<campo> (aparece quando não é 0 nem vazio)':
        'visible must be data.<key> or player.<field> (shown when it is not 0 or empty)',
    'visible deve ser true ou false':
        'visible must be true or false',
    '{} deve começar com um número ou um texto (para sim/não, use 1 e 0)':
        '{} must start as a number or a text (for yes/no, use 1 and 0)',
    '{} deve ser [x, y], em pixels da tela':
        '{} must be [x, y], in screen pixels',
    '{} deve ser uma cor "#RRGGBB" ou "#AARRGGBB" (com transparência)':
        '{} must be a color "#RRGGBB" or "#AARRGGBB" (with transparency)',
    '{} não é um valor: use data.<chave> ou player.<campo>':
        '{} is not a value: use data.<key> or player.<field>',
    '\'{}\' de :{}() precisa ser o caminho do PNG entre aspas, ex.: "assets/textures/gui/orbe.png"':
        '\'{}\' of :{}() must be the PNG path in quotes, e.g. "assets/textures/gui/orb.png"',
    "faltou o argumento '{}' de screen:{}()":
        "missing argument '{}' of screen:{}()",
    'screen não tem :{}() (tem {})':
        'screen has no :{}() (it has {})',
    'screen, data e player só servem como screen:metodo(...), data.chave e player.campo; não vão para variáveis nem para funções':
        'screen, data and player only work as screen:method(...), data.key and player.field; they do not go into variables or functions',
    'screen:{}() recebe até {} argumento(s)':
        'screen:{}() takes up to {} argument(s)',
    "textura '{}' não existe em assets/textures/gui/ (texturas: {})":
        "texture '{}' does not exist in assets/textures/gui/ (textures: {})",
    'data e player não têm métodos; leia os campos (data.chave, player.health)':
        'data and player have no methods; read their fields (data.key, player.health)',
    'rotation inválido; opções: "none" ou "horizontal"':
        'invalid rotation; options: "none" or "horizontal"',
    'seat deve ser um número entre 0 e 2 (a altura do assento, em blocos)':
        'seat must be a number from 0 to 2 (the seat height, in blocks)',
    '{} deve ser uma lista de caixas [x1, y1, z1, x2, y2, z2]':
        '{} must be a list of boxes [x1, y1, z1, x2, y2, z2]',
    '{}: cada caixa tem 6 números de -16 a 32 (em 1/16 de bloco): [x1, y1, z1, x2, y2, z2]':
        '{}: each box has 6 numbers from -16 to 32 (in 1/16 of a block): [x1, y1, z1, x2, y2, z2]',
    '{}: em cada caixa, x1, y1 e z1 não podem passar de x2, y2 e z2':
        '{}: in each box, x1, y1 and z1 cannot be greater than x2, y2 and z2',
    "'{}' está em values, mas o shader não usa":
        "'{}' is in values, but the shader does not use it",
    "'{}' está no arquivo, mas nenhum shader do filtro usa":
        "'{}' is in the file, but no shader of the filter uses it",
    'spectator_shader deve ser o nome de um filtro de assets/shaders/ ou um efeito do Minecraft, ex.: "minecraft:creeper"':
        'spectator_shader must be the name of a filter in assets/shaders/ or a Minecraft effect, e.g. "minecraft:creeper"',
    "spectator_shader: filtro '{}' não existe em assets/shaders/ (filtros: {})":
        "spectator_shader: filter '{}' does not exist in assets/shaders/ (filters: {})",
    '[targets.{}] precisa ser uma tabela':
        '[targets.{}] must be a table',
    '[targets.{}].{} deve ser um inteiro de 1 a 4096':
        '[targets.{}].{} must be an integer from 1 to 4096',
    '[targets] precisa ser uma tabela':
        '[targets] must be a table',
    "[targets]: nome '{}' inválido ou reservado; use letras minúsculas, números e underscore":
        "[targets]: invalid or reserved name '{}'; use lowercase letters, numbers and underscore",
    '[textures] precisa ser uma tabela':
        '[textures] must be a table',
    '[textures].{} aponta para arquivo inexistente: {}':
        '[textures].{} points to a missing file: {}',
    '[textures].{} deve ser um PNG de assets/textures/effect/':
        '[textures].{} must be a PNG in assets/textures/effect/',
    "[textures]: nome '{}' inválido; comece com maiúscula e termine em Sampler, ex.: NoiseSampler":
        "[textures]: invalid name '{}'; start with a capital letter and end with Sampler, e.g. NoiseSampler",
    'a opção {} liga um programa, mas nenhum shader a testa com #ifdef {}; no Starling ela ficaria sempre desligada':
        'option {} turns a program on, but no shader tests it with #ifdef {}; on Starling it would always be off',
    'assets/shaders/ aceita <nome>.fsh, .vsh e .toml, e as pastas passes/ (.fsh, .vsh), include/ (.glsl) e core/':
        'assets/shaders/ accepts <name>.fsh, .vsh and .toml, and the folders passes/ (.fsh, .vsh), include/ (.glsl) and core/',
    'assets/shaders/include/ só aceita arquivos .glsl com letras minúsculas, números e underscore':
        'assets/shaders/include/ only accepts .glsl files with lowercase letters, numbers and underscore',
    'com [[passes]], escreva bilinear dentro de cada passe':
        'with [[passes]], write bilinear inside each pass',
    'com [[passes]], os shaders ficam em assets/shaders/passes/; tire {}.fsh/.vsh':
        'with [[passes]], the shaders go in assets/shaders/passes/; remove {}.fsh/.vsh',
    'com levels, o shader precisa usar Strength (a força, de 0 a 1)':
        'with levels, the shader must use Strength (from 0 to 1)',
    'erro no GLSL: {}':
        'GLSL error: {}',
    'falta o shader: crie {} ou descreva os [[passes]]':
        'missing shader: create {} or describe the [[passes]]',
    'levels deve ser um inteiro de 2 a {}':
        'levels must be an integer from 2 to {}',
    'nenhum filtro usa este shader; aponte para ele num [[passes]] de assets/shaders/<nome>.toml':
        'no filter uses this shader; point to it in a [[passes]] of assets/shaders/<name>.toml',
    'nenhum passe escreve na tela; o último precisa de output = "screen"':
        'no pass writes to the screen; the last one needs output = "screen"',
    'no máximo {} passes por filtro':
        'at most {} passes per filter',
    'nomes do shaderpack só podem ter letras, números, _, . e -':
        'shader pack names may only have letters, numbers, _, . and -',
    'o Starling não lê este core shader; aceitos: {}':
        'Starling does not read this core shader; accepted: {}',
    "o filtro '{}' não tem força; ponha levels = 8 em assets/shaders/{}.toml e use Strength no shader":
        "filter '{}' has no strength; put levels = 8 in assets/shaders/{}.toml and use Strength in the shader",
    'o shaderpack não tem gbuffers_terrain, _textured_lit, _textured nem _basic; no Starling o terreno ficaria invisível':
        'the shader pack has no gbuffers_terrain, _textured_lit, _textured or _basic; on Starling the terrain would be invisible',
    'o shaderpack precisa da pasta shaders/ com os programas (ex.: assets/shaderpack/shaders/final.fsh)':
        'the shader pack needs the shaders/ folder with the programs (e.g. assets/shaderpack/shaders/final.fsh)',
    'os valores do shader passam de {} bytes (cabem uns 30 números)':
        'the shader values exceed {} bytes (about 30 numbers fit)',
    'passes deve ser uma lista de tabelas [[passes]]':
        'passes must be a list of [[passes]] tables',
    'troca um shader do Minecraft; se tiver erro, o jogo pode não abrir com o mod ligado (teste antes de publicar)':
        'replaces a Minecraft shader; if it has an error, the game may not open with the mod enabled (test before publishing)',
    'um .vsh precisa do {}.fsh ao lado':
        'a .vsh needs {}.fsh next to it',
    'um core shader precisa ser o arquivo inteiro, com #version e void main(); comece copiando o do Minecraft':
        'a core shader must be the whole file, with #version and void main(); start by copying the Minecraft one',
    '{} está em inputs, mas o shader não usa':
        '{} is in inputs, but the shader does not use it',
    "{} lê '{}' antes de algum passe escrever nele":
        "{} reads '{}' before any pass writes to it",
    '{}.inputs precisa ser uma tabela':
        '{}.inputs must be a table',
    "{}.inputs: nome '{}' inválido ou repetido; comece com maiúscula e termine em Sampler":
        "{}.inputs: invalid or repeated name '{}'; start with a capital letter and end with Sampler",
    '{}.{} deve ser um número ou uma lista de 2 a 4 números':
        '{}.{} must be a number or a list of 2 to 4 numbers',
    "{}: '{}' não existe; valores: {}":
        "{}: '{}' does not exist; values: {}",
    "{}: nome '{}' inválido ou reservado; use letras e números, ex.: Glow":
        "{}: invalid or reserved name '{}'; use letters and numbers, e.g. Glow",
    "{}: shader '{}' não existe em assets/shaders/passes/ (shaders: {})":
        "{}: shader '{}' does not exist in assets/shaders/passes/ (shaders: {})",
    "include '{}' não existe em assets/shaders/include/ (arquivos: {})":
        "include '{}' does not exist in assets/shaders/include/ (files: {})",
    "include '{}' inclui a si mesmo":
        "include '{}' includes itself",
    'escreva o include entre < >, ex.: #include <cores.glsl>':
        'write the include between < >, e.g. #include <colors.glsl>',
    "'{}' já tem um contrato neste arquivo":
        "'{}' already has a contract in this file",
    "'{}' não cumpre o contrato: {}; com {}, {}":
        "'{}' breaks the contract: {}; with {}, {}",
    "'{}' não devolve valor, então não há resultado para comparar; use always com self.campo":
        "'{}' returns no value, so there is no result to compare; use always with self.field",
    "'{}' não termina com {} (laço sem fim?)":
        "'{}' does not finish with {} (endless loop?)",
    'a condição precisa dar true ou false, não {}':
        'the condition must give true or false, not {}',
    "a função '{}' é pesada: {} entrada(s) não foram testadas até o fim":
        "function '{}' is heavy: {} input(s) were not fully tested",
    "contrato fraco: '{}' continuaria passando se, na linha {} do script, '{}' virasse '{}'; teste também a entrada {}":
        "weak contract: '{}' would still pass if, on script line {}, '{}' became '{}'; also test the input {}",
    "contrato fraco: '{}' deixa passar mais {} troca(s) como essas":
        "weak contract: '{}' misses {} more change(s) like these",
    'contrato vazio; escreva nome_da_funcao(parametros), as condições e end':
        'empty contract; write function_name(parameters), the conditions and end',
    'contratos (.target) só existem no Lua 5.4 Unbreakable: ponha lua = "5.4-unbreakable" no starconfig.toml':
        'contracts (.target) only exist in Lua 5.4 Unbreakable: put lua = "5.4-unbreakable" in starconfig.toml',
    "falta o 'end' do contrato de '{}'":
        "missing 'end' in the contract of '{}'",
    'nenhum valor testado cumpre o when; confira a condição':
        'no tested value satisfies the when; check the condition',
    'num contrato, result é o que a função devolve e self é o objeto; dê outro nome ao parâmetro no script':
        'in a contract, result is what the function returns and self is the object; rename the parameter in the script',
    "o contrato de '{}' não tem nenhuma condição; escreva um exemplo ou uma regra always":
        "the contract of '{}' has no condition; write an example or an always rule",
    'o contrato precisa do script ao lado, com o mesmo nome: {} não existe':
        'the contract needs the script next to it, with the same name: {} does not exist',
    'o contrato precisa estar em UTF-8: {}':
        'the contract must be UTF-8: {}',
    "o script não tem a classe '{}' (classes: {})":
        "the script has no class '{}' (classes: {})",
    "o script não tem a função '{}' (funções: {})":
        "the script has no function '{}' (functions: {})",
    "os parâmetros de '{}' no script são ({}), não ({})":
        "the parameters of '{}' in the script are ({}), not ({})",
    'sobrou {} no fim da linha':
        'unexpected {} at the end of the line',
    "{} não tem o método '{}' (métodos: {})":
        "{} has no method '{}' (methods: {})",
    '{}.{} é {}, não {}':
        '{}.{} is {}, not {}',
    "'{}' já tem outro sentido neste contrato; escolha outro nome":
        "'{}' already means something else in this contract; choose another name",
    "'{}' não devolve valor, então não há resultado para comparar; use then com self.campo, mob.vars.nome ou mob:health(), ou calls":
        "'{}' returns no value, so there is no result to compare; use then with self.field, mob.vars.name or mob:health(), or calls",
    "'{}' não é uma entidade deste contrato (entidades: {})":
        "'{}' is not an entity of this contract (entities: {})",
    ':{}() muda o jogo; numa condição só valem leituras. Para conferir que o script chamou, use calls':
        ':{}() changes the game; a condition can only read. To check that the script called it, use calls',
    ':{}() não tem um valor que o contrato possa escolher':
        ':{}() has no value that the contract can choose',
    ':{}() recebe até {} argumento(s) aqui':
        ':{}() takes up to {} argument(s) here',
    ':{}() só lê o jogo; calls confere ações, como mob:heal(2)':
        ':{}() only reads the game; calls checks actions, such as mob:heal(2)',
    "contrato fraco: '{}' continuaria passando se, na linha {} do script, '{}' virasse '{}'; confira mais do que acontece neste caso":
        "weak contract: '{}' would still pass if, on script line {}, '{}' became '{}'; check more of what happens in this case",
    'depois das entradas vem ==, then ou calls: (10, 3) == 7':
        'after the inputs comes ==, then or calls: (10, 3) == 7',
    'dê a posição inteira: = vec(x, y, z)':
        'give the whole position: = vec(x, y, z)',
    'em with, só entidades têm métodos, ex.: mob:health() = 5':
        'in with, only entities have methods, e.g. mob:health() = 5',
    'esta entidade é nil; dê uma com nome = entity("...")':
        'this entity is nil; give one with name = entity("...")',
    'num contrato só valem: (entradas) == resultado, always, never calls, when, with e end':
        'a contract only accepts: (inputs) == result, always, never calls, when, with and end',
    'o contrato ainda não sabe responder {} (linha {} do script)':
        'the contract cannot answer {} yet (script line {})',
    "o contrato não consegue criar o parâmetro '{}: {}'; use {}, entity ou damage_source":
        "the contract cannot create the parameter '{}: {}'; use {}, entity or damage_source",
    'o contrato precisa saber quanto vale {} (linha {} do script); escreva acima: with {} = valor':
        'the contract needs to know the value of {} (script line {}); write above: with {} = value',
    'os valores entre parênteses são {}; entidades e a fonte de dano ficam de fora, e se descrevem com with':
        'the values in parentheses are {}; entities and the damage source stay out and are described with with',
    'with aceita nome = entity("minecraft:bee"), mob:health() = 5, mob.vars.nome = 1 e fonte.attacker = nome':
        'with accepts name = entity("minecraft:bee"), mob:health() = 5, mob.vars.name = 1 and source.attacker = name',
    '{} é {}, não {}':
        '{} is {}, not {}',
    'height obrigatório: [mais baixo, mais alto], inteiros entre {} e {}':
        'height required: [lowest, highest], integers between {} and {}',
    'id de minério duplicado: {}':
        'duplicate ore id: {}',
    'o id ore_{} já é de uma regra de spawn; mude um dos dois':
        'the id ore_{} already belongs to a spawn rule; change one of them',
    'replaces deve ser um bloco (minecraft:netherrack), uma tag com # ou uma lista não vazia deles':
        'replaces must be a block (minecraft:netherrack), a tag with # or a non-empty list of them',
    'replaces não combina com deepslate_block: use um arquivo para cada bloco':
        'replaces cannot be used with deepslate_block: use one file for each block',
    '{} obrigatório: inteiro entre 1 e {}':
        '{} required: integer between 1 and {}',
    "{}: o bloco '{}' não existe em behavior/blocks/":
        "{}: the block '{}' does not exist in behavior/blocks/",
    '{} obrigatório: o id de um bloco seu ou namespace:caminho':
        '{} required: the id of one of your blocks or namespace:path',
    '{} deve ser o id de um bloco seu ou namespace:caminho':
        '{} must be the id of one of your blocks or namespace:path',
    "'{}' já é o nome de outro módulo neste arquivo":
        "'{}' is already the name of another module in this file",
    "'{}' é o nome de um módulo e de outra coisa neste arquivo; troque um dos dois":
        "'{}' is the name of a module and of something else in this file; rename one of them",
    "'{}' é um evento, e um módulo não tem eventos; dê outro nome à função e chame-a no evento do script":
        "'{}' is an event, and a module has no events; rename the function and call it from the script's event",
    "'{}' é um módulo, não um valor; use {}.nome":
        "'{}' is a module, not a value; use {}.name",
    "'{}' é uma constante; copie antes (local t = {}) e mude a cópia":
        "'{}' is a constant; copy it first (local t = {}) and change the copy",
    'a lista de :nearby() e outros métodos é só de leitura; crie uma com {} e use table.insert':
        'the list from :nearby() and other methods is read-only; create one with {} and use table.insert',
    'a posição em table.insert precisa ser número':
        'the position in table.insert must be a number',
    'a posição em table.remove precisa ser número':
        'the position in table.remove must be a number',
    'duas listas só são iguais quando são a mesma; compare os itens (#t == 0 para saber se está vazia)':
        'two lists are only equal when they are the same one; compare the items (#t == 0 to know if it is empty)',
    'esta lista é {}; não dá para pôr {}':
        'this list is {}; cannot put {} in it',
    'isto precisa ser uma lista, não {}':
        'this must be a list, not {}',
    'módulos que se pedem em círculo: {}':
        'modules that require each other in a circle: {}',
    'nenhum script pede este módulo com require; ele não faz nada no mod':
        'no script requires this module; it does nothing in the mod',
    'nil não entra numa lista; para tirar um item use table.remove(lista, posicao)':
        'nil cannot go in a list; to remove an item use table.remove(list, position)',
    'não dá para saber o que esta lista guarda: nada entra nela neste script; ponha um item com table.insert(lista, valor) ou comece com um: {0}':
        'cannot tell what this list holds: nothing goes into it in this script; add an item with table.insert(list, value) or start with one: {0}',
    'o item pode faltar na lista; confira antes com if lista[i] ~= nil then':
        'the item may be missing from the list; check it first with if list[i] ~= nil then',
    'o módulo {} não existe (módulos: {})':
        'the module {} does not exist (modules: {})',
    'o separador de table.concat precisa ser texto':
        'the table.concat separator must be text',
    'require só no topo do arquivo: local util = require("lib/util")':
        'require only at the top of the file: local util = require("lib/util")',
    'table.concat precisa de uma lista de números ou de textos':
        'table.concat needs a list of numbers or texts',
    'table.concat só junta listas de números ou de textos':
        'table.concat only joins lists of numbers or texts',
    'table.sort só ordena listas de números ou de textos':
        'table.sort only sorts lists of numbers or texts',
    'table.{} não existe (tem: {})':
        'table.{} does not exist (available: {})',
    "tipo desconhecido '{}': '{}' não é um módulo deste arquivo":
        "unknown type '{}': '{}' is not a module of this file",
    'um módulo não leva tipo: local util = require("lib/util")':
        'a module takes no type: local util = require("lib/util")',
    "um módulo não tem 'vars': cada script guarda as suas; receba o valor como parâmetro e devolva o novo":
        "a module has no 'vars': each script keeps its own; take the value as a parameter and return the new one",
    'uma lista não guarda {}':
        'a list cannot hold {}',
    'uma lista não pode guardar ela mesma':
        'a list cannot hold itself',
    "uma lista {...} só guarda itens em ordem, sem chaves: {1, 2, 3}; para juntar campos com nome use 'class' (Lua 5.4 Unbreakable)":
        "a {...} list only holds items in order, without keys: {1, 2, 3}; to group named fields use 'class' (Lua 5.4 Unbreakable)",
    'use require("lib/nome"), com o caminho entre aspas e sem .lua; os módulos ficam em behavior/scripts/lib/ (letras minúsculas, números e _)':
        'use require("lib/name"), with the path in quotes and without .lua; modules live in behavior/scripts/lib/ (lowercase letters, numbers and _)',
    'use table.concat(lista) ou table.concat(lista, ", ")':
        'use table.concat(list) or table.concat(list, ", ")',
    'use table.insert(lista, valor) ou table.insert(lista, posicao, valor)':
        'use table.insert(list, value) or table.insert(list, position, value)',
    'use table.remove(lista) ou table.remove(lista, posicao)':
        'use table.remove(list) or table.remove(list, position)',
    'use table.sort(lista): do menor ao maior; função de comparação não é suportada':
        'use table.sort(list): from smallest to largest; a comparison function is not supported',
    'valor inicial precisa ser um literal: número, texto, true/false ou uma lista deles{}':
        'the initial value must be a literal: number, text, true/false or a list of them{}',
    '{} precisa estar em UTF-8':
        '{} must be in UTF-8',
    '{}.{} não existe em {}.lua (tem: {})':
        '{}.{} does not exist in {}.lua (available: {})',
    "'{}' de :{}() precisa ser o nome do menu entre aspas":
        "'{}' of :{}() must be the menu name in quotes",
    "'{}' recebe {}, não {}":
        "'{}' takes {}, not {}",
    ':{}() recebe uma função: function(item) return ... end, ou o nome de uma função do script':
        ':{}() takes a function: function(item) return ... end, or the name of a function in the script',
    ':{}() só vale em listas de números':
        ':{}() only works on lists of numbers',
    'a função de :map() precisa devolver o item novo (return ...)':
        'the function of :map() must return the new item (return ...)',
    'a função de :reduce() precisa devolver {}, como o valor inicial':
        'the function of :reduce() must return {}, like the initial value',
    'a função de :sort_by() precisa devolver número ou texto: o valor que decide a ordem (use -valor para o maior primeiro)':
        'the function of :sort_by() must return a number or text: the value that decides the order (use -value for largest first)',
    'a função de :{}() precisa devolver true ou false (ex.: return x > 1)':
        'the function of :{}() must return true or false (e.g. return x > 1)',
    'a função de :{}() recebe no máximo {} parâmetros':
        'the function of :{}() takes at most {} parameters',
    'as posições de :sub() precisam ser números':
        'the positions of :sub() must be numbers',
    'columns deve ser inteiro entre 1 e 4 (botões por linha)':
        'columns must be an integer from 1 to 4 (buttons per row)',
    'com storage, template precisa ser um destes blocos, que abrem uma tela ao tocar: {} (a aparência vem de texture ou model)':
        'with storage, template must be one of these blocks, which open a screen when used: {} (the look comes from texture or model)',
    'function(...) sem nome só vale dentro dos métodos de lista, como lista:map(function(x) return x * 2 end); para o resto, declare a função no topo do arquivo':
        'an unnamed function(...) only works inside list methods, like list:map(function(x) return x * 2 end); otherwise declare the function at the top of the file',
    "função desconhecida '{}'":
        "unknown function '{}'",
    'funções com nome só no topo do arquivo; aqui use function(x) ... end':
        'named functions only at the top of the file; here use function(x) ... end',
    'key deve ser uma letra, um número ou f1 a f12, em minúsculas (ex.: "r")':
        'key must be a letter, a number or f1 to f12, in lowercase (e.g. "r")',
    'lista não tem :{}() (tem: {}){}':
        'a list has no :{}() (it has: {}){}',
    "menu '{}' não existe em behavior/forms/ (menus: {})":
        "menu '{}' does not exist in behavior/forms/ (menus: {})",
    'menus declarados, mas nenhum script chama :show_form(); eles não aparecem no jogo':
        'menus declared, but no script calls :show_form(); they will not appear in the game',
    'name é obrigatório: o nome da tecla em Opções > Controles':
        "name is required: the key's name in Options > Controls",
    'o contrato não consegue criar os values de um menu; separe a conta numa local function e ponha o contrato nela':
        "the contract cannot create a menu's values; move the calculation to a local function and put the contract on it",
    "o menu não tem um [[inputs]] com id '{}' (campos: {})":
        "the menu has no [[inputs]] with id '{}' (inputs: {})",
    'o menu tem [[inputs]], mas nenhum [[buttons]] para o jogador enviar':
        'the menu has [[inputs]], but no [[buttons]] for the player to submit',
    'o menu tem botões, mas falta o script behavior/scripts/forms/{}.lua com on_submit(player, button, values)':
        'the menu has buttons, but the script behavior/scripts/forms/{}.lua with on_submit(player, button, values) is missing',
    'o nome do arquivo do menu usa letras minúsculas, números e underscore, começa com letra e tem até 32 caracteres':
        'the menu file name uses lowercase letters, numbers and underscore, starts with a letter and has up to 32 characters',
    "o nome do script deve ser o de um menu de behavior/forms/: '{}' não existe":
        "the script name must match a menu in behavior/forms/: '{}' does not exist",
    "o script de um menu precisa de 'function on_submit(player, button, values)'":
        "a menu script needs 'function on_submit(player, button, values)'",
    'storage deve ser {} ou {} (quantos espaços; a tela do baú tem 9 por linha)':
        'storage must be {} or {} (number of slots; the chest screen has 9 per row)',
    'title é obrigatório (o título do menu)':
        "title is required (the menu's title)",
    'um menu aceita até {} [[{}]]':
        'a menu accepts up to {} [[{}]]',
    'um mod aceita até 64 gatilhos key':
        'a mod accepts up to 64 key triggers',
    'use lista:reduce(function(total, item) return ... end, valor inicial)':
        'use list:reduce(function(total, item) return ... end, initial value)',
    'use lista:sub(primeira, ultima)':
        'use list:sub(first, last)',
    'use lista:{}(function(item) return ... end)':
        'use list:{}(function(item) return ... end)',
    'use lista:{}(valor)':
        'use list:{}(value)',
    'use storage ou seat, não os dois: tocar no bloco só pode fazer uma coisa':
        'use storage or seat, not both: using the block can only do one thing',
    'use table.sort(lista): do menor ao maior; para outra ordem, use lista:sort_by(function(x) return ... end)':
        'use table.sort(list): from smallest to largest; for another order, use list:sort_by(function(x) return ... end)',
    '{} é uma lista: escreva [[{}]] para cada um':
        '{} is a list: write [[{}]] for each one',
    "{}campo desconhecido '{}' (use {})":
        "{}unknown field '{}' (use {})",
    "{}id repetido: '{}'":
        "{}repeated id: '{}'",
    '{}id é obrigatório: letras minúsculas, números e underscore, começando com letra':
        '{}id is required: lowercase letters, numbers and underscore, starting with a letter',
    '{}width deve ser inteiro entre 20 e 400':
        '{}width must be an integer from 20 to 400',
    '{}{} não aceita caracteres de controle{}':
        '{}{} does not accept control characters{}',
    '[armor.set_bonus] precisa ser uma tabela com effects':
        '[armor.set_bonus] must be a table with effects',
    '[armor] precisa ser uma tabela com slot e material':
        '[armor] must be a table with slot and material',
    '[armor]: falta a textura do corpo em {}':
        '[armor]: the body texture is missing at {}',
    "a situação de ataque se chama 'attacking'":
        "the attack state is called 'attacking'",
    'count deve ser um inteiro de 1 a 64':
        'count must be an integer from 1 to 64',
    'declare ao menos uma troca com [[trades]]':
        'declare at least one trade with [[trades]]',
    'effects deve ser uma lista [{ effect = ..., level = ... }]':
        'effects must be a list [{ effect = ..., level = ... }]',
    'effects[{}] precisa ser uma tabela':
        'effects[{}] must be a table',
    'effects[{}].effect deve ser um id, ex.: "minecraft:speed"':
        'effects[{}].effect must be an id, e.g. "minecraft:speed"',
    'effects[{}].level deve ser inteiro de 1 a 256 (1 = nível I)':
        'effects[{}].level must be an integer from 1 to 256 (1 = level I)',
    'item obrigatório: o id de um item seu ou namespace:caminho':
        'item is required: the id of one of your items or namespace:path',
    'level deve ser um inteiro de 1 a 5':
        'level must be an integer from 1 to 5',
    "material do jogo desconhecido: '{}'; existem: {}":
        "unknown game material: '{}'; available: {}",
    'material obrigatório: um nome seu (a textura em assets/textures/armor/) ou um do jogo, ex.: minecraft:diamond':
        'material is required: a name of your own (the texture in assets/textures/armor/) or one from the game, e.g. minecraft:diamond',
    'max_uses deve ser um inteiro de 1 a 10000':
        'max_uses must be an integer from 1 to 10000',
    "o bônus do conjunto '{}' já está em {}; escreva em uma peça só":
        "the bonus of the '{}' set is already in {}; write it in one piece only",
    'o comerciante ambulante não tem level; use pool':
        'the wandering trader has no level; use pool',
    "o conjunto '{}' tem uma peça só; [armor.set_bonus] precisa de duas ou mais":
        "the '{}' set has only one piece; [armor.set_bonus] needs two or more",
    "o item '{}' não existe em behavior/items/ nem em behavior/blocks/":
        "the item '{}' does not exist in behavior/items/ or behavior/blocks/",
    'o nome do arquivo deve ter letras minúsculas, números ou underscore':
        'the file name must use lowercase letters, numbers or underscore',
    'pool deve ser um de: {}':
        'pool must be one of: {}',
    'pool é só do comerciante ambulante; use level':
        'pool is only for the wandering trader; use level',
    'price_change deve ser um número de 0 a 1':
        'price_change must be a number from 0 to 1',
    'profession obrigatório: {}':
        'profession is required: {}',
    'repair_item deve ser o id de um item seu, namespace:caminho ou #tag':
        'repair_item must be the id of one of your items, namespace:path or #tag',
    'slot obrigatório: {}':
        'slot is required: {}',
    'textura de armadura de {}x{}; use 64x32 (ou 128x64, 192x96...)':
        'armor texture is {}x{}; use 64x32 (or 128x64, 192x96...)',
    'use o id de um item ou { item = ..., count = ... }':
        'use an item id or { item = ..., count = ... }',
    'xp deve ser um inteiro de 0 a 1000':
        'xp must be an integer from 0 to 1000',
    '{} deve ser um número de 0 a {}':
        '{} must be a number from 0 to {}',
    '{} obrigatório: o item da troca':
        '{} is required: the item of the trade',
    "'{}' de :{}() precisa ser o nome do projétil entre aspas":
        "'{}' of :{}() must be the projectile name in quotes",
    '[explosion] precisa ser uma tabela com power':
        '[explosion] must be a table with power',
    '[explosion].power obrigatório: um número de 0.1 a 16 (creeper 3, TNT 4)':
        '[explosion].power is required: a number from 0.1 to 16 (creeper 3, TNT 4)',
    'effects deve ser uma lista [{ effect = ..., level = ..., seconds = ... }]':
        'effects must be a list [{ effect = ..., level = ..., seconds = ... }]',
    'effects[{}].seconds deve ser um número maior que 0':
        'effects[{}].seconds must be a number greater than 0',
    'falta a aparência: texture (um PNG) ou item (um item seu)':
        'the appearance is missing: texture (a PNG) or item (one of your items)',
    'gravity deve ser true ou false':
        'gravity must be true or false',
    'item deve ser o id de um item seu, de behavior/items/; para outro visual, use texture':
        'item must be the id of one of your items, from behavior/items/; for another look, use texture',
    "já existe um item ou bloco '{}'; mude o nome do projétil, ou use item":
        "an item or block '{}' already exists; rename the projectile, or use item",
    "já existe um mob '{}'; mude o nome de um dos dois":
        "a mob '{}' already exists; rename one of them",
    'nenhum script chama :shoot(); este projétil não aparece no jogo':
        'no script calls :shoot(); this projectile will not appear in the game',
    "o item '{}' já é do projétil {}; um item só arremessa um projétil":
        "the item '{}' already belongs to the projectile {}; an item throws only one projectile",
    "o nome do script deve ser o de um projétil de behavior/projectiles/: '{}' não existe":
        "the script name must match a projectile in behavior/projectiles/: '{}' does not exist",
    'pierce deve ser um inteiro de 0 a 100':
        'pierce must be an integer from 0 to 100',
    "projétil '{}' não existe em behavior/projectiles/ (projéteis: {})":
        "projectile '{}' does not exist in behavior/projectiles/ (projectiles: {})",
    'use item ou {}, não os dois: com item, o projétil tem a cara do item':
        'use item or {}, not both: with item, the projectile looks like the item',
    "{} '{}' não existe em behavior/particles/":
        "{} '{}' does not exist in behavior/particles/",
    '{} deve ser um id, ex.: {}':
        '{} must be an id, e.g. {}',
    '{} deve ser um número de {} a {}':
        '{} must be a number from {} to {}',
    # moldes de estrutura (behavior/structures/)
    'o nome do molde só pode ter letras minúsculas, números e _, direto em behavior/structures/': 'a template name may only have lowercase letters, numbers and _, directly in behavior/structures/',
    'o molde de estrutura excede o limite de 8 MiB': 'the structure template is over the 8 MiB limit',
    'isto não é um molde de estrutura; use o .nbt que o bloco de estrutura do jogo salva': "this is not a structure template; use the .nbt file saved by the game's structure block",
    'behavior/structures/ só aceita moldes .nbt do bloco de estrutura': 'behavior/structures/ only accepts .nbt templates from the structure block',
    # fundo da tela de título (behavior/title/)
    '[flip] toca a cada troca de [pictures]; falta [pictures]':
        '[flip] plays every time [pictures] change; [pictures] is missing',
    '[{}] deve ser uma tabela': '[{}] must be a table',
    'o fundo do título precisa de pelo menos uma [[layer]]': 'the title background needs at least one [[layer]]',
    'pictures.count deve ser [mínimo, máximo]': 'pictures.count must be [minimum, maximum]',
    'pictures.fade deve caber duas vezes em pictures.every': 'pictures.fade must fit twice in pictures.every',
    'pictures.places deve ser uma lista de [x, y], em fração da tela':
        'pictures.places must be a list of [x, y], as a fraction of the screen',
    'pictures.size deve ser maior que 0 e até 2': 'pictures.size must be above 0 and up to 2',
    'só um arquivo em behavior/title/; já existe {}': 'only one file in behavior/title/; {} already exists',
    'use [[layer]], uma por imagem': 'use [[layer]], one per image',
    '{} aponta para arquivo inexistente: {}': '{} points to a missing file: {}',
    '{} deve ser [a, b], com {} de {} a {}': '{} must be [a, b], with {} from {} to {}',
    '{} deve ser inteiro de {} a 72000': '{} must be an integer from {} to 72000',
    '{} deve ser um PNG em assets/textures/gui/': '{} must be a PNG in assets/textures/gui/',
    '{}.images deve ser uma lista de PNGs': '{}.images must be a list of PNGs',
    # formato novo (core/compat.py), HUD, overlays e sons
    "'{}' de :{}() precisa ser o nome do HUD entre aspas":
        "'{}' of :{}() must be the HUD name in quotes",
    "'{}' de :{}() precisa ser o nome do overlay entre aspas":
        "'{}' of :{}() must be the overlay name in quotes",
    "'{}' está no topo do arquivo e em [{}]; deixe só a do topo":
        "'{}' is both at the top of the file and in [{}]; keep only the one at the top",
    "'{}' não foi declarado no [data] do HUD '{}' (chaves: {})":
        "'{}' was not declared in the [data] of HUD '{}' (keys: {})",
    ':{}() mudou de nome: use :{}() (o nome antigo ainda funciona)':
        ':{}() was renamed: use :{}() (the old name still works)',
    "HUD '{}' não existe em behavior/hud/ (HUDs: {})":
        "HUD '{}' does not exist in behavior/hud/ (HUDs: {})",
    '[{}] não é mais preciso: apague a linha e deixe as chaves dela no topo do arquivo, antes das outras tabelas (o jeito antigo ainda funciona; arquivos assim: {})':
        '[{}] is no longer needed: delete the line and leave its keys at the top of the file, before the other tables (the old way still works; files like this: {})',
    'a pasta mudou de nome: use {} (o nome antigo ainda funciona)':
        'the folder was renamed: use {} (the old name still works)',
    'este arquivo e {} são o mesmo, no lugar antigo e no novo; deixe só o novo':
        'this file and {} are the same one, in the old and the new place; keep only the new one',
    'este arquivo não é um som Ogg de verdade, só tem o nome; exporte como Ogg Vorbis (no Audacity, por exemplo)':
        'this file is not a real Ogg sound, only its name is; export it as Ogg Vorbis (in Audacity, for example)',
    'nenhum HUD de behavior/hud/ aponta para este script (ponha script = "{}" no TOML dele)':
        'no HUD in behavior/hud/ points to this script (put script = "{}" in its TOML)',
    'o HUD não tem [[controls]] nem script: não desenha nada':
        'the HUD has no [[controls]] and no script: it draws nothing',
    'o jogo só toca sons .ogg; exporte como Ogg Vorbis (no Audacity, por exemplo)':
        'the game only plays .ogg sounds; export it as Ogg Vorbis (in Audacity, for example)',
    'o nome do arquivo do HUD deve usar letras minúsculas, números e underscore':
        'the HUD file name must use lowercase letters, numbers and underscore',
    'o nome do arquivo do overlay deve usar letras minúsculas, números e underscore':
        'the overlay file name must use lowercase letters, numbers and underscore',
    "o script de HUD precisa de 'function on_draw(screen, data, player)'":
        "the HUD script needs 'function on_draw(screen, data, player)'",
    'o som Ogg está incompleto ou estragado; exporte de novo como Ogg Vorbis':
        'the Ogg sound is incomplete or broken; export it again as Ogg Vorbis',
    'o som está em {}, e o jogo só toca Ogg Vorbis; exporte de novo nesse formato':
        'the sound is in {}, and the game only plays Ogg Vorbis; export it again in that format',
    'os scripts dos mobs novos agora ficam em {}mobs/ (o lugar antigo ainda funciona)':
        'scripts of new mobs now go in {}mobs/ (the old place still works)',
    "overlay '{}' não existe em behavior/overlays/ (overlays: {})":
        "overlay '{}' does not exist in behavior/overlays/ (overlays: {})",
    'overlays declarados, mas nenhum script chama :show_overlay(); eles não aparecem no jogo':
        'overlays declared, but no script calls :show_overlay(); they never show up in the game',
    'script fora do lugar: mobs em scripts/mobs/, mobs vanilla em scripts/vanilla/, itens em scripts/items/, blocos em scripts/blocks/, efeitos em scripts/effects/, HUDs em scripts/hud/, menus em scripts/forms/, projéteis em scripts/projectiles/, módulos do require em scripts/lib/; outros só se um behavior/func/*.toml apontar para ele':
        'script in the wrong place: mobs in scripts/mobs/, vanilla mobs in scripts/vanilla/, items in scripts/items/, blocks in scripts/blocks/, effects in scripts/effects/, HUDs in scripts/hud/, menus in scripts/forms/, projectiles in scripts/projectiles/, require modules in scripts/lib/; others only if a behavior/func/*.toml points to it',
    'script obrigatório: o caminho de um .lua dentro de behavior/':
        'script is required: the path of a .lua inside behavior/',
    'scripts de HUD ainda não têm contrato de eventos; separe a conta numa local function e ponha o contrato nela':
        'HUD scripts have no event contracts yet; move the math to a local function and put the contract on it',
    'som estéreo toca igual em todo lugar, sem distância nem direção. Para música, tudo bem; para mobs e blocos, exporte em mono (sons estéreo no mod: {})':
        'stereo sound plays the same everywhere, without distance or direction. Fine for music; for mobs and blocks, export it in mono (stereo sounds in the mod: {})',
    ':{}() precisa de [visual.variants.nome] em algum mob de behavior/mobs/':
        ':{}() needs [visual.variants.name] in some mob of behavior/mobs/',
    '[visual].translucent deve ser true ou false':
        '[visual].translucent must be true or false',
    '{} precisa ser uma tabela':
        '{} must be a table',
    '{}: bone é obrigatório: o osso do modelo que segura o item':
        '{}: bone is required: the bone of the model that holds the item',
    '{}: {} deve ter três números, ex.: [0, -10, 0]':
        '{}: {} must have three numbers, e.g. [0, -10, 0]',
    '{}: scale deve ser maior que 0 e até 32':
        '{}: scale must be greater than 0 and at most 32',
    '{}: display deve ser um destes: {}':
        '{}: display must be one of: {}',
    "[visual]: o osso '{}', que segura o item, não existe no modelo":
        "[visual]: the bone '{}', which holds the item, does not exist in the model",
    '[visual].billboard deve ser true ou false':
        '[visual].billboard must be true or false',
    "a variante '{}' não existe em [visual.variants] de nenhum mob (variantes: default, {})":
        "variant '{}' does not exist in [visual.variants] of any mob (variants: default, {})",
    "chave desconhecida '{}'; aceitas: {}":
        "unknown key '{}'; accepted: {}",
    'frame_time deve ser um número de ticks de 1 a 1200':
        'frame_time must be a number of ticks from 1 to 1200',
    'frame_time só vale com mais de uma textura':
        'frame_time only applies with more than one texture',
    'glow tem {} imagens e texture tem {}; use uma só ou uma para cada textura':
        'glow has {} images and texture has {}; use a single one or one per texture',
    'há variantes em [visual.variants], mas nenhum script chama :set_variant(); elas nunca aparecem':
        'there are variants in [visual.variants], but no script calls :set_variant(); they never show up',
    'model deve apontar para um .geo.json existente em assets/geo/':
        'model must point to an existing .geo.json in assets/geo/',
    'nome inválido; use letras minúsculas, números e underscore ("{}" já é a aparência de [visual])':
        'invalid name; use lowercase letters, numbers and underscore ("{}" is already the look of [visual])',
    'texture é obrigatório':
        'texture is required',
    'variants é um grupo de tabelas, uma por aparência: [visual.variants.nome]':
        'variants is a group of tables, one per look: [visual.variants.name]',
    '{} aceita de 1 a {} texturas':
        '{} accepts 1 to {} textures',
    '{} deve apontar para um PNG existente em assets/textures/ ({} não existe)':
        '{} must point to an existing PNG in assets/textures/ ({} does not exist)',
    "a peça '{}' precisa de um destes ossos no modelo: {}":
        "the '{}' piece needs one of these bones in the model: {}",
    'equip_sound deve ser o id de um som, ex.: "minecraft:item.armor.equip_chain"':
        'equip_sound must be a sound id, e.g. "minecraft:item.armor.equip_chain"',
    'model precisa de um material seu (o nome do conjunto), não um do jogo':
        "model needs a material of your own (the set's name), not one of the game's",
    'falta a textura do model: {}':
        'the texture of the model is missing: {}',
    'texture só vale com model; sem ele a textura é assets/textures/armor/<material>.png':
        'texture is only valid with model; without it the texture is assets/textures/armor/<material>.png',
    'tags deve ser uma lista de tags sem #, ex.: ["c:ores", "minecraft:beacon_base_blocks"]':
        'tags must be a list of tags without #, e.g. ["c:ores", "minecraft:beacon_base_blocks"]',
    'blockstate deve apontar para um JSON em assets/blockstates/':
        'blockstate must point to a JSON in assets/blockstates/',
    'blockstate não existe: {}':
        'blockstate does not exist: {}',
    'o blockstate precisa de variants ou multipart':
        'the blockstate needs variants or multipart',
    'nenhum model no blockstate':
        'no model in the blockstate',
    'silk_touch deve ser true ou false':
        'silk_touch must be true or false',
    'silk_touch = true só vale com [[drops]] e item = true: com Toque Suave o bloco solta a si mesmo no lugar do sorteio':
        'silk_touch = true is only valid with [[drops]] and item = true: with Silk Touch the block drops itself instead of the draw',
    'xp deve ser [mínimo, máximo], inteiros de 0 a 1000 (a experiência ao quebrar)':
        'xp must be [minimum, maximum], integers from 0 to 1000 (the experience when broken)',
    'use texture (cubo) ou blockstate (um modelo por estado), não os dois':
        'use texture (cube) or blockstate (one model per state), not both',
    'tool inválido; opções: {}':
        'invalid tool; options: {}',
    'tool_level inválido; opções: {} (o material mínimo da ferramenta)':
        'invalid tool_level; options: {} (the lowest tool material)',
    "modelo '{}': use '{}<caminho>' (o JSON em assets/models/block/)":
        "model '{}': use '{}<path>' (the JSON in assets/models/block/)",
    "campo desconhecido '{}' (use item, weight, count, count_per, fortune)":
        "unknown field '{}' (use item, weight, count, count_per, fortune)",
    'count_per inválido; opções: {}':
        'invalid count_per; options: {}',
    'fortune deve ser true ou false':
        'fortune must be true or false',
    'use rotation ou blockstate, não os dois: o blockstate já diz como o modelo gira':
        'use rotation or blockstate, not both: the blockstate already says how the model turns',
    'tool_level precisa de tool (qual ferramenta quebra o bloco)':
        'tool_level needs tool (which tool breaks the block)',
    'com blockstate, model é obrigatório: é o modelo do item no inventário':
        "with blockstate, model is required: it is the item's model in the inventory",
    '{} deve ser o id de um item seu ou namespace:caminho':
        '{} must be the id of one of your items or namespace:path',
    "{}: o item '{}' não existe no starmod":
        "{}: the item '{}' does not exist in the starmod",
    'name obrigatório: o título da aba':
        "name is required: the tab's title",
    'items obrigatório: a lista de itens, na ordem em que aparecem':
        'items is required: the list of items, in the order they appear',
    'item repetido na aba: {}':
        'item repeated in the tab: {}',
    'id de aba repetido ou reservado: {}':
        'repeated or reserved tab id: {}',
    'damage_bonus deve ser uma lista [[damage_bonus]] com target e amount':
        'damage_bonus must be a [[damage_bonus]] list with target and amount',
    "campo desconhecido '{}' (use target, amount)":
        "unknown field '{}' (use target, amount)",
    'target deve ser um mob ou uma tag com #, ex.: "minecraft:zombie" ou "#minecraft:undead"':
        'target must be a mob or a tag with #, e.g. "minecraft:zombie" or "#minecraft:undead"',
    'amount deve ser um número maior que 0 e até 2048':
        'amount must be a number greater than 0, up to 2048',
    'hitboxes deve ser uma lista [[hitboxes]] de 1 a 16 partes, com position e size':
        'hitboxes must be a [[hitboxes]] list of 1 to 16 parts, with position and size',
    'name deve ser texto':
        'name must be text',
    'position obrigatório: [lado, altura, frente], em blocos a partir dos pés (até 32)':
        'position is required: [side, height, front], in blocks from the feet (up to 32)',
    'size obrigatório: o lado da caixa, em blocos (maior que 0, até 8)':
        "size is required: the box's side, in blocks (greater than 0, up to 8)",
    'damage deve ser um número de 0 a 100 (por quanto o dano é multiplicado)':
        'damage must be a number from 0 to 100 (what the damage is multiplied by)',
    'distribution inválido; opções: {}':
        'invalid distribution; options: {}',
    'air_exposure deve ser um número de 0 a 1 (0 = nunca aparece nas cavernas)':
        'air_exposure must be a number from 0 to 1 (0 = never shows in caves)',
    '[armor].model requer uses_geckolib = true no manifest':
        '[armor].model requires uses_geckolib = true in the manifest',
    ":{}() precisa de options em alguma [visual.layers.nome] de behavior/mobs/":
        ":{}() needs options in some [visual.layers.name] of behavior/mobs/",
    "a camada '{}' não tem options em [visual.layers] de nenhum mob (camadas: {})":
        "the layer '{}' has no options in [visual.layers] of any mob (layers: {})",
    'options deve ser { opcao = "assets/textures/...png" }':
        'options must be { option = "assets/textures/...png" }',
    "options.{} deve ser um PNG só":
        "options.{} must be a single PNG",
    "options.{}: nome inválido; use letras minúsculas, números e underscore":
        "options.{}: invalid name; use lowercase letters, numbers and underscores",
    "[visual.layers] só aparece nas aparências de [visual.variants]; declare ao menos uma":
        "[visual.layers] only shows on the looks of [visual.variants]; declare at least one",
    "a camada '{}' não existe; declare [visual.layers.{}]":
        "the layer '{}' does not exist; declare [visual.layers.{}]",
    "glow deve ser true ou false (o PNG da camada fica em cada aparência)":
        "glow must be true or false (the PNG of the layer goes in each look)",
    "layers deve ser { camada = \"assets/textures/...png\" }":
        "layers must be { layer = \"assets/textures/...png\" }",
    "layers é um grupo de tabelas, uma por camada: [visual.layers.nome]":
        "layers is a group of tables, one per layer: [visual.layers.name]",
    "layers.{} deve ser um PNG só":
        "layers.{} must be a single PNG",
    "nome inválido; use letras minúsculas, números e underscore":
        "invalid name; use lowercase letters, numbers and underscores",
    "o mob '{}' usa outro script (a chave script do TOML dele); este não faria nada":
        "the mob '{}' uses another script (the script key in its TOML); this one would do nothing",
    "region deve ser [x, y, largura, altura], nas medidas da textura do modelo":
        "region must be [x, y, width, height], in the texture size of the model",
    "region sai da textura do modelo, que mede {}x{}":
        "region goes outside the texture of the model, which is {}x{}",
    "revert deve ser { to = \"minecraft:dirt\", chance = 3 }: o bloco a que ele volta e 1 chance em quantas, de 1 a 10000, a cada tick aleatório":
        "revert must be { to = \"minecraft:dirt\", chance = 3 }: the block it turns back into and 1 chance in how many, from 1 to 10000, on each random tick",
    "revert já cuida dos ticks aleatórios; tire random_ticks":
        "revert already handles the random ticks; remove random_ticks",
    "script deve apontar para um arquivo existente de behavior/scripts/mobs/, ex.: \"scripts/mobs/dragao.lua\"":
        "script must point to an existing file in behavior/scripts/mobs/, e.g. \"scripts/mobs/dragon.lua\"",
    'count e enchant precisam de item': 'count and enchant need item',
    'item deve ser o id de um item seu ou namespace:caminho': 'item must be the id of one of your items or namespace:path',
    'items obrigatório: de 1 a {} tabelas [[items]]': 'items is required: 1 to {} [[items]] tables',
    'o nome do arquivo é o id do saque: use letras minúsculas, números e underscore': 'the file name is the loot id: use lowercase letters, numbers and underscore',
    'weight deve ser um número só': 'weight must be a single number',
    '{} deve ser um inteiro de {} a {} ou [mínimo, máximo]': '{} must be an integer from {} to {} or [minimum, maximum]',
    'parent dá a volta: uma conquista não pode depender dela mesma': "parent goes in a circle: an advancement can't depend on itself",
    'add_to deve ser uma lista de saques do jogo, como ["minecraft:chests/simple_dungeon"]': 'add_to must be a list of loot tables of the game, like ["minecraft:chests/simple_dungeon"]',
    'chance deve ser um número maior que 0, até 1': 'chance must be a number above 0, up to 1',
    'chance só vale com add_to': 'chance only works with add_to',
    'o nome do arquivo deve ter letras minúsculas, números ou underscore, e não pode ser o de uma profissão do jogo': "the file name must have lowercase letters, numbers or underscore, and can't be the one of a profession of the game",
    'name é obrigatório (o nome da profissão)': 'name is required (the name of the profession)',
    'workstation é obrigatório: um bloco do starmod, ou uma lista deles': 'workstation is required: a block of the starmod, or a list of them',
    'falta a roupa: assets/textures/entity/villager/profession/{}.png': 'the clothes are missing: assets/textures/entity/villager/profession/{}.png',
    'structure é obrigatório: o nome de um molde de behavior/structures/, sem o .nbt': 'structure is required: the name of a template in behavior/structures/, without .nbt',
    'villages é obrigatório: uma lista com {}': 'villages is required: a list with {}',
    'weight deve ser um inteiro de 1 a 150': 'weight must be an integer from 1 to 150',
    "workstation: o bloco '{}' não existe em behavior/blocks/": "workstation: block '{}' doesn't exist in behavior/blocks/",
    'work_sound e requested_items usam ids completos, como minecraft:paper': 'work_sound and requested_items use full ids, like minecraft:paper',
    'um mod aceita até 200 livros': 'a mod accepts up to 200 books',
    'livros declarados, mas nenhum script chama :open_book(); eles não aparecem no jogo': "there are books, but no script calls :open_book(); they won't show up in the game",
    'a profissão não tem nenhuma troca em behavior/trades/': 'the profession has no trades in behavior/trades/',
    "[screen]: o item '{}' não existe": "[screen]: item '{}' doesn't exist",
    'behavior deve estar em mobs/, vanilla/, items/, blocks/, effects/, particles/, damage_types/, func/, forms/, overlays/, hud/, conf/, controls/, recipes/, spawn_rules/, worldgen/, trades/, projectiles/, creative_tabs/, loot/, title/, structures/, books/, advancements/, professions/, village_houses/ ou scripts/{}': 'behavior must be in mobs/, vanilla/, items/, blocks/, effects/, particles/, damage_types/, func/, forms/, overlays/, hud/, conf/, controls/, recipes/, spawn_rules/, worldgen/, trades/, projectiles/, creative_tabs/, loot/, title/, structures/, books/, advancements/, professions/, village_houses/ or scripts/{}',
    '[screen]: {}': '[screen]: {}',
    "'{}' de :{}() precisa ser o nome do livro entre aspas": "'{}' of :{}() must be the name of the book in quotes",
    "livro '{}' não existe em behavior/books/ (livros: {})": "book '{}' doesn't exist in behavior/books/ (books: {})",
    '[buttons] deve ser uma tabela': '[buttons] must be a table',
    '[buttons]: {} é obrigatório: [x, y, largura, altura] no PNG': '[buttons]: {} is required: [x, y, width, height] in the PNG',
    '[when] deve ser uma tabela': '[when] must be a table',
    '[when].joined só aceita true': '[when].joined only accepts true',
    '[when].{} deve ser uma lista com ao menos um id': '[when].{} must be a list with at least one id',
    'a conquista sem parent abre uma aba e precisa de background: um PNG de assets/textures/, sem o .png': 'an advancement without parent opens a tab and needs background: a PNG of assets/textures/, without .png',
    'a tela própria precisa de [[buttons]]': 'a custom screen needs [[buttons]]',
    'a tela própria só tem botões; tire os [[inputs]]': 'a custom screen only has buttons; remove the [[inputs]]',
    'area deve ter quatro números: [x, y, largura, altura]': 'area must have four numbers: [x, y, width, height]',
    'background é só da conquista sem parent': 'background is only for the advancement without parent',
    'declare ao menos um capítulo com [[chapters]]': 'declare at least one chapter with [[chapters]]',
    'deve ser uma tabela': 'must be a table',
    'frame deve ser task, goal ou challenge': 'frame must be task, goal or challenge',
    'items é uma lista de { item = "id", at = [x, y] }': 'items is a list of { item = "id", at = [x, y] }',
    'o nome do arquivo do livro usa letras minúsculas, números e underscore, começa com letra e tem até 32 caracteres': 'the file name of a book uses lowercase letters, numbers and underscore, starts with a letter and has up to 32 characters',
    'page_sound deve ser o id de um som, ex.: "minecraft:item.book.page_turn"': 'page_sound must be the id of a sound, e.g. "minecraft:item.book.page_turn"',
    "parent '{}' não é uma conquista do starmod nem um id completo": "parent '{}' is neither an advancement of the starmod nor a full id",
    'size é obrigatório: [largura, altura] do livro na tela, a partir de 64': 'size is required: [width, height] of the book on the screen, 64 or more',
    'slots é obrigatório: onde ficam os botões, cada um [x, y, largura, altura]': 'slots is required: where the buttons go, each one [x, y, width, height]',
    'texture deve ser um PNG de assets/textures/gui/ que exista': 'texture must be an existing PNG of assets/textures/gui/',
    'title é obrigatório (o título do livro)': 'title is required (the title of the book)',
    'um livro aceita até {} capítulos': 'a book accepts up to {} chapters',
    '{} deve ter {} números': '{} must have {} numbers',
    '{} é obrigatório e deve ser um texto': '{} is required and must be a text',
    "{}: '{}' não existe no starmod": "{}: '{}' doesn't exist in the starmod",
    '{}: use um id seu ou namespace:caminho': '{}: use one of your ids or namespace:path',
    '{}area (no PNG) e at (no livro) são obrigatórios: [x, y, largura, altura]': '{}area (in the PNG) and at (in the book) are required: [x, y, width, height]',
    '{}at = [x, y] é obrigatório, e size vai de 1 a 256': '{}at = [x, y] is required, and size goes from 1 to 256',
    '{}id é obrigatório e não pode repetir: letras minúsculas, números e underscore': "{}id is required and can't repeat: lowercase letters, numbers and underscore",
    '{}item deve ser um id ou uma lista de ids': '{}item must be an id or a list of ids',
    "{}o item '{}' não existe": "{}item '{}' doesn't exist",
    '{}page deve ser uma página do capítulo, de 1 a {}': '{}page must be a page of the chapter, from 1 to {}',
    '{}pages deve ser uma lista de 1 a {} textos': '{}pages must be a list of 1 to {} texts',
    '{}texture deve ser um PNG de assets/textures/gui/ que exista': '{}texture must be an existing PNG of assets/textures/gui/',
    '{}title é obrigatório': '{}title is required',
    '{}{} deve ser uma lista de tabelas': '{}{} must be a list of tables',
    'o nome do arquivo é o id do padrão: use letras minúsculas, números e underscore': 'the file name is the id of the pattern: use lowercase letters, numbers and underscore',
    'name obrigatório: o nome do padrão no tear': 'name is required: the name of the pattern in the loom',
    '{} deve apontar para um PNG existente em assets/textures/': '{} must point to an existing PNG in assets/textures/',
    'connects_to deve ser "self" (só com ele mesmo) ou uma tag de blocos sem #': 'connects_to must be "self" (only with itself) or a block tag without #',
    'connects_to precisa de template = "minecraft:chorus_plant", o bloco que se liga dos seis lados': 'connects_to needs template = "minecraft:chorus_plant", the block that connects on its six sides',
    'connects_to precisa de blockstate, com um desenho para cada lado (north, south, east, west, up, down)': 'connects_to needs a blockstate, with a model for each side (north, south, east, west, up, down)',
    'type obrigatório; use shaped, shapeless, smithing, stonecutting, smelting, blasting, smoking ou campfire': 'type is required; use shaped, shapeless, smithing, stonecutting, smelting, blasting, smoking or campfire',
    'receita do cortador de pedra só usa ingredients, result e count': 'a stonecutting recipe only uses ingredients, result and count',
    'receita do cortador de pedra exige ingredients = "namespace:item" ou "#namespace:tag"': 'a stonecutting recipe needs ingredients = "namespace:item" or "#namespace:tag"',
    'behavior deve estar em mobs/, vanilla/, items/, blocks/, effects/, particles/, damage_types/, func/, forms/, overlays/, hud/, conf/, controls/, recipes/, spawn_rules/, worldgen/, trades/, projectiles/, creative_tabs/, loot/, title/, structures/, books/, advancements/, professions/, village_houses/, banner_patterns/ ou scripts/{}': 'behavior must be in mobs/, vanilla/, items/, blocks/, effects/, particles/, damage_types/, func/, forms/, overlays/, hud/, conf/, controls/, recipes/, spawn_rules/, worldgen/, trades/, projectiles/, creative_tabs/, loot/, title/, structures/, books/, advancements/, professions/, village_houses/, banner_patterns/ or scripts/{}',
    'assets/texts/ só aceita splashes.txt, as frases da tela inicial': 'assets/texts/ only accepts splashes.txt, the phrases of the title screen',
    'text deve ser um texto de até 80 letras': 'text must be a text of up to 80 letters',
    'text_color deve ser uma cor "#RRGGBB"': 'text_color must be a color "#RRGGBB"',
    'sounds com chaves precisa de pelo menos um som próprio; para os sons de outro bloco, use sounds = "minecraft:stone"': 'sounds with keys needs at least one sound of its own; for the sounds of another block, use sounds = "minecraft:stone"',
    'sounds deve ser um id de bloco vanilla minecraft:nome, ou { like = "minecraft:stone", step = "meu_som" }': 'sounds must be a vanilla block id minecraft:name, or { like = "minecraft:stone", step = "my_sound" }',
    'sounds.like deve ser um id de bloco vanilla minecraft:nome': 'sounds.like must be a vanilla block id minecraft:name',
    'sounds.{} deve ser o nome de um som, seu ou minecraft:nome': 'sounds.{} must be the name of a sound, yours or minecraft:name',
    'sounds.{}: o som {} não existe em assets/sounds.json nem em assets/sounds/': 'sounds.{}: the sound {} does not exist in assets/sounds.json or in assets/sounds/',
    "sounds: campo desconhecido '{}'; use like, {}": "sounds: unknown field '{}'; use like, {}",
}
