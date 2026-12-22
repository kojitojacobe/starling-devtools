#version 120

uniform sampler2D texture;
uniform sampler2D lightmap;
uniform vec4 entityColor;
uniform vec3 fogColor;
uniform float far;

varying vec2 uv;
varying vec2 luz;
varying vec4 cor;
varying float distancia;

void main() {
    vec4 c = texture2D(texture, uv) * cor;
    if (c.a < 0.1) discard;
    c.rgb = mix(c.rgb, entityColor.rgb, entityColor.a);
    c.rgb *= texture2D(lightmap, luz).rgb;
    c.rgb = mix(c.rgb, fogColor, smoothstep(far * 0.75, far, distancia));
    /* DRAWBUFFERS:0 */
    gl_FragData[0] = c;
}
