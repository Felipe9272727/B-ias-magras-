#!/usr/bin/env python3
# Python 3.12, numpy, opencv-python-headless, torch, tapnet[torch].
# API: https://github.com/google-deepmind/tapnet/blob/main/colabs/torch_tapir_demo.ipynb
# Geometria testada com trajetórias sintéticas. Inferência e tempo de CPU não medidos localmente.
# Curvas projetadas em 2D. Ângulos positivos no sentido anti-horário, Y para cima.
# @ indica o eixo da coroa para o manto. A qualidade manual vai de 0 a 1.
# Pontas ocultas e braços cortados pelo enquadramento recebem qualidade menor.

import os

os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import gc
import json
import math
import time
from pathlib import Path
from collections import defaultdict

import cv2
import numpy as np
import torch

try:
    from tapnet.torch import tapir_model
except ImportError:
    from tapnet import tapir_torch as tapir_model

FPS = 30
RES = 256
CHUNK = 16
SEG = 16
ORCAMENTO = 40 * 60
INICIO = time.monotonic()

torch.set_num_threads(4)
torch.set_num_interop_threads(1)
torch.manual_seed(27)
np.random.seed(27)
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)


def marca(texto):
    resultado = {}
    for linha in texto.strip().splitlines():
        linha = linha.strip()
        if not linha:
            continue
        nome, qualidade, *pares = linha.split()
        pontos = np.array(
            [tuple(map(float, par.split(","))) for par in pares],
            dtype=np.float64
        )
        assert pontos.ndim == 2 and pontos.shape[1] == 2, linha
        assert len(pontos) == 2 if nome == "@" else 9 <= len(pontos) <= 14, linha
        assert nome not in resultado, nome
        resultado[nome] = (pontos, float(qualidade))
    return resultado


VIDRO = {
    # 17,5 s
    24: marca("""
    @ 0.78 441,151 507,414
    alto_e 0.59 423,127 397,106 368,88 340,71 311,54 282,39 251,25 221,13 193,3
    alto_d 0.58 446,133 450,117 454,101 458,85 462,68 466,51 470,34 474,18 477,3
    lado_e 0.71 414,156 372,156 330,157 287,160 242,164 197,168 151,171 106,175 65,179 30,183 3,186
    lado_d 0.87 473,139 535,131 596,135 659,149 719,166 773,194 809,236 823,287 825,344 817,400 810,456 809,512 812,556 818,578
    arco_e 0.76 419,190 378,222 333,253 287,289 241,325 196,363 154,402 119,444 89,485 58,523 30,553 5,575
    miolo_e 0.71 444,198 443,244 434,290 422,340 409,392 396,443 381,495 367,548 353,600 339,653 327,695 322,717
    miolo_d 0.75 477,194 493,250 507,306 526,362 551,414 581,465 610,518 632,573 645,630 651,682 664,714 685,717 704,698 699,678
    arco_d 0.74 490,169 527,207 562,258 598,308 633,360 668,409 705,453 743,493 773,535 791,577 807,622 829,664 855,695 875,717
    """),

    # 19,2 s
    75: marca("""
    @ 0.83 482,186 555,509
    alto_e 0.59 467,165 453,146 440,124 430,103 422,81 417,59 411,38 407,18 404,3
    alto_d 0.57 488,169 500,151 512,130 524,108 535,85 545,63 554,41 561,20 568,3
    lado_e 0.89 450,177 397,155 344,134 286,119 229,115 173,127 128,154 99,198 79,249 62,300 40,346 19,376 3,392
    lado_d 0.91 517,168 579,177 642,201 705,228 768,254 826,285 865,326 872,376 861,425 831,468 806,523 786,582 755,611 726,575
    arco_e 0.76 464,224 414,259 363,297 313,337 264,380 220,427 177,474 129,513 86,546 50,581 20,619 4,651
    miolo_e 0.73 489,232 469,284 447,338 431,392 423,450 427,505 444,561 470,607 505,639 537,664 523,689 480,714
    miolo_d 0.77 517,230 503,285 493,342 488,402 493,462 510,521 536,578 563,633 588,681 617,710 653,715 685,691 686,646 656,624
    arco_d 0.72 535,215 573,254 611,304 640,357 660,414 672,471 684,528 697,582 712,633 730,679 753,716
    """),

    # 20,5 s
    114: marca("""
    @ 0.89 503,177 567,502
    alto_e 0.60 483,148 470,131 456,112 445,93 436,74 430,54 425,35 419,18 413,3
    alto_d 0.61 508,146 519,129 529,110 537,90 543,69 548,49 551,31 553,16 555,3
    lado_e 0.73 466,174 425,160 380,144 334,124 286,105 238,87 190,70 144,54 100,39 62,23 35,5
    lado_d 0.96 542,158 614,175 680,213 743,255 807,299 861,342 895,391 900,450 889,510 874,573 861,627 827,649 791,611 809,567
    arco_e 0.79 476,209 431,242 381,276 334,311 288,351 244,393 203,438 162,486 121,533 78,574 38,604 4,628
    miolo_e 0.80 497,222 469,268 443,315 419,365 403,419 395,474 397,531 412,585 437,635 467,673 501,698 539,714
    miolo_d 0.86 523,222 512,275 502,330 493,387 489,447 488,509 492,566 508,623 532,674 564,707 607,716 646,692 655,648 626,618
    arco_d 0.73 550,203 592,246 628,291 655,344 675,395 690,451 700,507 708,561 716,616 720,671 724,717
    """),

    # 22,93 s
    187: marca("""
    @ 0.88 590,191 640,486
    alto_e 0.58 568,163 547,143 525,122 505,100 485,79 466,58 446,37 428,18 411,3
    alto_d 0.59 603,159 615,135 628,112 645,89 664,68 684,48 706,30 728,14 749,3
    lado_e 0.73 552,168 495,150 438,132 379,113 319,94 260,76 202,59 145,43 91,30 42,18 3,10
    lado_d 0.72 625,189 664,191 703,198 747,204 792,211 835,216 878,216 919,212 957,205
    arco_e 0.88 558,224 505,262 453,304 400,350 348,394 297,438 253,489 221,548 201,600 207,635 244,651 269,677 257,707 232,717
    miolo_e 0.96 586,237 546,288 505,338 462,393 419,450 384,510 365,574 370,633 409,671 475,690 544,696 588,671 580,630 542,633
    miolo_d 0.92 612,239 594,294 580,348 579,399 608,431 665,438 720,426 766,435 777,478 749,511 689,529 640,553 623,605 658,645
    arco_d 0.78 631,225 694,251 758,272 822,289 875,315 908,349 910,393 884,438 844,478 798,516 757,563 728,616 704,674 691,717
    """),

    # 23,5 s
    204: marca("""
    @ 0.90 608,188 625,473
    alto_e 0.61 582,151 559,132 535,113 511,94 486,74 462,55 438,35 415,17 397,3
    alto_d 0.62 619,155 629,132 639,111 651,90 664,70 678,51 693,32 708,15 720,3
    lado_e 0.72 565,166 511,151 451,133 389,113 324,93 260,78 196,64 132,49 72,34 27,25 3,20
    lado_d 0.71 646,185 688,192 731,201 774,209 815,216 855,219 895,218 929,215 957,211
    arco_e 0.94 564,229 499,277 433,329 367,382 300,432 233,477 173,518 128,554 116,594 135,628 183,641 241,642 275,653 250,677
    miolo_e 0.97 594,239 549,297 504,356 458,419 410,483 361,544 325,600 324,646 361,672 424,681 485,674 519,648 507,609 467,609
    miolo_d 0.86 623,244 635,299 655,352 686,393 732,412 784,420 832,424 858,439 840,466 792,491 740,519 707,531 685,504 674,486
    arco_d 0.85 649,223 709,252 772,281 834,304 889,326 926,354 938,389 925,423 890,451 835,476 775,512 720,541 655,558 606,608
    """),

    # 24,77 s
    242: marca("""
    @ 0.87 632,188 611,448
    alto_e 0.59 605,154 582,133 557,111 533,90 509,70 484,50 460,32 438,15 423,3
    alto_d 0.59 652,154 667,132 685,111 703,91 720,71 736,51 747,32 754,15 758,3
    lado_e 0.74 590,169 528,141 466,118 402,101 336,96 270,101 205,111 140,116 79,114 31,109 3,106
    lado_d 0.71 668,180 705,187 744,199 783,209 822,218 861,225 900,231 932,233 957,230
    arco_e 0.96 584,227 524,276 463,328 402,380 342,424 277,470 210,515 145,554 90,580 69,604 93,623 151,630 212,632 235,609
    miolo_e 0.96 625,246 578,307 533,365 480,422 427,478 371,534 317,587 282,626 283,649 329,661 386,655 421,634 407,608 379,620
    miolo_d 0.84 650,246 644,294 641,342 650,383 675,413 714,429 760,431 803,423 844,406 880,390 899,384
    arco_d 0.83 681,234 745,263 809,282 870,306 918,340 942,387 953,440 956,489 922,515 865,531 810,546 780,532 780,507 806,507
    """),

    # 26,5 s
    294: marca("""
    @ 0.90 669,184 673,430
    alto_e 0.60 641,153 627,132 611,111 594,91 576,71 555,51 535,32 516,15 502,3
    alto_d 0.60 683,151 691,132 699,111 707,90 714,69 720,49 725,30 730,14 733,3
    lado_e 0.74 621,157 556,136 489,115 420,105 351,104 282,114 215,125 149,133 87,138 37,138 3,136
    lado_d 0.71 712,175 745,184 780,199 815,215 850,227 885,236 917,242 940,243 957,240
    arco_e 0.97 623,232 562,278 500,331 439,387 382,446 325,505 265,538 201,560 137,579 82,590 53,614 76,644 125,667 166,673
    miolo_e 0.94 654,241 623,300 594,364 567,427 541,487 516,541 477,588 426,617 368,625 314,624 287,642 291,680 323,703 350,680
    miolo_d 0.89 679,243 661,287 646,333 639,376 646,419 676,450 718,461 761,455 803,457 841,468 874,481
    arco_d 0.82 712,227 770,252 826,276 881,302 923,336 946,383 952,441 951,500 953,557 957,606 946,654 922,679 905,650 924,634
    """),

    # 29 s
    369: marca("""
    @ 0.88 614,139 679,402
    alto_e 0.58 592,119 583,104 574,89 564,73 551,58 539,42 527,27 515,13 505,3
    alto_d 0.57 621,114 623,98 624,83 626,68 627,53 627,39 625,25 621,13 617,3
    lado_e 0.75 566,104 510,89 451,75 391,71 333,77 272,87 214,96 155,101 98,99 45,92 3,84
    lado_d 0.72 657,133 694,142 734,153 774,168 815,184 855,194 895,201 931,204 957,204
    arco_e 0.97 568,180 509,218 450,263 393,317 341,377 294,436 250,489 203,531 151,551 106,563 93,589 111,628 146,664 166,673
    miolo_e 0.90 600,203 573,252 549,309 530,370 519,433 511,491 493,541 460,576 417,597 371,599 334,593 306,604 304,627 329,636
    miolo_d 0.95 631,207 641,259 647,318 652,374 667,419 695,455 739,481 789,492 831,483 844,461 821,446 784,447 757,458 777,473
    arco_d 0.83 665,187 722,215 782,247 838,280 889,318 927,365 947,421 954,477 957,528 953,581 935,606 908,600 897,564 918,551
    """),

    # Último quadro
    395: marca("""
    @ 0.82 606,115 733,391
    alto_e 0.55 586,92 577,82 568,71 559,59 549,47 539,35 529,23 519,12 512,3
    alto_d 0.54 607,88 605,77 603,66 601,55 599,44 597,33 594,22 591,11 588,3
    lado_e 0.73 557,102 503,109 444,119 386,132 326,140 266,142 206,137 148,129 90,120 36,116 3,118
    lado_d 0.69 653,104 691,119 730,138 771,159 814,180 856,201 897,221 932,237 957,248
    arco_e 0.84 567,160 502,208 442,264 386,328 338,397 300,469 272,536 243,582 204,612 177,634 185,668 219,695 239,716
    miolo_e 0.90 603,185 575,240 551,297 534,359 522,420 515,483 511,544 504,592 486,624 451,629 414,619 385,625 385,641
    miolo_d 0.93 633,193 632,248 639,303 662,355 691,405 728,456 766,501 804,531 834,536 855,514 849,479 827,469 823,490
    arco_d 0.69 665,157 698,185 733,216 769,248 805,280 841,311 878,344 913,376 939,402 957,424
    """)
}


VIDRO.update({
    # marcas extras: trechos em que o rastreio dobrava o braço (92, 152 e 170)
    92: marca("""
    @ 0.88 492,180 575,515
    alto_e 0.60 472,150 460,132 452,112 446,92 441,72 437,52 433,33 429,15 426,3
    alto_d 0.60 497,148 507,128 515,108 523,88 531,68 539,48 546,30 552,14 556,3
    lado_e 0.88 455,175 400,148 345,122 285,100 225,80 165,64 105,60 68,85 60,130 64,190 66,250 62,310 54,370 45,430
    lado_d 0.95 530,160 590,172 655,198 720,232 780,270 835,315 870,365 883,420 870,480 850,540 825,600 790,620 760,580 775,535
    arco_e 0.82 465,210 418,245 370,285 322,325 275,365 232,408 190,452 150,495 108,540 65,580 25,615
    miolo_e 0.78 485,225 460,275 435,325 418,380 408,435 408,490 418,545 435,600 465,650 500,680 545,700
    miolo_d 0.88 512,225 503,280 500,335 498,390 500,445 503,500 515,555 538,610 570,665 615,693 665,680 685,640 655,612 615,630
    arco_d 0.78 540,212 585,250 630,295 662,345 680,395 693,445 703,500 712,555 720,610 726,665 730,715
    """),
    152: marca("""
    @ 0.88 538,180 610,495
    alto_e 0.60 518,150 503,130 490,110 478,92 466,74 455,55 445,36 437,18 430,3
    alto_d 0.60 540,150 530,128 524,105 522,82 530,60 548,40 572,25 600,14 630,7 660,3
    lado_e 0.75 500,172 455,152 400,128 345,103 290,82 235,62 180,44 125,28 70,15 20,5
    lado_d 0.95 577,163 640,182 700,212 760,255 815,300 860,350 895,405 915,465 918,530 900,595 870,645 830,655 800,625 795,585
    arco_e 0.90 510,210 460,245 405,285 355,330 315,385 275,440 230,490 180,535 130,575 80,608 35,635 3,652
    miolo_e 0.80 530,222 500,275 470,330 445,385 425,440 412,500 408,560 415,615 440,655 480,685 520,700
    miolo_d 0.88 555,222 535,280 522,335 512,390 507,445 507,505 510,560 520,620 545,665 590,695 640,690 672,655 668,605 625,590
    arco_d 0.80 585,205 620,245 655,290 682,340 698,390 705,440 708,500 710,560 712,615 712,670 712,716
    """),
    170: marca("""
    @ 0.86 568,190 655,495
    alto_e 0.60 545,155 528,130 510,108 492,88 474,70 458,50 443,32 430,15 420,3
    alto_d 0.60 570,150 556,128 548,104 546,82 556,62 580,45 612,34 645,25 680,16 715,8 740,3
    lado_e 0.75 528,175 470,150 410,127 350,105 290,84 230,64 170,44 110,27 55,12 15,4
    lado_d 0.90 607,170 670,190 735,215 800,240 860,258 915,275 945,310 945,370 930,430 905,490 870,540 835,558 815,530 835,500
    arco_e 0.92 540,218 490,255 435,295 385,335 340,385 295,435 255,480 235,535 232,590 222,635 180,665 120,685 60,698 5,710
    miolo_e 0.88 562,235 530,290 495,340 460,385 435,435 415,490 400,545 395,600 410,645 450,675 505,690 555,692
    miolo_d 0.88 585,235 550,285 515,335 500,385 520,430 570,445 615,475 615,520 580,565 550,610 555,655 605,685 670,680 705,635
    arco_d 0.85 620,215 670,245 725,275 775,310 805,360 812,415 800,470 785,525 765,580 750,635 740,685 735,717
    """)
})

JATO = {
    # 0,2 s
    6: marca("""
    @ 0.94 503,184 592,221
    esquerda 0.86 473,198 457,231 438,264 414,292 384,315 356,340 345,358 343,372 347,386 353,397
    gancho 0.95 484,216 487,252 489,289 485,327 478,363 472,399 465,429 451,450 433,459 422,451 427,432 441,406
    longa 0.80 508,211 516,243 522,275 532,307 546,338 564,363 585,380 596,400 597,422 595,447 590,470 584,487
    fina 0.73 479,184 465,198 450,214 434,229 419,241 404,251 392,260 380,268 371,274
    nuca 0.62 533,158 525,145 515,136 505,128 496,122 489,120 484,124 481,134 480,147 482,158
    lateral 0.59 529,225 541,239 552,252 565,266 579,277 595,285 611,292 626,299 640,306 648,314
    fundo_d 0.48 533,233 549,248 566,259 585,269 605,278 622,284 638,288 649,280 644,265 644,249 651,258 659,281
    """),

    # 3 s
    90: marca("""
    @ 0.95 493,174 585,204
    esquerda 0.84 462,202 444,235 424,265 400,288 371,308 342,331 316,350 299,370 273,386 248,396 216,400 193,394 197,386 213,393
    gancho 0.96 474,208 475,246 475,284 470,321 464,358 458,394 451,422 439,440 420,446 407,436 411,418 428,394
    longa 0.81 495,200 505,235 511,269 520,304 534,335 554,359 573,375 581,397 581,420 577,444 570,469
    fina 0.72 470,176 455,191 440,207 425,222 410,234 395,245 382,252 371,259 363,264
    nuca 0.63 521,148 513,135 501,126 490,118 481,113 475,112 472,119 471,129 471,141 474,151
    lateral 0.62 520,218 533,235 548,250 565,263 581,273 598,282 614,289 626,296 633,304
    fundo_d 0.49 526,210 541,217 558,224 576,231 594,237 611,244 624,251 635,260 644,272
    """),

    # 5 s
    150: marca("""
    @ 0.96 489,172 601,194
    esquerda 0.84 459,198 442,229 424,258 405,279 377,299 349,320 323,340 302,359 283,381 268,394 246,395 221,393 200,397 185,401
    gancho 0.97 470,203 469,238 470,275 471,311 471,348 471,381 466,404 453,420 431,427 415,425 413,414 424,400 441,389
    longa 0.83 492,201 500,234 509,269 519,304 532,336 550,357 565,372 572,393 570,418 564,444 559,469 563,501 585,500 617,510
    fina 0.74 469,169 454,188 438,204 422,217 405,228 391,239 380,248 370,255 363,260
    nuca 0.62 513,140 505,128 495,120 486,114 478,110 474,115 472,125 471,136 470,147 469,156
    lateral 0.59 516,210 534,218 554,226 576,235 598,242 619,248 636,255 651,256 670,251 687,247 701,251 710,263
    fundo_d 0.60 524,193 546,192 568,192 591,194 613,197 632,202 644,214 644,232 643,251 646,266 659,275 677,278
    """),

    # 5,5 s
    165: marca("""
    @ 0.96 495,166 621,183
    esquerda 0.85 466,191 447,226 426,258 401,283 369,298 338,317 313,335 292,355 273,379 257,394 239,394 217,391 196,394 180,396
    gancho 0.97 475,201 473,238 472,275 472,312 474,349 477,384 475,411 459,424 441,426 430,418 432,403 443,391
    longa 0.83 500,196 505,230 512,266 521,303 534,337 551,356 566,374 573,397 572,422 566,449 564,476 568,505 589,515 585,535
    fina 0.76 477,164 458,182 441,197 424,208 408,220 394,233 383,244 374,252 367,258
    nuca 0.62 519,138 507,126 495,119 484,113 477,110 474,118 472,130 470,142 469,152
    fundo_d 0.68 526,183 551,189 580,191 610,193 638,193 665,186 686,182 696,186 689,202 671,220 657,241 653,262 661,279 679,287
    """),

    # 6 s
    180: marca("""
    @ 0.97 508,161 642,166
    esquerda 0.88 475,188 453,222 430,255 404,279 373,290 345,298 324,316 303,342 282,369 267,390 248,397 221,393 195,388 185,378
    gancho 0.96 480,194 473,229 469,265 466,301 465,338 466,374 471,405 467,426 452,437 437,437 431,427 436,408
    longa 0.84 509,190 511,225 514,262 520,299 532,334 547,358 561,374 569,398 570,424 568,452 566,479 564,507 562,535
    fina 0.79 485,163 463,180 441,195 421,205 404,217 389,231 378,242 370,249 365,254
    nuca 0.61 515,135 505,126 495,119 485,114 478,111 475,117 473,125 472,135 471,145
    fundo_d 0.72 532,182 558,195 587,203 615,205 646,202 679,193 711,185 737,176 755,167 766,164 753,172 731,184 709,201 691,221
    """),

    # 6,5 s
    195: marca("""
    @ 0.98 535,145 681,137
    esquerda 0.92 506,168 477,199 446,232 415,260 383,284 347,301 315,317 292,338 276,364 265,389 250,403 228,407 214,398 217,390
    gancho 0.96 501,181 484,217 472,253 463,291 457,328 456,366 460,400 460,422 450,438 437,440 429,433 430,420
    longa 0.85 530,174 531,211 531,249 530,288 533,325 542,353 555,379 560,407 563,438 565,468 566,500 566,530
    fina 0.84 510,148 488,164 465,176 442,188 421,202 402,220 386,237 375,248 366,256
    nuca 0.61 520,144 510,136 499,128 489,122 480,117 475,112 473,119 473,131 474,142
    fundo_d 0.81 554,170 576,191 607,204 643,205 684,201 726,196 765,190 799,177 815,156 812,137 794,130 768,139 742,155 718,178
    """),

    # 6,7 s
    201: marca("""
    @ 0.97 560,132 713,115
    esquerda 0.91 528,153 497,184 462,217 427,249 391,278 355,300 319,318 292,340 272,366 258,393 242,409 224,414 215,411
    gancho 0.94 520,167 500,205 480,245 462,284 451,322 444,359 443,393 443,419 437,434 425,437 427,428
    longa 0.84 553,155 546,195 540,236 534,276 532,313 536,346 544,380 550,414 553,446 554,479 558,510 561,536
    fina 0.86 536,132 513,147 488,164 464,181 441,199 417,217 397,235 381,249 369,259
    nuca 0.59 515,147 504,139 494,132 485,127 477,123 473,115 474,108 476,120 478,136
    fundo_d 0.79 573,173 587,203 609,215 643,218 680,214 720,208 755,201 788,191 809,176 818,154 808,135 790,128 769,131
    """),

    # 7 s
    210: marca("""
    @ 0.94 635,85 811,55
    esquerda 0.92 603,79 565,111 526,148 488,185 447,222 410,259 369,291 330,318 295,345 269,368
    gancho 0.91 611,105 577,137 542,171 510,206 482,239 458,275 444,311 438,347 435,379 432,399
    longa 0.87 638,109 609,145 578,180 551,217 531,257 517,295 512,329 515,359 522,391 531,422 539,452 545,482 550,511 555,537
    fina 0.89 617,65 587,85 555,107 527,132 499,158 470,185 443,213 416,237 391,256 372,268
    nuca 0.56 513,160 502,147 490,135 479,123 469,114 461,105 458,105 461,114 468,125
    fundo_d 0.72 619,120 597,150 577,183 561,218 571,234 595,242 625,244 654,238 683,227 711,218 735,213 758,212
    """),

    # 7,2 s
    216: marca("""
    @ 0.76 709,39 884,25
    esquerda 0.80 680,51 643,78 606,107 568,140 533,172 501,203 472,232 447,254 424,270 407,278
    gancho 0.80 689,65 650,92 612,122 575,155 541,188 511,223 485,263 467,302 455,342 447,377
    longa 0.79 710,78 668,111 626,144 588,179 552,219 524,265 507,312 504,353 511,392 524,432 539,468 551,502 560,537
    fina 0.81 674,35 637,58 601,85 565,116 530,148 495,181 462,213 430,240 399,258 374,270
    nuca 0.48 500,171 495,157 489,141 484,126 477,114 469,109 460,107 453,108 448,112
    fundo_d 0.50 635,137 614,163 591,193 570,221 553,246 563,254 576,261 588,267 600,271
    """),

    # 7,4 s
    222: marca("""
    esquerda 0.68 789,13 744,39 696,71 650,102 603,137 559,169 518,202 481,231 451,254 426,273
    gancho 0.69 806,23 763,50 716,81 670,113 623,148 580,182 541,221 503,266 476,309 455,351
    longa 0.68 828,35 781,64 734,96 685,130 635,166 587,204 545,244 514,283 493,327 487,364 499,402 520,442 545,480
    fina 0.71 742,4 699,32 656,63 613,96 571,130 530,162 490,191 454,214 427,231 410,243
    feixe_meio 0.63 766,6 724,34 680,66 635,99 592,131 555,159 522,183 491,208 461,231 438,244 420,246
    """),

    # 7,6 s
    228: marca("""
    fina 0.63 781,3 739,32 695,64 651,96 608,124 566,151 527,172 489,193 452,214 421,228 398,236
    feixe_meio 0.63 826,3 784,31 740,64 695,95 648,128 603,158 560,188 522,214 488,235 465,246
    feixe_baixo 0.65 911,4 863,33 816,62 766,92 716,121 667,150 619,178 574,208 532,238 497,269 475,300 463,329 457,350
    feixe_cima 0.62 758,3 722,26 686,50 649,73 610,97 571,120 535,142 503,161 481,174
    """),

    # 7,8 s
    234: marca("""
    fina 0.57 839,3 796,29 750,57 705,82 663,103 622,124 584,141 551,156 529,176 511,203 494,226
    feixe_meio 0.59 890,3 851,29 810,56 768,82 725,106 682,129 638,149 596,164 566,173 544,177
    feixe_baixo 0.62 948,7 900,34 850,62 800,89 751,114 700,137 650,158 601,178 556,196 516,217 488,236 471,248
    feixe_cima 0.55 819,3 782,23 743,44 705,65 669,85 635,102 602,118 574,132 553,145 542,156
    """),

    # 8,1 s
    243: marca("""
    feixe_cima 0.47 918,3 880,20 839,38 799,56 761,71 722,84 687,95 654,104 630,114
    feixe_meio 0.49 946,5 904,25 861,46 817,68 771,90 727,114 687,136 648,151 614,157 584,158 568,157
    feixe_baixo 0.50 957,29 916,48 875,69 833,89 790,110 747,132 706,152 666,166 630,171 600,172 582,171
    feixe_interno 0.45 953,6 918,21 878,39 839,59 800,79 763,99 729,119 702,136 679,151 658,160
    """)
}

TRECHOS = {
    "vidro": (VIDRO, 960, 720, 396),
    "jato": (JATO, 960, 540, 246)
}


def norma(x):
    return np.linalg.norm(x, axis=-1)


def ang(x):
    return np.arctan2(-x[..., 1], x[..., 0])


def volta(a):
    return np.arctan2(np.sin(a), np.cos(a))


def interp(t, x, y):
    t = np.asarray(t)
    y = np.asarray(y)
    a = y.reshape(len(y), -1)
    b = np.stack([np.interp(t, x, coluna) for coluna in a.T], axis=1)
    return b.reshape((len(t),) + y.shape[1:])


def filtro(a, w, sigma):
    r = int(np.ceil(3 * sigma))
    d = np.arange(-r, r + 1)
    ix = np.clip(np.arange(len(a))[:, None] + d, 0, len(a) - 1)
    b = np.exp(-0.5 * (d / sigma) ** 2) * w[ix]
    b /= np.maximum(b.sum(1, keepdims=True), 1e-12)
    return np.einsum("ij,ij...->i...", b, a[ix])


def arco(p, n, cubica=False):
    p = np.asarray(p, dtype=np.float64)
    p = p[np.r_[True, norma(np.diff(p, axis=0)) > 0.001]]
    if len(p) < 2:
        return np.repeat(p, n + 1, axis=0), 0.0

    if cubica:
        d = np.diff(p, axis=0)
        h = norma(d)[:, None]
        v = d / h
        m = np.vstack((v[0], (v[1:] + v[:-1]) * 0.5, v[-1]))
        u = np.arange(12)[None, :, None] / 12.0
        z = (
            p[:-1, None]
            + u * u * (3 - 2 * u) * d[:, None]
            + u * (1 - u) * h[:, None]
            * ((1 - u) * m[:-1, None] - u * m[1:, None])
        )
        p = np.vstack((z.reshape(-1, 2), p[-1]))

    s = np.r_[0.0, np.cumsum(norma(np.diff(p, axis=0)))]
    return interp(np.linspace(0, s[-1], n + 1), s, p), float(s[-1])


def carregar_modelo():
    arquivo = Path("bootstapir.pt")
    if not arquivo.is_file():
        raise FileNotFoundError(arquivo.resolve())

    try:
        estado = torch.load(arquivo, map_location="cpu", weights_only=True)
    except TypeError:
        estado = torch.load(arquivo, map_location="cpu")

    for chave in ("state_dict", "model_state_dict", "model"):
        if isinstance(estado, dict) and isinstance(estado.get(chave), dict):
            estado = estado[chave]
            break

    if not isinstance(estado, dict):
        raise RuntimeError("Formato inesperado do checkpoint BootsTAPIR.")

    for prefixo in ("module.", "_orig_mod.", "model."):
        if estado and all(k.startswith(prefixo) for k in estado):
            estado = {k[len(prefixo):]: v for k, v in estado.items()}

    classe = getattr(tapir_model, "TAPIR", None)
    if classe is None:
        classe = getattr(tapir_model, "Tapir", None)
    if classe is None:
        raise ImportError("A classe TAPIR não foi encontrada no pacote tapnet.")

    modelo = classe(pyramid_level=1)
    modelo.load_state_dict(estado, strict=True)
    del estado

    modelo.cpu().eval()
    modelo.requires_grad_(False)

    if hasattr(modelo, "feature_extractor_chunk_size"):
        modelo.feature_extractor_chunk_size = 4

    gc.collect()
    return modelo


def ler_video(nome, largura, altura, esperado):
    caminho = Path(nome + ".mp4")
    cap = cv2.VideoCapture(str(caminho))
    if not cap.isOpened():
        raise FileNotFoundError(caminho.resolve())

    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps > 0 and abs(fps - FPS) > 0.2:
        cap.release()
        raise ValueError(f"{nome} tem {fps:.4f} qps. Esperados 30.")

    frames = []
    try:
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            if bgr.shape[:2] != (altura, largura):
                raise ValueError(f"Dimensões inesperadas em {nome}: {bgr.shape}")
            pequeno = cv2.resize(
                bgr, (RES, RES), interpolation=cv2.INTER_AREA
            )
            frames.append(cv2.cvtColor(pequeno, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()

    if abs(len(frames) - esperado) > 2:
        raise RuntimeError(
            f"{nome}.mp4 tem {len(frames)} quadros. Esperados {esperado}."
        )

    return np.ascontiguousarray(np.stack(frames), dtype=np.uint8)


def validar_marcas(dados, largura, altura):
    for k, grupos in dados.items():
        for nome, (p, qualidade) in grupos.items():
            assert np.isfinite(p).all(), (k, nome)
            assert 0 < qualidade <= 1, (k, nome)
            assert (p[:, 0] >= 0).all() and (p[:, 0] < largura).all(), (k, nome)
            assert (p[:, 1] >= 0).all() and (p[:, 1] < altura).all(), (k, nome)
            assert (norma(np.diff(p, axis=0)) > 0.1).all(), (k, nome)


def janela(nome, chaves, j, n):
    k = chaves[j]
    anterior = k - chaves[j - 1] if j else k
    seguinte = chaves[j + 1] - k if j + 1 < len(chaves) else n - 1 - k

    if nome == "vidro":
        esq = max(32, min(95, math.ceil(anterior * 1.02)))
        dire = max(32, min(95, math.ceil(seguinte * 1.02)))
    elif k < 150:
        esq = max(35, min(90, anterior + 4))
        dire = max(35, min(90, seguinte + 4))
    elif k < 195:
        esq = max(22, min(68, anterior + 9))
        dire = max(20, min(38, seguinte + 9))
    elif k < 222:
        esq = max(14, anterior + 8)
        dire = max(14, seguinte + 8)
    else:
        esq = max(9, anterior + 4)
        dire = max(9, seguinte + 4)

    if not j:
        esq = k
    if j == len(chaves) - 1:
        dire = n - 1 - k

    return max(0, k - esq), min(n - 1, k + dire)


def amostras(a, k, b, passo):
    esquerda = np.arange(k, a - 1, -passo, dtype=np.int64)[::-1]
    direita = np.arange(k + passo, b + 1, passo, dtype=np.int64)
    return np.unique(np.r_[a, esquerda, direita, b]).astype(np.int64)


class OrcamentoCPU:
    def __init__(self):
        self.custo = None
        self.feitos = 0
        self.total = 0.0

        for nome, (dados, _, _, n) in TRECHOS.items():
            chaves = sorted(dados)
            for j, k in enumerate(chaves):
                a, b = janela(nome, chaves, j, n)
                pontos = sum(len(p) for p, _ in dados[k].values())
                self.total += (b - a + 1) * (pontos + 35)

    def passo(self, nome, k, a, b, pontos):
        preferido = 1 if nome == "jato" and k >= 165 else 2
        if self.custo is None:
            return preferido

        livre = max(30.0, ORCAMENTO - (time.monotonic() - INICIO) - 100.0)
        restante = max(1.0, self.total - self.feitos)
        requerido = math.ceil(self.custo * restante * 1.12 / livre)

        if nome == "jato" and k >= 195:
            return min(3, max(preferido, math.ceil(requerido * 0.6)))
        return min(7, max(preferido, requerido))

    def registrar(self, duracao, usados, completos, pontos):
        custo = duracao / max(1, usados * (pontos + 35))
        if self.custo is None:
            self.custo = custo
        else:
            self.custo = self.custo * 0.72 + custo * 0.28
        self.feitos += completos * (pontos + 35)


@torch.inference_mode()
def rastreia(modelo, video, escala, k, dados, ids):
    pontos = np.concatenate([p for p, _ in dados.values()], axis=0)
    r = int(np.searchsorted(ids, k))
    assert ids[r] == k

    consultas = np.empty((len(pontos), 3), dtype=np.float32)
    consultas[:, 0] = r
    consultas[:, 1:] = ((pontos + 0.5) / escala)[:, ::-1]

    frames = torch.from_numpy(
        np.ascontiguousarray(video[ids])
    ).float().mul_(2.0 / 255.0).sub_(1.0)

    query = torch.from_numpy(consultas)

    # TAPIR offline é bidirecional. A consulta pode estar no meio da janela.
    saida = modelo(
        frames.unsqueeze(0),
        query.unsqueeze(0),
        is_training=False,
        query_chunk_size=CHUNK
    )

    tracks = saida["tracks"]
    occ = saida["occlusion"]
    dist = saida["expected_dist"]

    assert tracks.shape == (1, len(pontos), len(ids), 2), tracks.shape
    assert occ.shape == (1, len(pontos), len(ids)), occ.shape
    assert dist.shape == occ.shape, dist.shape

    p = tracks[0].transpose(0, 1).contiguous().numpy().astype(np.float64)
    p = p * escala - 0.5

    vis = torch.sigmoid(-occ) * torch.sigmoid(-dist)
    v = vis[0].transpose(0, 1).contiguous().numpy().astype(np.float64)

    valido = (
        np.isfinite(p).all(-1)
        & np.isfinite(v)
        & ((p >= -0.5) & (p < escala * RES - 0.5)).all(-1)
    )

    v = np.where(valido, v, 0.0)
    p = np.where(valido[..., None], p, pontos[None])

    p[r] = pontos
    v[r] = 1.0

    del saida, tracks, occ, dist, vis, frames, query

    t = np.arange(ids[0], ids[-1] + 1)
    p = interp(t, ids, p)
    v = interp(t, ids, v)

    i = 0
    grupos = {}
    for nome, (ref, qualidade) in dados.items():
        j = i + len(ref)
        grupos[nome] = (
            k, t, p[:, i:j].copy(), v[:, i:j].copy(), qualidade
        )
        i = j

    assert i == len(pontos)
    return grupos


def acompanha(modelo, video, dados, nome, largura, altura, orcamento):
    n = len(video)
    escala = np.array([largura, altura], dtype=np.float64) / RES
    chaves = sorted(k for k in dados if k < n)
    colecao = defaultdict(list)

    for j, k in enumerate(chaves):
        a, b = janela(nome, chaves, j, n)
        pontos = sum(len(p) for p, _ in dados[k].values())
        passo = orcamento.passo(nome, k, a, b, pontos)
        ids = amostras(a, k, b, passo)

        print(
            f"{nome}  chave {k:3d}  janela {a:3d}-{b:3d}  "
            f"{len(ids):3d} amostras  {pontos:3d} pontos  passo {passo}",
            flush=True
        )

        antes = time.monotonic()
        grupos = rastreia(modelo, video, escala, k, dados[k], ids)
        duracao = time.monotonic() - antes

        orcamento.registrar(duracao, len(ids), b - a + 1, pontos)

        for braco, item in grupos.items():
            colecao[braco].append(item)

        print(
            f"  {duracao:.1f} s  acumulado "
            f"{(time.monotonic() - INICIO) / 60:.2f} min",
            flush=True
        )

        del grupos
        gc.collect()

    return colecao


def limpa(p, v, ref):
    h = norma(np.diff(ref, axis=0))
    s = np.r_[0.0, h.cumsum()]
    a = norma(np.diff(p, axis=1))

    r = np.maximum(0.0, a - 1.65 * h - 6) / (10 + 0.45 * h)

    z = np.zeros((len(p), 1))
    l = np.hstack((z, r))
    b = np.hstack((r, z))

    v = v / (
        1 + np.minimum(l, b) ** 2 + 0.15 * np.maximum(l, b) ** 2
    )

    if len(p) >= 3:
        anterior = p[:-2]
        meio = p[1:-1]
        seguinte = p[2:]
        erro = norma(meio - (anterior + seguinte) * 0.5)
        velocidade = norma(seguinte - anterior)
        salto = np.maximum(erro - 7 - 0.45 * velocidade, 0)
        v[1:-1] /= 1 + (salto / 13.0) ** 2

    for i in range(len(p)):
        ok = v[i] > 0.33
        if ok.any():
            delta = interp(s, s[ok], (p[i] - ref)[ok])
            w = np.clip((v[i] - 0.09) / 0.45, 0, 1)[:, None]
            p[i] = ref + delta + w * (p[i] - ref - delta)

    return p, v


def prepara(lista, n, eixo=False):
    dim = 2 if eixo else 65
    blocos = []
    chaves = {}

    for k, t, p, v, qualidade in lista:
        p = p.copy()
        v = v.copy()
        centro = k - t[0]
        ref = p[centro].copy()

        if not eixo:
            p, v = limpa(p, v, ref)

        p[centro] = ref
        v[centro] = 1.0

        d = abs(t - k)
        raio = np.where(t < k, k - t[0] + 1, t[-1] - k + 1)
        borda = np.where(t < k, t[0] == 0, t[-1] == n - 1)
        g = np.where(borda, 1.0, np.clip((raio - d) / 9, 0, 1))
        g *= np.exp(-d / 30.0) / (1 + (d / 19.0) ** 2)
        g[d == 0] = 12.0

        a = np.empty((len(t), dim, 2), dtype=np.float64)
        c = np.empty((len(t), dim), dtype=np.float64)

        for j in range(len(t)):
            if eixo:
                a[j], c[j] = p[j], v[j]
            else:
                a[j], comprimento = arco(p[j], dim - 1, True)
                s = np.r_[0.0, norma(np.diff(p[j], axis=0)).cumsum()]
                c[j] = np.interp(np.linspace(0, s[-1], dim), s, v[j])

                if comprimento < 5:
                    c[j] = 0.0

        chaves[k] = a[centro].copy()
        blocos.append((k, t, a, c, g, qualidade))

    return blocos, chaves


def funde(lista, n, eixo=False):
    dim = 2 if eixo else 65
    blocos, chaves = prepara(lista, n, eixo)

    num = np.zeros((n, dim, 2), dtype=np.float64)
    den = np.zeros((n, dim), dtype=np.float64)
    cred = np.zeros_like(den)
    peso = np.zeros(n, dtype=np.float64)

    for k, t, a, c, g, qualidade in blocos:
        w = g[:, None] * qualidade * (0.025 + c) ** 2
        num[t] += w[..., None] * a
        den[t] += w
        peso[t] += g
        cred[t] += (
            g[:, None] * qualidade * c
            * np.exp(-abs(t - k)[:, None] / 140.0)
        )

    media = num / np.maximum(den[..., None], 1e-12)

    num.fill(0)
    den.fill(0)
    desacordo = np.zeros_like(den)

    for k, t, a, c, g, qualidade in blocos:
        erro = norma(a - media[t])

        if eixo:
            limite = 36.0
        else:
            extensao = norma(np.diff(a, axis=1)).sum(axis=1)
            limite = np.maximum(12.0, extensao[:, None] * 0.075)

        robusto = 1.0 / (1.0 + (erro / limite) ** 2)
        robusto[t == k] = 1.0

        w = g[:, None] * qualidade * (0.025 + c) ** 2 * robusto

        num[t] += w[..., None] * a
        den[t] += w
        desacordo[t] += w * np.minimum(erro / limite, 3.0)

    a = num / np.maximum(den[..., None], 1e-12)
    c = cred / np.maximum(peso[:, None], 0.001)
    c *= np.exp(-0.33 * desacordo / np.maximum(den, 1e-12))
    c = np.clip(c, 0, 1)

    conf = 0.7 * c.mean(1) + 0.3 * np.percentile(c, 15, axis=1)
    todos = np.arange(n)

    for i in range(dim):
        bons = np.flatnonzero(c[:, i] > 0.18)
        if not len(bons):
            bons = np.array(sorted(chaves))

        if len(bons):
            b = interp(todos, bons, a[bons, i])
            w = np.clip((c[:, i] - 0.05) / 0.30, 0, 1)[:, None]
            a[:, i] = b + w * (a[:, i] - b)

    a = filtro(a, 0.025 + conf ** 2, 1.05 if not eixo else 1.8)

    if not eixo:
        interno = a[:, 1:-1].copy()
        vizinhos = (a[:, :-2] + a[:, 2:]) * 0.5
        fator = 0.12 + 0.30 * (1.0 - c[:, 1:-1])
        a[:, 1:-1] = interno + fator[..., None] * (vizinhos - interno)

    for k, ref in chaves.items():
        t = np.arange(max(k - 3, 0), min(n, k + 4))
        a[t] += np.exp(-0.5 * ((t - k) / 1.45) ** 2)[:, None, None] * (
            ref - a[k]
        )

    conf = filtro(conf, np.ones(n), 0.85)
    conf[peso <= 0] = 0.0

    return a, conf.clip(0, 1)


def referencia_corpo(lista, n, nome):
    a, c = funde(lista, n, True)

    chaves = np.array(sorted(z[0] for z in lista))
    v = a[:, 1] - a[:, 0]
    t = np.arange(n)

    prior = np.interp(t, chaves, np.unwrap(ang(v[chaves])))
    tam = np.interp(t, chaves, norma(v[chaves]))
    tam = np.maximum(tam, 1.0)

    erro = volta(ang(v) - prior)

    w = (
        np.clip(c * 1.5, 0, 1)
        * np.exp(-((norma(v) / tam - 1) / 0.42) ** 2)
        * np.exp(-(erro / 0.72) ** 2)
    )

    theta = filtro(prior + w * erro, np.ones(n), 1.6)

    escala = norma(v) / tam
    escala = 1.0 + w * (np.clip(escala, 0.85, 1.15) - 1.0)
    escala = filtro(escala, np.ones(n), 4.0)

    if nome == "jato":
        ultimo = int(chaves[-1])
        theta[ultimo + 1:] = theta[ultimo]
        escala[ultimo + 1:] = escala[ultimo]
        c[ultimo + 1:] = c[ultimo] * np.exp(
            -np.arange(1, n - ultimo) / 13.0
        )

    return a, theta, escala, c


def mediana_ponderada(x, w):
    ordem = np.argsort(x)
    x = x[ordem]
    w = w[ordem]
    soma = np.cumsum(w)

    if soma[-1] < 1e-10:
        return float(np.median(x))

    return float(x[np.searchsorted(soma, soma[-1] * 0.5)])


def mede(a, conf, theta, escala, conf_corpo):
    p, comprimentos = zip(*(arco(x, SEG) for x in a))
    p = np.stack(p)
    comprimentos = np.asarray(comprimentos)

    v = np.diff(p, axis=1)
    phi = ang(v)

    # Dezesseis segmentos têm quinze juntas internas.
    # O primeiro segmento usa base e curva[0] permanece zero.
    curva = np.zeros_like(phi)
    curva[:, 1:] = volta(np.diff(phi, axis=1))

    base = np.unwrap(volta(phi[:, 0] - theta))
    melhor = int(np.argmax(conf))
    base -= base[melhor] - volta(base[melhor])

    comprimento = comprimentos / np.maximum(escala, 0.1)
    referencia = mediana_ponderada(comprimento, conf ** 3)
    comp = comprimento / max(1.0, referencia)

    compr_segmentos = norma(v)
    tipico = np.maximum(comprimentos / SEG, 1e-6)
    regularidade = np.clip(
        np.percentile(compr_segmentos, 10, axis=1) / tipico, 0, 1
    )

    conf = conf * (0.60 + 0.40 * conf_corpo)
    conf *= 0.75 + 0.25 * regularidade
    conf[comprimentos < 8] = 0.0
    conf = np.clip(conf, 0, 1)

    bons = np.flatnonzero(conf > 0.045)
    if len(bons):
        todos = np.arange(len(conf))
        ruins = conf <= 0.045

        base[ruins] = np.interp(todos[ruins], bons, base[bons])
        comp[ruins] = np.interp(todos[ruins], bons, comp[bons])

        for j in range(1, SEG):
            angulos = np.unwrap(curva[bons, j])
            curva[ruins, j] = volta(
                np.interp(todos[ruins], bons, angulos)
            )

    base, curva, comp, conf = alisa(base, curva, comp, conf)

    resultado = {
        "base": base,
        "curva": curva,
        "comp": comp,
        "conf": conf
    }

    for chave, valor in resultado.items():
        if not np.isfinite(valor).all():
            raise FloatingPointError(f"Valor inválido em {chave}")

    assert resultado["curva"].shape == (len(conf), SEG)

    return p, resultado


def alisa(base, curva, comp, conf):
    """tira o que braço nenhum faz: dobra em quina e salto de um quadro para o outro. A volta total fica igual"""
    dobra = np.abs(curva).max(1)
    acumulada = np.cumsum(curva, axis=1)[:, 5:]
    salto = np.zeros(len(conf))
    if len(conf) > 2:
        d = np.abs(np.diff(acumulada, axis=0)).max(1)
        salto[1:] = d
        salto[:-1] = np.maximum(salto[:-1], d)
    conf = conf / (1 + (np.maximum(dobra - 1.5, 0) / 0.35) ** 2)
    conf = conf / (1 + (np.maximum(salto - 0.22, 0) / 0.20) ** 2)
    c = curva[:, 1:]
    for _ in range(2):   # espalha a quina pelas juntas vizinhas, sem perder volta
        m = np.pad(c, ((0, 0), (1, 1)), mode="edge")
        c = 0.25 * m[:, :-2] + 0.5 * m[:, 1:-1] + 0.25 * m[:, 2:]
    w = conf ** 2 + 1e-6
    novo = np.zeros_like(curva)
    novo[:, 1:] = filtro(c, w, 2.2)
    return filtro(base, w, 2.2), novo, filtro(comp, w, 2.2), filtro(conf, np.ones(len(conf)), 1.2).clip(0, 1)


def calcular(colecao, n, nome):
    corpo, theta, escala, conf_corpo = referencia_corpo(
        colecao["@"], n, nome
    )

    geometria = {}
    resultado = {}

    for braco, lista in colecao.items():
        if braco == "@":
            continue

        a, conf = funde(lista, n)

        p, valores = mede(a, conf, theta, escala, conf_corpo)
        geometria[braco] = p
        resultado[braco] = valores

        validos = valores["conf"] >= 0.12
        if not validos.any():
            validos = valores["conf"] > 0
        if not validos.any():
            validos = np.ones(n, dtype=bool)

        curva = valores["curva"][validos, 1:]
        media = valores["conf"].mean()
        cobertura = validos.mean()

        print(
            f"{nome:6s}  {braco:17s}  "
            f"confiança média {media:.4f}  "
            f"cobertura {cobertura:.1%}  "
            f"curvatura mín {curva.min():+.4f}  "
            f"máx {curva.max():+.4f} rad",
            flush=True
        )

    return resultado, geometria, corpo, theta, conf_corpo


PALETA = [
    (55, 225, 255),
    (230, 100, 255),
    (75, 255, 100),
    (255, 180, 40),
    (60, 80, 255),
    (250, 245, 40),
    (255, 100, 125),
    (90, 165, 255),
    (180, 255, 180),
    (255, 195, 230),
    (215, 150, 255),
    (140, 230, 100),
    (255, 255, 255)
]


def texto_video(im, texto, pos, cor, tam=0.43):
    cv2.putText(
        im, texto, pos, cv2.FONT_HERSHEY_SIMPLEX,
        tam, (5, 5, 5), 3, cv2.LINE_AA
    )
    cv2.putText(
        im, texto, pos, cv2.FONT_HERSHEY_SIMPLEX,
        tam, cor, 1, cv2.LINE_AA
    )


def desenhar_braco(im, p, cor, conf, indice):
    pontos = np.rint(p).astype(np.int32)
    pontos = np.clip(pontos, -10000, 10000)
    cor = tuple(int(c * (0.55 + 0.45 * conf)) for c in cor)

    if conf >= 0.28:
        cv2.polylines(im, [pontos], False, (8, 8, 8), 5, cv2.LINE_AA)
        cv2.polylines(im, [pontos], False, cor, 3, cv2.LINE_AA)
    else:
        for j in range(SEG):
            a = tuple(map(int, pontos[j]))
            b = tuple(map(int, pontos[j + 1]))
            if j % 2 == 0:
                cv2.line(im, a, b, (8, 8, 8), 4, cv2.LINE_AA)
                cv2.line(im, a, b, cor, 2, cv2.LINE_AA)

    for j, xy in enumerate(pontos):
        xy = tuple(map(int, xy))
        raio = 5 if j == 0 else 4 if j == SEG else 2
        cv2.circle(im, xy, raio + 1, (10, 10, 10), -1, cv2.LINE_AA)
        cv2.circle(im, xy, raio, cor, -1, cv2.LINE_AA)

    x, y = pontos[-1]
    h, w = im.shape[:2]
    pos = (int(np.clip(x + 6, 3, w - 26)), int(np.clip(y - 5, 16, h - 5)))
    texto_video(im, str(indice + 1), pos, cor, 0.46)


def gravar_video(nome, resultado, geometria, corpo, theta, conf_corpo,
                 largura, altura):
    entrada = cv2.VideoCapture(nome + ".mp4")
    if not entrada.isOpened():
        raise RuntimeError(f"Não foi possível reabrir {nome}.mp4")

    destino = Path(f"confere_{nome}.mp4")
    temporario = Path(f"confere_{nome}.temporario.mp4")

    escritor = cv2.VideoWriter(
        str(temporario),
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS,
        (largura, altura)
    )

    if not escritor.isOpened():
        entrada.release()
        raise RuntimeError("OpenCV não conseguiu abrir o codificador mp4v.")

    n = len(theta)
    nomes = list(resultado)

    try:
        for f in range(n):
            ok, im = entrada.read()
            if not ok:
                raise RuntimeError(f"Falha ao decodificar {nome}, quadro {f}.")

            ativos = []

            for i, braco in enumerate(nomes):
                conf = float(resultado[braco]["conf"][f])
                if conf < 0.045:
                    continue

                cor = PALETA[i % len(PALETA)]
                ativos.append((i, braco, conf, cor))
                desenhar_braco(im, geometria[braco][f], cor, conf, i)

            if conf_corpo[f] >= 0.20:
                origem = corpo[f, 0]
                direcao = np.array([np.cos(theta[f]), -np.sin(theta[f])])
                fim = origem + direcao * 82.0

                a = tuple(map(int, np.rint(origem)))
                b = tuple(map(int, np.rint(fim)))

                cv2.arrowedLine(
                    im, a, b, (0, 0, 0), 5, cv2.LINE_AA, tipLength=0.19
                )
                cv2.arrowedLine(
                    im, a, b, (255, 255, 255), 2, cv2.LINE_AA, tipLength=0.19
                )

            tempo = f / FPS + (16.7 if nome == "vidro" else 0.0)
            titulo = f"{nome}  {f:03d}/{n-1:03d}  {tempo:.3f} s"

            if f in TRECHOS[nome][0]:
                titulo += "  CHAVE"

            texto_video(im, titulo, (12, 23), (255, 255, 255), 0.56)

            for linha, (i, braco, conf, cor) in enumerate(ativos):
                texto_video(
                    im,
                    f"{i+1:02d} {braco} {conf:.2f}",
                    (12, 44 + 17 * linha),
                    cor,
                    0.43
                )

            escritor.write(im)

    finally:
        entrada.release()
        escritor.release()

    verificar = cv2.VideoCapture(str(temporario))
    if not verificar.isOpened():
        raise RuntimeError(f"Falha ao validar {temporario}")

    quantidade = int(round(verificar.get(cv2.CAP_PROP_FRAME_COUNT)))
    ok, _ = verificar.read()
    verificar.release()

    if not ok or (quantidade > 0 and quantidade != n):
        raise RuntimeError(
            f"Vídeo incompleto em {temporario}, {quantidade}/{n} quadros."
        )

    temporario.replace(destino)
    print(f"Gravado {destino}", flush=True)


def numero(x):
    x = float(x)
    if not math.isfinite(x):
        raise ValueError("Número não finito no JSON.")
    if abs(x) < 0.00005:
        x = 0.0
    return f"{x:.4f}"


def escrever_array(arq, a):
    a = np.asarray(a)
    if a.ndim == 1:
        arq.write("[")
        arq.write(",".join(numero(x) for x in a))
        arq.write("]")
    elif a.ndim == 2:
        arq.write("[")
        for i, linha in enumerate(a):
            if i:
                arq.write(",")
            escrever_array(arq, linha)
        arq.write("]")
    else:
        raise ValueError(a.shape)


def gravar_json(trechos):
    temporario = Path("curvas.temporario.json")

    with temporario.open("w", encoding="utf-8", buffering=1024 * 1024) as arq:
        arq.write('{"fps":30,"trechos":{')

        for i, (nome, bracos) in enumerate(trechos.items()):
            if i:
                arq.write(",")

            arq.write(json.dumps(nome, ensure_ascii=False))
            arq.write(':{"bracos":{')

            for j, (braco, dados) in enumerate(bracos.items()):
                if j:
                    arq.write(",")

                arq.write(json.dumps(braco, ensure_ascii=False))
                arq.write(":{")

                for k, campo in enumerate(("base", "curva", "comp", "conf")):
                    if k:
                        arq.write(",")
                    arq.write(json.dumps(campo))
                    arq.write(":")
                    escrever_array(arq, dados[campo])

                arq.write("}")

            arq.write("}}")

        arq.write("}}")

    with temporario.open("r", encoding="utf-8") as arq:
        teste = json.load(arq)

    assert teste["fps"] == FPS

    for nome, bracos in trechos.items():
        recuperados = teste["trechos"][nome]["bracos"]
        assert set(recuperados) == set(bracos)

        for braco, dados in bracos.items():
            novo = recuperados[braco]
            n = len(dados["base"])

            assert len(novo["base"]) == n
            assert len(novo["comp"]) == n
            assert len(novo["conf"]) == n
            assert np.asarray(novo["curva"]).shape == (n, SEG)
            assert all(0.0 <= x <= 1.0 for x in novo["conf"])

    temporario.replace("curvas.json")
    print("Gravado curvas.json", flush=True)


def autoteste():
    p = np.column_stack((
        np.linspace(0, 160, 11),
        np.zeros(11)
    ))

    linha, tamanho = arco(p, SEG, True)
    assert linha.shape == (17, 2)
    assert abs(tamanho - 160) < 1e-6
    assert np.allclose(norma(np.diff(linha, axis=0)), 10.0)

    x = np.linspace(0, 1.6 * np.pi, 14)
    p = np.column_stack((200 + 80 * np.cos(x), 200 - 80 * np.sin(x)))
    a, _ = arco(p, 64, True)

    a = np.repeat(a[None], 12, axis=0)
    conf = np.ones(12)
    theta = np.zeros(12)

    pos, dados = mede(a, conf, theta, conf, conf)

    assert pos.shape == (12, 17, 2)
    assert dados["curva"].shape == (12, 16)
    assert np.allclose(dados["curva"][:, 0], 0)
    assert np.all(dados["curva"][:, 1:] > 0)
    assert np.allclose(dados["comp"], 1.0)

    escala = np.array([960, 720], dtype=np.float64) / RES
    xy = np.array([[0, 0], [479.5, 359.5], [959, 719]], dtype=np.float64)
    yx = ((xy + 0.5) / escala)[:, ::-1]
    recuperado = yx[:, ::-1] * escala - 0.5
    assert np.allclose(xy, recuperado)

    for nome, (dados, largura, altura, _) in TRECHOS.items():
        validar_marcas(dados, largura, altura)


def main():
    autoteste()

    print("Carregando BootsTAPIR em CPU...", flush=True)
    modelo = carregar_modelo()
    orcamento = OrcamentoCPU()
    resultados = {}
    revisao = {}

    for nome, (dados, largura, altura, esperado) in TRECHOS.items():
        print(f"\nLendo {nome}.mp4", flush=True)
        video = ler_video(nome, largura, altura, esperado)
        n = len(video)

        print(
            f"{n} quadros, {largura}x{altura}, rastreio {RES}x{RES}",
            flush=True
        )

        colecao = acompanha(
            modelo, video, dados, nome, largura, altura, orcamento
        )

        del video
        gc.collect()

        print(f"\nFundindo rastreios de {nome}", flush=True)
        resultado, geometria, corpo, theta, conf_corpo = calcular(
            colecao, n, nome
        )

        resultados[nome] = resultado
        revisao[nome] = (
            geometria, corpo, theta, conf_corpo, largura, altura
        )

        del colecao
        gc.collect()

    del modelo
    gc.collect()

    gravar_json(resultados)

    for nome, elementos in revisao.items():
        print(f"Renderizando confere_{nome}.mp4", flush=True)
        gravar_video(nome, resultados[nome], *elementos)

    duracao = time.monotonic() - INICIO
    print(f"\nConcluído em {duracao / 60:.2f} minutos.", flush=True)


if __name__ == "__main__":
    main()