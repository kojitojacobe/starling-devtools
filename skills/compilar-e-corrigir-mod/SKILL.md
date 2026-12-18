---
name: compilar-e-corrigir-mod
description: "Use para conferir e corrigir um mod nativo do Starling com Tools/compilar.py (checagem rápida e cargo check), ler os códigos de erro e registrar erros novos."
---

# Compilar e corrigir um mod nativo

```bash
python3 -I Tools/compilar.py meu_mod                                  # segundos, sem cargo
python3 -I Tools/compilar.py meu_mod --cargo --sdk <fonte do Starling> # compila de verdade
python3 -I Tools/compilar.py meu_mod --corrigir                       # aplica as correções seguras
```
O `--cargo` usa uma pasta de build compartilhada (`~/.cache/starling-devtools/target`): a 1ª vez
compila o SDK (10 a 15 min), depois leva segundos.

## Códigos da checagem rápida
`P` pacote · `S` sintaxe · `H` hooks · `R` Parts · `I` imports · `A` métodos de host/handle ·
`E` campos de evento · `J` restos de Java · `G001/G002` estado global sem limpeza no `server_stopped`.
Cada erro sai como `arquivo:linha:coluna: erro[CÓDIGO]: ...` com uma dica.

## Como corrigir
1. Corrija na ordem em que aparecem: um erro de import ou de sintaxe gera vários outros.
2. Erro de método ou campo: confirme o nome certo com `Tools/buscar_api.py` (não adivinhe).
3. A checagem rápida é por texto: tipos, empréstimos e genéricos só o `--cargo` vê. Termine sempre
   com `--cargo` limpo (0 erros, 0 avisos).
4. Erro do rustc sem dica: `rustc --explain <CÓDIGO>`.

## Erro novo
Erro que custou uma rodada de teste vai para `Documentacao/Erros/<assunto>.md` com **sintoma**,
**causa**, **correção** e **como evitar**, e, se der para pegar automaticamente, vira checagem no
`Tools/compilar.py`.
