#include <cores.glsl>

void main() {
    vec3 c = texture(InSampler, texCoord).rgb;
    fragColor = vec4(c * smoothstep(0.55, 0.9, brilhoDe(c)), 1.0);
}
