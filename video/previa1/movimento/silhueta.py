# silhueta.py CLIPE (usa o que estiver em resultado/clipes): recorta os bichos no 3D e em cada resultado (SAM 2.1, Apache 2.0) e compara quadro a quadro
import json, os, sys, glob
import cv2, numpy as np, torch
from transformers import Sam2VideoModel, Sam2VideoProcessor
import real
from PIL import Image
# caixa de cada bicho no quadro 0, em 1280x720: x1, y1, x2, y2
CX = {"taru_p4": [[295, 20, 1250, 565]], "taru_p3": [[160, 0, 1145, 540]], "taru_patas": [[0, 0, 885, 390]], "taru_cava": [[90, 10, 1130, 580]], "taru_chega": [[350, 290, 975, 520]], "polvo_anda": [[130, 165, 1060, 635]], "polvo_perto": [[195, 10, 1279, 719]], "pinguim_perto": [[125, 285, 315, 630], [310, 250, 515, 540], [315, 320, 565, 719], [605, 180, 765, 590], [700, 280, 935, 695]],
      "pinguim_aberto": [[405, 400, 515, 590], [520, 405, 625, 590], [620, 375, 720, 590], [810, 415, 960, 595]], "caranguejo_perto": [[0, 0, 1110, 560]]}
nome = sys.argv[1]
if not glob.glob(f"resultado/clipes/{nome}__*.mp4"): print("sem resultado deste clipe ainda"); sys.exit()
D = "cuda" if torch.cuda.is_available() else "cpu"; M = "facebook/sam2.1-hiera-tiny"; R = "de431c4043854a71d8101e17995dfe596bf101a5"; W, H = 1280, 720; SAI = "saida_silhueta"; os.makedirs(SAI, exist_ok=True)
m = Sam2VideoModel.from_pretrained(M, revision=R).to(D).eval(); pr = Sam2VideoProcessor.from_pretrained(M, revision=R)
def mascaras(fr):
    s = pr.init_video_session(video=[Image.fromarray(f) for f in fr], inference_device=D, dtype=torch.float32); n = len(CX[nome])
    pr.add_inputs_to_inference_session(inference_session=s, frame_idx=0, obj_ids=list(range(1, n + 1)), input_boxes=[CX[nome]]); r = np.zeros((len(fr), H, W), bool)
    with torch.inference_mode():
        m(inference_session=s, frame_idx=0)
        for o in m.propagate_in_video_iterator(s): r[o.frame_idx] = pr.post_process_masks([o.pred_masks], original_sizes=[[H, W]], binarize=True)[0].cpu().numpy().reshape(-1, H, W).any(0)
    return r
def padrao(f):  # todo clipe no mesmo enquadramento de 1280x720, desfazendo o corte de borda feito na entrada da IA
    h, w = f.shape[1:3]; e = max(w / W, h / H); nw, nh = min(W, round(w / e)), min(H, round(h / e)); x, y = (W - nw) // 2, (H - nh) // 2
    return np.stack([cv2.copyMakeBorder(cv2.resize(q, (nw, nh), interpolation=cv2.INTER_AREA if e > 1 else cv2.INTER_CUBIC), y, H - nh - y, x, W - nw - x, cv2.BORDER_REPLICATE) if (nw, nh) != (w, h) or x or y else q for q in f])
def chao(fr, mk):  # pontos do chao (fora do bicho) seguidos por 12 quadros: quantos ficam firmes e quanto escorregam
    g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in fr]; viv, tre = [], []; lk = dict(winSize=(15, 15), maxLevel=2)
    for a in range(0, len(g) - 12, 8):
        z = (cv2.dilate(mk[a:a + 13].any(0).astype(np.uint8), np.ones((41, 41))) == 0).astype(np.uint8); z[:H * 45 // 100] = 0; p = cv2.goodFeaturesToTrack(g[a], 500, .005, 9, mask=z)
        if p is None or len(p) < 30: continue
        x = p; bom = np.ones(len(p), bool)
        for k in range(a, a + 12): x, o, _ = cv2.calcOpticalFlowPyrLK(g[k], g[k + 1], x, None, **lk); bom &= o.ravel() == 1
        y = x
        for k in range(a + 12, a, -1): y, o, _ = cv2.calcOpticalFlowPyrLK(g[k], g[k - 1], y, None, **lk); bom &= o.ravel() == 1
        bom &= np.hypot(*(y - p).reshape(-1, 2).T) < 1.0; viv.append(bom.mean())
        if bom.sum() < 30: continue
        T, _ = cv2.estimateAffinePartial2D(p[bom], x[bom], ransacReprojThreshold=2); tre.append(float(np.median(np.hypot(*((p[bom].reshape(-1, 2) @ T[:, :2].T + T[:, 2]) - x[bom].reshape(-1, 2)).T))))
    f = lambda v: round(float(np.mean(v)), 3) if v else None
    return dict(chao_pontos_firmes=f(viv), chao_desvio_px=f(tre))
L = {i["nome"]: i for i in json.load(open("lista_real.json"))}; q = next(i["quadros"] for i in L.values() if i["clipe"] == nome and not i.get("vaivem")); E = padrao(real.le_video(f"entrada_real/{nome}.mp4", q)); ME = mascaras(E)
res = [dict(nome="entrada", clipe=nome, area_pct=round(float(ME.mean() * 100), 1), **chao(E, ME))]; print("iou", json.dumps(res[0]), flush=True)
for a in sorted(glob.glob(f"resultado/clipes/{nome}__*.mp4")):
    id_ = os.path.basename(a)[:-4]
    if "longo" in id_: continue
    F = padrao(real.le_video(a, q)); MF = mascaras(F); n = len(F); iou = (ME[:n] & MF).sum((1, 2)) / (ME[:n] | MF).sum((1, 2)).clip(1); c = lambda M: np.array([np.argwhere(x).mean(0) if x.any() else [np.nan] * 2 for x in M]); d = np.hypot(*(c(ME[:n]) - c(MF)).T)
    r = dict(nome=id_, clipe=nome, iou_media=round(float(iou.mean()), 3), iou_pior=round(float(iou.min()), 3), quadro_pior=int(iou.argmin()), iou_fim=round(float(iou[-5:].mean()), 3), centro_desvio_px=round(float(np.nanmean(d)), 1), centro_desvio_max_px=round(float(np.nanmax(d)), 1),
             area_relativa=round(float(MF.sum() / ME[:n].sum()), 3), **chao(F, MF)); res.append(r); print("iou", json.dumps(r), flush=True); lin = []
    for k in [0, n // 3, 2 * n // 3, n - 1, int(iou.argmin()), n // 2]:  # vermelho = contorno do 3D, verde = contorno do resultado
        v = F[k].copy()
        for M_, cor in ((ME, (255, 40, 40)), (MF, (40, 255, 40))): cv2.drawContours(v, cv2.findContours(M_[k].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, cor, 2)
        lin.append(cv2.resize(v, (640, 360), interpolation=cv2.INTER_AREA))
    cv2.imwrite(f"{SAI}/{id_}.jpg", np.concatenate([np.concatenate(lin[j:j + 3], 1) for j in (0, 3)], 0)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump(res, open(f"{SAI}/{nome}.json", "w"), indent=1)
