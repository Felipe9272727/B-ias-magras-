"""Simula a areia em volta do buraco na cena A, até 19 s, e guarda num arquivo que o render só lê.
Roda com o python comum (numpy + gcc). Uso: buraco.py <pasta de saída> [tempo final] [grão médio em mm] [nome do ensaio] [arquivo do andar]
Com o arquivo do andar, as oito patas de verdade também mexem a areia, desde que a primeira chega perto do buraco."""
import hashlib, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, graos, rola, puxa
from chao import suave
exec(os.environ.get('TROCA', ''))          # para ensaiar outras medidas: TROCA="chao.BOCA = .030; puxa.PUXA[1]['z'] = -.005"

saida = sys.argv[1]; fim = float(sys.argv[2]) if len(sys.argv) > 2 else 19.; meio = float(sys.argv[3]) / 1000 if len(sys.argv) > 3 else .00056; T0, QPS, ASSENTA = puxa.MARCOS['trouxa_encosta'] - .5, 60, .45; nome = sys.argv[4] if len(sys.argv) > 4 else 'teste'
CAIXA = [-.122, -.090, -.034, .116, .094, .032]; BORDA = .006; andar = np.load(sys.argv[5]) if len(sys.argv) > 5 else None
if andar is not None: puxa.usa_andar(andar, maos='MAOS' in os.environ)
if andar is not None and 'ponta' in andar:          # o arquivo pode trazer só as pinças
    P = np.asarray(andar['ponta'], float); pousos = np.array([p[:2] for p in chao.pisadas_do_andar(andar) if p[2] < fim])
    for _ in range(3):                      # a beira da caixa não pode cortar uma pegada ao meio: quem está a menos de 11 mm dela entra
        for x, y in pousos:
            if CAIXA[0] - .011 < x < CAIXA[3] + .011 and CAIXA[1] - .011 < y < CAIXA[4] + .011: CAIXA[0], CAIXA[3], CAIXA[1], CAIXA[4] = min(CAIXA[0], x - .011), max(CAIXA[3], x + .011), min(CAIXA[1], y - .011), max(CAIXA[4], y + .011)
    CAIXA = [round(v * 500) / 500 for v in CAIXA]; perto = ((P[..., 0] > CAIXA[0]) & (P[..., 0] < CAIXA[3]) & (P[..., 1] > CAIXA[1]) & (P[..., 1] < CAIXA[4]) & (P[..., 2] < .010)).any(1); T0 = min(T0, round(max(np.argmax(perto) / float(andar['qps']) - .1, 0) * 15) / 15)
if 'COMO' in os.environ: _c = np.load(os.environ['COMO'], allow_pickle=False); CAIXA, T0 = [float(v) for v in _c['caixa']], float(_c['t0'])          # mesma caixa e mesmo começo de outra areia, para costurar (costura.py)
print('CAIXA', CAIXA, 'T0', round(T0, 3), flush=True)


def topo(x, y): return chao.altura(x, y, 0., parada=True)


def fundo(x, y):
    """areia firme: 4,5 mm abaixo da superfície, mais fundo onde a pinça cava e por baixo do monte; sobe na borda da caixa"""
    r = np.hypot(x, y); sem_monte = topo(x, y) - chao.monte(x, y); borda = np.min([x - CAIXA[0], CAIXA[3] - x, y - CAIXA[1], CAIXA[4] - y], axis=0)
    cava = .0045 + .0035 * suave(.078 - r, 0, .02) * suave(r, .020, .034); return sem_monte - cava * suave(borda, 0, BORDA) - .0012


t = time.time(); P, R = rola.pilha(CAIXA, topo, fundo, meio, .25, .00034, .00100); ok = (P[:, 0] > CAIXA[0] + .0006) & (P[:, 0] < CAIXA[3] - .0006) & (P[:, 1] > CAIXA[1] + .0006) & (P[:, 1] < CAIXA[4] - .0006); P, R = P[ok], R[ok]; R = R * np.exp(.13 * graos.mancha(P[:, 0], P[:, 1])); print('GRAOS', len(P), round(time.time() - t, 1), 's', flush=True)
if 'IDS' in os.environ:          # só descobre o número de cada grão numa areia guardada antes de `quais` existir, e sai
    _a = np.load(os.environ['IDS'], allow_pickle=False); R4 = R.astype(np.float32); k, q = 0, np.zeros(len(_a['raio']), np.int32); ordem = np.argsort(R4, kind='stable'); S4 = R4[ordem]
    for n_, (i, j) in enumerate(zip(np.searchsorted(S4, _a['raio'], 'left'), np.searchsorted(S4, _a['raio'], 'right'))):
        m = ordem[i:j]; m = m[m >= k]; assert len(m), f'grão {n_} sem par'; q[n_] = m[0]; k = m[0] + 1
    longe = np.hypot(*(P[q, :2] - _a['inicio'][:, :2]).T); print('IDS', len(q), 'grãos; andou ao assentar, mm: mediana', round(float(np.median(longe)) * 1e3, 2), 'p99,9', round(float(np.percentile(longe, 99.9)) * 1e3, 2), flush=True); np.savez_compressed(f'{saida}/{os.path.basename(os.environ["IDS"])}', **{x: _a[x] for x in _a.files}, quais=q); sys.exit()
solto = 1 - (1 - puxa.SOLTO) * suave(P[:, 2] - (topo(P[:, 0], P[:, 1]) - chao.monte(P[:, 0], P[:, 1])), -.0010, .0010) * (chao.monte(P[:, 0], P[:, 1]) > .0005)
if puxa.SULCO < 1:                           # a areia por onde a pinça passa fica revirada, menos na parede da cova, que tem de ficar em pé até ser coberta
    x, y = P[:, 0], P[:, 1]; solto = np.minimum(solto, 1 - (1 - puxa.SULCO) * suave(.027 - puxa.rastro(x, y) * (1 + .15 * chao.ruido(x, y, .015, 61)), 0, .008) * suave(np.hypot(x, y), .034, .042) * suave(P[:, 2] - (topo(x, y) - chao.monte(x, y)), -.0080, -.0060))
print('SOLTOS', int((solto < .99).sum()), flush=True)          # a areia cavada é solta: escorre até ficar mansa
prog = rola.compila(); op = dict(prog=prog, solto=solto, **eval('dict(%s)' % os.environ.get('MUDA', '')))
_, P = rola.roda(P, R, np.ones(len(P), 'u1'), fundo, CAIXA, ASSENTA, QPS, None, manso=220, **op); print('ASSENTOU', round(time.time() - t, 1), 's', flush=True)
umido0 = np.maximum(chao.umido(P[:, 0], P[:, 1]), .55 * suave(topo(P[:, 0], P[:, 1]) - P[:, 2], .0012, .0036))
ev, final = rola.roda(P, R, np.zeros(len(P), 'u1'), fundo, CAIXA, fim - T0, QPS, lambda s: puxa.capsulas(T0 + s), **op); print('RODOU', round(time.time() - t, 1), 's; quadros', len(ev), flush=True)

# mapa de alturas a cada 1/15 s, em casas de 1 mm
CEL = .001; nx, ny = int(round((CAIXA[3] - CAIXA[0]) / CEL)), int(round((CAIXA[4] - CAIXA[1]) / CEL))
def mapa(Q):
    i = np.clip(((Q[:, 0] - CAIXA[0]) / CEL).astype(int), 0, nx - 1); j = np.clip(((Q[:, 1] - CAIXA[1]) / CEL).astype(int), 0, ny - 1); H = np.full(ny * nx, -1.); np.maximum.at(H, j * nx + i, Q[:, 2] + .5 * R); H = H.reshape(ny, nx)
    for _ in range(4): v = np.pad(H, 1, 'edge'); H = np.where(H < -.5, np.max([v[:-2, 1:-1], v[2:, 1:-1], v[1:-1, :-2], v[1:-1, 2:]], 0), H)
    for _ in range(2): v = np.pad(H, 1, 'edge'); H = (v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:] + 2 * H) / 6
    return H
# quem aparece alguma vez: perto da superfície na hora em que ela foi olhada, ou que se mexeu
Q = P.copy(); H = [mapa(Q)]; visto = np.zeros(len(P), bool); mexeu = np.zeros(len(P), bool)
def olha():
    i = np.clip(((Q[:, 0] - CAIXA[0]) / CEL).astype(int), 0, nx - 1); j = np.clip(((Q[:, 1] - CAIXA[1]) / CEL).astype(int), 0, ny - 1); visto[Q[:, 2] > H[-1][j, i] - .0017] = True
olha()
for q, i, p in ev:
    Q[i] = p; mexeu[i] = True
    if q % 4 == 0: H.append(mapa(Q)); olha()
novo = np.cumsum(visto) - 1; quadro, quem, onde = [], [], []
for q, i, p in ev:
    k = visto[i]; quadro.append(int(k.sum())); quem.append(novo[i[k]].astype(np.int32)); onde.append(p[k])
quem, onde = np.concatenate(quem), np.concatenate(onde); base = np.array(CAIXA[:3]); passo = 2e-6                      # 2 micrômetros por unidade
marca = hashlib.md5(repr((puxa.puxadas(), puxa.APERTO, puxa.CEDE, puxa.SOLTO, puxa.SULCO, puxa.ROLA, puxa.GIRA_PA, puxa.FUNDO_NA_ENTRADA, puxa.SOBE, puxa.AFUNDA, puxa.ASSENTA, chao.MONTES, chao.TOPO, chao.LEQUE, chao.FUNDO, chao.BOCA, chao.ATRAS, CAIXA, T0, meio, hashlib.md5(andar['mundo'].tobytes()).hexdigest() if andar is not None else None)).encode()).hexdigest()[:8]
H = np.array(H); D = (H - H[:1])[:, :ny // 2 * 2, :nx // 2 * 2]; D = D.reshape(len(D), ny // 2, 2, nx // 2, 2).mean((2, 4)); D = np.round(np.where(np.abs(D) < 6e-5, 0, D) / 2e-5).astype(np.int16); muda = np.diff(D, axis=0, prepend=0 * D[:1]).astype(np.int16)          # só o que mudou, em casas de 2 mm e degraus de 0,02 mm
casas = np.round((onde - base) / passo); teto = np.ceil((np.array(CAIXA[3:]) + .01 - base) / passo); fora = ((casas < 0) | (casas > teto)).any(1)          # o teto é a caixa de verdade: com um teto fixo de 26 cm, os grãos além de x = 14 cm iam todos para a mesma linha e faziam uma paredinha
print('GRÃOS FORA DA CAIXA', int(fora.sum()), 'de', len(casas), 'lances;', len(np.unique(quem[fora])), 'grãos', flush=True); casas = casas.clip(0, teto).astype(np.uint32)
np.savez_compressed(f'{saida}/chao_reacao_{nome}.npz', marca=marca, caixa=np.array(CAIXA), t0=T0, qps=QPS, quais=np.flatnonzero(visto).astype(np.int32), raio=R[visto].astype(np.float32), umido=umido0[visto].astype(np.float32), inicio=P[visto].astype(np.float32), conta=np.array(quadro, np.int32), quem=quem, onde=casas, passo=passo, mapa_cel=2 * CEL, mapa_qps=QPS / 4, patas=andar is not None, muda=muda)
np.savez_compressed(f'{saida}/reacao_altura.npz', marca=marca, caixa=np.array(CAIXA), t0=T0, mapa_cel=2 * CEL, mapa_qps=QPS / 4, patas=andar is not None, muda=muda)
print('GUARDOU', int(visto.sum()), 'de', len(P), 'grãos;', len(quem), 'mudanças;', int(mexeu.sum()), 'mexeram;', [f'{f} {os.path.getsize(saida + "/" + f) / 1e6:.1f} MB' for f in sorted(os.listdir(saida)) if f.endswith('npz')], round(time.time() - t, 1), 's', flush=True)

# folha: vista de cima e de perfil, sem Blender
from PIL import Image, ImageDraw
def cima(H, L=(-.80, -.45, .40)):
    gy, gx = np.gradient(H, CEL); L = np.array(L) / np.linalg.norm(L); q = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); return np.clip((-gx * L[0] - gy * L[1] + L[2]) * q, 0, 1)
M = puxa.MARCOS; p1 = M['puxadas'][0]; gestos = [*M['puxadas'], *M['alisa']]; no = lambda q, f: q[1] + f * (q[2] - q[1]); quando = [T0, *[no(q, f) for q in M['puxadas'] for f in (.42, .58, .74, .86, 1.)][:15], *[q[2] for q in M['alisa']], fim]; quando = [s for s in quando if s <= fim]
F = Image.new('L', (4 * 470, 5 * 480), 20); D = ImageDraw.Draw(F)
for k, s in enumerate(quando):
    i = min(max(int(round((s - T0) * QPS / 4)), 0), len(H) - 1); im = Image.fromarray((cima(H[i])[::-1] ** .7 * 255).astype('uint8')).resize((460, 371), Image.BICUBIC); F.paste(im, ((k % 4) * 470 + 5, (k // 4) * 480 + 5)); j = int((0 - CAIXA[1]) / CEL); c = H[i][j]; x0, y0 = (k % 4) * 470 + 5, (k // 4) * 480 + 425
    D.line([(x0 + 460 * a / nx, y0 - c[a] * 2000) for a in range(nx)], fill=255); D.line([(x0, y0), (x0 + 460, y0)], fill=90); D.text((x0 + 4, y0 + 30), f'{s:.2f} s   corte em y=0', fill=255)
F.save(f'{saida}/buraco.jpg', quality=90); z = H[-1]; X, Y = np.meshgrid(CAIXA[0] + (np.arange(nx) + .5) * CEL, CAIXA[1] + (np.arange(ny) + .5) * CEL); m = np.hypot(X, Y) < .065; print('FINAL em 6,5 cm: media', round(z[m].mean() * 1000, 2), 'desvio', round(z[m].std() * 1000, 2), 'min', round(z[m].min() * 1000, 1), 'max', round(z[m].max() * 1000, 1), 'mm; falta no buraco', round(float(-z[np.hypot(X, Y) < .032].sum() * CEL ** 2 * 1e6), 1), 'cm3')
X, Y = np.meshgrid(CAIXA[0] + (np.arange(nx) + .5) * CEL, CAIXA[1] + (np.arange(ny) + .5) * CEL); cova = np.hypot(X, Y) < .034; em = lambda s: H[min(max(int(round((s - T0) * QPS / 4)), 0), len(H) - 1)][cova]; vazio = float(-em(T0).sum())
for rotulo, s in [('antes', p1[1])] + [(q[0] + ' puxa', q[2] + .1) for q in M['puxadas']] + [(q[0] + ' alisa', q[2] + .1) for q in M['alisa']]:
    if s <= fim: print('VOLUME depois de', rotulo, round(s, 2), 's: entrou', round(float((em(s) - em(T0)).sum()), 1), 'cm3 de', round(vazio, 1), '; centro', round(float(np.median(em(s)[np.hypot(X, Y)[cova] < .008])) * 1000, 1), 'mm', flush=True)
# a areia continua caindo depois que a pinça sai? grãos que ainda descem, a cada décimo de segundo
Q = P.copy(); cai = {}
for q, i, p in ev: cai[q] = int((Q[i][:, 2] - p[:, 2] > .0004).sum()); Q[i] = p
for q in M['puxadas']:
    if q[2] + .5 < fim: print('AVALANCHE depois de', q[0], [max(cai.get(int((q[2] - T0 + .1 * k) * QPS) + e, 0) for e in range(6)) for k in range(-2, 6)], 'grãos descendo de -0,2 a +0,5 s', flush=True)

# o que o público tem de ver: o monte na frente da pinça e a trouxa sumindo por um lado de cada vez
import trouxa
Hm = lambda s: H[min(max(int(round((s - T0) * QPS / 4)), 0), len(H) - 1)]; C, rb = trouxa.bolas(); D0 = puxa.provisao(puxa.MARCOS['alisa'][-1][2]); W = C @ D0[:3, :3].T + D0[:3, 3]; raso = chao.sem_cova(X, Y)
for q, _ in zip(gestos, puxa.PUXA + puxa.ALISA):
    L = []
    for f in (.36, .45, .55, .65, .75, .84):
        g = puxa.gesto(q[0], no(q, f))
        if g is None: continue
        d = (X - g['ponta'][0]) * g['rumo'][0] + (Y - g['ponta'][1]) * g['rumo'][1]; l = -(X - g['ponta'][0]) * g['rumo'][1] + (Y - g['ponta'][1]) * g['rumo'][0]; m = (d > .002) & (d < .030) & (abs(l) < .012); a = (Hm(no(q, f)) - raso)[m]; L.append((round(float(np.percentile(a, 97)) * 1e3, 1), round(float(np.maximum(a, 0).sum() * CEL ** 2 * 1e6), 1)))
    print('MONTE na frente', q, 'altura mm e cm3:', L, flush=True)
for s in [T0 + 1.4] + [q[2] + .1 for q in gestos] + [fim]:
    D0 = puxa.provisao(s); W = C @ D0[:3, :3].T + D0[:3, 3]; h = Hm(s); i, j = ((W[:, 0] - CAIXA[0]) / CEL).astype(int), ((W[:, 1] - CAIXA[1]) / CEL).astype(int); fora = W[:, 2] + rb - h[j, i]; cobre = -fora; lado = lambda m: round(float((fora[m] > .0012).mean()), 2); print('TROUXA de fora aos', round(s, 2), 's: ponta D', lado(W[:, 0] < -.004), 'meio', lado(abs(W[:, 0] - .002) <= .006), 'ponta E', lado(W[:, 0] > .008), 'areia em cima: menor', round(float(cobre.min()) * 1e3, 1), 'mediana', round(float(np.median(cobre)) * 1e3, 1), 'mm', flush=True)
i, j = ((W[:, 0] - CAIXA[0]) / CEL).astype(int), ((W[:, 1] - CAIXA[1]) / CEL).astype(int); depois = [(T0 + 4 * k / QPS, float((H[k][j, i] - W[:, 2] - rb).min()) * 1e3) for k in range(len(H)) if T0 + 4 * k / QPS >= M['alisa'][-1][2]]          # a regra: depois da última alisada nada dela aparece, em quadro nenhum
if depois: s, v = min(depois, key=lambda d: d[1]); print('COBERTA em todos os', len(depois), 'mapas de', round(depois[0][0], 2), 'a', round(depois[-1][0], 2), 's: o pior é', round(v, 1), 'mm aos', round(s, 2), 's', flush=True)
z = H[-1] - raso; r = np.hypot(X, Y)
for raio in (.035, .065, .085): v = z[r < raio] * 1e3; print('SOBRA final ate', raio, 'm: p2', round(float(np.percentile(v, 2)), 1), 'p98', round(float(np.percentile(v, 98)), 1), 'media', round(float(v.mean()), 2), 'min', round(float(v.min()), 1), 'max', round(float(v.max()), 1), flush=True)
np.save(f'{saida}/final.npy', (z * 1e5).astype(np.int16))
