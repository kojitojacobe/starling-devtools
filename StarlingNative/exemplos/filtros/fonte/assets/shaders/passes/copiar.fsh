void main() {
    fragColor = vec4(texture(InSampler, texCoord).rgb, 1.0);
}
