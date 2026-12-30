// Quem é quem no filme: cada nome é o arquivo de uma pessoa (Microsoft Rocketbox, licença MIT).
import {Marca} from './base';
import {Humano} from './gente';
export const ELENCO = ['opus', 'astra', 'neon', 'vendedora', 'primeira', 'func1', 'func2', 'func3', 'func4', 'func5', 'func6', 'fiscal', 'cli1', 'cli2', 'cli3', 'cli4', 'cli5', 'cli6', 'cli7', 'investidor', 'politico', 'vendedor', 'pf1', 'pf2', 'pf3', 'espiao', 'espiao2'];
/** a primeira funcionária é a cozinheira que está com a Opus desde o carrinho; os outros vestem avental e boné da casa */
export const FUNC: Humano[] = [{quem: 'primeira', marca: 'opus', s: 1}, ...[1, 2, 3, 4, 5, 6].map((i): Humano => ({quem: 'func' + i, avental: true, bone: true, s: i + 1}))];
/** gente com o uniforme de uma marca, para encher a firma e a rua */
export const equipe = (n: number, marca: Marca): Humano[] => { const Q = ['func1', 'func2', 'func3', 'func4', 'func5', 'func6', 'cli1', 'cli2', 'cli3', 'cli4', 'cli5', 'cli6', 'cli7']; return Array.from({length: n}, (_, i) => ({quem: Q[(i * 5 + Math.floor(i / 13)) % 13], marca, avental: true, bone: i % 4 !== 3, s: 30 + i})); };
