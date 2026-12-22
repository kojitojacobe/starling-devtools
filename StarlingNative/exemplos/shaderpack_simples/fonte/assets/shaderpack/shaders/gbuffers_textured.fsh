#version 120

uniform sampler2D texture;

varying vec2 uv;
varying vec4 cor;

void main() {
    /* DRAWBUFFERS:0 */
    gl_FragData[0] = texture2D(texture, uv) * cor;
}
