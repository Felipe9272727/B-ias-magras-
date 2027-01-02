# monta lista_real.json: o teste "3D simples + IA" (LTX-2.5 destilada com a LoRA 3DREAL por cima)
import json
T = "3DREAL. Make it photorealistic. "
FIM = " Real wildlife documentary footage shot on a cinema camera, natural light, sharp fine detail, natural motion blur. Exactly the same animals, limbs, pose, timing and camera movement as the input. Quiet natural ambient sound, no music, no speech."
AREIA = " The ground is real coarse dark volcanic sand made of countless tiny dry grains and a few pale shell crumbs; every grain is solid and stays fixed in place on the ground, and only the sand that is touched moves, falling as loose dry grains."
P = {
 "taru_cava": ("A real ghost crab with a dark brown shell, a rust orange rim, two black eyes on stalks, two big ivory claws and eight ivory jointed walking legs digs in the sand. The two claws scoop and push sand over a small bundle of twisted green seaweed lying in a shallow pit until the bundle is buried. Close shot, the camera drifts very slowly." + AREIA, 121),
 "taru_chega": ("A real ghost crab with a dark brown shell, a rust orange rim, two black eyes on stalks, two big ivory claws and eight ivory jointed walking legs walks sideways over a dark beach, holding a small bundle of twisted green seaweed between its claws. Wide shot, clear pale blue sky, soft hill of sand on the horizon, the camera follows slowly." + AREIA, 113),
 "polvo_anda": ("A real blue ringed octopus with warm brown wet skin, small skin bumps, bright blue rings and one round golden yellow ring around its eye walks on eight arms across the sandy sea floor; a second octopus with blue rings follows behind it. Each arm has rows of pale suckers. Clear shallow turquoise water, tall kelp, soft moving sunlight patterns on pale solid sand with fine grains that stay in place, tiny floating particles. The camera moves slowly.", 49),
 "polvo_perto": ("A real blue ringed octopus with warm brown wet skin, small skin bumps, bright blue rings and one round golden yellow ring around one eye turns slowly in front of the camera, its thick arms with rows of pale suckers curling and stepping. Close shot in clear deep turquoise water, blurred kelp behind, tiny floating particles, soft sun rays.", 73),
 "pinguim_perto": ("Five real black footed penguins with dense short black and white feathers, black beaks and black feet stand in a circle on a snow field, turning their heads and shifting their weight; the tallest one has a thin golden band across its chest. Snow dusted brown rocks behind them. The snow is real packed snow with a fine sparkling crust that stays firm and fixed in place, with soft blue shadows in low warm sunlight. The camera orbits slowly.", 105),
 "pinguim_aberto": ("Five real black footed penguins with dense black and white feathers stand on a wide flat snow field; the tallest one in the middle has a thin golden band across its white chest. Behind them a huge dark rock wall covered with snow, and thin snow mist drifting slowly along its base. The snow is real packed snow with fine texture that stays firm and fixed in place. Wide shot, low warm sunlight, the camera moves very slowly.", 97),
 "caranguejo_perto": ("A real beach crab with a brown green shell, two big pale claws raised and orange jointed walking legs walks sideways and turns around over wet sand with a thin film of water and green algae; one big claw carries a thin golden spiral mark. Other crabs stand out of focus behind it, blurred brown rocks and tide pools. Close low shot, warm sunlight, real water reflections that stay calm.", 81),
}
# o que a areia empurrada faz: A diz tambem o que nao pode (sem poeira, sem fumaca); B so afirma
CORPO = P["taru_cava"][0].split(" The ground is real")[0]
AR_A = " Coarse black volcanic sand. The crab physically pushes loose, individually visible sand grains into small granular piles. Sand crumbles, rolls and settles under gravity. Preserve the original claw geometry and ground displacement. No smoke, no liquid, no mud, no dust clouds."
AR_B = " The ground is damp, coarse, heavy black volcanic sand with a few pale shell crumbs, solid and fixed in place. Where a claw pushes, a small crumbling heap of thick wet gravel like grains builds up in front of the claw tip, and single sharp grains roll down its slope and come to rest."
P["areia_a"], P["areia_b"] = (CORPO + AR_A, 121), (CORPO + AR_B, 121); P["taru_p4"] = (P["taru_cava"][0], 177)
P["taru_patas"] = ("Close shot low over the beach of a real ghost crab walking sideways to the right, its two big mottled ivory claws hanging in front and its brown jointed hairy walking legs stepping one after another, each pointed foot pressing a small hole in the sand, hard low sunlight and long sharp shadows. The camera follows slowly." + AR_A.replace("The crab physically pushes", "Each foot physically pushes").replace("original claw geometry", "original leg and claw geometry"), 119)
P4_ = "A real ghost crab with a dark brown shell with an orange rim, two amber eyes, two big mottled ivory claws, a pale golden spiral mark on the nearer claw and dark brown jointed hairy walking legs digs in the sand. The two claws scoop and push sand over a small bundle of twisted dark seaweed lying in a shallow pit until the bundle is buried. Close shot, the camera drifts very slowly, hard low sunlight."
P["taru_p3"] = (P4_.replace("digs in the sand. The two claws scoop and push sand over a small bundle of twisted dark seaweed lying in a shallow pit until the bundle is buried. Close shot,", "lowers a small bundle of twisted olive seaweed into a shallow pit in the sand and lets it go, then lifts its claws. Seen from above, close shot,") + AR_A, 68)
P["taru_p4"], P["p4_a"] = (P4_ + AREIA, 144), (P4_ + AR_A, 144)
import os
L = []
def poe(clipe, lora, modo="720", real=True, modelo="25", quadros_=None, **k):
    n = f"{clipe}__{lora}{'' if real else '_sem'}{'' if modo == '720' else '_' + modo}{'' if modelo == '25' else '_ltx23'}{'_' + k['marca'] if 'marca' in k else ''}"
    L.append(dict(nome=n, clipe=clipe, lora=lora, modo=modo, real=real, modelo=modelo, pedido=T + P[k.pop("texto", clipe)][0] + FIM, quadros=quadros_ or P[clipe][1], semente=7, **{a: b for a, b in k.items() if a != "marca"}))
if os.path.exists("entrada_real/taru_p4.mp4"):  # base nova, com areia de graos; muda uma coisa por vez
    poe("taru_p4", "strong-v2"); poe("taru_p4", "strong-v2", texto="p4_a", marca="texto"); poe("taru_p4", "strong-v2", texto="p4_a", marca="texto_forca07", forca=0.7)
    poe("taru_p4", "light", texto="p4_a", marca="texto"); poe("taru_p4", "strong-v2", texto="p4_a", marca="texto_espera", espera=8)
if os.path.exists("entrada_real/taru_p3.mp4"): poe("taru_p3", "strong-v2")  # plano anterior ao P4: o bicho continua o mesmo?
poe("taru_cava", "strong-v2")                                            # igual ao da T4, so que em 1280x704: o tamanho resolve?
if os.path.exists("entrada_real/taru_patas.mp4"):  # por cima do 3D final (pele e areia prontas), com o primeiro quadro do proprio render: melhora, empata ou estraga?
    for l in ("light", "strong-v2"): poe("taru_patas", l)
poe("taru_cava", "strong-v2", texto="areia_a", marca="texto"); poe("taru_cava", "strong-v2", texto="areia_a", marca="texto_forca07", forca=0.7)
poe("taru_cava", "strong-v2", texto="areia_b", marca="textoB"); poe("taru_cava", "strong-v2", texto="areia_a", marca="texto_espera", espera=8); poe("taru_cava", "light", texto="areia_a", marca="texto")
for c in ("polvo_anda", "pinguim_perto"): poe(c, "strong-v2"); poe(c, "light")
poe("taru_cava", "strong-v2", "1080"); poe("polvo_anda", "strong-v2", "1080")
for c in ("taru_chega", "polvo_perto", "pinguim_aberto", "caranguejo_perto"): poe(c, "light"); poe(c, "strong-v2")
for c in ("taru_cava", "taru_chega"): poe(c, "light", real=False); poe(c, "strong-v2", real=False)
# quantos quadros cabem de uma vez (8 s e 15 s) e a emenda de trechos
for m_, q_ in (("longo8", 241), ("longo15", 449)): poe("taru_cava", "strong-v2", marca=m_, quadros_=q_, vaivem=121)
poe("taru_cava", "strong-v2", marca="emenda9", trecho=65, sobra=9); poe("taru_cava", "strong-v2", marca="emenda1", trecho=65, sobra=1)
poe("taru_cava", "light"); poe("taru_cava", "strong-v2", "1080r")                                  # a ampliacao tambem olhando o 3D
poe("taru_cava", "strong-v2", marca="anc", agendador="ancestral")
poe("pinguim_perto", "strong-v2", "1080")
poe("taru_cava", "light", modelo="23"); poe("taru_cava", "strong-v2", modelo="23"); poe("polvo_anda", "strong-v2", modelo="23")
frente = ["taru_p4__strong-v2", "taru_p4__strong-v2_texto", "taru_patas__light", "taru_patas__strong-v2", "taru_p4__strong-v2_texto_forca07", "taru_p3__strong-v2", "taru_p4__light_texto", "taru_cava__strong-v2"]; L.sort(key=lambda i: frente.index(i["nome"]) if i["nome"] in frente else 99)
json.dump(L, open("lista_real.json", "w"), indent=1, ensure_ascii=False); print(len(L)); [print(i["nome"]) for i in L]
