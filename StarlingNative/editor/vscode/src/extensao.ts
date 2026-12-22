// Liga o VS Code ao servidor (editor/servidor), que dá as sugestões e os erros do compilador.

import * as vscode from "vscode";
import { LanguageClient, TransportKind } from "vscode-languageclient/node";

let cliente: LanguageClient | undefined;

export async function activate(contexto: vscode.ExtensionContext): Promise<void> {
  const iniciar = async () => {
    await cliente?.stop();
    cliente = new LanguageClient("starlingnative", "StarlingNative",
      { module: contexto.asAbsolutePath("saida/servidor.js"), transport: TransportKind.stdio },
      {
        // Só arquivos de starmod: outros projetos em Lua e TOML ficam como estavam.
        documentSelector: [
          { scheme: "file", language: "lua", pattern: "**/behavior/**/*.lua" },
          { scheme: "file", language: "starmod-target" },
          { scheme: "file", language: "toml", pattern: "**/{behavior/**/*,manifest,starconfig}.toml" },
        ],
        initializationOptions: {
          vscode: true,
          compilador: vscode.workspace.getConfiguration("starlingnative").get<string>("compilador") || undefined,
          // Conferir roda o compilador da pasta do projeto: só onde a pessoa disse que confia.
          conferir: vscode.workspace.isTrusted,
        },
      });
    await cliente.start();
  };
  contexto.subscriptions.push(
    vscode.workspace.onDidGrantWorkspaceTrust(iniciar),
    vscode.workspace.onDidChangeConfiguration((e) => e.affectsConfiguration("starlingnative") && iniciar()),
  );
  await iniciar();
}

export const deactivate = () => cliente?.stop();
