/* Areia seca grão a grão: cada grão cai, encosta, atrita e para. Milímetros e segundos, todo grão com massa 1.
   Uso: rola <entrada.bin> <saida.bin>      compila: gcc -O3 -march=x86-64-v3 -fopenmp rola.c -o rola -lm
   Método: mola e amortecedor em cada contato, com atrito que tem memória (segura a pilha parada). Grão não gira: isso faz o
   papel da quina do grão de verdade. Grão parado dorme e só acorda se um vizinho ou uma pata se mexe.
   Cada grão soma as próprias forças e escreve só em si mesmo: o resultado não depende do número de núcleos. */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define VIZ 30
typedef struct { float x, y, z; } v3;
typedef struct { double x, y, z; } d3;
typedef struct { int n, cx, cy, caps, passos, cada, voltas, dorme, manso; float dt, atrito, mola, perde, freio, acorda, x0, y0, z0, x1, y1, z1, cel, folga; } Cab;

static Cab c; static d3 *X; static v3 *V, *G, *xi, *xe; static float *R, *H, *K, *L; static uint8_t *vivo; static uint16_t *calmo;
static int gx, gy, gz, *ini, *pos, *ordem, *casa, *A, *viz, na; static uint8_t *nv; static uint64_t *toca; static float h;
static inline float ponto(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

static float chao(float x, float y, v3 *n) {                            /* fundo firme: mapa de alturas */
    float u = (x - c.x0) / c.cel, v = (y - c.y0) / c.cel; int i = (int)u, j = (int)v;
    if (i < 0) i = 0; if (j < 0) j = 0; if (i > c.cx - 2) i = c.cx - 2; if (j > c.cy - 2) j = c.cy - 2; u -= i; v -= j;
    float a = H[j * c.cx + i], b = H[j * c.cx + i + 1], d = H[(j + 1) * c.cx + i], e = H[(j + 1) * c.cx + i + 1];
    float dx = ((b - a) * (1 - v) + (e - d) * v) / c.cel, dy = ((d - a) * (1 - u) + (e - b) * u) / c.cel, s = 1 / sqrtf(1 + dx * dx + dy * dy); n->x = -dx * s; n->y = -dy * s; n->z = s;
    return (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + e * u) * v;
}
static int qual(d3 p) {
    int i = (int)((p.x - c.x0) / h), j = (int)((p.y - c.y0) / h), k = (int)((p.z - c.z0) / h);
    i = i < 0 ? 0 : i >= gx ? gx - 1 : i; j = j < 0 ? 0 : j >= gy ? gy - 1 : j; k = k < 0 ? 0 : k >= gz ? gz - 1 : k; return (k * gy + j) * gx + i;
}
static void arruma(void) {                                              /* quem está em cada casa da grade */
    size_t t = (size_t)gx * gy * gz; memset(ini, 0, sizeof(int) * (t + 1));
    #pragma omp parallel for schedule(static)
    for (int i = 0; i < c.n; i++) casa[i] = qual(X[i]);
    for (int i = 0; i < c.n; i++) ini[casa[i] + 1]++;
    for (size_t i = 0; i < t; i++) ini[i + 1] += ini[i];
    memcpy(pos, ini, sizeof(int) * t);
    for (int i = 0; i < c.n; i++) ordem[pos[casa[i]]++] = i;
}
static void vizinhos(int i) {                                           /* refaz a lista de i e leva junto a memória do atrito */
    int velho[VIZ], nvelho = nv[i], m = 0; v3 mem[VIZ]; size_t b = (size_t)i * VIZ; memcpy(velho, viz + b, sizeof(int) * nvelho); memcpy(mem, xi + b, sizeof(v3) * nvelho);
    int w = casa[i], ci = w % gx, cj = w / gx % gy, ck = w / gx / gy; d3 p = X[i];
    for (int z = ck - 1; z <= ck + 1; z++) if (z >= 0 && z < gz) for (int y = cj - 1; y <= cj + 1; y++) if (y >= 0 && y < gy) {
        int l0 = (z * gy + y) * gx + (ci > 0 ? ci - 1 : 0), l1 = (z * gy + y) * gx + (ci < gx - 1 ? ci + 1 : ci);
        for (int q = ini[l0]; q < ini[l1 + 1]; q++) { int j = ordem[q]; if (j == i || m >= VIZ) continue; float dx = p.x - X[j].x, dy = p.y - X[j].y, dz = p.z - X[j].z, r = R[i] + R[j] + c.folga; if (dx * dx + dy * dy + dz * dz >= r * r) continue;
            v3 s = {0, 0, 0}; for (int k = 0; k < nvelho; k++) if (velho[k] == j) { s = mem[k]; break; }
            viz[b + m] = j; xi[b + m++] = s; } }
    nv[i] = m;
}
static inline void contato(v3 *f, v3 n, float fundo, v3 vel, v3 *s, float dt, float solto) {
    float vn = ponto(vel, n), fn = c.mola * fminf(fundo, .16f) - c.perde * vn; if (fn < 0) fn = 0;
    v3 vt = {vel.x - vn * n.x, vel.y - vn * n.y, vel.z - vn * n.z}; s->x += vt.x * dt; s->y += vt.y * dt; s->z += vt.z * dt; float sn = ponto(*s, n); s->x -= sn * n.x; s->y -= sn * n.y; s->z -= sn * n.z;
    float kt = .5f * c.mola, gt = .35f * c.perde; v3 t = {-kt * s->x - gt * vt.x, -kt * s->y - gt * vt.y, -kt * s->z - gt * vt.z}; float l = sqrtf(ponto(t, t)), teto = c.atrito * solto * fn;
    if (l > teto) { float g = l > 1e-9f ? teto / l : 0; t.x *= g; t.y *= g; t.z *= g; s->x = -t.x / kt; s->y = -t.y / kt; s->z = -t.z / kt; }
    f->x += fn * n.x + t.x; f->y += fn * n.y + t.y; f->z += fn * n.z + t.z;
}
/* cápsula k no passo s: ponta a, ponta b, raio em a, raio em b (raio 0 = desligada) */
static inline float *cap(int s, int k) { return K + ((size_t)s * c.caps + k) * 8; }

int main(int ac, char **av) {
    FILE *f = fopen(av[1], "rb"); if (ac < 3 || !f || fread(&c, sizeof c, 1, f) != 1) return 2;
    int n = c.n; size_t nk = (size_t)(c.passos + 1) * c.caps * 8, nh = (size_t)c.cx * c.cy; v3 *lido = malloc(sizeof(v3) * n);
    X = malloc(sizeof(d3) * n); V = calloc(n, sizeof(v3)); G = malloc(sizeof(v3) * n); R = malloc(4 * n); H = malloc(4 * nh); K = malloc(4 * nk + 4); L = malloc(4 * n); xe = calloc(2 * (size_t)n, sizeof(v3)); xi = calloc((size_t)n * VIZ, sizeof(v3)); viz = malloc(4 * (size_t)n * VIZ);
    vivo = malloc(n); calmo = calloc(n, 2); casa = malloc(4 * n); ordem = malloc(4 * n); A = malloc(4 * n); nv = calloc(n, 1); toca = calloc(2 * (size_t)n, 8); if (c.caps > 128) return 4; int *B = malloc(4 * n);
    if (fread(lido, sizeof(v3), n, f) != (size_t)n || fread(R, 4, n, f) != (size_t)n || fread(vivo, 1, n, f) != (size_t)n || fread(H, 4, nh, f) != nh || fread(K, 4, nk, f) != nk || fread(L, 4, n, f) != (size_t)n) return 3;          /* L: quanto cada grão agarra (1 = firme; menos = seco e solto, escorre até ficar manso) */
    fclose(f); float rm = 0; for (int i = 0; i < n; i++) { X[i] = (d3){lido[i].x, lido[i].y, lido[i].z}; if (R[i] > rm) rm = R[i]; }
    h = 2 * rm + c.folga; gx = (int)((c.x1 - c.x0) / h) + 1; gy = (int)((c.y1 - c.y0) / h) + 1; gz = (int)((c.z1 - c.z0) / h) + 1; ini = malloc(sizeof(int) * ((size_t)gx * gy * gz + 1)); pos = malloc(sizeof(int) * ((size_t)gx * gy * gz + 1));
    FILE *o = fopen(av[2], "wb"); d3 *ult = malloc(sizeof(d3) * n); memcpy(ult, X, sizeof(d3) * n); double t0 = omp_get_wtime(); long soma = 0; float dt = c.dt / c.voltas;     /* nos primeiros `manso` passos ninguém corre: desfaz a sobreposição do sorteio sem explodir */
    printf("graos %d grade %dx%dx%d passos %d x %d nucleos %d\n", n, gx, gy, gz, c.passos, c.voltas, omp_get_max_threads()); fflush(stdout);
    for (int s = 0; s < c.passos; s++) {
        float cx[128][6], U[6] = {1e9f, 1e9f, 1e9f, -1e9f, -1e9f, -1e9f}; int nc = 0;             /* a pata que se move acorda quem está perto */
        for (int k = 0; k < c.caps; k++) { float *a = cap(s, k), *b = cap(s + 1, k); if (b[6] <= 0) continue; float m = 0; for (int q = 0; q < 6; q++) m += fabsf(a[q] - b[q]); if (m < 1e-5f && a[6] > 0) continue; float e = fmaxf(b[6], b[7]) + 1.5f * rm + .3f;
            for (int q = 0; q < 3; q++) { cx[nc][q] = fminf(b[q], b[q + 3]) - e; cx[nc][q + 3] = fmaxf(b[q], b[q + 3]) + e; U[q] = fminf(U[q], cx[nc][q]); U[q + 3] = fmaxf(U[q + 3], cx[nc][q + 3]); } nc++; }
        if (nc) {
            #pragma omp parallel for schedule(static)
            for (int i = 0; i < n; i++) if (!vivo[i] && X[i].x > U[0] && X[i].x < U[3] && X[i].y > U[1] && X[i].y < U[4] && X[i].z > U[2] && X[i].z < U[5]) for (int k = 0; k < nc; k++) { float *w = cx[k]; if (X[i].x > w[0] && X[i].x < w[3] && X[i].y > w[1] && X[i].y < w[4] && X[i].z > w[2] && X[i].z < w[5]) { vivo[i] = 1; calmo[i] = 0; break; } }
        }
        na = 0; for (int i = 0; i < n; i++) if (vivo[i]) A[na++] = i; soma += na;
        if (na) {
            arruma();
            #pragma omp parallel for schedule(dynamic, 256)
            for (int a = 0; a < na; a++) { int i = A[a]; vizinhos(i); uint64_t m[2] = {0, 0};      /* que peças podem encostar neste grão durante o passo */
                for (int k = 0; k < c.caps; k++) { float *a0 = cap(s, k), *b0 = cap(s + 1, k); if (b0[6] <= 0) continue; float e = fmaxf(b0[6], b0[7]) + R[i] + 1.1f; int fora = 0;
                    for (int q = 0; q < 3; q++) { float p = q == 0 ? X[i].x : q == 1 ? X[i].y : X[i].z, lo = fminf(b0[q], b0[q + 3]), hi = fmaxf(b0[q], b0[q + 3]); if (a0[6] > 0) { lo = fminf(lo, fminf(a0[q], a0[q + 3])); hi = fmaxf(hi, fmaxf(a0[q], a0[q + 3])); } if (p < lo - e || p > hi + e) { fora = 1; break; } }
                    if (!fora) m[k >> 6] |= 1ull << (k & 63); }
                toca[2 * (size_t)i] = m[0]; toca[2 * (size_t)i + 1] = m[1]; }
            for (int volta = 0; volta < c.voltas; volta++) { float u = (volta + 1.f) / c.voltas;
                #pragma omp parallel for schedule(dynamic, 256)
                for (int a = 0; a < na; a++) { int i = A[a]; size_t b = (size_t)i * VIZ; d3 p = X[i]; v3 v = V[i], fo = {0, 0, -9810};
                    for (int q = 0; q < nv[i]; q++) { int j = viz[b + q]; float dx = p.x - X[j].x, dy = p.y - X[j].y, dz = p.z - X[j].z, r = R[i] + R[j], l2 = dx * dx + dy * dy + dz * dz; if (l2 >= r * r) { xi[b + q] = (v3){0, 0, 0}; continue; }
                        float l = sqrtf(l2); v3 nn = l > 1e-6f ? (v3){dx / l, dy / l, dz / l} : (v3){0, 0, 1}, vr = {v.x - V[j].x, v.y - V[j].y, v.z - V[j].z}; contato(&fo, nn, r - l, vr, &xi[b + q], dt, fminf(L[i], L[j])); }
                    v3 nn; float z = chao(p.x, p.y, &nn), fundo = (z - p.z) * nn.z + R[i]; if (fundo > 0) contato(&fo, nn, fundo, v, &xe[2 * (size_t)i], dt, 1); else xe[2 * (size_t)i] = (v3){0, 0, 0};
                    int tocou = 0;
                    for (int lote = 0; lote < 2; lote++) for (uint64_t resto = toca[2 * (size_t)i + lote]; resto; resto &= resto - 1) { int k = 64 * lote + __builtin_ctzll(resto); float *m1 = cap(s + 1, k), *m0 = cap(s, k); if (m0[6] <= 0) m0 = m1; float w[8]; for (int q = 0; q < 8; q++) w[q] = m0[q] + (m1[q] - m0[q]) * u;
                        v3 e = {w[3] - w[0], w[4] - w[1], w[5] - w[2]}, g = {p.x - w[0], p.y - w[1], p.z - w[2]}; float ee = ponto(e, e), t = ee > 1e-9f ? ponto(g, e) / ee : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
                        v3 d = {g.x - t * e.x, g.y - t * e.y, g.z - t * e.z}; float raio = w[6] + (w[7] - w[6]) * t + R[i], l2 = ponto(d, d); if (l2 >= raio * raio) continue; float l = sqrtf(l2); if (l < 1e-6f) { d = (v3){0, 0, 1}; l = 1; } d.x /= l; d.y /= l; d.z /= l;
                        v3 vr = {v.x - ((m1[0] - m0[0]) * (1 - t) + (m1[3] - m0[3]) * t) / c.dt, v.y - ((m1[1] - m0[1]) * (1 - t) + (m1[4] - m0[4]) * t) / c.dt, v.z - ((m1[2] - m0[2]) * (1 - t) + (m1[5] - m0[5]) * t) / c.dt}; contato(&fo, d, raio - l, vr, &xe[2 * (size_t)i + 1], dt, 1); tocou = 1; }
                    if (!tocou) xe[2 * (size_t)i + 1] = (v3){0, 0, 0};
                    G[i] = fo; }
                #pragma omp parallel for schedule(static)
                for (int a = 0; a < na; a++) { int i = A[a]; v3 v = {V[i].x + G[i].x * dt, V[i].y + G[i].y * dt, V[i].z + G[i].z * dt}; float l = sqrtf(ponto(v, v)), teto = s < c.manso ? 18 : 900; if (l > teto) { float g = teto / l; v.x *= g; v.y *= g; v.z *= g; } V[i] = v;
                    X[i].x += v.x * dt; X[i].y += v.y * dt; X[i].z += v.z * dt; double e = R[i]; X[i].x = fmin(fmax(X[i].x, c.x0 + e), c.x1 - e); X[i].y = fmin(fmax(X[i].y, c.y0 + e), c.y1 - e); }
            }
            #pragma omp parallel for schedule(static)
            for (int a = 0; a < na; a++) { int i = A[a]; float l = sqrtf(ponto(V[i], V[i]));
                if (l < c.freio) { if (++calmo[i] > c.dorme) vivo[i] = 2; } else { calmo[i] = 0; if (l > c.acorda) for (int q = 0; q < nv[i]; q++) { int j = viz[(size_t)i * VIZ + q]; if (!vivo[j]) { calmo[j] = 0; vivo[j] = 3; } } } }
            #pragma omp parallel for schedule(static)
            for (int i = 0; i < n; i++) if (vivo[i] == 2) { vivo[i] = 0; V[i] = (v3){0, 0, 0}; } else if (vivo[i] == 3) vivo[i] = 1;
        }
        if ((s + 1) % c.cada == 0) {                                    /* grava só quem saiu do lugar desde a última vez */
            int q = (s + 1) / c.cada, m = 0; for (int i = 0; i < n; i++) { float dx = X[i].x - ult[i].x, dy = X[i].y - ult[i].y, dz = X[i].z - ult[i].z; if (dx * dx + dy * dy + dz * dz > .0009f) { B[m++] = i; ult[i] = X[i]; } }
            fwrite(&q, 4, 1, o); fwrite(&m, 4, 1, o); fwrite(B, 4, m, o); for (int a = 0; a < m; a++) { v3 p = {X[B[a]].x, X[B[a]].y, X[B[a]].z}; fwrite(&p, sizeof p, 1, o); }
            if (q % 30 == 0) { printf("quadro %d  acordados %d  mexeram %d  %.0f s\n", q, na, m, omp_get_wtime() - t0); fflush(stdout); }
        }
    }
    int fim = -1; fwrite(&fim, 4, 1, o); for (int i = 0; i < n; i++) { v3 p = {X[i].x, X[i].y, X[i].z}; fwrite(&p, sizeof p, 1, o); } fclose(o); printf("FIM %.0f s, media de %ld acordados\n", omp_get_wtime() - t0, soma / c.passos); return 0;
}
