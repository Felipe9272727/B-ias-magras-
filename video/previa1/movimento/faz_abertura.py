# faz_abertura.py PASTA_ENTRADA VARIANTE MODO [TRECHO]: monta lista_abertura.json com os planos que ja tem base (CHAVE.mp4) e quadro realista (CHAVE_real.png)
import json, os, subprocess, sys
T = "3DREAL. Make it photorealistic. "
FIM = " Real wildlife documentary footage shot on a cinema camera, natural light, sharp fine detail, natural motion blur. Exactly the same animals, limbs, pose, timing and camera movement as the input. Quiet natural ambient sound, no music, no speech."
A = " The ground is real coarse dark volcanic sand made of countless tiny dry grains; every grain is solid and stays fixed in place on the ground, and only the sand that is touched moves, falling as loose dry grains."
V = " There are no animals and no people."
P = {
 "k3_pedra_chegam": "A dry beach of dark volcanic sand with low wind. A low flat empty rock stands close to the lens, out of focus. In the distance two real crabs with pale shells, each with two claws and eight jointed legs, walk sideways toward it; one holds a seashell full of food in its claw. Camera hidden low on the ground." + A,
 "k3_toca_doente": "Seen from very far with a long lens: the dark mouth of a burrow in the sand, and inside its shadow a sick real crab lies down with folded legs, only the front of its shell catching light. Smooth untouched sand in front of it." + A,
 "k3_pedra_larga": "Very close, low on the ground: the pale claw of a real crab sets a seashell filled with bits of seaweed and fish down on top of a flat rock. Another real crab waits behind." + A,
 "k3_pedra_costas": "Two real crabs with pale shells walk away sideways, small in the background. In sharp focus in front, a seashell with bits of seaweed and fish rests on top of a flat rock." + A,
 "k3_pedra_toca": "Wide and empty beach: on the left a flat rock with a seashell of food on top; far away on the right the dark mouth of a burrow with a sick real crab lying still inside. Between them a wide stretch of untouched sand." + A,
 "k3_pedra_de_dentro": "From inside a dark sand burrow looking out: far away, small in the bright daylight, a flat rock with a seashell on top. The rough edges of the burrow are in deep shadow." + A,
 "k3_ensina_cima": "Seen from high above: a community of real crabs with pale shells standing still on the sand, each with two claws and eight jointed legs, black eyes on stalks raised toward the lens. One sick crab lies in the middle with a seashell of food beside it and another crab next to it." + A,
 "k3_concha_perto": "Very close, low on the ground: a seashell with dried bits of seaweed and fish rests on a flat rock in strong sunlight. The empty beach behind is out of focus." + A + V,
 "x1_mundo_cima": "A very high flight over an empty world at dawn: a volcanic coast of dark sand, blue sea with real waves, grassland, forest, pale desert and far away ice and high mountains under soft clouds and haze." + V,
 "k0_olho": "Extreme close up: the two dark eyes of a real crab with a violet brown shell rise on their stalks, wet shell with fine texture and water drops, blurred sea behind.",
 "n0_olho": "Extreme close up in profile: the eye and the black beak of a real African penguin, dense short black and white feathers, snow flakes flying in the wind.",
 "o0_olho": "Extreme close up under water: the eye of a real brown octopus with a horizontal slit pupil, wrinkled living skin with tiny bumps, soft moving sunlight.",
 "m_costa": "A low fast flight over the dark sand of an empty volcanic coast, real waves breaking with white foam, a wide mountain in the background." + A + V,
 "k0_de_cima": "Seen from high above: real crabs with violet brown shells stand still on wet sand, each with two claws and eight jointed legs, black eyes on stalks raised toward the lens." + A,
 "m_junco": "A huge empty field of tall green reeds moving softly in the wind under an open sky, a mountain in the background." + V,
 "m_floresta": "A humid empty forest that runs down to the sea, low mist drifting slowly between the trees, wet leaves, soft light." + V,
 "k0_do_chao": "Low on the ground, from behind a rock: real crabs with violet brown shells go about their life on wet sand, walking and feeding, each with two claws and eight jointed legs; none looks at the lens." + A,
 "m_sol_nasce": "The sun rises over the sea, seen from a dark empty beach, golden low light on wet sand, real gentle waves with thin foam." + A + V,
 "m_recife": "Under water: a shallow empty reef of corals, rocks and pale sand, clear blue water, sunlight patterns dancing on the bottom, tiny floating particles." + V,
}
if __name__ == "__main__":
    pasta, lora, modo = sys.argv[1:4]; tr = int(sys.argv[4]) if len(sys.argv) > 4 else None; L = []; falta = []
    for c, t in P.items():
        v, r = f"{pasta}/{c}.mp4", f"{pasta}/{c}_real.png"
        if not (os.path.exists(v) and os.path.exists(r)): falta.append(c); continue
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip().strip(","))
        L.append(dict(nome=c, clipe=c, lora=lora, modo=modo, real=True, modelo="25", pedido=T + t + FIM, quadros=n, semente=7, **({"trecho": tr, "sobra": 9} if tr and n > tr else {})))
    json.dump(L, open("lista_abertura.json", "w"), indent=1); print(len(L), "planos,", sum(i["quadros"] for i in L), "quadros; faltam", falta)
