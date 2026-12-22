#version 120

// Sol, lua e o que tem textura mas não recebe luz.
varying vec2 uv;
varying vec4 cor;

void main() {
    gl_Position = ftransform();
    uv = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    cor = gl_Color;
}
