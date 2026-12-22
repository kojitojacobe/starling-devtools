# Testes

Testes automáticos, na pasta do StarlingNative:

```sh
python3 -m unittest discover -s testes -v              # segundos: exemplos e mensagens de erro
python3 testes/checar_cargo.py                         # cargo check de verdade no Rust gerado
python3 testes/checar_contratos.py                     # o avaliador dos .target contra o Rust gerado (rustc)
python3 testes/checar_shaders.py                       # os filtros no tradutor de GLSL do Starling (naga)
```

O `checar_cargo.py` usa o código do Starling em `modding/starling/` e a pasta de
build compartilhada da DevTools (a 1ª vez compila o SDK, de 10 a 15 min). Ele
atualiza a data dos arquivos extraídos: o `.smod` grava datas fixas, e sem isso o
cargo reaproveita o resultado de um build anterior e mostra erros/avisos velhos.

Ao mudar o formato, acrescente um caso em `test_compilador.py` (sucesso e erro).
O teste `test_referencia_em_dia` falha se `docs/04-referencia/` não foi regerada
depois de mudar `core/script/api.py` ou `core/func/`.

O `test_extensao.py` faz o mesmo com os dados das extensões de editor: regere com
`python3 ferramentas/gerar_extensao.py`. As sugestões e os erros no editor têm teste
próprio: `npm ci && npm test` em `editor/servidor/`.
