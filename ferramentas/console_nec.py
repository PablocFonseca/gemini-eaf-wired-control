# Console de testes NEC para o Gemini EAF - RP2040-Zero + CircuitPython
# Digite comandos pelo Shell do Thonny ou pelo Terminal (screen/tio).
# Sinal no GP8 -> anel do P2 | 3V3 -> ponta | GND -> corpo
#
# Comandos (digite "ajuda" para ver de novo):
#   slow | fast | left | right | l1 | r1 | l2 | r2   envia o botão uma vez
#   segurar <botão> <seg>     ex.: segurar right 3   (envia + repetições)
#   cmd <hex>                 envia código qualquer   ex.: cmd 0x10
#   segurarcmd <hex> <seg>    código qualquer segurado
#   addr <hex>                muda o endereço (padrão 0x80)
#   scan <ini> <fim> [pausa] [segurar]
#                             varre códigos; ex.: scan 0x00 0x3F 3 1
#                             Ctrl+C interrompe a varredura
#   pular on|off              na varredura, pula os códigos já conhecidos

import array, time, board, rp2pio

OUT_PIN = board.GP8
ACTIVE_LOW = True
addr = 0x80
pular_conhecidos = True

BOTOES = {
    "slow": 0x12, "fast": 0x1A,
    "left": 0x1E, "right": 0x01,
    "l1": 0x02, "r1": 0x03,
    "l2": 0x04, "r2": 0x05,
}
NOMES = {v: k for k, v in BOTOES.items()}

# ---------- gerador NEC via PIO (unidade = 562,5 us) ----------
def nec_units(a, c):
    u = [1] * 16 + [0] * 8
    data = a | ((a ^ 0xFF) << 8) | (c << 16) | ((c ^ 0xFF) << 24)
    for i in range(32):
        u += [1] + ([0, 0, 0] if (data >> i) & 1 else [0])
    return u + [1]

def pack(units):
    idle = 1 if ACTIVE_LOW else 0
    lv = [(1 - x) if ACTIVE_LOW else x for x in units]
    while len(lv) % 32:
        lv.append(idle)
    lv += [idle] * 32
    w = array.array("I")
    for k in range(0, len(lv), 32):
        v = 0
        for b in lv[k:k + 32]:
            v = (v << 1) | b
        w.append(v)
    return w

sm = rp2pio.StateMachine(
    array.array("H", [0x7F01]),            # "out pins, 1 [31]"
    frequency=int(32 / 562.5e-6),
    first_out_pin=OUT_PIN, out_pin_count=1,
    initial_out_pin_state=1 if ACTIVE_LOW else 0,
    initial_out_pin_direction=1,
    auto_pull=True, pull_threshold=32, out_shift_right=False,
)
REPEAT = pack([1] * 16 + [0] * 4 + [1])
t0 = time.monotonic()

def ts():
    return "[%7.2f]" % (time.monotonic() - t0)

def nome(c):
    return " (%s)" % NOMES[c] if c in NOMES else ""

def enviar(c, segundos=0.0):
    sm.write(pack(nec_units(addr, c)))
    t = time.monotonic()
    inicio = t
    reps = 0
    while time.monotonic() - inicio < segundos:
        while time.monotonic() - t < 0.108:
            pass
        t = time.monotonic()
        sm.write(REPEAT)
        reps += 1
    extra = " + %d repetições (%.2f s)" % (reps, segundos) if segundos else ""
    print("%s TX addr=0x%02X cmd=0x%02X%s%s" % (ts(), addr, c, nome(c), extra))

def num(s):
    return int(s, 0)

def scan(ini, fim, pausa=3.0, seg=0.0):
    print("Varredura 0x%02X..0x%02X, pausa %.1f s, segurando %.1f s. Ctrl+C para parar."
          % (ini, fim, pausa, seg))
    try:
        for c in range(ini, fim + 1):
            if pular_conhecidos and c in NOMES:
                continue
            enviar(c, seg)
            time.sleep(pausa)
        print("Varredura concluída.")
    except KeyboardInterrupt:
        print("\nVarredura interrompida no código 0x%02X." % c)

def ajuda():
    print("""
Comandos:
  slow | fast | left | right | l1 | r1 | l2 | r2
  segurar <botão> <seg>        ex.: segurar right 3
  cmd <hex>                    ex.: cmd 0x10
  segurarcmd <hex> <seg>       ex.: segurarcmd 0x10 2
  rajada <botão|hex> <qtd> [ms]  frames seguidos ex.: rajada r2 20 110
  addr <hex>                   endereço NEC (atual 0x%02X)
  scan <ini> <fim> [pausa] [segurar]   ex.: scan 0x00 0x3F 3 1
  pular on|off                 pular códigos conhecidos no scan (%s)
  ajuda""" % (addr, "on" if pular_conhecidos else "off"))

print("\n=== Console NEC - Gemini EAF ===")
ajuda()
while True:
    try:
        linha = input("\nnec> ").strip().lower()
    except KeyboardInterrupt:
        print()
        continue
    if not linha:
        continue
    p = linha.split()
    try:
        if p[0] in BOTOES:
            enviar(BOTOES[p[0]])
        elif p[0] == "segurar":
            enviar(BOTOES[p[1]], float(p[2]))
        elif p[0] == "cmd":
            enviar(num(p[1]) & 0xFF)
        elif p[0] == "segurarcmd":
            enviar(num(p[1]) & 0xFF, float(p[2]))
        elif p[0] == "rajada":
            # rajada <botão> <qtd> <intervalo_ms>: frames completos seguidos
            c = BOTOES[p[1]] if p[1] in BOTOES else num(p[1]) & 0xFF
            n = int(p[2]); iv = float(p[3]) / 1000 if len(p) > 3 else 0.11
            ini = time.monotonic()
            for _ in range(n):
                t = time.monotonic()
                sm.write(pack(nec_units(addr, c)))
                while time.monotonic() - t < iv:
                    pass
            print("%s rajada cmd=0x%02X%s x%d, intervalo %d ms, %.2f s"
                  % (ts(), c, nome(c), n, iv * 1000, time.monotonic() - ini))
        elif p[0] == "addr":
            addr = num(p[1]) & 0xFF
            print("endereço = 0x%02X" % addr)
        elif p[0] == "scan":
            scan(num(p[1]), num(p[2]),
                 float(p[3]) if len(p) > 3 else 3.0,
                 float(p[4]) if len(p) > 4 else 0.0)
        elif p[0] == "pular":
            pular_conhecidos = p[1] == "on"
            print("pular conhecidos:", pular_conhecidos)
        elif p[0] == "ajuda":
            ajuda()
        else:
            print("comando desconhecido - digite 'ajuda'")
    except (IndexError, ValueError, KeyError):
        print("parâmetros inválidos - digite 'ajuda'")
