// AMONG US HUMANO VS 9 IAS (The Skeld, 10 jogadores: Roxo = Humano/Felipe + 9 IAs, 5 partidas).
// Le public/timeline_au_humano.json e public/au_humano/partida{n}.json.
// Regras obrigatorias:
// - ZERO emojis (somente icones SVG inline) e ZERO legendas de narrador (apenas baloes de fala/pensamento).
// - Protagonista vivo (Roxo) com aura roxa discreta e cracha SVG "VOCE"; ao morrer ou ser ejetado, desliga
//   automaticamente foco/aura e ativa MODO ESPECTADOR acompanhando jogadores vivos.
// - Posicionamento seguro de memes (MemeSafe): nunca cobre baloes, numeros, selos ou placar de votos.
// - Suporte a sabotagens Reator (pulso vermelho de alarme) e Luzes (vinheta escura com halo de visao nos vivos).
// - Pensamentos com meta.inferido tratados visualmente como pensamento normal do Roxo sem quebrar render.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Audio, continueRender, delayRender, interpolate, Sequence, staticFile, useCurrentFrame, type CalculateMetadataFunction} from 'remotion';
import type {MemeInfo} from '../components/overlays';
import {AU2Comentarios, type Comentario} from '../amongus3/Comentarios';
import {corHumano, estaHumanoVivo, JogoHumano, relogio, type Cam, type CamKey, type Log} from './JogoHumano';
import {
  AlertaSabotagem,
  Balao,
  Barra,
  Capitulo,
  DUR_TRANS_HUMANO,
  Feed,
  FimPartida,
  Ideia,
  ladoMemeSeguro,
  MemeSafe,
  ModoEspectador,
  NumeroHumano,
  Selo,
  TagCam,
  TransicaoHumano,
  Vivos,
  type ModoMeme,
  type TipoTransicao,
} from './HudHumano';
import {
  CloseFala,
  Ejecao,
  Elenco,
  Encerramento,
  Mesa,
  Papeis,
  Placar,
  type EncerramentoCard,
  type LinhaPlacar,
  type PapelCartao,
} from './TelasHumano';

type OverMeta = {inferido?: boolean; [k: string]: unknown};

type Over =
  | {tipo: 'fala' | 'pensa' | 'chat'; at: number; dur: number; cor: string; texto: string; meta?: OverMeta; inferido?: boolean}
  | {tipo: 'selo'; at: number; dur: number; texto: string; cor?: string}
  | {tipo: 'meme'; at: number; dur: number; id: string; pos?: string; info: MemeInfo}
  | {tipo: 'numero'; at: number; dur: number; texto: string; sub?: string | null}
  | {tipo: 'marco'; at: number; dur: number; titulo: string; sub?: string}
  | {tipo: 'fim'; at: number; dur: number; titulo: string; sub?: string; cor?: string}
  | {tipo: 'ideia'; at: number; dur: number; autor: string; oque?: string};

type Visual =
  | {tipo: 'reuniao' | 'votos' | 'ejecao'; indice: number}
  | {tipo: 'papeis'; lista: PapelCartao[]; titulo?: string}
  | {tipo: 'elenco'; titulo?: string; destaques?: string[]; nota?: Record<string, string>}
  | {tipo: 'comentarios'; comentarios: Comentario[]}
  | {tipo: 'placar'; titulo: string; linhas: LinhaPlacar[]}
  | {tipo: 'encerramento'; titulo: string; sub?: string; esquerda?: EncerramentoCard; direita?: EncerramentoCard; rodape?: string};

type Cena = {
  id: string;
  dur: number;
  partida: number;
  t0: number;
  vel: number;
  tk?: [number, number][];
  entrada?: TipoTransicao;
  cam?: Cam;
  camKeys?: CamKey[];
  tagCam?: string | null;
  foco?: string | null;
  hud?: boolean;
  semFeed?: boolean;
  papeis?: boolean;
  over: Over[];
  audio: {src: string; at: number; vol?: number}[];
  visual?: Visual;
  segredo?: boolean;
};

type TL = {cenas: Cena[]};

export const calcAUHumano: CalculateMetadataFunction<{tl: TL | null}> = async () => {
  const tl = await (await fetch(staticFile('timeline_au_humano.json'))).json();
  return {durationInFrames: tl.cenas.reduce((a: number, c: Cena) => a + c.dur, 0), props: {tl}};
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const sobrepoe = (a: {at: number; dur: number}, b: {at: number; dur: number}) => a.at < b.at + b.dur && a.at + a.dur > b.at;
type FalaOver = Extract<Over, {tipo: 'fala' | 'pensa' | 'chat'}>;
type MemeOver = Extract<Over, {tipo: 'meme'}>;

const CenaView: React.FC<{c: Cena; log: Log; elenco: Log}> = ({c, log, elenco}) => {
  const f = useCurrentFrame();
  const camPadrao: Cam = c.cam ?? {};
  const R = useMemo(() => relogio(c.t0, c.vel, c.tk ?? [], log.tiques.length), [c, log]);
  const T = R.T(f);
  const hCor = corHumano(log);

  let soco = 0, tremor = 0;
  for (const o of c.over) {
    const d = f - o.at;
    if (d >= 0 && d < 12 && (o.tipo === 'selo' || o.tipo === 'meme' || o.tipo === 'numero')) soco = Math.max(soco, 0.055 * (1 - d / 12));
    if (d >= 0 && d < 14 && o.tipo === 'numero') tremor = Math.max(tremor, 12 * (1 - d / 14));
  }

  // Deriva lenta de zoom em toda cena (+8%)
  const zoomDe = (g: number, camAtiva: Cam) => {
    const k = c.dur > 1 ? clamp01(g / (c.dur - 1)) : 0;
    const baseZoom = camAtiva.zoom ?? (camAtiva.mapa ? 1 : !camAtiva.sala && (!camAtiva.cor || camAtiva.cor === hCor) ? 1.55 : 1.6);
    return baseZoom * (1 + 0.08 * k * k * (3 - 2 * k));
  };

  const falasOver = c.over.filter((o): o is FalaOver => o.tipo === 'fala' || o.tipo === 'pensa' || o.tipo === 'chat');
  const memesOver = c.over.filter((o): o is MemeOver => o.tipo === 'meme');
  const tq = log.tiques[Math.max(0, Math.min(log.tiques.length - 1, Math.ceil(T) - 1))];

  // Apenas jogadores VIVOS (e nao ejetados) no quadro g puxam foco da camera
  const vivoNoQuadro = (cor: string, g: number) => {
    const tqG = log.tiques[Math.max(0, Math.min(log.tiques.length - 1, Math.ceil(R.T(g)) - 1))];
    const est = tqG.estados.find((e) => e.cor === cor);
    return est ? est.vivo && !est.ejetado : true;
  };
  const falas = (g: number) =>
    falasOver
      .filter((o) => vivoNoQuadro(o.cor, g))
      .map((o) => ({cor: o.cor, peso: clamp01(Math.min(g - o.at + 6, o.at + o.dur - g) / 12)}))
      .filter((a) => a.peso > 0);

  const J = Object.fromEntries(log.jogadores.map((j) => [j.cor, j]));
  const mascara = useMemo(() => {
    if (!c.segredo) return undefined;
    const m: Record<string, string> = {};
    for (let n = Math.max(1, Math.ceil(c.t0)); n <= Math.min(log.tiques.length, Math.ceil(R.T(c.dur - 1))); n++) {
      for (const e of log.tiques[n - 1].estados) if (e.ap) m[e.cor] = e.ap;
    }
    return m;
  }, [c, log, R]);

  const v = c.visual;
  const tqFala = v && 'indice' in v ? log.tiques[Math.max(0, Math.min(log.tiques.length - 1, log.reunioes[Math.max(0, Math.min(log.reunioes.length - 1, v.indice))].tique - 2))] : tq;
  const estadoDe = (cor: string) => tqFala.estados.find((e) => e.cor === cor);
  const falando = falasOver.filter((o) => f >= o.at && f < o.at + o.dur).map((o) => o.cor);
  // Close: ultima fala/pensamento ativo (minimo 90 quadros) numa cena de reuniao
  const closeI = v?.tipo === 'reuniao' ? falasOver.reduce((m, o, i) => (o.dur >= 90 && f >= o.at && f < o.at + o.dur ? i : m), -1) : -1;
  const closeO = closeI >= 0 ? falasOver[closeI] : null;
  // Fala longa: close -> mesa (reacao) -> close do outro lado, para nenhuma tela ficar parada
  const closeK = closeO ? (f - closeO.at) / closeO.dur : 0;
  const closeFase = !closeO || closeO.dur < 200 || closeK < 0.5 ? 0 : closeO.dur >= 330 && closeK >= 0.76 ? 2 : 1;
  const close = closeFase === 1 ? null : closeO;
  const closeIni = closeO ? closeO.at + (closeFase === 2 ? Math.round(closeO.dur * 0.76) : 0) : 0;
  const ehVotos = v?.tipo === 'votos';
  const ehReuniao = v?.tipo === 'reuniao';
  const ehEncerramento = v?.tipo === 'encerramento';
  const modoMeme: ModoMeme = ehVotos ? 'votos' : ehReuniao ? 'reuniao' : ehEncerramento ? 'encerramento' : 'mapa';

  // Analise de sobreposicao para posicionamento seguro de MemeSafe, Balao, Selo, Numero e Feed
  const conflitoNo = (m: MemeOver) => {
    const temBalaoM = falasOver.some((x) => sobrepoe(m, x));
    const temNumeroM = c.over.some((x) => x.tipo === 'numero' && sobrepoe(m, x));
    const temSeloM = c.over.some((x) => x.tipo === 'selo' && sobrepoe(m, x));
    return {temBalaoM, temNumeroM, temSeloM, lado: ladoMemeSeguro(m.pos ?? 'right', temBalaoM || temNumeroM || temSeloM, modoMeme)};
  };

  const memeLadoPara = (o: {at: number; dur: number}): 'left' | 'right' | null => {
    for (const m of memesOver) {
      if (!sobrepoe(m, o)) continue;
      const {lado} = conflitoNo(m);
      if (lado === 'left' || lado === 'right') return lado;
    }
    return null;
  };

  const memesAtivosAgora = memesOver.filter((m) => f >= m.at && f < m.at + m.dur);
  const temMemeDireitaAgora = memesAtivosAgora.some((m) => conflitoNo(m).lado !== 'left');
  const memeLadoAgora: 'left' | 'right' | null = (() => {
    for (const m of memesAtivosAgora) {
      const {lado} = conflitoNo(m);
      if (lado === 'left' || lado === 'right') return lado;
    }
    return null;
  })();

  const temOverlayEmbaixo =
    falando.length > 0 ||
    c.over.some((o) => (o.tipo === 'numero' || o.tipo === 'selo') && f >= o.at && f < o.at + o.dur);

  // Estado do humano (Roxo) no quadro atual para MODO ESPECTADOR
  const humanoStatus = estaHumanoVivo(log, R, f);
  const tagCamAtiva = (() => {
    if (c.camKeys?.length) {
      let et: string | undefined = c.tagCam ?? undefined;
      for (const ck of c.camKeys) {
        if (ck.at <= f) et = ck.etiqueta;
      }
      return et;
    }
    return c.tagCam ?? undefined;
  })();

  const alarmeReator = tq.sab === 'Reator' || tq.sab === 'O2' || tq.sab === 'Sismografo';
  const flash = c.entrada ? 0 : interpolate(f, [0, 5], [0.45, 0], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{background: '#050814'}}>
      <AbsoluteFill style={{transform: `${tremor ? `translate(${Math.sin(f * 2.7) * tremor}px, ${Math.cos(f * 3.3) * tremor}px) ` : ''}scale(${1 + soco})`}}>
        {!v ? (
          <JogoHumano
            log={log}
            R={R}
            cam={camPadrao}
            camKeys={c.camKeys}
            zoomDe={zoomDe}
            falas={falas}
            f={f}
            foco={c.foco ?? undefined}
            papeis={c.papeis}
            mascara={mascara}
            segredo={c.segredo}
          />
        ) : null}
        {v?.tipo === 'reuniao' && close ? <CloseFala log={log} idx={v.indice} f={f} cor={close.cor} inicio={closeIni} dur={close.dur} pensa={close.tipo === 'pensa'} lado={closeI + (closeFase === 2 ? 1 : 0)} segredo={c.segredo} /> : null}
        {v?.tipo === 'reuniao' && !close ? <Mesa log={log} idx={v.indice} f={f} dur={c.dur} fase="discussao" falando={falando} segredo={c.segredo} /> : null}
        {v?.tipo === 'votos' ? (
          <Mesa
            log={log}
            idx={v.indice}
            f={f}
            dur={c.dur}
            fase="votos"
            falando={falando}
            segredo={c.segredo}
            temBalao={falando.length > 0}
            ocupadoEmbaixo={temOverlayEmbaixo}
            memeLado={memeLadoAgora}
          />
        ) : null}
        {v?.tipo === 'ejecao' ? <Ejecao log={log} idx={v.indice} f={f} dur={c.dur} /> : null}
        {v?.tipo === 'papeis' ? <Papeis lista={v.lista} titulo={v.titulo} f={f} dur={c.dur} /> : null}
        {v?.tipo === 'elenco' ? <Elenco log={elenco} f={f} dur={c.dur} titulo={v.titulo} destaques={v.destaques} nota={v.nota} /> : null}
        {v?.tipo === 'placar' ? <Placar titulo={v.titulo} linhas={v.linhas} f={f} dur={c.dur} memeAt={memesOver[0]?.at} /> : null}
        {v?.tipo === 'encerramento' ? (
          <Encerramento
            titulo={v.titulo}
            sub={v.sub}
            esquerda={v.esquerda}
            direita={v.direita}
            rodape={v.rodape}
            f={f}
            dur={c.dur}
            comMeme={temMemeDireitaAgora}
          />
        ) : null}
        {v?.tipo === 'comentarios' ? (
          <AbsoluteFill style={{background: '#0b1428'}}>
            <AbsoluteFill style={{transform: `scale(${0.9 + 0.03 * clamp01(f / Math.max(1, c.dur))})`}}>
              <AU2Comentarios comentarios={v.comentarios} passo={Math.max(24, Math.floor((c.dur - 50) / Math.max(1, v.comentarios.length)))} />
            </AbsoluteFill>
          </AbsoluteFill>
        ) : null}
      </AbsoluteFill>

      {!v && c.hud !== false ? (
        <>
          <Barra partida={log.partida} T={T} t={tq} limite={log.cfg.limite} />
          {!humanoStatus.vivo ? <ModoEspectador ejetado={humanoStatus.ejetado} f={f} /> : null}
          {tagCamAtiva ? <TagCam texto={tagCamAtiva} abaixoEspectador={!humanoStatus.vivo} /> : null}
          {tq.sab ? <AlertaSabotagem sab={tq.sab} f={f} /> : null}
          <Vivos t={tq} />
          <Feed eventos={log.eventos} T={T} segredo={c.segredo} esconder={temMemeDireitaAgora || Boolean(c.semFeed)} />
        </>
      ) : null}

      {c.over.map((o, i) => {
        if (o.tipo === 'fala' || o.tipo === 'pensa' || o.tipo === 'chat') {
          const est = estadoDe(o.cor);
          const jog = J[o.cor];
          const ehHumano = Boolean(jog?.ehHumano || o.cor === hCor);
          // Em cenas de reuniao/votos, se um meme compacto entrar junto com o balao, o balao abre espaco lateral
          const memeLadoBalao = ehReuniao || ehVotos ? memeLadoPara(o) : null;
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <SeqBalao
                o={o}
                modelo={jog?.modelo ?? ''}
                ehHumano={ehHumano}
                vivo={est ? est.vivo && !est.ejetado : true}
                ejetado={Boolean(est?.ejetado)}
                papel={c.segredo ? undefined : est?.papel ?? jog?.papel}
                time={c.segredo ? undefined : est?.time ?? jog?.time}
                memeLado={memeLadoBalao}
              />
            </Sequence>
          );
        }
        if (o.tipo === 'selo') {
          const temBalaoS = falasOver.some((x) => sobrepoe(o, x));
          const temNumS = c.over.some((x) => x.tipo === 'numero' && sobrepoe(o, x));
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <SeqSelo texto={o.texto} cor={o.cor} memeLado={memeLadoPara(o)} baixo={temNumS} sobreVotos={ehVotos} temBalao={temBalaoS} topo={ehReuniao ? 690 : v?.tipo === 'placar' ? 190 : v?.tipo === 'elenco' ? 925 : v?.tipo === 'ejecao' ? 110 : undefined} />
            </Sequence>
          );
        }
        if (o.tipo === 'meme') {
          const {temBalaoM, temNumeroM, temSeloM} = conflitoNo(o);
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <MemeSafe
                info={o.info}
                dur={o.dur}
                pos={o.pos ?? 'right'}
                modo={modoMeme}
                temBalao={temBalaoM}
                temNumero={temNumeroM}
                temSelo={temSeloM}
              />
            </Sequence>
          );
        }
        if (o.tipo === 'numero') {
          const temBalaoN = falasOver.some((x) => sobrepoe(o, x));
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <NumeroHumano texto={o.texto} sub={o.sub} dur={o.dur} sobreVotos={ehVotos} memeLado={memeLadoPara(o)} temBalao={temBalaoN} topo={v?.tipo === 'ejecao' ? 40 : undefined} />
            </Sequence>
          );
        }
        if (o.tipo === 'marco') {
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <SeqCap titulo={o.titulo} sub={o.sub} dur={o.dur} />
            </Sequence>
          );
        }
        if (o.tipo === 'fim') {
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <SeqFim o={o} />
            </Sequence>
          );
        }
        if (o.tipo === 'ideia') {
          return (
            <Sequence key={i} from={o.at} durationInFrames={o.dur}>
              <SeqIdeia o={o} />
            </Sequence>
          );
        }
        return null;
      })}

      {c.audio.map((a, i) => (
        <Sequence key={`a${i}`} from={a.at}>
          <Audio src={staticFile(a.src)} volume={a.vol ?? 1} />
        </Sequence>
      ))}

      {/* Pulso vermelho de alarme de Reator nas bordas */}
      {!v && alarmeReator ? (
        <AbsoluteFill style={{pointerEvents: 'none', boxShadow: `inset 0 0 ${115 + Math.sin(f / 4.5) * 32}px rgba(220,24,38,${0.28 + 0.14 * Math.sin(f / 4.5)})`}} />
      ) : null}

      {c.segredo ? (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 14, background: 'linear-gradient(180deg, rgba(2,4,12,0.85), transparent)', pointerEvents: 'none'}} />
          <div style={{position: 'absolute', right: 28, bottom: 16, display: 'inline-flex', alignItems: 'center', gap: 8, background: 'rgba(10,14,28,0.84)', border: '2px solid rgba(192,132,252,0.65)', borderRadius: 10, padding: '4px 14px', fontFamily: "'Poppins', 'Inter', sans-serif", fontWeight: 800, fontSize: 16, letterSpacing: 2, color: '#e9d5ff', pointerEvents: 'none'}}>
            <span style={{width: 8, height: 8, borderRadius: 99, background: '#c084fc'}} />
            ABERTURA · SEM SPOILER
          </div>
        </>
      ) : null}

      <AbsoluteFill style={{background: '#fff', opacity: flash, pointerEvents: 'none'}} />
    </AbsoluteFill>
  );
};

const SeqBalao: React.FC<{
  o: FalaOver;
  modelo: string;
  ehHumano: boolean;
  vivo: boolean;
  ejetado: boolean;
  papel?: string;
  time?: string;
  memeLado?: 'left' | 'right' | null;
}> = ({o, modelo, ehHumano, vivo, ejetado, papel, time, memeLado}) => (
  <Balao
    k={o.tipo}
    cor={o.cor}
    modelo={modelo}
    ehHumano={ehHumano}
    vivo={vivo}
    ejetado={ejetado}
    papel={papel}
    time={time}
    texto={o.texto}
    f={useCurrentFrame()}
    dur={o.dur}
    memeLado={memeLado}
  />
);

const SeqSelo: React.FC<{
  texto: string;
  cor?: string;
  memeLado?: 'left' | 'right' | null;
  baixo?: boolean;
  sobreVotos?: boolean;
  temBalao?: boolean;
  topo?: number;
}> = ({texto, cor, memeLado, baixo, sobreVotos, temBalao, topo}) => (
  <Selo texto={texto} cor={cor} memeLado={memeLado} baixo={baixo} sobreVotos={sobreVotos} temBalao={temBalao} topo={topo} f={useCurrentFrame()} />
);

const SeqCap: React.FC<{titulo: string; sub?: string; dur: number}> = ({titulo, sub, dur}) => (
  <Capitulo titulo={titulo} sub={sub} f={useCurrentFrame()} dur={dur} />
);

const SeqFim: React.FC<{o: {dur: number; titulo: string; sub?: string; cor?: string}}> = ({o}) => (
  <FimPartida titulo={o.titulo} sub={o.sub} cor={o.cor} f={useCurrentFrame()} dur={o.dur} />
);

const SeqIdeia: React.FC<{o: {dur: number; autor: string; oque?: string}}> = ({o}) => (
  <Ideia autor={o.autor} oque={o.oque} f={useCurrentFrame()} dur={o.dur} />
);

const SeqTrans: React.FC<{tipo: TipoTransicao}> = ({tipo}) => <TransicaoHumano tipo={tipo} f={useCurrentFrame()} />;

export const AUHumanoVideo: React.FC<{tl: TL | null}> = ({tl}) => {
  const [logs, setLogs] = useState<Record<number, Log> | null>(null);
  const [h] = useState(() => delayRender('logs au_humano'));

  useEffect(() => {
    (async () => {
      const partidas = tl?.cenas?.length
        ? Array.from(new Set(tl.cenas.map((c) => c.partida))).sort((a, b) => a - b)
        : [1, 2, 3, 4, 5];
      const out: Record<number, Log> = {};
      for (const n of partidas) {
        out[n] = await (await fetch(staticFile(`au_humano/partida${n}.json`))).json();
      }
      setLogs(out);
      continueRender(h);
    })();
  }, [h, tl]);

  if (!tl || !logs) return null;
  const inicios: number[] = [];
  let ini = 0;
  for (const c of tl.cenas) {
    inicios.push(ini);
    ini += c.dur;
  }
  const logFallback = logs[1] ?? Object.values(logs)[0];

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {tl.cenas.map((c, i) => {
        const logPartida = logs[c.partida] ?? logFallback;
        return (
          <Sequence key={c.id} from={inicios[i]} durationInFrames={c.dur}>
            <CenaView c={c} log={logPartida} elenco={logPartida} />
          </Sequence>
        );
      })}
      {tl.cenas.map((c, i) =>
        c.entrada ? (
          <Sequence key={`t${c.id}`} from={Math.max(0, inicios[i] - 22)} durationInFrames={DUR_TRANS_HUMANO}>
            <SeqTrans tipo={c.entrada} />
          </Sequence>
        ) : null
      )}
    </AbsoluteFill>
  );
};
