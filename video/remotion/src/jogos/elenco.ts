// Elenco de "OS JOGOS DA INFÂNCIA": 12 IAs. As 6 que vieram do Porão mantêm o mesmo visual (continuidade).
// As 6 novas têm visual próprio; cabelos/acessórios novos são desenhados por cima pelo Jogador (jogos/Jogador.tsx).
// A cor de cada IA é a cor da camisa (manga) e da faixa do colete de Educação Física.
import {VISUAIS, Visual} from '../porao/Pessoa';

// Acessórios desenhados por cima da Pessoa (sem editar o Pessoa.tsx)
export type ExtraJogos =
  | 'flor' // flores de cerejeira no coque (haiku)
  | 'ondulado' // cabelo longo ondulado próprio, atrás e na frente (sonnet)
  | 'tiara' // faixa de cabelo com laço (sonnet)
  | 'sardas'
  | 'gorro' // gorro listrado com pompom (inkling)
  | 'tinta' // mancha de tinta na bochecha (inkling)
  | 'chiquinhas' // marias-chiquinhas fofas (gemma)
  | 'topete' // topete em forma de chama (ember)
  | 'fuligem' // risco de fuligem na bochecha (ember)
  | 'bone' // boné virado pra trás com raio (hy4flash)
  | 'curativo'; // bandaid no nariz (hy4flash)

export type MembroElenco = {
  id: string;
  nome: string; // nome na tela
  cor: string; // cor da IA (camisa, faixa do colete, HUD)
  numero: number; // número do colete
  visual: Visual;
  extras: ExtraJogos[];
};

const novo = (v: Visual): Visual => v;

export const ELENCO_JOGOS: MembroElenco[] = [
  {
    id: 'haiku', nome: 'Haiku', cor: '#ec4899', numero: 1, extras: ['flor'],
    visual: novo({pele: '#f6d5b8', cabelo: 'coque', corCabelo: '#1d1a2e', camisa: '#ec4899', calca: '#334155', sapato: '#3a2a1e', olhos: '#3b2a1c', cilios: true, corpo: 0.88, mandibula: 'fino', sorrisoCanto: true}),
  },
  {
    id: 'sonnet', nome: 'Sonnet', cor: '#facc15', numero: 2, extras: ['ondulado', 'tiara', 'sardas'],
    visual: novo({pele: '#f4c7a4', cabelo: 'careca', corCabelo: '#c2531f', camisa: '#facc15', calca: '#2f4f7f', sapato: '#2b1d14', olhos: '#3f8f4a', cilios: true, corpo: 0.96, mandibula: 'fino', relogio: true}),
  },
  {id: 'qwen', nome: 'Qwen', cor: VISUAIS.qwen.camisa, numero: 3, extras: [], visual: VISUAIS.qwen},
  {id: 'luna', nome: 'Luna', cor: VISUAIS.luna.camisa, numero: 4, extras: [], visual: VISUAIS.luna},
  {id: 'mimo', nome: 'MiMo', cor: VISUAIS.mimo.camisa, numero: 5, extras: [], visual: VISUAIS.mimo},
  {id: 'glm', nome: 'GLM', cor: VISUAIS.glm.camisa, numero: 6, extras: [], visual: VISUAIS.glm},
  {id: 'deepseek', nome: 'DeepSeek', cor: VISUAIS.deepseek.camisa, numero: 7, extras: [], visual: VISUAIS.deepseek},
  {id: 'minimax', nome: 'MiniMax', cor: VISUAIS.minimax.camisa, numero: 8, extras: [], visual: VISUAIS.minimax},
  {
    id: 'inkling', nome: 'Inkling', cor: '#06b6d4', numero: 9, extras: ['gorro', 'tinta'],
    visual: novo({pele: '#c08a5e', cabelo: 'careca', corCabelo: '#2b1b12', camisa: '#06b6d4', calca: '#44403c', sapato: '#1f2937', olhos: '#2b1a10', corpo: 0.94, mandibula: 'normal', nervoso: true}),
  },
  {
    id: 'gemma', nome: 'Gemma', cor: '#c026d3', numero: 10, extras: ['chiquinhas'],
    visual: novo({pele: '#8a5a3c', cabelo: 'careca', corCabelo: '#1a1020', camisa: '#c026d3', calca: '#1e293b', sapato: '#3a2a1e', olhos: '#24150d', cilios: true, brincos: true, corpo: 0.92, mandibula: 'fino', saia: true}),
  },
  {
    id: 'ember', nome: 'Ember', cor: '#9a4a1c', numero: 11, extras: ['topete', 'fuligem'],
    visual: novo({pele: '#f0c29a', cabelo: 'careca', corCabelo: '#d9441c', camisa: '#9a4a1c', calca: '#3f3a36', sapato: '#221811', olhos: '#6b3a16', corpo: 1.16, mandibula: 'largo', mangaCurta: true}),
  },
  {
    id: 'hy4flash', nome: 'HY4 Flash', cor: '#e2e8f0', numero: 12, extras: ['bone', 'curativo'],
    visual: novo({pele: '#d9a57a', cabelo: 'careca', corCabelo: '#17120e', camisa: '#e2e8f0', calca: '#0f3b5f', sapato: '#dc2626', olhos: '#3a2618', corpo: 0.86, mandibula: 'fino'}),
  },
];

export const IDS_JOGOS = ELENCO_JOGOS.map((m) => m.id);
export const membro = (id: string): MembroElenco => ELENCO_JOGOS.find((m) => m.id === id) ?? ELENCO_JOGOS[0];
export const corJogo = (id: string) => membro(id).cor;
export const nomeJogo = (id: string) => membro(id).nome;
// cor de texto que contrasta com a cor da IA (HY4 Flash é branco, Sonnet é amarelo)
export const tintaSobre = (cor: string) => {
  const h = cor.replace('#', '');
  const r = parseInt(h.slice(0, 2), 16);
  const g = parseInt(h.slice(2, 4), 16);
  const b = parseInt(h.slice(4, 6), 16);
  return 0.299 * r + 0.587 * g + 0.114 * b > 160 ? '#2a1d14' : '#ffffff';
};
