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
L = []
def poe(clipe, lora, modo="720", real=True, modelo="25", quadros_=None, **k):
    n = f"{clipe}__{lora}{'' if real else '_sem'}{'' if modo == '720' else '_' + modo}{'' if modelo == '25' else '_ltx23'}{'_' + k['marca'] if 'marca' in k else ''}"
    L.append(dict(nome=n, clipe=clipe, lora=lora, modo=modo, real=real, modelo=modelo, pedido=T + P[clipe][0] + FIM, quadros=quadros_ or P[clipe][1], semente=7, **{a: b for a, b in k.items() if a != "marca"}))
for c in ("taru_cava", "polvo_anda", "pinguim_perto"): poe(c, "light"); poe(c, "strong-v2")
poe("taru_cava", "strong-v2", "1080"); poe("polvo_anda", "strong-v2", "1080")
for c in ("taru_chega", "polvo_perto", "pinguim_aberto", "caranguejo_perto"): poe(c, "light"); poe(c, "strong-v2")
for c in ("taru_cava", "taru_chega"): poe(c, "light", real=False); poe(c, "strong-v2", real=False)
# quantos quadros cabem de uma vez (8 s e 15 s) e a emenda de trechos
for m_, q_ in (("longo8", 241), ("longo15", 449)): poe("taru_cava", "strong-v2", marca=m_, quadros_=q_, vaivem=121)
poe("taru_cava", "strong-v2", marca="emenda9", trecho=65, sobra=9); poe("taru_cava", "strong-v2", marca="emenda1", trecho=65, sobra=1)
poe("taru_cava", "strong-v2", "1080r")                                  # a ampliacao tambem olhando o 3D
poe("taru_cava", "strong-v2", marca="anc", agendador="ancestral")
poe("pinguim_perto", "strong-v2", "1080")
poe("taru_cava", "light", modelo="23"); poe("taru_cava", "strong-v2", modelo="23"); poe("polvo_anda", "strong-v2", modelo="23")
json.dump(L, open("lista_real.json", "w"), indent=1, ensure_ascii=False); print(len(L)); [print(i["nome"]) for i in L]
