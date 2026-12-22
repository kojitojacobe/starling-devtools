void main() {
    vec2 passo = Direction / InSize;
    vec3 soma = texture(InSampler, texCoord).rgb * 0.227;
    soma += texture(InSampler, texCoord + passo * 1.385).rgb * 0.316;
    soma += texture(InSampler, texCoord - passo * 1.385).rgb * 0.316;
    soma += texture(InSampler, texCoord + passo * 3.231).rgb * 0.070;
    soma += texture(InSampler, texCoord - passo * 3.231).rgb * 0.070;
    fragColor = vec4(soma, 1.0);
}
