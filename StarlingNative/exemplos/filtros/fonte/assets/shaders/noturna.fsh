#include <cores.glsl>

// Visão do mob "vigia": tons de verde, com linhas que descem.
void main() {
    vec3 c = texture(InSampler, texCoord).rgb;
    float linha = 0.92 + 0.08 * sin((texCoord.y * ScreenSize.y + TIME * 30.0) * 0.8);
    fragColor = vec4(vec3(0.15, 1.0, 0.3) * sqrt(brilhoDe(c)) * linha, 1.0);
}
