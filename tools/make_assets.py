"""Gera print.png e demo.gif do ARA 233 com PIL (marrom/preto + lima)."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(RAIZ, exist_ok=True)
FUNDO, CARTAO, LIMA, TERRA, TEXTO, SUAVE = (
    (18, 12, 7), (52, 34, 19), (182, 240, 156), (224, 138, 90),
    (246, 236, 219), (201, 179, 148))


def fonte(tamanho, negrito=False):
    nomes = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
             else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in nomes:
        if os.path.exists(n):
            return ImageFont.truetype(n, tamanho)
    return ImageFont.load_default()


def cena(progresso=1.0):
    img = Image.new("RGB", (1200, 750), FUNDO)
    d = ImageDraw.Draw(img)
    d.ellipse([760, -320, 1420, 300], fill=(61, 40, 18))
    d.text((48, 36), "ARA 233 · Economia Solidária", font=fonte(30, True), fill=TEXTO)
    for i, rotulo in enumerate(["Banco de horas", "Trocas", "Consumo coletivo"]):
        x = 620 + i * 185
        cor = LIMA if i == 0 else CARTAO
        d.rounded_rectangle([x, 30, x + 172, 74], 22, fill=cor)
        d.text((x + 86, 52), rotulo, font=fonte(17, i == 0),
               fill=(28, 43, 18) if i == 0 else SUAVE, anchor="mm")
    d.rounded_rectangle([48, 110, 740, 360], 28, fill=CARTAO)
    d.text((84, 140), "HORAS MOVIMENTADAS NA REDE", font=fonte(19), fill=SUAVE)
    d.text((84, 180), f"{round(18 * progresso)}h", font=fonte(120, True), fill=LIMA)
    d.text((84, 316), "Rede Horizonte · 4 membros · referência 2026-12-16",
           font=fonte(20), fill=SUAVE)
    d.rounded_rectangle([772, 110, 1152, 360], 28, fill=CARTAO)
    d.text((808, 140), "TROCAS PAREADAS", font=fonte(19), fill=SUAVE)
    d.text((808, 180), str(round(4 * progresso)), font=fonte(120, True), fill=TERRA)
    d.text((808, 316), "sem dinheiro no meio", font=fonte(20), fill=SUAVE)
    membros = [("Ana", "+4h", 1.0, LIMA), ("Cida", "0h", 0.06, SUAVE),
               ("Beto", "-2h", 0.5, TERRA), ("Davi", "-2h", 0.5, TERRA)]
    for i, (nome, saldo, frac, cor) in enumerate(membros):
        x = 48 + i * 282
        d.rounded_rectangle([x, 392, x + 262, 580], 26, fill=CARTAO)
        d.text((x + 28, 420), nome.upper(), font=fonte(19), fill=SUAVE)
        d.text((x + 28, 452), saldo, font=fonte(58, True), fill=cor)
        d.rounded_rectangle([x + 28, 536, x + 234, 550], 7, fill=(70, 52, 34))
        d.rounded_rectangle([x + 28, 536, x + 28 + 206 * frac * progresso, 550],
                            7, fill=cor)
    d.rounded_rectangle([48, 612, 1152, 706], 26, fill=CARTAO)
    d.text((84, 640), "Beto → Ana: Conserto de bicicleta", font=fonte(24), fill=TEXTO)
    d.rounded_rectangle([980, 632, 1116, 678], 23, fill=(40, 62, 30))
    d.text((1048, 655), "1h", font=fonte(22, True), fill=LIMA, anchor="mm")
    return img


cena(1.0).save(os.path.join(RAIZ, "print.png"))
quadros = [cena(p / 11) for p in range(12)]
quadros[0].save(os.path.join(RAIZ, "demo.gif"), save_all=True,
                append_images=quadros[1:], duration=140, loop=0)
print("print.png e demo.gif gerados")
