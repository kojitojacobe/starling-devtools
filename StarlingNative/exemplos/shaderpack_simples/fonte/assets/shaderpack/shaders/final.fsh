#version 120

#define SATURATION 1.25 // [0.00 0.50 0.75 1.00 1.25 1.50]
#define CONTRAST 1.10 // [0.90 1.00 1.10 1.20]
#define VIGNETTE

uniform sampler2D colortex0;
varying vec2 uv;

void main() {
    vec3 c = texture2D(colortex0, uv).rgb;
    c = mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, SATURATION);
    c = (c - 0.5) * CONTRAST + 0.5;
#ifdef VIGNETTE
    vec2 d = uv - 0.5;
    c *= 1.0 - dot(d, d) * 0.7;
#endif
    gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
