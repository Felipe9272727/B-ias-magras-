/* Conta rápida da areia empurrada: mapa de alturas; a mão tira o que ocupa e põe na casa livre mais perto; a areia escorre até o talude.
   Serve para escolher o lugar dos montes antes da simulação com grãos (rola.c). Tudo em milímetros. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define LONGE 98.f
static int perto_livre(int nx, int ny, const float *B, int i, int j, int *oi, int *oj) {
    float m = 1e9f; for (int r = 1; r < 46; r++) { if ((float)(r - 1) * (r - 1) > m) break; for (int e = -r; e <= r; e++) { int q[4][2] = {{i + e, j - r}, {i + e, j + r}, {i - r, j + e}, {i + r, j + e}};
        for (int k = 0; k < 4; k++) { int a = q[k][0], b = q[k][1]; if (a < 0 || b < 0 || a >= nx || b >= ny || B[b * nx + a] < LONGE) continue; float d = (float)(a - i) * (a - i) + (float)(b - j) * (b - j); if (d < m) m = d, *oi = a, *oj = b; } } } return m < 1e8f; }
void envelope(int nx, int ny, float D, float x0, float y0, const float *K, int nk, float alto, float *B) {
    for (int n = 0; n < nx * ny; n++) B[n] = 99.f;
    for (int k = 0; k < nk; k++) { const float *c = K + 8 * k; if (c[6] <= 0) continue; float e[3] = {c[3] - c[0], c[4] - c[1], c[5] - c[2]}, L = sqrtf(e[0] * e[0] + e[1] * e[1] + e[2] * e[2]); int n = (int)(L / 1.2f) + 2;
        for (int s = 0; s < n; s++) { float u = (float)s / (n - 1), px = c[0] + e[0] * u, py = c[1] + e[1] * u, pz = c[2] + e[2] * u, r = c[6] + (c[7] - c[6]) * u; if (pz - r > alto) continue;
            int i0 = (int)((px - r - x0) / D), i1 = (int)((px + r - x0) / D) + 1, j0 = (int)((py - r - y0) / D), j1 = (int)((py + r - y0) / D) + 1;
            for (int j = j0 < 0 ? 0 : j0; j <= j1 && j < ny; j++) for (int i = i0 < 0 ? 0 : i0; i <= i1 && i < nx; i++) { float dx = x0 + i * D - px, dy = y0 + j * D - py, d = r * r - dx * dx - dy * dy; if (d > 0) { float z = pz - sqrtf(d); if (z < B[j * nx + i]) B[j * nx + i] = z; } } } } }
/* nt passos; K = (nt, nk, 8); tan = (ny, nx) talude de cada casa; guarda o mapa nos passos pedidos */
void roda(int nx, int ny, float D, float x0, float y0, float *H, const float *piso, const float *tang, const float *K, int nt, int nk, int voltas, float passa, const int *quando, int nq, float *fotos) {
    int N = nx * ny; float *B = malloc(4 * N), *teto = malloc(4 * N), *poe = malloc(4 * N); static const int dx[4] = {1, 0, 1, 1}, dy[4] = {0, 1, 1, -1};
    for (int t = 0; t < nt; t++) {
        envelope(nx, ny, D, x0, y0, K + (size_t)t * nk * 8, nk, 26.f, B); memset(poe, 0, 4 * N); int algum = 0;
        for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) { int n = j * nx + i; if (B[n] >= H[n]) continue; float e = H[n] - B[n], m = H[n] - piso[n]; if (e > m) e = m; if (e <= 0) continue; int a, b; if (!perto_livre(nx, ny, B, i, j, &a, &b)) continue; H[n] -= e * (1 - passa); poe[b * nx + a] += e * (1 - passa); algum = 1; }
        if (algum) for (int n = 0; n < N; n++) H[n] += poe[n];
        for (int n = 0; n < N; n++) teto[n] = B[n] < LONGE ? (B[n] > H[n] ? B[n] : H[n]) : 1e6f;
        for (int v = 0; v < voltas; v++) { float mud = 0; for (int k = 0; k < 4; k++) { float dist = D * (k > 1 ? 1.41421f : 1.f); for (int j = dy[k] < 0 ? 1 : 0; j < ny - (dy[k] > 0); j++) for (int i = 0; i < nx - dx[k]; i++) {
            int a = j * nx + i, b = (j + dy[k]) * nx + i + dx[k]; float d = H[a] - H[b], tg = .5f * (tang[a] + tang[b]) * dist; if (fabsf(d) <= tg) continue; int de = d > 0 ? a : b, pr = d > 0 ? b : a; float q = (fabsf(d) - tg) * .25f, s = H[de] - piso[de], c = teto[pr] - H[pr]; if (q > s) q = s; if (q > c) q = c; if (q > 0) { H[de] -= q; H[pr] += q; if (q > mud) mud = q; } } } if (mud < .01f) break; }
        for (int q = 0; q < nq; q++) if (quando[q] == t) memcpy(fotos + (size_t)q * N, H, 4 * N);
    }
    free(B); free(teto); free(poe);
}
