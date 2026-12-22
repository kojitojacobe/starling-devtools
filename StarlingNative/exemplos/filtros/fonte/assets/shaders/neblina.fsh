// Neblina: quanto mais longe da câmera, mais a cor FogColorRgb aparece.
void main() {
    vec4 c = texture(InSampler, texCoord);
    float longe = 1.0 - exp(-sceneDistance(texCoord) * Density);
    fragColor = vec4(mix(c.rgb, FogColorRgb, longe * Strength), 1.0);
}
