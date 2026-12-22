#ifndef CORES_GLSL
#define CORES_GLSL
float brilhoDe(vec3 c) {
    return dot(c, vec3(0.299, 0.587, 0.114));
}
#endif
