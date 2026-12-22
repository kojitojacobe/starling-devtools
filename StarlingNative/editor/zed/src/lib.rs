//! Liga o Zed ao servidor (editor/servidor), que dá as sugestões e os erros do compilador.
//! O servidor vai dentro da extensão; aqui ele é gravado na pasta de trabalho dela e aberto com o Node.

use std::fs;
use zed_extension_api::{self as zed, serde_json, settings::LspSettings, LanguageServerId, Result, Worktree};

const SERVIDOR: &str = include_str!("../../servidor/saida/servidor.js");
const ARQUIVO: &str = "servidor.js";

struct StarlingNative;

impl zed::Extension for StarlingNative {
    fn new() -> Self {
        StarlingNative
    }

    fn language_server_command(&mut self, _id: &LanguageServerId, _worktree: &Worktree) -> Result<zed::Command> {
        if fs::read_to_string(ARQUIVO).map_or(true, |atual| atual != SERVIDOR) {
            fs::write(ARQUIVO, SERVIDOR).map_err(|e| format!("não deu para gravar o servidor: {e}"))?;
        }
        let pasta = std::env::current_dir().map_err(|e| e.to_string())?;
        Ok(zed::Command {
            command: zed::node_binary_path()?,
            args: vec![pasta.join(ARQUIVO).to_string_lossy().into_owned(), "--stdio".into()],
            env: vec![],
        })
    }

    /// `"lsp": { "starlingnative": { "initialization_options": { "compilador": "/pasta/StarlingNative" } } }`
    fn language_server_initialization_options(
        &mut self,
        id: &LanguageServerId,
        worktree: &Worktree,
    ) -> Result<Option<serde_json::Value>> {
        Ok(LspSettings::for_worktree(id.as_ref(), worktree)?.initialization_options)
    }
}

zed::register_extension!(StarlingNative);
