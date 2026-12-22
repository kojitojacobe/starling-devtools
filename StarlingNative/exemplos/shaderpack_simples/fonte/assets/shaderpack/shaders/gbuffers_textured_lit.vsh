#version 120

// Terreno, mobs, itens e partículas: quem não tem um programa próprio usa este.
varying vec2 uv;
varying vec2 luz;
varying vec4 cor;
varying float distancia;

void main() {
    vec4 posicao = gl_ModelViewMatrix * gl_Vertex;
    gl_Position = gl_ProjectionMatrix * posicao;
    uv = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    luz = (gl_TextureMatrix[1] * gl_MultiTexCoord1).xy;
    cor = gl_Color;
    distancia = length(posicao.xyz);
}
