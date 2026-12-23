import {APAGA, DUR_D, FILA, QUEM} from './desfile';
console.log(JSON.stringify({DUR: DUR_D, FIM: DUR_D, APAGA, cortes: [...QUEM.map((q) => q.t), FILA], passos: []}));
