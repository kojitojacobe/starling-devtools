void main() {
    vec3 agora = texture(InSampler, texCoord).rgb;
    vec3 antes = texture(LastSampler, texCoord).rgb;
    fragColor = vec4(mix(agora, antes, 0.8), 1.0);
}
