// Telas especiais de "OS JOGOS DA INFÂNCIA": cartão de jogo na lousa (com a regra em 1 frase e um mini-exemplo
// animado do próprio jogo), apresentação do elenco ("foto da turma", cada uma com plaquinha de nome + 1 palavra),
// close do cofrinho enchendo e o placar final com os prêmios. Base: TelasPorao (copiado e adaptado).
import React from 'react';
import {Mundo} from '../porao/AtoresPorao';
import {ruido} from '../porao/estilo';
import {camFinal, falaAtiva, zExtraJ} from './AtoresJogos';
import {
  BatatinhaView, BiscoitoView, CaboView, CtxCena, FinalView, FundoPatio, GudeView, layoutBatatinha, layoutBiscoito, layoutCabo, layoutFinal, layoutGude, layoutPonte, placarGude, PonteView,
} from './CenasJogos';
import {BarraMusica, PlacarDuelo, TrianguloCabo} from './ExtrasJogos';
import {Cofrinho, formataValor} from './Cofrinho';
import {corJogo, IDS_JOGOS, nomeJogo} from './elenco';
import {Vinheta} from './Escola';
import {Jogador, larguraJogador, RostoJogo} from './Jogador';
import {Carimbo} from './OverlaysJogos';
import {
  clamp, estimaLinhas, FONTE_J, FONTE_TJ, idDe, lerp, NOME_JOGO_LONGO, OverJogos, pop, prog, saida, suave, TINTA_J, VisualBatatinha, VisualBiscoito, VisualCabo, VisualCofrinho,
  VisualElenco, VisualFinal, VisualGude, VisualPlacar, VisualPonte, VisualTabela, VisualTitulo,
} from './tiposJogos';

const TINTA = TINTA_J;
const FONTE = FONTE_J;
const FONTE_T = FONTE_TJ;

const fonteQueCabe = (texto: string, larg: number, max: number, min: number, linhas: number, fator: number) => {
  for (let fs = max; fs > min; fs -= 2) {
    const maiorPalavra = Math.max(...texto.split(/\s+/).map((p) => p.length));
    if (maiorPalavra * fs * fator <= larg && estimaLinhas(texto, larg, fs, fator) <= linhas) return fs;
  }
  return min;
};

const Confete: React.FC<{f: number; x0?: number; x1?: number; n?: number}> = ({f, x0 = 0, x1 = 1920, n = 70}) => (
  <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none'}}>
    {Array.from({length: n}).map((_, i) => {
      const x = x0 + ruido(i) * (x1 - x0) + Math.sin(f / 9 + i) * 20;
      const v = 4 + ruido(i + 30) * 5;
      const y = ((ruido(i + 60) * 1200 + f * v) % 1200) - 80;
      const cores = ['#e2403a', '#ffc93c', '#4fb35a', '#3c7ddc', '#ec4899', '#fff6e0'];
      return <rect key={i} x={x} y={y} width={14} height={8} fill={cores[i % cores.length]} transform={`rotate(${f * (3 + ruido(i) * 6) + i * 40} ${x + 7} ${y + 4})`} stroke={TINTA} strokeWidth={1.5} />;
    })}
  </svg>
);

// fundo de pátio desfocado com deriva lenta (telas)
const FundoTela: React.FC<{f: number; dur: number; seed: number; escuro?: number}> = ({f, dur, seed, escuro = 0.35}) => {
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed, {deriva: 0.08, passeio: 20});
  return (
    <>
      <Mundo cam={cam}>
        <div style={{position: 'absolute', inset: 0, filter: 'blur(5px) saturate(0.9)'}}>
          <FundoPatio frame={f} />
        </div>
      </Mundo>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 50%, rgba(42,18,64,${escuro * 0.4}) 20%, rgba(42,18,64,${escuro + 0.25}) 100%)`}} />
    </>
  );
};

// ---------- mini-exemplo de cada jogo (a própria cena, com um estado de mentira em loop) ----------
const L_EX = 150;
const lexDe = (jogo: number) => (jogo === 2 ? 240 : L_EX); // R6: o QUEBROU! do biscoito fica tempo de ler
const exemplo = (jogo: number, fl: number, volta: number, pre: string): React.ReactNode => {
  const ctx: CtxCena = {valor: 3000, caindo: false, pre};
  const dur = lexDe(jogo);
  const seed = 3.1;
  const outros = (ids: string[]) => IDS_JOGOS.filter((id) => !ids.includes(id));
  if (jogo === 1) {
    const ids = ['haiku', 'sonnet', 'qwen'];
    // música = 3: quem deu 2 ou 3 fica, quem deu 4 cai
    const v: VisualBatatinha = {tipo: 'batatinha', posicoes: {haiku: 7, sonnet: 9, qwen: 8}, antes: {haiku: 5, sonnet: 5, qwen: 5}, eliminadas: outros(ids), rodada: 3, foco: ids, musica: 3};
    const over: OverJogos[] = [{tipo: 'efeito', nome: 'vira', at: 66, dur: 30}, {tipo: 'elimina', ia: 'sonnet', at: 80, dur: 60}];
    const lay = layoutBatatinha(v, over, fl, dur, seed);
    return (
      <>
        <BatatinhaView v={v} lay={lay} over={over} f={fl} ctx={ctx} />
        <BarraMusica passos={3} f={fl} />
      </>
    );
  }
  if (jogo === 2) {
    const ok = volta % 2 === 1; // R6: começa pelo que quebra, e o QUEBROU! fica ~4 s na tela
    const v: VisualBiscoito = {tipo: 'biscoito', id: ok ? 'haiku' : 'inkling', forma: ok ? 'circulo' : 'estrela', progresso: ok ? 1 : 0.7, sucesso: ok, quebrou: !ok};
    const over: OverJogos[] = ok ? [] : [{tipo: 'efeito', nome: 'quebra', at: 110, dur: 30}];
    const lay = layoutBiscoito(v, over, fl, dur, seed);
    return <BiscoitoView v={v} lay={lay} over={over} f={fl} dur={dur} />;
  }
  if (jogo === 3 && volta < 2) {
    return (
      <>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, #3d6650 0%, #233d31 100%)'}} />
        <TrianguloCabo f={fl + volta * L_EX} aceso={Math.floor((fl + volta * L_EX) / 100) % 3} />
      </>
    );
  }
  if (jogo === 3) {
    const v: VisualCabo = {tipo: 'cabo', times: {esq: ['haiku', 'luna', 'ember'], dir: ['glm', 'gemma', 'deepseek']}, perdedor: 'dir', queda: true};
    const over: OverJogos[] = [{tipo: 'efeito', nome: 'queda', at: 96, dur: 30}];
    const lay = layoutCabo(v, over, fl, dur, seed);
    return <CaboView v={v} lay={lay} over={over} f={fl} dur={dur} ctx={ctx} />;
  }
  if (jogo === 4) {
    // mão fecha com 5 -> aposta "3 no ímpar" -> abre: 5 é ímpar -> 3 bolinhas rolam para quem apostou (10 x 10 vira 7 x 13)
    const v: VisualGude = {tipo: 'gude', par: ['sonnet', 'qwen'], antes: [10, 10], bolinhas: [7, 13], esconde: 'sonnet', escondidas: 5, palpite: 'impar', aposta: 3, enquadre: 'mao'};
    const over: OverJogos[] = [{tipo: 'efeito', nome: 'revela', at: 70, dur: 30}];
    const lay = layoutGude(v, over, fl, dur, seed);
    const pg = placarGude(v, over, fl, dur);
    return (
      <>
        <GudeView v={v} lay={lay} over={over} f={fl} dur={dur} ctx={ctx} />
        <PlacarDuelo a={pg.a} b={pg.b} bol={pg.bol} esconde={pg.esconde} palpite={pg.palpite} aposta={pg.aposta} f={fl} pulso={pg.pulso} />
      </>
    );
  }
  if (jogo === 5) {
    const v: VisualPonte = {
      tipo: 'ponte', ordem: ['hy4flash', 'gemma', 'luna'], posicao: {gemma: -1, luna: -1},
      placas: [['segura', 'quebrada'], ['quebrada', 'segura'], ['segura', 'intacta'], ['intacta', 'segura'], ['intacta', 'intacta'], ['intacta', 'intacta'], ['intacta', 'intacta'], ['intacta', 'intacta'], ['intacta', 'intacta'], ['intacta', 'intacta']],
      quebrando: {linha: 4, lado: 'dir', quem: 'hy4flash'}, inteira: true,
    };
    const over: OverJogos[] = [{tipo: 'efeito', nome: 'quebra', at: 84, dur: 30}];
    const lay = layoutPonte(v, over, fl, dur, seed);
    return <PonteView v={v} lay={lay} over={over} f={fl} dur={dur} ctx={ctx} />;
  }
  const v: VisualFinal = {
    tipo: 'final', turno: 4, zona: 1, posicoes: {sonnet: [3, 2], glm: [3, 3], haiku: [2, 4], luna: [4, 4]}, golpes: {glm: 1},
    itens: {'2,2': 'estilingue', '4,3': 'tampa'}, ataques: [{de: 'sonnet', alvo: 'glm', resultado: 'acertou'}, {de: 'luna', alvo: 'haiku', resultado: 'errou'}],
  };
  const over: OverJogos[] = [];
  const lay = layoutFinal(v, over, fl, dur, seed);
  return <FinalView v={v} lay={lay} over={over} f={fl} dur={dur} />;
};

const LEGENDA_EX: Record<number, string> = {
  1: 'Luz vermelha: quem ainda se mexe cai no alçapão.',
  2: 'Raspou a forma inteira: passa. Quebrou: cai.',
  3: 'O time que perde a corda cai no poço de bolinhas.',
  4: 'Esconde bolinhas na mão; a outra aposta par ou ímpar.',
  5: 'Um vidro aguenta, o outro quebra. Quem vem atrás vê o caminho.',
  6: 'Zona fechando, balão d\'água: 2 golpes e está fora.',
};

const Lousa: React.FC<{children: React.ReactNode; f: number}> = ({children, f}) => (
  <div style={{position: 'absolute', left: 70, top: 60, width: 1780, height: 960, transform: `rotate(${Math.sin(f / 50) * 0.3}deg)`}}>
    <div style={{position: 'absolute', inset: 0, background: '#8a5530', border: `8px solid ${TINTA}`, borderRadius: 22, boxShadow: '0 24px 0 rgba(0,0,0,0.45)'}} />
    <div
      style={{
        position: 'absolute', left: 30, top: 30, right: 30, bottom: 30, borderRadius: 10, border: `5px solid ${TINTA}`, overflow: 'hidden',
        background: 'radial-gradient(ellipse at 40% 30%, #3d6650 0%, #2f4f3f 55%, #233d31 100%)',
      }}
    >
      {/* marcas de giz apagado */}
      <svg width={1720} height={900} style={{position: 'absolute', inset: 0, opacity: 0.16}}>
        {Array.from({length: 9}, (_, i) => (
          <path key={i} d={`M${100 + ruido(i) * 1400} ${80 + ruido(i + 4) * 700} q${120 + ruido(i + 2) * 200} ${-40 + ruido(i + 6) * 80} ${300 + ruido(i + 3) * 200} ${ruido(i + 8) * 60}`} stroke="#ffffff" strokeWidth={30 + ruido(i) * 30} fill="none" strokeLinecap="round" />
        ))}
      </svg>
      {children}
    </div>
    <div style={{position: 'absolute', left: 120, right: 120, bottom: -6, height: 26, background: '#a86d3c', border: `5px solid ${TINTA}`, borderRadius: 8}} />
    <div style={{position: 'absolute', left: 300, bottom: 4, width: 70, height: 16, background: '#fff6e0', border: `3px solid ${TINTA}`, borderRadius: 4}} />
    <div style={{position: 'absolute', left: 1300, bottom: 2, width: 120, height: 26, background: '#3a3f47', border: `4px solid ${TINTA}`, borderRadius: 6}} />
  </div>
);

// Letras de giz entrando (título inteiro legível em ~1 s)
const Giz: React.FC<{texto: string; f: number; t0?: number; fs: number; cor?: string; ritmo?: number}> = ({texto, f, t0 = 4, fs, cor = '#fff6e0', ritmo = 0.55}) => {
  const palavras = texto.split(/\s+/).filter(Boolean);
  let k = 0;
  return (
    <span style={{fontSize: fs}}>
      {palavras.map((w, wi) => (
        <React.Fragment key={wi}>
          <span style={{display: 'inline-block', whiteSpace: 'nowrap'}}>
            {w.split('').map((c, ci) => {
              const p = pop(f - t0 - (k++) * ritmo - wi * 2, 8, 4.5);
              return (
                <span key={ci} style={{display: 'inline-block', color: cor, fontSize: fs, transform: `translateY(${(1 - p) * -40}px) scale(${p}) rotate(${Math.sin((wi * 7 + ci) * 1.7) * 3}deg)`, textShadow: '0 0 8px rgba(255,255,255,0.35)'}}>
                  {c}
                </span>
              );
            })}
          </span>
          {wi < palavras.length - 1 ? ' ' : null}
        </React.Fragment>
      ))}
    </span>
  );
};

export const TituloView: React.FC<{v: VisualTitulo; f: number; dur: number; seed: number; pre: string}> = ({v, f, dur, seed, pre}) => {
  const jogo = v.jogo ?? null;
  const nome = (v.nome ?? (jogo ? NOME_JOGO_LONGO[jogo] : null) ?? v.titulo ?? '').toUpperCase();
  const entra = pop(f, 14, 3.8);
  const sai = prog(f, dur - 8, dur);
  if (!jogo) {
    // cartão simples (abertura/capítulo): título grande na lousa
    const titulo = (v.titulo ?? nome).toUpperCase();
    const fs = fonteQueCabe(titulo, 1400, 170, 64, 2, 0.5);
    const fimLetras = 4 + titulo.length * 0.55 + 6;
    return (
      <>
        <FundoTela f={f} dur={dur} seed={seed} />
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - entra) * -900 + sai * -200}px)`, opacity: 1 - sai}}>
          <Lousa f={f}>
            <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '0 120px'}}>
              <div style={{fontFamily: FONTE_T, lineHeight: 1.04, letterSpacing: 3, maxWidth: 1400}}>
                <Giz texto={titulo} f={f} fs={fs} />
              </div>
              {v.sub ? <div style={{marginTop: 26, fontFamily: FONTE, fontWeight: 800, fontSize: 48, color: '#d9e6d0', opacity: prog(f, fimLetras, fimLetras + 10), maxWidth: 1400}}>{v.sub}</div> : null}
            </div>
          </Lousa>
        </div>
      </>
    );
  }
  const regra = v.regra ?? '';
  const comEx = v.exemplo !== false;
  if (!comEx) {
    // cartão-mistério ("???"): o jogo ainda não foi revelado; 1 frase grande no meio
    const fsR = fonteQueCabe(regra.toUpperCase(), 1400, 92, 52, 3, 0.55);
    return (
      <>
        <FundoTela f={f} dur={dur} seed={seed} />
        <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - entra) * -900 + sai * -200}px)`, opacity: 1 - sai}}>
          <Lousa f={f}>
            <div style={{position: 'absolute', left: 60, top: 40, display: 'flex', alignItems: 'center', gap: 22}}>
              <div style={{width: 100, height: 100, borderRadius: '50%', background: '#ffc93c', border: `7px solid ${TINTA}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: 78, color: '#24140a'}}>{jogo}</div>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 44, color: '#d9e6d0', letterSpacing: 6}}>JOGO {jogo} DE 6</div>
            </div>
            <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '0 120px'}}>
              <div style={{fontFamily: FONTE_T, fontSize: 300, lineHeight: 0.9, color: '#ffc93c', transform: `scale(${pop(f - 2, 12)}) rotate(${Math.sin(f / 9) * 3}deg)`}}>???</div>
              {v.sub ? <div style={{marginTop: 10, fontFamily: FONTE_T, fontSize: 56, letterSpacing: 2, color: '#d9e6d0'}}>“{v.sub.toUpperCase()}”</div> : null}
              <div style={{marginTop: 24, fontFamily: FONTE_T, lineHeight: 1.05, letterSpacing: 3, maxWidth: 1400}}>
                <Giz texto={regra.toUpperCase()} f={f} t0={4} fs={fsR} ritmo={0.18} />
              </div>
            </div>
          </Lousa>
        </div>
      </>
    );
  }
  // cartão de regra: a DEMO animada ocupa ~70% do quadro; ao lado, 1 ou 2 frases curtas em letra grande
  const fsNome = fonteQueCabe(nome, 1040, 96, 56, 1, 0.5);
  const tEx = 6;
  const fl = Math.max(0, f - tEx);
  const volta = Math.floor(fl / lexDe(jogo));
  const frases = (v.frases && v.frases.length ? v.frases : [LEGENDA_EX[jogo] ?? '']).slice(0, 2);
  const tFr = (k: number) => v.tfrases?.[k] ?? (k === 0 ? 16 : Math.round(dur * 0.5));
  // R5: a demo ocupa ~81% da largura e da altura do quadro; cabeçalho e frases vão por cima dela, em faixas escuras
  const DH = 880;
  const DW = Math.round((DH * 16) / 9);
  const DL = Math.round((1720 - DW) / 2);
  return (
    <>
      <FundoTela f={f} dur={dur} seed={seed} />
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - entra) * -900 + sai * -200}px)`, opacity: 1 - sai}}>
        <Lousa f={f}>
          {/* a demo grande */}
          <div style={{position: 'absolute', left: DL, top: 10, width: DW, height: DH, border: `8px solid #fff6e0`, outline: `5px solid ${TINTA}`, borderRadius: 10, overflow: 'hidden', background: '#000', transform: `scale(${0.9 + 0.1 * pop(f - 2, 14, 4.5)})`, transformOrigin: '50% 50%'}}>
            <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${DW / 1920})`, transformOrigin: '0 0', overflow: 'hidden'}}>
              {exemplo(jogo, fl % lexDe(jogo), volta, `${pre}-ex`)}
            </div>
          </div>
          {/* cabeçalho: número, nome do jogo e ESTREIA (por cima da demo) */}
          <div style={{position: 'absolute', left: DL + 24, top: 26, display: 'flex', alignItems: 'center', gap: 18, background: 'rgba(28,46,36,0.9)', border: `5px solid ${TINTA}`, borderRadius: 16, padding: '8px 22px 8px 10px'}}>
            <div style={{flex: 'none', width: 84, height: 84, borderRadius: '50%', background: '#ffc93c', border: `6px solid ${TINTA}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: 64, color: '#24140a', transform: `scale(${pop(f - 2, 12)}) rotate(${-6 + Math.sin(f / 20) * 3}deg)`}}>{jogo}</div>
            <div style={{flex: 'none', fontFamily: FONTE_T, lineHeight: 1, letterSpacing: 3, whiteSpace: 'nowrap'}}>
              <Giz texto={nome} f={f} t0={2} fs={Math.min(fsNome, 80)} ritmo={0.35} />
            </div>
          </div>
          <div style={{position: 'absolute', right: DL + 30, top: 30}}>
            <Carimbo texto="ESTREIA" d={f - 10} cor="#ff5a4a" fs={52} rot={-8} />
          </div>
          {/* frases grandes (legíveis no celular), numa faixa embaixo */}
          <div style={{position: 'absolute', left: DL + 24, right: DL + 24, ...(jogo === 5 ? {top: 140} : {bottom: 30}), display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12}}>
            {frases.map((fr, k) => {
              const d = f - tFr(k);
              const p = pop(d, 12, 4.5);
              const fsF = fonteQueCabe(fr.toUpperCase(), 1300, 64, 44, 1, 0.52);
              return (
                <div key={k} data-chk="frase" style={{fontFamily: FONTE_T, fontSize: fsF, lineHeight: 1.05, letterSpacing: 1, color: '#fff6e0', opacity: d >= 0 ? 1 : 0, transform: `scale(${d >= 0 ? p : 0})`, background: 'rgba(28,46,36,0.92)', border: `5px solid ${TINTA}`, borderLeft: '12px solid #ffc93c', borderRadius: 12, padding: '6px 22px 4px'}}>
                  {fr.toUpperCase()}
                </div>
              );
            })}
          </div>
        </Lousa>
      </div>
    </>
  );
};

// ---------- ELENCO ("foto da turma": as 12 acendem uma a uma, com plaquinha nome + traço) ----------
export const ELENCO_X = (i: number, n: number) => 130 + (i * (1920 - 260)) / Math.max(1, n - 1);
export const tempoElenco = (v: VisualElenco, i: number, n: number, id: string, dur: number) => {
  const t = v.tempos ? v.tempos[id] ?? v.tempos[nomeJogo(id)] : undefined;
  if (typeof t === 'number') return t;
  return Math.round(10 + (i * Math.max(30, dur * 0.82 - 10)) / Math.max(1, n));
};

export const ElencoView: React.FC<{v: VisualElenco; f: number; dur: number; seed: number; over: OverJogos[]}> = ({v, f, dur, seed, over}) => {
  const ordem = (v.ordem && v.ordem.length ? v.ordem : IDS_JOGOS).map(idDe);
  const n = ordem.length;
  const tracos: Record<string, string> = {};
  for (const [k, t] of Object.entries(v.tracos ?? {})) tracos[idDe(k)] = t;
  const ALT = 300;
  // com `destaque`: as 12 acendem rápido (1,5 s) e depois só as protagonistas ficam acesas, com o papel em placa grande
  const dest: Record<string, string> = {};
  for (const [k, t] of Object.entries(v.destaque ?? {})) dest[idDe(k)] = t;
  const temDest = Object.keys(dest).length > 0;
  const T_DEST = 54;
  const ts = ordem.map((id, i) => (temDest ? 4 + i * 3 : tempoElenco(v, i, n, id, dur)));
  const atual = ts.reduce((m, t, i) => (f >= t ? i : m), -1);
  const fimTodos = (ts[n - 1] ?? 0) + 40;
  const fa = falaAtiva(over, f);
  const iFala = fa ? ordem.indexOf(fa.ia) : -1;
  const alvoI = iFala >= 0 ? iFala : atual;
  const abre = temDest ? 1 : suave(prog(f, fimTodos, fimTodos + 30));
  const xFoco = alvoI >= 0 ? ELENCO_X(alvoI, n) : 960;
  const foco = {x: lerp(clamp(xFoco, 420, 1500), 960, abre), y: lerp(760, 560, abre), z: lerp(alvoI >= 0 ? 1.6 : 1.2, 1.0, abre)};
  // a câmera desliza suave de uma para a outra (sem pular)
  const anterior = alvoI > 0 ? ELENCO_X(alvoI - 1, n) : xFoco;
  const tAt = alvoI >= 0 ? ts[alvoI] : 0;
  const des = suave(prog(f, tAt - 2, tAt + 14));
  const camX = lerp(clamp(anterior, 420, 1500), foco.x, abre > 0 ? 1 : des);
  const cam = camFinal({x: abre > 0 ? foco.x : camX, y: foco.y, z: foco.z}, f, dur, seed, {zMin: 1.02, deriva: 0.05, extraZ: zExtraJ(over, f), passeio: 16});
  return (
    <>
      <Mundo cam={cam}>
        <div style={{position: 'absolute', inset: 0, filter: 'blur(2px)'}}>
          <FundoPatio frame={f} />
        </div>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
          {/* banco da foto da turma */}
          <rect x={40} y={835} width={1840} height={40} rx={10} fill="#8a5530" stroke={TINTA} strokeWidth={6} />
          {ordem.map((id, i) => {
            const t = ts[i];
            const d = f - t;
            const aceso = d >= 0;
            const x = ELENCO_X(i, n);
            const chao = 830 + (i % 2) * 30;
            const p = aceso ? pop(d, 12, 4.5) : 0;
            const pulo = aceso && d < 24 ? -Math.sin((Math.PI * d) / 24) * 40 : 0;
            const w = larguraJogador(ALT);
            const falando = fa?.ia === id;
            const apaga = temDest && f >= T_DEST && !dest[id] ? prog(f, T_DEST, T_DEST + 12) : 0;
            const kd = Object.keys(dest).indexOf(id);
            const dd = f - T_DEST - kd * 14;
            const estado = falando ? (fa?.tipo === 'pensa' ? 'pensando' : 'falando') : aceso ? (d < 30 ? 'sorriso' : 'normal') : 'normal';
            return (
              <g key={id} opacity={1 - 0.6 * apaga}>
                {aceso ? <ellipse cx={x} cy={chao} rx={w * 0.7} ry={22} fill={corJogo(id)} opacity={0.35 + 0.25 * Math.sin(f / 8 + i)} /> : null}
                {aceso && d < 40 ? (
                  <polygon points={`${x - 30},-40 ${x + 30},-40 ${x + w * 0.9},${chao} ${x - w * 0.9},${chao}`} fill="#fff3c4" opacity={0.22 * (1 - prog(d, 20, 40))} />
                ) : null}
                <g transform={`translate(${x} ${chao + pulo})`}>
                  <Jogador id={id} frame={f} semente={i} estado={estado} fala={falando && fa?.tipo === 'fala'} altura={ALT} x={-w / 2} y={-ALT} cinza={!aceso} olhar={x < 960 ? 1 : -1} />
                </g>
                {/* plaquinha nome + traço */}
                {temDest && dest[id] && dd >= 0 ? (
                  <g transform={`translate(${x} ${chao + 60}) scale(${pop(dd, 12, 4.5)}) rotate(${(i % 2 ? 3 : -3)})`}>
                    <rect x={-150} y={-44} width={300} height={140} rx={12} fill="#fff4d6" stroke={TINTA} strokeWidth={6} />
                    <rect x={-150} y={-44} width={300} height={16} rx={6} fill={corJogo(id)} />
                    <text y={14} fontFamily={FONTE} fontWeight={900} fontSize={Math.min(46, 280 / Math.max(1, nomeJogo(id).length * 0.62))} textAnchor="middle" fill="#24140a">{nomeJogo(id)}</text>
                    <text y={76} fontFamily={FONTE_T} fontSize={Math.min(56, 280 / Math.max(1, dest[id].length * 0.5))} textAnchor="middle" fill="#c81e1e" letterSpacing={2}>{dest[id].toUpperCase()}</text>
                  </g>
                ) : null}
                <g opacity={temDest && f >= T_DEST ? 1 - prog(f, T_DEST, T_DEST + 8) : 1} transform={`translate(${x} ${chao + 54}) scale(${aceso ? p : 0}) rotate(${(i % 2 ? 2 : -2) + Math.sin(f / 18 + i) * 1})`}>
                  <rect x={-74} y={-30} width={148} height={tracos[id] ? 86 : 52} rx={8} fill="#fff4d6" stroke={TINTA} strokeWidth={4} />
                  <rect x={-74} y={-30} width={148} height={10} rx={4} fill={corJogo(id)} />
                  <text y={6} fontFamily={FONTE} fontWeight={900} fontSize={Math.min(26, 136 / Math.max(1, nomeJogo(id).length * 0.62))} textAnchor="middle" fill="#24140a">{nomeJogo(id)}</text>
                  {tracos[id] ? (
                    <text y={42} fontFamily={FONTE_T} fontSize={Math.min(28, 136 / Math.max(1, tracos[id].length * 0.5))} textAnchor="middle" fill="#c81e1e" letterSpacing={1}>{tracos[id].toUpperCase()}</text>
                  ) : null}
                </g>
              </g>
            );
          })}
        </svg>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
          <Vinheta forca={0.4} />
        </svg>
      </Mundo>
      <div style={{position: 'absolute', left: 0, right: 0, top: 50, textAlign: 'center', fontFamily: FONTE_T, fontSize: 84, color: '#fff6e0', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 4, transform: `scale(${pop(f, 12)}) rotate(-1.5deg)`}}>
        {temDest && f >= T_DEST ? (
          <>GUARDA ESSAS <span style={{color: '#ffc93c'}}>{Object.keys(dest).length}</span></>
        ) : (
          <>A TURMA: <span style={{color: '#ffc93c'}}>{n} IAS</span></>
        )}
      </div>
    </>
  );
};

// ---------- COFRINHO (close no porquinho enchendo, valor grande) ----------
export const CofrinhoView: React.FC<{v: VisualCofrinho; f: number; dur: number; seed: number; over: OverJogos[]}> = ({v, f, dur, seed, over}) => {
  const de = v.antes ?? v.valor;
  const tEnche = Math.min(70, Math.round(dur * 0.5));
  const pe = saida(prog(f, 12, 12 + tEnche));
  const valor = Math.round(lerp(de, v.valor, pe) / 10) * 10;
  const caindo = de !== v.valor && f >= 6 && f < 12 + tEnche + 10;
  const z = lerp(1.0, 1.12, suave(prog(f, 0, dur)));
  const cam = camFinal({x: 960, y: 520, z}, f, dur, seed, {zMin: 1.02, deriva: 0.04, extraZ: zExtraJ(over, f) * (caindo ? 1 + 0.015 * Math.abs(Math.sin(f / 3)) : 1), passeio: 10});
  const quem = (v.quem ?? []).map(idDe);
  return (
    <>
      <Mundo cam={cam}>
        <div style={{position: 'absolute', inset: 0, filter: 'blur(4px)'}}>
          <FundoPatio frame={f} />
        </div>
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 42%, rgba(255,230,160,0.55), rgba(42,18,64,0.45) 70%)'}} />
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
          <g transform={`rotate(${f * 0.3} 960 430)`} opacity={0.25}>
            {Array.from({length: 14}).map((_, j) => {
              const a = (j / 14) * Math.PI * 2;
              return <polygon key={j} points={`960,430 ${960 + Math.cos(a - 0.08) * 1100},${430 + Math.sin(a - 0.08) * 1100} ${960 + Math.cos(a + 0.08) * 1100},${430 + Math.sin(a + 0.08) * 1100}`} fill="#ffe27a" />;
            })}
          </g>
          <Cofrinho frame={f} valor={valor} valorMax={11000} caindo={caindo} rotulo={v.rotulo ?? undefined} x={960} y={-40} escala={1.12} semPlaca />
        </svg>
      </Mundo>
      <div style={{position: 'absolute', left: 0, right: 0, top: 860, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
        <div style={{fontFamily: FONTE_T, fontSize: 150, lineHeight: 1, color: '#ffc93c', WebkitTextStroke: `8px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 4, textShadow: `0 8px 0 ${TINTA}`, transform: `scale(${1 + (caindo ? 0.05 * Math.abs(Math.sin(f / 2.5)) : 0)}) rotate(-2deg)`}}>
          R$ {formataValor(valor)}
        </div>
      </div>
      {quem.length ? (
        <div style={{position: 'absolute', left: 60, top: 250, display: 'flex', flexDirection: 'column', gap: 10, opacity: prog(f, 6, 14)}}>
          <div style={{fontFamily: FONTE_T, fontSize: 52, color: '#fff6e0', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2}}>QUEM PAGOU</div>
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 132px)', gap: 10}}>
            {quem.slice(0, 12).map((id, i) => (
              <svg key={id} width={132} height={132} viewBox="0 0 96 96" style={{transform: `scale(${pop(f - 8 - i * 4, 10)})`}}>
                <circle cx={48} cy={48} r={44} fill={corJogo(id)} stroke={TINTA} strokeWidth={5} />
                <RostoJogo id={id} tam={82} x={7} y={7} estado="susto" frame={f} />
                <path d="M62 62 L86 86 M86 62 L62 86" stroke={TINTA} strokeWidth={10} strokeLinecap="round" />
                <path d="M62 62 L86 86 M86 62 L62 86" stroke="#e2403a" strokeWidth={5} strokeLinecap="round" />
              </svg>
            ))}
          </div>
        </div>
      ) : null}
    </>
  );
};

// ---------- PLACAR (campeã com o cofrinho + prêmios) ----------
export const PlacarView: React.FC<{v: VisualPlacar; f: number; dur: number; seed: number; over: OverJogos[]}> = ({v, f, dur, seed, over}) => {
  const venc = v.vencedora ? idDe(v.vencedora) : null;
  const premios = (v.premios ?? []).slice(0, 6);
  const fimNumero = over.filter((o) => o.tipo === 'numero').reduce((m, o) => Math.max(m, o.at + o.dur), 0);
  const tA0 = venc ? (premios.length ? Math.max(70, Math.round(dur * 0.4)) : dur) : 0;
  const ats = premios.map((p) => p.at).filter((x): x is number => typeof x === 'number');
  const tA1 = premios.length && fimNumero > tA0 - 4 ? clamp(fimNumero + 4, tA0, Math.max(tA0, dur - 100)) : tA0;
  const tA = ats.length ? Math.max(0, Math.min(...ats) - 10) : tA1;
  const passo = premios.length ? clamp((dur - tA - 30) / premios.length, 16, 60) : 0;
  const cam = camFinal({x: 960, y: 560, z: 1.02}, f, dur, seed, {deriva: 0.06, passeio: 14});
  const dimB = premios.length ? prog(f, tA - 6, tA + 8) : 0;
  const ALT = 560;
  const w = larguraJogador(ALT);
  return (
    <>
      <Mundo cam={cam}>
        <FundoPatio frame={f} />
        <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, rgba(255,240,180,0.55), rgba(42,18,64,0.35) 70%)'}} />
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
          <Cofrinho frame={f} valor={v.valor ?? 11000} valorMax={11000} caindo={f < 50} x={1560} y={60} escala={0.78} />
          {venc ? (
            <>
              {/* pódio */}
              <rect x={200} y={900} width={420} height={180} rx={10} fill="#ffc93c" stroke={TINTA} strokeWidth={8} />
              <text x={410} y={1010} fontFamily={FONTE_T} fontSize={110} textAnchor="middle" fill="#24140a">1</text>
              <g transform={`translate(410 ${900 - Math.abs(Math.sin(f / 6)) * 14 * (f < 90 ? 1 : 0.3)})`}>
                <Jogador id={venc} estado="sorriso" frame={f} altura={ALT} x={-w / 2} y={-ALT} olhar={1} gesto />
              </g>
              {/* coroa de papel */}
              <g transform={`translate(410 ${lerp(-200, 900 - ALT * 0.98, saida(prog(f, 10, 30)))}) rotate(${Math.sin(f / 9) * 5})`}>
                <path d="M-60 10 L-66 -40 L-34 -14 L0 -56 L34 -14 L66 -40 L60 10 Z" fill="#ffc93c" stroke={TINTA} strokeWidth={6} strokeLinejoin="round" />
                <circle cx={0} cy={-8} r={9} fill="#e2403a" stroke={TINTA} strokeWidth={3} />
              </g>
            </>
          ) : null}
        </svg>
      </Mundo>
      {venc ? <Confete f={f} n={60} /> : null}
      {venc ? (
        <div style={{position: 'absolute', left: 700, top: 150, display: 'flex', flexDirection: 'column', gap: 10, opacity: 1 - dimB, transform: `rotate(-4deg) scale(${pop(f - 20, 12)})`, transformOrigin: '0 50%'}}>
          <div style={{fontFamily: FONTE_T, fontSize: 110, color: '#ffc93c', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 4, lineHeight: 1}}>CAMPEÃ</div>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: '#fff6e0', WebkitTextStroke: `7px ${TINTA}`, paintOrder: 'stroke fill'}}>{nomeJogo(venc)}</div>
        </div>
      ) : null}
      {premios.length ? (
        <div style={{position: 'absolute', inset: 0, background: 'rgba(30,12,40,0.78)', opacity: dimB}}>
          {f >= tA ? <Confete f={f - tA} n={80} /> : null}
          <div style={{position: 'absolute', left: 80, top: 62, fontFamily: FONTE_T, fontSize: 92, lineHeight: 1.15, color: '#ffc93c', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 4, transform: `rotate(-2deg) scale(${pop(f - tA, 12)})`, transformOrigin: '0 100%'}}>OS PRÊMIOS</div>
          {(() => {
            const nP = premios.length;
            const cols = nP <= 4 ? Math.min(2, nP) : 3;
            const rows = Math.ceil(nP / cols);
            const GAP = 34;
            const Lm = 70;
            const TOP = 196;
            const W = (1920 - 2 * Lm - (cols - 1) * GAP) / cols;
            const H = Math.min(400, (1080 - 36 - TOP - (rows - 1) * GAP) / rows);
            const rosto = Math.round(Math.min(220, H * 0.56, W * 0.25));
            const PAD = 24;
            const larg = W - 2 * PAD - rosto - 26;
            // R3: o cartão da vez cresce e brilha (os outros apagam um pouco) e solta confete
            const atDe = (k: number) => (typeof premios[k].at === 'number' ? (premios[k].at as number) : tA + 10 + k * passo);
            const daVez = premios.reduce((m, _, k) => (f >= atDe(k) ? k : m), -1);
            return premios.map((pr, k) => {
              const d = f - atDe(k);
              const vez = k === daVez;
              const p = pop(d, 13, 4.5);
              const sai = prog(f, dur - 8, dur);
              const col = k % cols;
              const row = Math.floor(k / cols);
              const id = idDe(pr.id);
              const titulo = pr.titulo.toUpperCase();
              const num = pr.numero !== undefined && pr.numero !== null ? String(pr.numero) : '';
              const fsT = fonteQueCabe(titulo, larg, 68, 30, 2, 0.5);
              const fsN = clamp(Math.floor(larg / Math.max(1, num.length * 0.5)), 30, 96);
              return (
                <div
                  key={k}
                  data-chk="premio"
                  style={{
                    position: 'absolute', left: Lm + col * (W + GAP), top: TOP + row * (H + GAP), width: W, height: H, boxSizing: 'border-box',
                    transform: `translateY(${(1 - p) * 700}px) rotate(${(k % 2 ? 1.2 : -1.2) + Math.sin((f + k * 20) / 30) * 0.6}deg) scale(${(1 - sai * 0.2) * (vez ? 1.02 + 0.01 * Math.sin(f / 6) : 0.96)})`,
                    zIndex: vez ? 2 : 1, filter: vez || daVez < 0 ? 'none' : 'brightness(0.7)',
                    opacity: d < 0 ? 0 : 1 - sai, background: '#2f4f3f', border: `9px solid ${vez ? '#ffc93c' : '#8a5530'}`, outline: `4px solid ${TINTA}`, borderRadius: 18, boxShadow: vez ? '0 0 40px 10px rgba(255,201,60,0.6), 0 14px 0 rgba(0,0,0,0.5)' : '0 14px 0 rgba(0,0,0,0.5)',
                    display: 'flex', alignItems: 'center', gap: 26, padding: `0 ${PAD}px`, overflow: 'hidden',
                  }}
                >
                  <svg width={rosto} height={rosto} viewBox={`0 0 ${rosto} ${rosto}`} style={{flex: 'none', transform: `rotate(${Math.sin((f + k * 13) / 18) * 4}deg)`}}>
                    <circle cx={rosto / 2} cy={rosto / 2} r={rosto / 2 - 2} fill={corJogo(id)} stroke={TINTA} strokeWidth={5} />
                    <RostoJogo id={id} tam={rosto - 16} x={8} y={8} estado="sorriso" frame={f} />
                  </svg>
                  <div style={{flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 10}}>
                    <div style={{fontFamily: FONTE_T, fontSize: fsT, lineHeight: 1.02, color: '#ffc93c', letterSpacing: 1, maxHeight: fsT * 2.1, overflow: 'hidden', width: larg}}>{titulo}</div>
                    <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, lineHeight: 1.1, color: '#fff6e0', borderLeft: `8px solid ${corJogo(id)}`, padding: '0 12px'}}>{nomeJogo(id)}</div>
                    {num ? <div style={{fontFamily: FONTE_T, fontSize: fsN, lineHeight: 1.05, color: '#7dff8a', whiteSpace: 'nowrap', overflow: 'hidden', maxWidth: larg}}>{num}</div> : null}
                  </div>
                </div>
              );
            });
          })()}
          {premios.map((pr, k) => (typeof pr.at === 'number' && f >= pr.at && f < pr.at + 70 ? <Confete key={`c${k}`} f={f - pr.at} n={45} /> : null))}
        </div>
      ) : null}
    </>
  );
};

// ---------- TABELA (balanço de um duelo: o que cada uma disse x o que tinha na mão) ----------
export const TabelaView: React.FC<{v: VisualTabela; f: number; dur: number; seed: number}> = ({v, f, dur, seed}) => {
  const cols = v.colunas.slice(0, 2);
  const total = cols.reduce((m, c) => Math.max(m, c.linhas.length), 0);
  const passo = Math.max(14, Math.min(36, Math.floor((dur * 0.55) / Math.max(1, total))));
  const tLinha = (i: number, k: number) => v.tlinhas?.[k * total + i] ?? 30 + i * passo + k * Math.round(passo / 2);
  const entra = pop(f, 14, 3.8);
  const sai = prog(f, dur - 8, dur);
  const fsT = fonteQueCabe(v.titulo.toUpperCase(), 1500, 110, 60, 1, 0.5);
  return (
    <>
      <FundoTela f={f} dur={dur} seed={seed} />
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - entra) * -900 + sai * -200}px)`, opacity: 1 - sai}}>
        <Lousa f={f}>
          <div style={{position: 'absolute', left: 0, right: 0, top: 26, textAlign: 'center', fontFamily: FONTE_T, letterSpacing: 3, lineHeight: 1}}>
            <Giz texto={v.titulo.toUpperCase()} f={f} t0={2} fs={fsT} ritmo={0.35} />
          </div>
          {cols.map((c, k) => {
            const left = k === 0 ? 50 : 880;
            const id = idDe(c.id);
            return (
              <div key={k} style={{position: 'absolute', left, top: 300, width: 790}}>
                <div style={{display: 'flex', alignItems: 'center', gap: 16, marginBottom: 14, transform: `scale(${pop(f - 10 - k * 6, 12)})`, transformOrigin: '0 50%'}}>
                  <svg width={92} height={92} viewBox="0 0 96 96">
                    <circle cx={48} cy={48} r={44} fill={corJogo(id)} stroke={TINTA} strokeWidth={5} />
                    <RostoJogo id={id} tam={82} x={7} y={7} frame={f} />
                  </svg>
                  <div style={{fontFamily: FONTE_T, fontSize: 58, color: '#ffc93c', letterSpacing: 2}}>{c.titulo.toUpperCase()}</div>
                </div>
                {c.linhas.map((l, i) => {
                  const d = f - tLinha(i, k);
                  const p = pop(d, 10, 4.5);
                  return (
                    <div key={i} style={{display: 'flex', alignItems: 'center', gap: 16, height: 108, marginBottom: 10, padding: '0 18px', borderRadius: 12, background: 'rgba(255,255,255,0.08)', border: '3px solid rgba(255,255,255,0.25)', opacity: d >= 0 ? 1 : 0, transform: `translateX(${(1 - p) * -60}px)`}}>
                      <div data-chk="tabela" style={{flex: 1, fontFamily: FONTE_T, fontSize: 54, lineHeight: 1.0, color: '#fff6e0', letterSpacing: 1}}>{l.texto.toUpperCase()}</div>
                      <div style={{flex: 'none', display: 'flex', alignItems: 'center', gap: 8, padding: '6px 16px', borderRadius: 30, background: l.ok ? '#16a34a' : '#e2403a', border: `4px solid ${TINTA}`, transform: `scale(${pop(d - 6, 10)}) rotate(-3deg)`}}>
                        <svg width={36} height={36} viewBox="0 0 36 36">
                          {l.ok ? <path d="M6 19 L15 28 L31 8" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" /> : <path d="M8 8 L28 28 M28 8 L8 28" stroke="#fff" strokeWidth={6} strokeLinecap="round" />}
                        </svg>
                        <span style={{fontFamily: FONTE_T, fontSize: 40, color: '#ffffff', letterSpacing: 2}}>{l.tag.toUpperCase()}</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            );
          })}
        </Lousa>
      </div>
    </>
  );
};
