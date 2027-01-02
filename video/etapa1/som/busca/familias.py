# Procura por palavra em cada familia de som e mostra os melhores pela ficha (titulo vale mais que etiqueta, que vale mais que descricao)
import sys, re, gzip
F = {
 'pata_areia': (r'hermit crab|crab.{0,20}(walk|step|foot|leg|scuttl|run|crawl)|(walk|step|foot|scuttl|crawl).{0,20}crab|(insect|beetle|spider|tarantula|lizard|mouse|rat|bird|small animal|creature|critter|bug|claw|paw|hamster|turtle|tortoise|dog|cat|chicken|hedgehog).{0,25}(walk|step|foot|scuttl|scurr|crawl|scratch)|(tap|touch|finger|poke|pat|scratch|brush|drag|scrap)\w*.{0,20}\bsand|\bsand.{0,20}(tap|touch|finger|poke|pat|scratch|brush|drag|scrap|step|foot|walk|crunch|hit|impact|grit|foley)|scuttl|scurr|skitter', r'zombie|monster|song|music|beat|loop|drum|synth'),
 'unha_pedra': (r'(shell|seashell|clam|mussel|oyster|snail|conch|nail|claw|pebble|stone|rock|nut|bone|tooth|antler|horn).{0,20}(tap|click|clack|knock|hit|tick|rattl|scrap|scratch|clink)|(tap|click|clack|knock|tick|rattl|scrap|scratch|clink)\w*.{0,20}(shell|seashell|clam|mussel|oyster|snail|conch|claw|pebble|stone|rock|bone|antler)', r'guitar|music|synth|drum|shotgun|mouse click|artillery|gun|bell|shotshell'),
 'casca_estalo': (r'(crab|lobster|shrimp|prawn|crawfish|crayfish|egg|nut|walnut|pistachio|peanut|snail|insect|turtle|cicada|chitin|carapace|exoskeleton).{0,20}(shell|crack|claw|break|crunch|leg|peel|snap|creak|open|click)|nutcracker|pincer|chitin|exoskeleton|(crack|break|crunch|snap|creak)\w*.{0,20}(shell|crab|lobster|walnut|pistachio|chitin)|crab claw', r'synth|music|drum|gun'),
 'areia_cai': (r'(pour|fall|trickl|slid|shovel|dig|scoop|drop|spill|sift|sprinkl|dump|throw|flow|stream|cascad|bury|sweep)\w*.{0,20}\bsand\b|\bsand\b.{0,20}(pour|fall|trickl|slid|shovel|dig|scoop|drop|spill|sift|sprinkl|dump|throw|flow|stream|cascad|bury|sweep|grain)|hourglass|sandbox|sand pit', r'synth|music|drum|sandbox game'),
 'alga_seca': (r'seaweed|kelp|dry lea(f|ves)|dried lea(f|ves)|leaf crunch|lea(f|ves).{0,15}(crunch|crumpl|crush|rustl|squeez|scrunch)|(crunch|crumpl|crush|rustl|squeez|scrunch)\w*.{0,15}(lea(f|ves)|straw|hay|husk|grass)|corn husk|dry grass|dried grass|straw.{0,10}(rustl|crunch)|hay.{0,10}(rustl|crunch)', r'music|synth|walk|footstep|running'),
 'vento': (r'(beach|coast|sea|ocean|dune|desert|sand|shore|island|cliff|grass|soft|light|gentle|low|steady).{0,20}(wind|breeze)|(wind|breeze)\w*.{0,20}(beach|coast|sea|ocean|dune|desert|sand|shore|island|grass)', r'music|synth|chime|instrument|windshield|window|winding|turbine|generator|sci-?fi|pad|drone|horror'),
 'mar_longe': (r'(distant|far|faraway|distance|remote).{0,25}(sea|ocean|surf|waves|beach|shore)|(sea|ocean|surf|waves|beach|shore)\b.{0,25}(distant|far|distance|from afar|from the dune|dunes)', r'music|synth|farm|radio|voice|people talking|children|traffic|microwave'),
 'onda_areia': (r'swash|backwash|(wave|surf|water|sea|ocean)s?.{0,25}(sand|shore|lapping|wash|reced|retreat|close|gentl|small)|lapping|(gentle|small|little|soft|calm|close).{0,15}(wave|surf)', r'music|synth|square wave|sine|sawtooth|waveform|microwave|sand ?paper|voice|people|children|radio|seagull|gull'),
 'espuma': (r'sea ?foam|\bfoam\b|froth|fizz|(soap|small|tiny|beer|soda|champagne) bubbl|bubbl\w*.{0,15}(pop|fizz|foam|small|tiny)|effervesc|suds', r'synth|music|foam (roller|sword|dart|gun|cup|board|block)|styrofoam|polystyrene|voice|drum'),
}
L = [l.rstrip('\n').split('\t') for l in gzip.open(sys.argv[1], 'rt') if l.strip()]
quer = sys.argv[3].split(',') if len(sys.argv) > 3 else list(F); n = int(sys.argv[2])
print(len(L), 'sons livres na lista')
for f in quer:
    sim, nao = (re.compile(x, re.I) for x in F[f]); R = []; vis = set()
    for r in L:
        if len(r) < 9 or r[0] in vis: continue
        t, g, d = r[6], r[7].replace(',', ' '), r[8]
        if nao.search(t) or nao.search(g): continue
        p = 4 * bool(sim.search(t)) + 2 * bool(sim.search(g)) + 2 * bool(sim.search(d)) + (r[1] == 'CC0') - bool(nao.search(d))
        if p >= 3: R.append((p, r)); vis.add(r[0])
    R.sort(key=lambda x: (-x[0], int(x[1][0])))
    print(f'\n== {f}: {len(R)} achados')
    for p, r in R[:n]: print(p, r[0], r[1].replace('CC ', ''), r[5][:16], '|', r[6][:60], '|', r[8][:150])
