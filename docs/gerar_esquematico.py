"""Gera o diagrama de ligações do controle com fio / generates the wiring diagram.

Uso / usage:
    python3 docs/gerar_esquematico.py docs/esquematico.svg pt
    python3 docs/gerar_esquematico.py docs/schematic.svg en
"""
import sys

OUT = sys.argv[1]
LANG = sys.argv[2] if len(sys.argv) > 2 else "pt"
T = {
    "pt": {
        "title": "Controle com fio para Gemini EAF — RP2040-Zero",
        "sub": "Placa vista de cima (lado dos componentes), USB-C para cima",
        "gnd": "GND comum", "wago": "(Wago 221)", "btn": "Botão",
        "b1": "foco ←", "b2": "foco →", "b3": "SLOW/FAST · segurar: passo · 2×: brilho",
        "jumper": "jumper", "debug": "debug",
        "plug": "Plugue P2 3,5 mm (3 vias) → entrada do receptor IR do Gemini EAF",
        "tip": "Ponta: +3,3 V (alimenta a placa)", "ring": "Anel: sinal NEC",
        "sleeve": "Corpo: GND", "no5v": "5V: não usar",
        "free": "GP0/GP1: livres (I2C p/ display futuro)", "led": "LED RGB (GP16)",
    },
    "en": {
        "title": "Wired controller for the Gemini EAF — RP2040-Zero",
        "sub": "Board seen from the top (component side), USB-C up",
        "gnd": "Common GND", "wago": "(Wago 221)", "btn": "Button",
        "b1": "focus ←", "b2": "focus →", "b3": "SLOW/FAST · hold: step · 2×: brightness",
        "jumper": "debug", "debug": "jumper",
        "plug": "3.5 mm TRS plug (3 poles) → Gemini EAF IR-receiver input",
        "tip": "Tip: +3.3 V (powers the board)", "ring": "Ring: NEC signal",
        "sleeve": "Sleeve: GND", "no5v": "5V: do not use",
        "free": "GP0/GP1: free (I2C for a future display)", "led": "RGB LED (GP16)",
    },
}[LANG]
W, H = 980, 660
BX0, BX1 = 310, 530          # placa
Y0, DY = 150, 38             # 1º pino e passo
LEFT = ["5V", "GND", "3V3", "GP29", "GP28", "GP27", "GP26", "GP15", "GP14"]
RIGHT = ["GP0", "GP1", "GP2", "GP3", "GP4", "GP5", "GP6", "GP7", "GP8"]
y = {n: Y0 + i * DY for i, n in enumerate(LEFT)}
y.update({n: Y0 + i * DY for i, n in enumerate(RIGHT)})

C_GND, C_V, C_SIG, C_BTN, C_DBG = "#333333", "#d62728", "#1f77b4", "#e67e22", "#8e44ad"
s = []
a = s.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
  'font-family="Helvetica, Arial, sans-serif">')
a(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
a(f'<text x="{W/2}" y="34" text-anchor="middle" font-size="22" font-weight="bold" fill="#111">'
  f'{T["title"]}</text>')
a(f'<text x="{W/2}" y="58" text-anchor="middle" font-size="13" fill="#555">'
  f'{T["sub"]}</text>')

def line(pts, color, w=2.5, dash=None):
    d = " ".join(f"{x},{yy}" for x, yy in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    a(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
      f'stroke-linejoin="round"{da}/>')

def dot(x, yy, color):
    a(f'<circle cx="{x}" cy="{yy}" r="4.5" fill="{color}"/>')

def text(x, yy, t, size=13, anchor="start", color="#111", weight="normal"):
    a(f'<text x="{x}" y="{yy}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
      f'font-weight="{weight}">{t}</text>')

# ---- placa ----
top, bot = Y0 - 45, Y0 + 8 * DY + 30
a(f'<rect x="{BX0}" y="{top}" width="{BX1-BX0}" height="{bot-top}" rx="10" '
  'fill="#1d2a3a" stroke="#0b121b" stroke-width="2"/>')
a(f'<rect x="{(BX0+BX1)/2-28}" y="{top-14}" width="56" height="26" rx="6" fill="#b9bec4" '
  'stroke="#7d848c"/>')
text((BX0 + BX1) / 2, top + 3, "USB-C", 10, "middle", "#333")
text((BX0 + BX1) / 2, Y0 + 3.6 * DY, "RP2040-Zero", 16, "middle", "#ffffff", "bold")
text((BX0 + BX1) / 2, Y0 + 4.2 * DY, "CircuitPython", 12, "middle", "#c9d3df")
a(f'<rect x="{(BX0+BX1)/2-9}" y="{Y0+4.7*DY}" width="18" height="18" rx="3" fill="#e8e8e8"/>')
text((BX0 + BX1) / 2, Y0 + 5.55 * DY, T["led"], 11, "middle", "#c9d3df")
for n in LEFT:
    a(f'<circle cx="{BX0}" cy="{y[n]}" r="6" fill="#d4af37" stroke="#8a6d1a"/>')
    text(BX0 + 12, y[n] + 4, n, 12, "start", "#ffffff")
for n in RIGHT:
    a(f'<circle cx="{BX1}" cy="{y[n]}" r="6" fill="#d4af37" stroke="#8a6d1a"/>')
    text(BX1 - 12, y[n] + 4, n, 12, "end", "#ffffff")

# ---- barramento GND (direita) ----
GX = 790
PY = 585                       # linha do plugue P2
line([(BX0, y["GND"]), (200, y["GND"]), (200, 80), (GX, 80), (GX, PY)], C_GND)
text(GX + 8, 96, T["gnd"], 12, "start", C_GND, "bold")
text(GX + 8, 112, T["wago"], 11, "start", "#666")

# ---- botões ----
BTN = [("GP2", "−", T["b1"]), ("GP4", "+", T["b2"]),
       ("GP6", "M", T["b3"])]
for pin, lab, desc in BTN:
    yy = y[pin]
    x1, x2 = 610, 680
    line([(BX1, yy), (x1, yy)], C_BTN)
    # símbolo de botão (contato aberto)
    dot(x1, yy, C_BTN); dot(x2, yy, C_BTN)
    line([(x1, yy - 14), (x2, yy - 14)], C_BTN, 3)
    line([((x1 + x2) / 2, yy - 14), ((x1 + x2) / 2, yy - 26)], C_BTN, 3)
    line([(x2, yy), (GX, yy)], C_GND)
    dot(GX, yy, C_GND)
    text((x1 + x2) / 2, yy - 32, f"{T['btn']} {lab}", 13, "middle", "#111", "bold")
    text(BX1 + 14, yy + 18, desc, 11, "start", "#666")

# ---- jumper de debug ----
JX = 270
line([(BX0, y["GP27"]), (JX, y["GP27"])], C_DBG)
line([(BX0, y["GP26"]), (JX, y["GP26"])], C_DBG)
a(f'<rect x="{JX-16}" y="{y["GP27"]-10}" width="16" height="{DY+20}" rx="4" fill="{C_DBG}" '
  'opacity="0.85"/>')
text(JX - 24, y["GP27"] + DY / 2 - 4, T["jumper"], 12, "end", C_DBG, "bold")
text(JX - 24, y["GP27"] + DY / 2 + 12, T["debug"], 12, "end", C_DBG, "bold")

# ---- plugue P2 ----
PX0, PX1 = 120, 850
a(f'<rect x="{PX0}" y="{PY-6}" width="{PX1-PX0}" height="58" rx="10" fill="#f4f4f4" '
  'stroke="#999"/>')
text((PX0 + PX1) / 2, PY + 44, T["plug"],
     13, "middle", "#333", "bold")
TX, RX = 190, 560
# ponta (3V3)
line([(BX0, y["3V3"]), (TX, y["3V3"]), (TX, PY)], C_V)
dot(TX, PY, C_V)
text(TX + 10, PY + 20, T["tip"], 12, "start", C_V, "bold")
# anel (sinal)
line([(BX1, y["GP8"]), (RX, y["GP8"]), (RX, PY)], C_SIG)
dot(RX, PY, C_SIG)
text(RX - 10, PY + 20, T["ring"], 12, "end", C_SIG, "bold")
# corpo (GND)
dot(GX, PY, C_GND)
text(GX - 10, PY + 20, T["sleeve"], 12, "end", C_GND, "bold")

# ---- avisos ----
text(BX0 - 14, y["5V"] + 4, T["no5v"], 12, "end", "#999")
text(BX1 + 14, y["GP0"] + 4, T["free"], 11, "start", "#888")

a("</svg>")
open(OUT, "w").write("\n".join(s))
print("ok", OUT)
