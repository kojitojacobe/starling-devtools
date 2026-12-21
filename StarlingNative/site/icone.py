# Ícone do site em pixel art (16x16): um estorninho (starling) com pintas claras.
# Para mudar: edite ARTE (um caractere = um pixel; cores em COR) e rode
#   python3 icone.py src/assets/logo.svg && cp src/assets/logo.svg public/favicon.svg
import sys
ARTE = [
 "................",
 "................",
 "..+.......##....",
 ".+++.....####...",
 "..+......#o##>>.",
 "........#####...",
 ".......###*##...",
 ".....####*##*#..",
 "...####*###*##..",
 "..###*###*###...",
 ".###..#######...",
 ".#.....#####....",
 "........|..|....",
 ".....========...",
 "................",
 "................",
]
COR = {"#": "#17132b", "*": "#b9adf5", "o": "#ffffff", ">": "#f6c945", "+": "#ffffff", "|": "#f6c945", "=": "#2b2550"}
def svg():
    px = []
    for y, linha in enumerate(ARTE):
        assert len(linha) == 16, (y, len(linha))
        for x, c in enumerate(linha):
            if c in COR:
                px.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{COR[c]}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
            'shape-rendering="crispEdges" role="img" aria-label="StarlingNative">'
            '<defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#6a4be0"/><stop offset="1" stop-color="#4f60e6"/></linearGradient></defs>'
            '<rect width="16" height="16" rx="3.5" fill="url(#f)" shape-rendering="geometricPrecision"/>'
            + "".join(px) + "</svg>\n")
open(sys.argv[1], "w").write(svg())
