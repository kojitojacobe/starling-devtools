#version 120

// Céu e linhas: só cor, sem textura.
varying vec4 cor;

void main() {
    gl_Position = ftransform();
    cor = gl_Color;
}
