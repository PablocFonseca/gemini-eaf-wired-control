# Captura e decodifica códigos IR (protocolo NEC) - CircuitPython
# Receptor IR de 38 kHz (ex.: VS1838B): OUT -> GP2, GND -> GND, VCC -> 3V3
# Aponte o controle para o receptor e aperte os botões; o Shell mostra
# endereço, código e quantas repetições chegaram (botão segurado).

import board, pulseio, time

p = pulseio.PulseIn(board.GP2, maxlen=400, idle_state=True)

def decode(d):
    for i in range(len(d) - 1):
        if 8000 < d[i] < 10000 and 4000 < d[i + 1] < 5000:   # cabeçalho NEC
            bits = d[i + 3:i + 3 + 64:2]                       # espaços dos bits
            if len(bits) < 32:
                return None
            v = 0
            for k, s in enumerate(bits):
                if s > 1000:
                    v |= 1 << k                                # LSB primeiro
            return v
    return None

print("Aguardando sinais IR...")
while True:
    n = len(p)
    if n:
        time.sleep(0.15)
        if len(p) == n:                                        # fim do comando
            d = [p[i] for i in range(n)]
            p.clear()
            v = decode(d)
            reps = sum(1 for i in range(len(d) - 1)
                       if 8000 < d[i] < 10000 and 1800 < d[i + 1] < 2700)
            if v is None:
                print("?", n, d[:20])
            else:
                print("addr=0x%02X cmd=0x%02X (inv 0x%02X) repeticoes=%d" %
                      (v & 0xFF, (v >> 16) & 0xFF, (v >> 24) & 0xFF, reps))
    time.sleep(0.02)
