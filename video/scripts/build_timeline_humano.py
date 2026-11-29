#!/usr/bin/env python3
"""QUEM É O HUMANO? — roteiro.json (storyboard do Opus) -> public/humano/timeline.json + vozes (public/humano/voz)
+ lista de áudios (public/humano/audio.json, montada fora do Remotion por humano_audio.py).
Narrador = Felipe (1ª pessoa, voz Gabriel). Pensamento (do Felipe ou secreto de IA) = mesma voz com ECO, nunca sussurro.
Toda fala de IA em balão tem voz. Selo = tempo de leitura; meme = tempo do selo da cena (2,2 s sem selo); nada cortado.
Uso: python3 video/scripts/build_timeline_humano.py [--contar]   (--contar: só soma caracteres que faltam gerar)"""
import json, os, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import build_timeline_au7 as B  # noqa: E402  (tts com cache por hash, falado(), dur())

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / 'remotion' / 'public'
VOZ = PUB / 'humano' / 'voz'; VOZ.mkdir(parents=True, exist_ok=True)
B.VOZ = VOZ
B.MAPA_VOZES = {}  # a conta V2 tem as vozes com os ids originais
FPS = 30
CONTAR = '--contar' in sys.argv
B.CONTAR = CONTAR
ROTEIRO = json.loads((ROOT / 'youtube' / 'humano' / 'roteiro.json').read_text())

NARRADOR = 'lvkgCBi6spByiTZMPJEK'  # Gabriel = voz do Felipe
VOZES = {'Haiku': 'YU8EsJtXFMyKMxYtheDk', 'Sonnet': 'dX7gRq1dIvLTgUaWpEFn', 'Opus': '2CECaLAGTS5NRGxgbcxr', 'DeepSeek': 'bJrNspxJVFovUxNBQ0wh',
         'Inkling': 'ohZOfA9iwlZ5nOsoY7LB', 'Qwen': 'YbP0Eq5RE5uOoCEl7F3T', 'GLM': 'ZYCQDYoXnl78dNdU6JeG', 'HY4': 'ql4fb8XWpCYNjwQt2ib2',
         'MiniMax': 'jI8gi97LTzuskVoRI6ma'}
B.PRON.update({'Haiku': 'Raicu', 'Opus': 'Ópus', 'Sonnet': 'Sónet', 'HY4': 'Agá Ípsilon Quatro', 'Inkling': 'Ínkling', 'MiniMax': 'Mini Mécs',
               'GLM': 'Gê Éle Ême', 'DeepSeek': 'Dípsíque', 'Qwen': 'Cuên'})
SFX = {'whoosh': 'whoosh', 'ding': 'correct-ding', 'erro': 'wrong-buzzer', 'tambor': 'drumroll', 'boom': 'impact-epic', 'vitoria': 'tada',
       'vitória': 'tada', 'risada': 'crowd-laugh', 'pop': 'pop', 'carimbo': 'pop', 'suspense': 'riser', 'glitch': 'glitch', 'triste': 'sad-trombone',
       'gasp': 'gasp', 'click': 'mouse-click', 'digitando': 'typing', 'coracao': 'heartbeat', 'scratch': 'record-scratch', 'aplauso': 'crowd-applause'}
CATALOGO = {g['id']: g for g in json.loads((PUB / 'gifs' / 'catalog.json').read_text())}


def chave_v2():
    for arq in ('/data/data/com.termux/files/home/storage/shared/geminineon/apis.txt',):
        for ln in Path(arq).read_text().splitlines():
            if ln.lower().startswith('eleven labs v2'):
                return ln.split(':', 1)[1].strip()
    raise SystemExit('sem chave ElevenLabs V2')


os.environ.setdefault('ELEVENLABS_API_KEY', chave_v2())


def tts(texto, voz, eco=False):
    src, d = B.tts(texto, voz, eco=eco)
    return (src.replace('au7/voz/', 'humano/voz/') if src else None), d


def sfx(nome):
    arq = SFX.get(nome, nome)
    if not (PUB / 'sfx' / f'{arq}.mp3').exists():
        raise SystemExit(f'efeito sonoro {nome} não existe em public/sfx')
    return f'sfx/{arq}.mp3'


def seg(s):
    return int(round(s * FPS))


def leitura(txt):
    return min(3.0, max(1.6, 0.9 + 0.3 * len(txt.split())))


def main():
    cams, estados, ovs, hud, audio, caps = [], [], [], [], [], []
    erros, memes = [], Counter()
    t = 0
    ultima_cam = None
    alterna = Counter()

    def cam(ini, nome):
        nonlocal ultima_cam
        if nome != ultima_cam:
            cams.append({'ini': ini, 'nome': nome}); ultima_cam = nome

    for c in ROTEIRO['cenas']:
        ini_cena = t
        fel = c.get('felipe')
        base_cam = c.get('cam', 'geral')
        gest_cena = {int(k): v for k, v in (c.get('gestos') or {}).items()}
        tensao = c.get('tensao', 0)
        fim_ov = t
        fim_selo = t
        dur_selo_cena = None
        votos_atuais, humano_atual = None, None
        k_ini = None

        def estado(a, b, **kw):
            e = {'ini': a, 'fim': b, 'gestos': {**gest_cena, **kw.pop('gestos', {})}, 'tensao': tensao}
            if votos_atuais:
                e.update(votos=votos_atuais, kIni=k_ini, kDur=seg(2.5))
            if humano_atual:
                e['humano'] = humano_atual
            e.update(kw)
            estados.append(e)

        def ov(o):
            nonlocal fim_ov
            ovs.append(o); fim_ov = max(fim_ov, o['ini'] + o['dur'])

        if c.get('cap'):
            d = seg(2.6)
            ov({'tipo': 'cap', 'ini': t, 'dur': d, 'texto': c['cap'], 'sobre': f"PARTIDA {c['partida']}" if c.get('partida') else ''})
            caps.append({'ini': t, 'partida': c.get('partida'), 'cap': c['cap']})
            audio.append({'src': sfx('whoosh'), 'ini': t, 'vol': 0.8})
            cam(t, 'orbita'); estado(t, t + d); t += d
        if c.get('regra'):
            d = seg(max(3.5, leitura(c['regra']) + 1.2))
            ov({'tipo': 'regra', 'ini': t, 'dur': d, 'texto': c['regra']})
            audio.append({'src': sfx('ding'), 'ini': t, 'vol': 0.7})
            cam(t, 'cima'); estado(t, t + d); t += d

        for it in c['itens']:
            if 'narr' in it:
                src, d = tts(it['narr'], NARRADOR)
                audio.append({'src': src, 'ini': t, 'vol': 1}); n = seg(d)
                cam(t, base_cam); estado(t, t + n + seg(0.25)); t += n + seg(0.25)
            elif 'ia' in it:
                nome, num, tipo = it['ia'], int(it['n']), it.get('tipo', 'fala')
                if nome not in VOZES:
                    erros.append(f"{c['id']}: IA sem voz: {nome}")
                eco = tipo == 'pensamento'
                src, d = tts(it['texto'], VOZES.get(nome, NARRADOR), eco=eco)
                audio.append({'src': src, 'ini': t, 'vol': 1}); n = seg(d) + seg(0.5)
                ov({'tipo': 'balao', 'ini': t, 'dur': n, 'n': num, 'ia': nome, 'texto': it['texto'], 'sub': tipo})
                alterna[num] += 1
                cam(t, (f'close:{num}' if alterna[num] % 2 else f'meio:{num}') if tipo != 'pensamento' else f'meio:{num}')
                if tipo == 'pensamento':
                    estado(t, t + n, gestos={num: 'pensar'})
                else:
                    estado(t, t + n, falando=num)
                t += n + seg(0.15)
            elif 'felipe_pensa' in it:
                src, d = tts(it['felipe_pensa'], NARRADOR, eco=True)
                audio.append({'src': src, 'ini': t, 'vol': 1}); n = seg(d) + seg(0.4)
                ov({'tipo': 'pensa', 'ini': t, 'dur': n, 'texto': it['felipe_pensa'], 'n': fel})
                cam(t, f'ombro:{fel}' if fel else base_cam)
                estado(t, t + n, gestos={fel: 'pensar'} if fel else {}); t += n + seg(0.15)
            elif 'felipe_digita' in it:
                pub = it.get('publicado') or it['felipe_digita']
                src, d = tts(pub, NARRADOR)
                n = max(seg(d) + seg(1.6), seg(0.9 + 0.3 * len(it['felipe_digita'].split()) + 0.2 * len(pub.split())))
                audio.append({'src': sfx('digitando'), 'ini': t, 'vol': 0.5})
                audio.append({'src': src, 'ini': t + seg(1.2), 'vol': 1})
                ov({'tipo': 'digita', 'ini': t, 'dur': n, 'n': fel, 'antes': it['felipe_digita'], 'depois': pub})
                cam(t, f'close:{fel}' if fel else base_cam)
                estado(t, t + n, falando=fel); t += n + seg(0.15)
            elif 'selo' in it:
                d = seg(leitura(it['selo'])); a = max(t, fim_selo)
                dur_selo_cena = dur_selo_cena or d
                ov({'tipo': 'selo', 'ini': a, 'dur': d, 'texto': it['selo'], 'cor': it.get('cor')}); fim_selo = a + d
                audio.append({'src': sfx('pop'), 'ini': a, 'vol': 0.8})
            elif 'meme' in it:
                g = CATALOGO.get(it['meme'])
                if not g:
                    erros.append(f"{c['id']}: meme não existe: {it['meme']}"); continue
                memes[it['meme']] += 1
                ov({'tipo': 'meme', 'ini': t, 'dur': dur_selo_cena or seg(2.2), 'src': g['file_gif'], 'w': g['width'], 'h': g['height'], 'id': g['id']})
            elif 'numero' in it:
                ov({'tipo': 'numero', 'ini': t, 'dur': seg(2.4), 'texto': it['numero'], 'legenda': it.get('legenda', ''), 'cor': it.get('cor')})
                audio.append({'src': sfx('boom'), 'ini': t, 'vol': 0.7}); t += seg(1.4)
            elif 'sfx' in it:
                audio.append({'src': sfx(it['sfx']), 'ini': t, 'vol': 0.8})
            elif 'votos' in it:
                votos_atuais = {int(a): int(b) for a, b in it['votos'].items() if b}
                k_ini = t
                cont = Counter(votos_atuais.values())
                if it.get('humano'):
                    humano_atual = int(it['humano'])
                d = seg(4.0)
                ov({'tipo': 'placar', 'ini': t, 'dur': d + seg(2), 'contagem': {str(k): v for k, v in cont.items()}, 'humano': humano_atual, 'revela': bool(it.get('humano'))})
                audio.append({'src': sfx('tambor'), 'ini': t, 'vol': 0.6})
                if humano_atual:
                    audio.append({'src': sfx('boom'), 'ini': t + seg(2.6), 'vol': 0.9})
                cam(t, 'cima'); estado(t, t + d); t += d
            elif 'pausa' in it:
                n = seg(float(it['pausa'])); estado(t, t + n); t += n
            else:
                erros.append(f"{c['id']}: item desconhecido {list(it)}")
        fim = max(t, fim_ov) + seg(0.3)
        if fim > t:
            estado(t, fim)
        if c.get('pergunta'):
            rot = f"PARTIDA {c['partida']}" + (f" · RODADA {c['rodada']}" if c.get('rodada') else '')
            ovs.append({'tipo': 'pergunta', 'ini': ini_cena, 'dur': fim - ini_cena, 'texto': c['pergunta'], 'rotulo': rot})
        if fel:
            hud.append({'ini': ini_cena, 'fim': fim, 'felipe': fel, 'partida': f"PARTIDA {c['partida']}" if c.get('partida') else '',
                        'rodada': f"RODADA {c['rodada']}/3" if c.get('rodada') else ''})
        t = fim

    erros += [f'meme repetido: {m} ({n}x)' for m, n in memes.items() if n > 1]
    for o in ovs:  # nada pode passar do fim do vídeo
        o['dur'] = min(o['dur'], t - o['ini'])
    estados.sort(key=lambda e: e['ini'])
    ovs.sort(key=lambda o: o['ini'])
    if CONTAR:
        print(f'faltam gerar {B.falta} caracteres; duração estimada {t / FPS / 60:.1f} min')
    else:
        (PUB / 'humano' / 'timeline.json').write_text(json.dumps({'fps': FPS, 'dur': t, 'cams': cams, 'estados': estados, 'ovs': ovs, 'hud': hud}, ensure_ascii=False))
        (PUB / 'humano' / 'audio.json').write_text(json.dumps({'dur': t, 'fps': FPS, 'clips': audio, 'caps': caps}, ensure_ascii=False))
        print(f'timeline: {t / FPS / 60:.2f} min, {len(ovs)} sobreposições, {len(cams)} câmeras, {sum(memes.values())} memes; gerados {B.gasto} caracteres')
    for e in erros:
        print('ERRO', e)


if __name__ == '__main__':
    main()
