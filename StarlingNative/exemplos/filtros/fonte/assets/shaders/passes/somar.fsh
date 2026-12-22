void main() {
    vec3 c = texture(InSampler, texCoord).rgb;
    fragColor = vec4(c + texture(GlowSampler, texCoord).rgb * Strength, 1.0);
}
