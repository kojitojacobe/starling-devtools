#version 120

varying vec4 cor;

void main() {
    /* DRAWBUFFERS:0 */
    gl_FragData[0] = cor;
}
