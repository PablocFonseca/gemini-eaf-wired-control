# Teste do controle Gemini EAF - CircuitPython no RP2040-Zero
# Receptor IR: OUT -> GP2, GND -> GND, VCC -> 3V3
# Pede cada botão, lê o código e compara com o esperado.

import board, pulseio, time

ADDR = 0x80
ESPERADO = [
    ("SLOW", 0x12), ("FAST", 0x1A),
    ("←", 0x1E),    ("→", 0x01),
    ("←|", 0x02),   ("|→", 0x03),
    ("←||", 0x04),  ("||→", 0x05),
]
TENTATIVAS = 3

p = pulseio.PulseIn(board.GP2, maxlen=400, idle_state=True)

def decode(d):
    for i in range(len(d) - 1):
        if 8000 < d[i] < 10000 and 4000 < d[i + 1] < 5000:
            bits = d[i + 3:i + 3 + 64:2]
            if len(bits) < 32:
                return None
            v = 0
            for k, s in enumerate(bits):
                if s > 1000:
                    v |= 1 << k
            return v
    return None

def ler_codigo():
    p.clear()
    while True:
        n = len(p)
        if n:
            time.sleep(0.15)
            if len(p) == n:
                d = [p[i] for i in range(n)]
                p.clear()
                v = decode(d)
                if v is None:
                    print("   (sinal incompleto, aperte de novo)")
                    continue
                return v & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF
        time.sleep(0.02)

resultado = []
print("\n=== Teste do controle Gemini ===")
for nome, cmd in ESPERADO:
    ok = False
    for t in range(1, TENTATIVAS + 1):
        print("\nAperte  [ %s ]  (tentativa %d/%d)" % (nome, t, TENTATIVAS))
        addr, c, ci = ler_codigo()
        integro = (c ^ ci) == 0xFF
        if addr == ADDR and c == cmd and integro:
            print("   OK  -> cmd 0x%02X" % c)
            ok = True
            break
        print("   DIFERENTE -> addr 0x%02X cmd 0x%02X (esperado 0x%02X)%s"
              % (addr, c, cmd, "" if integro else " [checksum ruim]"))
        time.sleep(0.5)
    resultado.append((nome, cmd, ok, c))
    time.sleep(0.5)

print("\n=== Resumo ===")
for nome, cmd, ok, lido in resultado:
    print("%-5s esperado 0x%02X  lido 0x%02X  %s"
          % (nome, cmd, lido, "OK" if ok else "<-- CONFERIR"))
print("Fim.")
