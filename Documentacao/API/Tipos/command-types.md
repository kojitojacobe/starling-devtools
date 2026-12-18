# Tipos: `command-types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/command/types.rs`

The server's retained callable for an executable command usage. See [`Command::executes`].

```rust
pub type CommandExecutor = dyn Fn(&mut dyn ServerHost, &CommandSource, &CommandInvocation) -> Result<i32, Box<Text>>
    + Send
    + Sync
    + 'static;
```

A server command usage together with its executor. Create it with [`Command::executes`].

```rust
pub struct CommandRegistration {
    command: Command,
    executor: Arc<CommandExecutor>,
}
```

Separate a registration's display descriptor from its process-local executor.

```rust
pub fn split_command_registration(registration: CommandRegistration, ) -> (Command, Arc<CommandExecutor>);
```

The client's retained callable for an executable client command usage.

```rust
pub type ClientCommandExecutor =
    dyn Fn(&mut dyn ClientHost, &CommandInvocation) -> Option<i32> + Send + Sync + 'static;
```

A client command usage together with its executor. Create it with [`Command::executes_client`].

```rust
pub struct ClientCommandRegistration {
    command: Command,
    executor: Arc<ClientCommandExecutor>,
}
```

Separate a client registration's descriptor from its process-local executor.

```rust
pub fn split_client_command_registration(registration: ClientCommandRegistration, ) -> (Command, Arc<ClientCommandExecutor>);
```

A data-only command usage. Attach behavior with [`Command::executes`] when
registering it on the server, or [`Command::executes_client`] when registering
it on the client.

Literal words use lowercase letters, digits, `_` and `-`. Only the first word may
additionally begin with one `/`: register `/set <x:word>` and type `//set stone` in chat.
The command's literals retain `/set`. A slash alone, repeated leading slashes and
slashes in later literal words are refused.

A usage is words followed by arguments `<name:kind>`, with optional arguments
last in brackets `[name:kind]`:
`pay <player:player> <amount:integer>`, `balance [player:player]`,
`eco give <player:player> <amount:integer>`. Kinds: `word`, `string` (one word or one
`"quoted"` / `'quoted'` phrase, Brigadier's `StringArgumentType.string()`; delivered decoded as
`String`, and other arguments may follow it), `text` (the rest of the line, last), `integer`, `integer(min,max)` (Brigadier's
`IntegerArgumentType.integer(min, max)`; either bound may be left empty, `integer(0,)`, and a
value out of range is refused with `argument.integer.low` / `big` before the executor runs),
`long` and `long(min,max)` (`LongArgumentType.longArg(min, max)`, delivered as `Long`, refused
with `argument.long.low` / `big`), `number`, `boolean`, `player`, `players`,
`entity`, `entities`, `item`, `block_pos`, `vec3` (a point, `Vec3Argument.vec3()`; delivered
as `Vec3`), `id` (a free `namespace:path` identifier, delivered as that canonical string),
`mod_id` (a loaded package id, delivered as a string), `resource:<registry>` (an id that
registry holds, delivered as `Id`: `<kind:resource:minecraft:entity_type>`),
`resource_or_tag:<registry>` (vanilla's `ResourceOrTagKeyArgument`: an id or a `#tag` of
that registry, completed by the chat box and delivered as `ResourceOrTag`, unchecked
against the registry: `<biome:resource_or_tag:minecraft:worldgen/biome>`), or a command
argument type a mod registered with `Registrar::register_command_argument`, named by its namespaced id:
`machine use <machine:mymod:machine>`. Usages of one command share their
words; the server merges them into one tree. A public `foo bar` lets everyone traverse
`foo`, but does not by itself make an operator-only `foo` executable. Optional arguments
allow a usage to execute at their preceding prefixes too. If accepted usages execute at
the same node, each later accepted registration overwrites that node's executor (matching
Brigadier's `CommandNode.addChild`) and updates Sunrise's paired execution permission
level for that node.

A usage whose first word is a vanilla command's merges into it, as NeoForge's
`RegisterCommandsEvent` registers into vanilla's dispatcher (`CommandDispatcher.register`,
Brigadier's `CommandNode.addChild`): `time season <name:word>` adds `season` beside vanilla's
`time set`, `add` and `query`, which stay. Vanilla's nodes keep their permission, so the
mod's words under `/time` are reached only by who may use `/time`. A usage that executes at a
vanilla node replaces vanilla's executor there, as the later registration does in
Brigadier. A mod argument cannot share the place of a vanilla node of the same name, and a
mod literal cannot share a vanilla argument's: the usage is left out, with the reason in the
log. Sunrise's own `/modprofile` and `/pregen` are never merged into. The dedicated server's
console runs a few vanilla commands itself before the dispatcher (`kick`, `say` and the
others in its console handling), so a mod word merged under one of those is reached by players
and functions but not from that console.

A `resource:<registry>` or `resource_or_tag:<registry>` usage requires a `namespace:path`
registry name; an invalid name refuses the usage. There is no separate registration budget for registry names.

Side: server. Selector arguments use vanilla's source position, permissions,
cardinality and selection order; `player`/`entity` require one result and
`players`/`entities` require a nonempty result. Unresolvable entity handles are
omitted; lists have no extra cap beyond the wire frame limits.

```rust
pub struct Command {
    /// The usage.
    pub usage: String,
    /// The operator level a player needs to run this usage (0: everyone).
    /// Shared prefixes stay visible when needed to reach a lower-level usage.
    pub level: u8,
}
```

#### Métodos de `Command`

- A usage every player may run.
  ```rust
  pub fn new(usage: &str) -> Self;
  ```
- The same, for operators of `level` and above.
  ```rust
  pub fn op(usage: &str, level: u8) -> Self;
  ```
- Bind this usage to a server executor for `register_commands`.
  ```rust
  pub fn executes(self, executor: impl Fn(&mut dyn ServerHost, &CommandSource, &CommandInvocation, ) -> Result<i32, Box<Text>>+ Send + Sync + 'static, ) -> CommandRegistration;
  ```
- Bind this usage to a client executor for `register_client_commands`.
  ```rust
  pub fn executes_client(self, executor: impl Fn(&mut dyn ClientHost, &CommandInvocation) -> Option<i32>+ Send + Sync + 'static, ) -> ClientCommandRegistration;
  ```
The server role that fired a world lifecycle or server tick phase.

```rust
pub enum Authority {
    /// The server thread of a single-player or LAN world.
    IntegratedServer,
    /// A dedicated server.
    DedicatedServer,
}
```

`PermissionLevel`: how much a player may do, as `op-permission-level` and
the operator list name it.

```rust
pub enum PermissionLevel {
    /// 0: every player.
    All,
    /// 1: moderators.
    Moderators,
    /// 2: game masters.
    Gamemasters,
    /// 3: admins.
    Admins,
    /// 4: owners.
    Owners,
}
```

#### Métodos de `PermissionLevel`

- The level a list entry's number names; out of range keeps to 0 or 4.
  ```rust
  pub fn from_level(level: i32) -> Self;
  ```
- The level as the list stores it, 0 to 4.
  ```rust
  pub fn level(self) -> u8;
  ```