# `FluidPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `fluid_rules`

How a mod's world fluid flows at `pos`, starting from what it declared (NeoForge's
`BaseFlowingFluid` and `FluidType` getters: `getTickDelay`, `getDropOff`,
`getSlopeFindDistance`, `canConvertToSource`). `fluid` is the id it was declared with.
Asked for every flow step and every cell a spread looks at: answer fast. Answers take
NeoForge's domain, any `int`, except a negative `drop_off`, which is refused (the
declared value stands) because the level a spread computes must stay within
`FlowingFluid.LEVEL`. Server-side.
Side: server.

```rust
fn fluid_rules(&self, level: &dyn LevelHost, event: &mut FluidRulesEvent<'_>);
```
