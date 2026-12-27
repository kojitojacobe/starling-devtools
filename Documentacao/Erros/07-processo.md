# 07 — Erros de processo

Erros de método, que fizeram os erros técnicos durarem mais rodadas.

## 7.1 — Escrever o port sem comparar com um que funciona

- **O que houve:** o Nightmare foi escrito inteiro antes de olhar como o Don't Cry (que já
  funcionava no celular) movia e fazia o mob golpear. A comparação só veio quando o usuário pediu
  "aprenda com outros mods que portamos".
- **Como evitar:** antes de escrever um sistema (IA, golpe, brilho, partícula, pacote de rede),
  abrir o port nosso que já faz isso e seguir o mesmo caminho. Referências testadas:
  - mob, IA e golpe: Don't Cry (`sunmods/dontcry-caves-*`);
  - brilho e partículas próprias: Boiled (`port-boiled/smod/boiled`);
  - modelos e animações: RustGeckoLib (`GeckoLib/`).

## 7.2 — Afirmar a causa antes de confirmar

- **O que houve:** na primeira correção da IA, a troca de modo foi apresentada como *a* causa.
  O print seguinte mostrou um segundo problema (o mob não andava) que não tinha sido investigado.
- **Como evitar:** dizer "uma causa confirmada" e listar o que ainda não foi verificado. Pôr no
  debug o suficiente para confirmar cada hipótese (goals rodando, navegação, animação, perna).

## 7.3 — Chamar de "final" o que não foi testado

- **O que houve:** o Nightmare foi empacotado e marcado como 1.0.0 "versão final" antes de o
  usuário confirmar que atacava e perseguia.
- **Como evitar:** "final" só depois do teste no celular. Até lá: "compila, não testado".

## 7.4 — Casos extremos esquecidos

- **O que houve:** clique repetido (Scorched Guns), troca de mundo e jogador morrendo no meio da
  perseguição (Nightmare) só foram tratados depois do relato ou na revisão.
- **Como evitar:** para cada sistema novo, perguntar:
  - e se o jogador apertar 10 vezes por segundo?
  - e se trocar de item, de mundo ou de dimensão no meio?
  - e se o alvo morrer, sair ou virar criativo/espectador?
  - e se o recurso (textura, animação) ainda não carregou?

## 7.5 — Corrigir movendo, em vez de trocar

- **O que houve:** `do_hurt_target` falhou no `entity_tick_post` e foi movido para o
  `level_tick_post`, falhando de novo.
- **Como evitar:** se a mesma chamada falha, a segunda tentativa usa um método diferente, de
  preferência um já testado.

## 7.6 — Usar função `pub` que o jogo marca como oculta

- **O que houve:** no Utilities 0.9.0, a replantação da enxada combinou os flags de atualização
  com `BlockUpdateFlags::from_bits_retain(3)`. A função é `pub` e compila, mas está marcada
  `#[doc(hidden)]` com o comentário "game-side conversion ..., not part of the mod surface".
  Pego na revisão, antes da entrega.
- **Correção:** `BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS` (o tipo implementa
  `BitOr`; é o que as docs oficiais usam).
- **Como evitar:** ao buscar uma API no código do jogo (lacuna da DevTools), olhar as linhas acima
  da função: `#[doc(hidden)]` ou `// hidden:` = interna, não usar. Os complementos em
  `API/*/…-complemento.md` já marcam essas funções como "Oculta".

## 7.7 — Pacote grande demais para o GitHub compilar

- **O que houve:** o Don't Cry 1.0.0 saiu com 33 MB (24 MB de sons: ambiente estéreo a
  160 kb/s, música a 499 kb/s; 3,3 MB das folhas do vídeo EBS). O GitHub recusou compilar por
  tamanho. O limite do Starling (64 MB de código, 512 MB de conteúdo) não foi o problema.
- **Correção:** `projetos/dontcry/tools/comprimir_sons.py` (libsndfile + libsamplerate do sistema,
  sem instalar nada): Vorbis VBR 0.1 e 22,05 kHz nos arquivos > 256 KB, **mantendo mono/estéreo**
  (mono = posicional). Folhas de vídeo em PNG com paleta de 256 cores (Java `IndexColorModel`).
  Resultado: 16,7 MB, sem mudar duração nem canais (conferido arquivo a arquivo).
- **Como evitar:** antes de entregar, olhar o tamanho do `.smod`. Sons longos já entram
  recomprimidos; a duração de sons usados no código (fitas: 807 t etc.) deve continuar igual.

## 7.8 — Mixin num alvo que o launcher não indexa

**Erro (ParCool 0.8.2/0.8.3):** `E_MIXIN_TARGET_MISSING ... no function '...' in this game
build's function index (functions.json)`. O mod inteiro ficou de fora no celular.

**Causa:** o índice de mixins (`functions.json`) só tem as funções dos crates de jogabilidade
(`sunrise_gameplay_common`, `sunrise_gameplay`, `sunrise_client_gameplay`) e, nos crates de baixo
(`sunrise_client`, `sunrise_core`...), só as marcadas `#[sunrise_mod_api_macros::replaceable]`
(`crates/sunrise-mod-api-gen/src/functions.rs`, `index_of_with_context`). O render de mobs
(`sunrise_client::mobs::render::*`) não está em nenhum dos dois. `cargo check` não pega isso.

**Antes de usar um mixin:** confira se o alvo começa por um desses três crates ou tem
`#[replaceable]` em cima na fonte da base. Se não, não há mixin possível: use um hook ou registre
a lacuna.

## 7.9 — `cargo test` enche o disco

**Erro (StarlingModMenu 1.1.0, 2026-12-06):** `No space left on device` no meio do build; o disco
(49 GB) ficou com 31 MB livres.

**Causa:** `cargo check` reaproveita a pasta de build já aquecida, mas `cargo test` compila o SDK
inteiro de novo no perfil de teste (com cache incremental): centenas de MB por pasta de build.
Antes disso, um `compilar.py --cargo` numa pasta fria (`modding/.target`) tinha sido interrompido
no meio, também ocupando espaço.

**Como evitar:** `df -h /home` antes de compilar. Para conferir um mod use `cargo check` com
`CARGO_INCREMENTAL=0` numa pasta `.target-1205` já aquecida. Testes de lógica pura (zip, PNG,
TOML) rodam com `rustc --test` num arquivo à parte, sem o SDK (ver o teste do StarlingModMenu).

## 7.10 — Crate de fora num mod nativo: o jogo fecha antes da primeira tela

**Erro (Presence Footsteps 0.1.0, 2026-12-06, port feito por outro agente):** compila, mas o jogo
com mods nativos fecha ao abrir; depois de duas vezes o Starling deixa esse jogo de lado ("closed
twice before it showed") e **todos** os mods nativos ficam de fora.

**Causa provável (não confirmada por log):** era o único mod nosso com dependências do crates.io
(`rand = "0.8"`, `serde_json = "1"`). Cada mod nativo é uma `dylib` que leva a sua cópia das
crates de fora (`sunrise-native-build/src/registry_shared.rs`). Todos os mods que funcionam usam
só `sunrise-mod-api`.

**Correção:** 0.1.1 sem dependências de fora: `src/json.rs` (leitor mínimo, conferido contra o
Python nas 4 tabelas) e `src/rng.rs` (xorshift).

**Como evitar:** `[dependencies]` só com `sunrise-mod-api`. Precisou de JSON, PNG, zip ou sorteio:
código próprio (ver `json.rs`/`rng.rs` do Presence Footsteps, `imagem.rs` do StarlingModMenu).
Se o jogo ainda fechar, pedir o aviso exato que o Starling mostra na abertura seguinte.

## 7.11 — Função só do servidor chamada no cliente: o mod não faz nada

**Erro (Presence Footsteps 0.1.1):** carrega, mas nenhum passo toca. Como ele também calava os
`*.step` do jogo, ficava silêncio total.

**Causa:** `EntityRef::on_block` é `Side: server`; no cliente devolve `None` e o
`client_tick_pre` saía logo. (`PlayerRef::on_block` é `Side: both`.) Fora isso, as chaves do
`primitivemap` eram cortadas no primeiro `.`, e a velocidade em blocos/s era comparada com um
limite em blocos/tick.

**Como evitar:** num mod `side = "client"`, conferir o `Side:` de cada função na doc da API antes
de usar. Um `let ... else { return }` no começo de um hook esconde a recusa: em modo de
depuração, avisar no chat qual leitura falhou. E calar um som do jogo só quando o mod tem certeza
de que vai tocar o seu.

## 7.12 — Rastreador que nunca atualiza a última posição: som em rajada

**Erro (Presence Footsteps 0.1.2):** ao pisar, o som de passo repete sem parar e o FPS cai.

**Causa:** `MotionState::update` só gravava `last_pos` no primeiro tick. A "distância andada no
tick" era a distância desde o ponto de nascimento: passado um bloco, todo tick dava um passo, mesmo
parado, e em todos os mobs por perto.

**Como evitar:** todo estado "do tick anterior" (`last_pos`, `last_y`...) é gravado em todo caminho
de saída do update. Teste o rastreador fora do jogo com cenários (andar, parar, pular, cair,
teleporte) antes de entregar. Som disparado por tick precisa de trava: intervalo mínimo por
entidade e teto global por tick.

## `capabilities` no manifesto que não bate com o código

Sintoma (12-11, StarlingBedrockShader): o launcher recusa o `.smod`: "capabilities = [] but
the tool writes ["registries"]; delete the capabilities line".

Causa: o Starling calcula as capabilities a partir do código do mod e compara com a linha do
`sunrise-mod.toml`. Uma lista escrita à mão que não bate, inclusive a vazia, faz o mod ser
recusado.

Regra: não escreva `capabilities` à mão; se o modelo do `novo_smod.py` trouxer a linha e você
mudar o que o mod usa, apague a linha. O `empacotar_smod.py` agora recusa `capabilities = []`.

## Maiúsculas em `assets/` ou `data/`

Sintoma (12-11, StarlingBedrockShader): "is not a plain assets/ or data/ path ... rename it
`.../lang/en_us.lang`". O pack embutido tinha `en_US.lang`.

Regra: depois de `assets/` ou `data/`, cada parte do caminho só pode ter `a-z 0-9 _ . -`.
Arquivos de shaderpack embutidos no mod usam `en_us.lang`/`pt_br.lang` (o leitor de lang do
Starling ignora maiúsculas). O `empacotar_smod.py` agora recusa esses nomes.

## Cópia de scripts sem seguir os `require`

Sintoma (12-24, TaCZ 1.0.0): seis armas (.22 Model 943, HM50B, Kar98k, M95, AWM, SPAS-12) sem animação
e com as duas mãos no mesmo ponto.

Causa: o script Lua delas carrega outros scripts com `require`, e a ferramenta de cópia levava só o
que o display cita. No jogo, a máquina de estados falhava ao abrir e a arma ficava sem animação.

Regra: ao copiar um arquivo que pode carregar outros (Lua com `require`, modelo com `parent`, JSON que
cita JSON), siga as dependências até o fim (`com_dependencias`, em `tacz_copiar.py`), e tenha um
teste que abra TODOS os itens e confira que algo se mexe (`toda_arma_tem_animacao`), não só uma amostra.

## Tela de baú do mod usada para mover itens

Sintoma (12-26, TaCZ 1.1.1): na tela de montar acessórios nenhum item se movia, nem no próprio inventário.

Causa: o menu de `open_chest_menu` é só de exibição; o Starling não move item nenhum nele. A 1.1.1 corrigiu
outro defeito (toques descartados) e foi entregue sem conferir o que o motor faz com o toque.

Regra: para mover itens, use um tipo de menu com `owned_slots` (receita em `Lacunas/README.md`). Antes de
entregar correção de tela, siga o toque no código do motor (`lan_menu_clicked`) até o item mudar de lugar.
Não guarde `container_id` logo após abrir (a abertura pode ser adiada). Em `menu_slot_rules`, o jogador pode
não ser encontrado no toque de quem hospeda o mundo: não recuse tudo nesse caso.
