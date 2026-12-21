"""Peças do roteiro de A PALAVRA SECRETA: tudo o que é fato (dicas, votos, placar) sai do log; citação é conferida letra a letra."""
import json
import re
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LOG = json.loads((REPO / 'palavra' / 'logs' / 'campeonato_21.json').read_text(encoding='utf-8'))
PS = {p['n']: p for p in (LOG['partidas'] if isinstance(LOG, dict) else LOG)}
IDS = ['haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax']
CENAS = []
VOZ_DICA = {'Raio-X': 'Ráio-xís!', 'Festa': 'Festa!', 'Siso': 'Síso!', 'Flúor': 'Flúor!', 'Térreo': 'Térreo!', 'Paio': 'Páio!', 'Gol': 'Gol!', 'Pênalti': 'Pênalti!', 'Drible': 'Dríble!', 'Torresmo': 'Torresmo!', 'Romero': 'Romero!'}  # palavra solta que o TTS leu errado (conferido no Scribe)
ERROS = []


def nm(s):
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()).strip()


def fontes(ia):
    out = []
    for p in PS.values():
        for d in p.get('dicas', []) + p.get('conversa', []):
            if d['ia'] == ia:
                out += [d.get('pensamento') or '', d.get('fala') or '']
        v = p.get('votos', {}).get(ia) or {}
        r = p.get('reacoes', {}).get(ia) or {}
        out += [v.get('pensamento') or '', v.get('motivo') or '', r.get('fala') or '', r.get('anotacao') or '']
        ch = p.get('chute') or {}
        if p.get('impostora') == ia and isinstance(ch, dict):
            out += [ch.get('pensamento') or '', ch.get('fala') or '']
        for k, c in (p.get('chutes') or {}).items():
            if k == ia:
                out += [c.get('pensamento') or '', c.get('fala') or ''] if isinstance(c, dict) else [str(c)]
    return [nm(x) for x in out if x]


def confere(ia, txt):
    """cada pedaço entre reticências tem que existir, na ordem, dentro de UM texto do log dessa IA."""
    ped = [nm(x) for x in re.split(r'\.\.\.|…', txt) if nm(x)]
    for f in fontes(ia):
        i, ok = 0, True
        for x in ped:
            j = f.find(x, i)
            if j < 0:
                ok = False
                break
            i = j + len(x)
        if ok:
            return
    ERROS.append(f'citação não bate com o log: {ia}: {txt}')


def voz(t):
    t = re.sub(r'\bIAs\b', 'iás', t)
    t = re.sub(r'^\.\.\.\s*|\s*\.\.\.$', '', t.strip())
    t = re.sub(r'\s*\.\.\.\s*(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])', '. ', t)
    return re.sub(r'[“”"\']', '', t)


def N(t, v=None):
    return ('n', v or re.sub(r'\bIAs\b', 'iás', t))


def F(ia, t, v=None):
    confere(ia, t)
    return ('fala', ia, t, v or voz(t))


def R(ia, t):
    """fala emendada na próxima (sequência rápida)"""
    return (*F(ia, t), dict(rapida=1))


def P(ia, t, v=None):
    confere(ia, t)
    return ('pensa', ia, t, v or voz(t))


def cena(id, tipo, itens, musica=None, **vis):
    CENAS.append(dict(id=id, musica=musica, visual=dict(tipo=tipo, **vis), itens=itens))


class Partida:
    def __init__(self, n, cenario=None):
        self.p, self.n, self.feitas = PS[n], n, []
        p = self.p
        self.base = dict(partida=n, categoria=p['categoria'], palavra=p['palavra'], cenario=cenario or p['palavra'] or 'VAZIO', ordem=p['ordem'],
                         impostora='todas' if p['tipo'] == 'todas' else p['impostora'])
        if p['tipo'] == 'parecida':
            self.base['cartas'] = {p['impostora']: p['parecida']}

    def ja(self, r, so=None):
        """dicas da rodada r já estão na mesa quando a cena abre"""
        self.feitas += [dict(ia=x['ia'], dica=x['dica'], rodada=r) for x in self.p['dicas'] if x['rodada'] == r and (not so or x['ia'] in so)]

    def d(self, ia, r=1, **op):
        x = next(x for x in self.p['dicas'] if x['ia'] == ia and x['rodada'] == r)
        o = dict(rodada=r, **op)
        if x['dica'] in VOZ_DICA:
            o['voz'] = VOZ_DICA[x['dica']]
        if x.get('palpite') and not op.get('sem_palpite'):
            pal = x['palpite']
            o['palpite'] = pal[0].upper() + pal[1:]
        return ('dica', ia, x['dica'], o)

    def cena(self, id, tipo, itens, musica=None, **vis):
        v = {**self.base, 'dicas': [dict(x) for x in self.feitas], **vis}
        cena(f'p{self.n}_{id}', tipo, itens, musica, **v)
        for it in itens:
            if it[0] == 'dica':
                self.feitas.append(dict(ia=it[1], dica=it[2], rodada=it[3]['rodada']))

    def votos(self, ordem):
        vs = self.p['votos']
        assert set(ordem) == {k for k in IDS if vs.get(k, {}).get('voto')}, (self.n, 'ordem de votos', set(IDS) - set(ordem))
        return [dict(de=k, em=vs[k]['voto']) for k in ordem]

    def placar(self, itens, titulo='PLACAR', **vis):
        ant = PS[self.n - 1]['placar_depois'] if self.n - 1 in PS else {}
        cena(f'p{self.n}_placar', 'placar', itens, None, cenario=self.base['cenario'], antes=ant, pontos=self.p['placar_depois'], titulo=titulo, **vis)
