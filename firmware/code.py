# Controle com fio para o Gemini EAF - RP2040-Zero + CircuitPython
# Wired controller for the Gemini EAF focuser - RP2040-Zero + CircuitPython
#
# Autor / Author: Pablo Fonseca - https://github.com/PablocFonseca
# Repositório / Repository: https://github.com/PablocFonseca/gemini-eaf-wired-control
# Licença / License: MIT
#
# Gera o sinal NEC já demodulado (igual ao que sai do receptor IR)
# no pino GP8, para ligar no fio de sinal (anel) do P2 do EAF.
#
# Botões (um lado no GPIO, outro no GND comum) - pinos com 1 de folga:
#   GP2 -> "-"  (foco ←)
#   GP4 -> "+"  (foco →)
#   GP6 -> "M"  toque curto: SLOW/FAST | segurar 0,8 s: contínuo/passo
# Debug: jumper entre GP26 e GP27 (pinos vizinhos) = mensagens na serial USB
#   LED magenta: 2 piscadas = debug ligado, 1 = desligado
# Livres para o futuro display I2C: GP0 (SDA) e GP1 (SCL)
# Duplo clique no M: brilho do LED 10% -> 50% -> 100%
# LED RGB da placa (GP16):
#   vermelho = SLOW, verde = FAST | fixo = contínuo, piscando = passo
#   branco fraco = movendo | 3 piscadas rápidas = mudou contínuo/passo
# Modo contínuo: clique = LEFT/RIGHT | segurar = passos r1, após 2 s r2 (LED ciano)

import array, time, board, digitalio, rp2pio, neopixel_write

OUT_PIN = board.GP8
ACTIVE_LOW = True       # receptor IR: repouso alto, pulso baixo
ADDR = 0x80
LONG_PRESS = 0.8        # segundos para trocar contínuo/passo
NIVEIS_BRILHO = [0.10, 0.50, 1.00]   # duplo clique no M cicla entre eles
T_DUPLO = 0.3           # s: janela para o 2º clique do duplo clique

# Aceleração no modo contínuo (ajuste após medir no Gemini)
T_SEGURAR = 0.4         # s: até aqui é clique (envia LEFT/RIGHT uma vez)
T_R2 = 2.0              # s segurando: passa de r1 para r2 (turbo)
INTERVALO_R1 = 0.15     # s entre passos r1
INTERVALO_R2 = 0.15     # s entre passos r2

CMD = {
    "SLOW": 0x12, "FAST": 0x1A,
    "LEFT": 0x1E, "RIGHT": 0x01,   # contínuo
    "L1": 0x02, "R1": 0x03,        # passo pequeno
    "L2": 0x04, "R2": 0x05,        # passo grande
}

# ---------- gerador NEC via PIO (unidade = 562,5 us) ----------
def nec_units(addr, cmd):
    u = [1] * 16 + [0] * 8
    data = addr | ((addr ^ 0xFF) << 8) | (cmd << 16) | ((cmd ^ 0xFF) << 24)
    for i in range(32):
        u += [1] + ([0, 0, 0] if (data >> i) & 1 else [0])
    return u + [1]

def pack(units):
    idle = 1 if ACTIVE_LOW else 0
    lv = [(1 - x) if ACTIVE_LOW else x for x in units]
    while len(lv) % 32:
        lv.append(idle)
    lv += [idle] * 32
    words = array.array("I")
    for k in range(0, len(lv), 32):
        w = 0
        for b in lv[k:k + 32]:
            w = (w << 1) | b
        words.append(w)
    return words

sm = rp2pio.StateMachine(
    array.array("H", [0x7F01]),          # "out pins, 1 [31]"
    frequency=int(32 / 562.5e-6),
    first_out_pin=OUT_PIN, out_pin_count=1,
    initial_out_pin_state=1 if ACTIVE_LOW else 0,
    initial_out_pin_direction=1,
    auto_pull=True, pull_threshold=32, out_shift_right=False,
)

FRAMES = {k: pack(nec_units(ADDR, v)) for k, v in CMD.items()}
REPEAT = pack([1] * 16 + [0] * 4 + [1])

DEBUG = False   # definido pelo jumper GP26-GP27

def log(msg):
    if DEBUG:
        print("[%8.2f] %s" % (time.monotonic(), msg))

def send(name):
    sm.write(FRAMES[name])
    log("TX %-5s addr=0x%02X cmd=0x%02X" % (name, ADDR, CMD[name]))

# ---------- LED ----------
led = digitalio.DigitalInOut(board.GP16)
led.direction = digitalio.Direction.OUTPUT
nivel = 0                                   # índice em NIVEIS_BRILHO
# cores em GRB, escala 0-255 (o brilho é aplicado no set_led)
VERMELHO, VERDE, BRANCO, APAGADO = (0, 255, 0), (255, 0, 0), (255, 255, 255), (0, 0, 0)
CIANO = (255, 0, 255)
MAGENTA = (0, 255, 255)

def set_led(grb):
    f = NIVEIS_BRILHO[nivel]
    neopixel_write.neopixel_write(led, bytearray([int(c * f) for c in grb]))

def cor_modo():
    return VERDE if fast else VERMELHO

def piscar_confirmacao():
    for _ in range(3):
        set_led(BRANCO); time.sleep(0.08)
        set_led(APAGADO); time.sleep(0.08)

# ---------- botões ----------
def button(pin):
    b = digitalio.DigitalInOut(pin)
    b.switch_to_input(pull=digitalio.Pull.UP)
    return b

b_minus = button(board.GP2)
b_plus = button(board.GP4)
b_mode = button(board.GP6)

# jumper de debug: GP27 fica em nível baixo, GP26 lê (pull-up)
dbg_out = digitalio.DigitalInOut(board.GP27)
dbg_out.switch_to_output(value=False)
dbg_in = button(board.GP26)

fast = True      # False = SLOW, True = FAST (começa em FAST)
passo = False    # False = contínuo, True = passo

def enviar_velocidade():
    send("FAST" if fast else "SLOW")

def mover(btn, direcao):
    set_led(BRANCO)
    if passo:
        tam = "2" if fast else "1"
        send(("L" if direcao < 0 else "R") + tam)
        time.sleep(0.1)                   # pulso branco curto = 1 passo
        set_led(APAGADO)
        while not btn.value:              # um passo por toque
            time.sleep(0.01)
    else:
        # contínuo: clique = LEFT/RIGHT | segurar = acelera r1 -> r2
        lado = "L" if direcao < 0 else "R"
        inicio = time.monotonic()
        while not btn.value and time.monotonic() - inicio < T_SEGURAR:
            time.sleep(0.005)
        if btn.value:                     # soltou antes: foi clique
            send("LEFT" if direcao < 0 else "RIGHT")
            time.sleep(0.1)
        else:                             # segurando: rajada de passos
            n1 = n2 = 0
            aceso = True
            while not btn.value:
                turbo = time.monotonic() - inicio >= T_R2
                t = time.monotonic()
                send(lado + ("2" if turbo else "1"))
                if turbo:
                    n2 += 1
                else:
                    n1 += 1
                aceso = not aceso
                set_led((CIANO if turbo else BRANCO) if aceso else APAGADO)
                iv = INTERVALO_R2 if turbo else INTERVALO_R1
                while not btn.value and time.monotonic() - t < iv:
                    time.sleep(0.002)
            log("   soltou: %d x %s1 + %d x %s2 (%.1f s)"
                % (n1, lado, n2, lado, time.monotonic() - inicio))
    time.sleep(0.05)                      # debounce

def botao_modo():
    global fast, passo, nivel
    t0 = time.monotonic()
    longo = False
    while not b_mode.value:
        if not longo and time.monotonic() - t0 >= LONG_PRESS:
            longo = True
            passo = not passo
            log("modo: " + ("PASSO" if passo else "CONTÍNUO"))
            piscar_confirmacao()
        time.sleep(0.01)
    if not longo:
        # espera um 2º clique para ver se é duplo clique
        time.sleep(0.03)
        t1 = time.monotonic()
        duplo = False
        while time.monotonic() - t1 < T_DUPLO:
            if not b_mode.value:
                duplo = True
                break
            time.sleep(0.005)
        if duplo:
            while not b_mode.value:       # espera soltar o 2º clique
                time.sleep(0.01)
            nivel = (nivel + 1) % len(NIVEIS_BRILHO)
            log("brilho: %d%%" % (NIVEIS_BRILHO[nivel] * 100))
            set_led(cor_modo()); time.sleep(0.3)
        else:
            fast = not fast
            log("velocidade: " + ("FAST" if fast else "SLOW"))
            enviar_velocidade()
    time.sleep(0.05)                      # debounce

def checar_debug():
    # jumper colocado = debug ligado (pode pôr/tirar com a placa ligada)
    global DEBUG
    novo = not dbg_in.value
    if novo != DEBUG:
        DEBUG = novo
        print("DEBUG", "LIGADO" if DEBUG else "DESLIGADO")
        if DEBUG:
            log("estado: %s / %s" % ("FAST" if fast else "SLOW",
                                     "PASSO" if passo else "CONTÍNUO"))
        for _ in range(2 if DEBUG else 1):
            set_led(MAGENTA); time.sleep(0.15)
            set_led(APAGADO); time.sleep(0.15)

# ---------- início ----------
time.sleep(0.5)
enviar_velocidade()

while True:
    checar_debug()
    if not b_mode.value:
        botao_modo()
    elif not b_minus.value:
        mover(b_minus, -1)
    elif not b_plus.value:
        mover(b_plus, +1)

    # LED: fixo no contínuo, piscando (1 Hz) no passo
    if passo and int(time.monotonic() * 2) % 2:
        set_led(APAGADO)
    else:
        set_led(cor_modo())
    time.sleep(0.01)
