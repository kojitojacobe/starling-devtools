# DevTools — license notice

DevTools
Copyright (C) 2026 Kojito Jacobe
Credits: Kojito Jacobe and Claude (Anthropic).

DevTools is free software: you can redistribute it and/or modify it under the terms of
the GNU General Public License version 3 (GPL-3.0-only), whose full text is in
[LICENSE](LICENSE). It is distributed WITHOUT ANY WARRANTY; see the license for details.

In plain words: you may use, copy, share and change DevTools, but every version you
distribute, changed or not, must stay open under these same terms, with its source code,
and must keep the credits of the original authors.

## Additional terms (GPL-3.0, section 7)

1. **Author attribution (section 7(b)).** Every copy or modified version must keep the
   copyright and credit lines of the original authors: this file, the "Credits" sections of
   `README.md`, `README.pt-BR.md` and `CHANGELOG.md`, and the credit lines inside source
   files. A modified version must say that it was modified and by whom, and must not present
   itself as the original.
2. **Mods you build with DevTools are yours (additional permission).** Files that DevTools
   copies or generates into a mod are not bound by the GPL inside that mod, and the mod may
   use any license its author chooses. This covers, for example, the StarlingNative runtime
   (`StarlingNative/core/script/runtime.rs`, copied as `src/sm_rt.rs`), the Rust code
   StarlingNative generates from starmods, and the templates written by `Tools/novo_smod.py`.
   The permission covers using those files in mods; it does not allow distributing DevTools
   itself, or a changed DevTools, under other terms.

## Parts under other licenses

| Path | License |
| --- | --- |
| `crates/` | PolyForm Shield 1.0.0 with the Sunrise Additional Terms (`crates/starling-12.05/LICENSE`). Required Notice: Copyright The Sunrise contributors (https://github.com/sunrise-org/sunrise) |
| `Documentacao/Basicas/Docs-oficiais/` | Copied from the Starling/Sunrise docs, same license as `crates/` |
| `StarlingNative/Native View/vendor/` | MIT (`vendor/LICENSE-three.txt`): three.js r147 by the three.js authors, copied unchanged |
| `lib/RustGeckoLib/` | MIT (`lib/RustGeckoLib/LICENSE`, `lib/RustGeckoLib/NOTICE.md`); adaptation of GeckoLib by Gecko and the GeckoLib team |
