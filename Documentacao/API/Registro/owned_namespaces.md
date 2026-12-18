# Registro: `owned_namespaces`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/owned_namespaces.rs`

#### Métodos de `NamespaceAuthority`

- Build the indexed authority table once from a package inventory snapshot.
  ```rust
  pub fn from_packages(packages: &[crate::PackageInfo]) -> Self;
  ```
- Whether `owner` has authority over `namespace`, in O(1) without scanning packages.
  ```rust
  pub fn owns(&self, owner: &str, namespace: &str) -> bool;
  ```
- Every namespace `owner` has authority over (its own ID first, then owned/served namespaces).
  ```rust
  pub fn namespaces_for<'a>(&'a self, owner: &'a str) -> impl Iterator<Item =&'a str>+ 'a;
  ```
The package inventory carries the same namespace set as content files and
the package loader's collision fence. A package always owns its own ID;
a code mod also serves the file namespaces delegated to it by `served_by`.

```rust
pub fn owns_namespace(owner: &str, namespace: &str) -> bool;
```

`name` with its namespace: a bare name is in mod `owner`'s own, for a declared id and
for the block and item references a declaration names (`block_item`, `pick_item`,
`wall_block`, `base_block`, `crafting_remainder`, `Item::block`) alike.

```rust
pub fn qualified(owner: &str, name: &str) -> String;
```

Qualify a bare declaration name with the mod ID and validate the resulting identifier.

```rust
pub fn declaration_id(owner: &str, name: &str) -> Result<String, String>;
```
