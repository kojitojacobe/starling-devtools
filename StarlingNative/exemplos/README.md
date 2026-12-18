# Exemplos de starmod

Cada pasta é um starmod de exemplo:

```text
<nome>/
├── fonte/          # o que você edita: manifest.toml, behavior/, assets/
├── <nome>.star     # a fonte empacotada (entrada do compilador)
└── <nome>.smod     # o resultado, pronto para o Starling
```

Depois de mudar uma fonte, refaça o `.star` e o `.smod` (na pasta do StarlingNative):

```sh
python3 exemplos/empacotar.py               # todos
python3 exemplos/empacotar.py mob_zumbi     # só um
```

Os testes (`testes/`) compilam todos os `.star` daqui; um exemplo novo entra na
lista `EXEMPLOS` de `testes/test_compilador.py`.
