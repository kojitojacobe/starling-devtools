# API do Starling (extraída do código do jogo)

> Dúvida sobre uma assinatura ou se algo existe? A palavra final é o crate:
> `DevTools/crates/starling-12.05/` (busca: `python3 -I DevTools/Tools/buscar_api.py <nome>`).

Starling **preview-2026.12.05** (`sunrise = 7a34d592…`, `game = 26.3`, `api = 0.2`).

Nada aqui foi escrito à mão: cada entrada é o **comentário oficial** e a **assinatura exata** tirados do
código-fonte do jogo e do código que o SDK gera na compilação (`mod_api_generated*.rs`). Os corpos
das funções foram removidos para caber. Os comentários estão em inglês, como no original.

| Pasta | O que tem | Arquivos | Tamanho |
|---|---|---|---|
| [`Hooks/`](Hooks/) | Momentos do jogo que o mod escuta (métodos de `Hooks`), por tema, com os campos do evento. | 11 | 672 KiB |
| [`Handles/`](Handles/) | Métodos dos objetos do jogo: `EntityRef`, `LivingRef`, `MobRef`, `PlayerRef`, `LevelRef`, `ItemEntityRef`... | 50 | 564 KiB |
| [`Host/`](Host/) | Métodos chamados direto no host (`host.player(...)`, `host.commands().run_command(...)`, `host.levels()`...). | 3 | 243 KiB |
| [`Parts/`](Parts/) | Comportamento por tipo de objeto registrado pelo mod: `ItemPart`, `BlockPart`, `BlockEntityPart`, `EntityPart`, `MenuPart`, `FluidPart`, `MobEffectPart`. | 8 | 220 KiB |
| [`Registro/`](Registro/) | Registro no hook `register` (`&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas e mais. | 46 | 145 KiB |
| [`Tipos/`](Tipos/) | Tipos centrais: `Text`, `Command`/`CommandSource`/`CommandInvocation`, `ItemStack`, tipos de entidade e de mundo, `Flow`, `HostSide`; tipos do cliente (`HandRender`, `HandDrawContext`, `Hand`…). | 9 | 226 KiB |
| [`Conteudo/`](Conteudo/) | Conteúdo por dados (`data/<id>/sunrise/*.json`): formato exato de bloco, item, aba, efeito, menu e fluido, e as regras de recusa (uma recusa derruba todo o conteúdo e só aparece no log). | 3 | 30 KiB |
| [`nomes-exportados.md`](nomes-exportados.md) | Todo nome importável de `mod_api` (3 mil+) | 1 | 68 KiB |
| [`indice-api.json`](indice-api.json) | Índice de máquina de TODA a API pública (3,7 mil funções, 1,2 mil structs), inclusive o que os `.md` não detalham. Usado pelo `Tools/compilar.py`; procure um nome nele para saber em que tipo e arquivo mora | 1 | 355 KiB |
| `*/…-complemento.md` | **Lacunas**: APIs que faltavam aqui, buscadas no código do jogo (uso + referência extraída). Não são regeradas. Índice: [`../Lacunas/README.md`](../Lacunas/README.md) | 6 | — |
| [`NeoForge-para-Starling.md`](NeoForge-para-Starling.md) | Evento/método NeoForge → hook ou Part do Starling, com nível de confiança | 1 | 74 KiB |

Total: cerca de 2056 KiB. Nenhum arquivo passa de ~100 KiB, para caber no contexto de um chatBot.
Cada pasta tem um `.skill` (texto) que diz a uma IA quando e como usar aquela pasta.

> Num starmod não se escreve hook: o que o StarlingNative já liga a cada um está em
> [`hooks-do-starling.md`](../../StarlingNative/docs/04-referencia/hooks-do-starling.md), e os métodos, eventos e
> gatilhos estão em [`StarlingNative/docs/04-referencia/`](../../StarlingNative/docs/04-referencia/README.md).

## Como procurar

```bash
grep -rn '### `entity_tick_pre`' Documentacao/API/Hooks/     # um hook
grep -rn '### `hurt`' Documentacao/API/Handles/              # um método
grep -rln 'teleport' Documentacao/API/                       # por palavra
```

Regras:
- NUNCA invente nome de hook, método, campo ou tipo. Procure nestes arquivos, nos `*-complemento.md` (lacunas já achadas) e em `nomes-exportados.md`/`indice-api.json`. Se ainda faltar, procure no código do Starling (`crates/sunrise-mod-vocab/src/`), confira que não é `#[doc(hidden)]` e registre a lacuna em `Documentacao/Lacunas/README.md`.
- Importe só de `mod_api` (`use mod_api::{...}`).
- Leia a linha `Side:` do comentário: `server` exige `&mut dyn ServerHost`; `client`, `ClientHost`; `both`, os dois.
- `None`/`false` costuma significar handle velho (objeto sumiu), lado errado ou valor recusado: trate sempre.
- Antes de entregar: `python3 -I DevTools/Tools/compilar.py <mod>` (checagem rápida; `--cargo` compila de verdade) e o checklist de `Documentacao/Erros/README.md`.

## Regerar (nova versão do Starling)

`Tools/gerar_api_docs.py` refaz esta pasta a partir do código-fonte e do `OUT_DIR` do build de
`sunrise-mod-vocab` (criado ao compilar um mod nativo contra o SDK). Ver o cabeçalho do script.
