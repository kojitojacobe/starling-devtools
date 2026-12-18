# Registro: `crash_sections`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/crash_sections.rs`

A crash report line a mod computes: NeoForge's `ISystemReportExtender`, `ICrashReportHeader`,
or a `registerCrashCallable` supplier with its active check. It is asked in registration order
when a report is built, on the thread that builds it after the panicking thread has unwound,
as vanilla builds a report outside the throw. Read the mod's own state, and keep it cheap.

```rust
pub trait CrashSection: Send + Sync + 'static {
    /// The full text to include in the report, or `None` to omit this entry.
    fn value(&self) -> Option<String>;
}
```

The registration side of [`CrashSection`]: what [`Registrar`] adds them with.

```rust
pub trait CrashSectionsRegistrar {
    /// `registerCrashCallable(label, supplier)`: a system detail, `<mod id>: <label>: <value>`,
    /// run and written after Sunrise's own lines in registration order, even if the crash is
    /// attributed to the registering mod. Continuation lines in multiline labels, values and
    /// errors are prefixed with `\t\t<mod id> | ` so they stay attributed to the registering mod.
    /// A failed entry starts with `~~ERROR~~`
    /// without preventing later entries from running. A panic logs the mod, queues an error toast,
    /// and disables only this registration for the rest of the session.
    fn crash_section(&mut self, label: &str, section: Arc<dyn CrashSection>);
    /// `registerHeader`: an entry under the report's title, `<mod id>: <value>`, with continuation
    /// lines prefixed `\t<mod id> | `, asked as a [`crash_section`](Self::crash_section) is.
    fn crash_header(&mut self, header: Arc<dyn CrashSection>);
}
```

Enabled crash report entries in registration order: the mod's `[mod] id`, label
(`None` for a header), and the callable under the shared retained callback boundary.

```rust
pub fn mod_crash_lines(headers: bool, ) -> impl Iterator<Item =(&'static str, Option<&'static str>, impl FnOnce() -> Result<Option<String>, String>+ Send + 'static, ), >;
```
