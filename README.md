# Wired controller for the Gemini EAF focuser

🇬🇧 **English** · 🇧🇷 [Português](README.pt-BR.md)

A 3-button physical controller built around an **RP2040-Zero** that replaces the infrared remote of the **Gemini EAF** electronic focuser. It plugs into the focuser's IR-receiver jack (3.5 mm), is powered by it, and sends the same commands as the original remote (NEC protocol), over a wire instead of infrared.

<p align="center"><img src="img/controle-montado.jpg" width="420" alt="Assembled controller: Patola PB-060 box with three blue buttons and a 3.5 mm cable"></p>

Author: **Pablo Fonseca** ([@PablocFonseca](https://github.com/PablocFonseca))

---

## Features

- **3 buttons**: − (focus ←), + (focus →) and **M** (mode).
- **No batteries, no IR**: power and signal go through the same 3.5 mm cable.
- **Continuous mode**: click for a nudge; hold to accelerate (small steps, then large steps after 2 s, the "turbo").
- **Step mode**: every click moves exactly one step, small (SLOW) or large (FAST).
- **RGB LED** showing speed and mode, with adjustable brightness (10%, 50% and 100%) for night use.
- **Debug mode** with a jumper: messages over USB serial.

## How to use

### Quick reference

| I want to… | Do this… |
|---|---|
| Nudge the focus a little | **click** **+** or **−** |
| Move the focus continuously | **hold** **+** or **−**: starts with small steps and speeds up after 2 s (cyan LED) |
| Switch between FAST and SLOW | **click** **M** |
| Enter or leave step mode | **hold** **M** for ~1 s, until the 3 white blinks |
| Move exactly one step | in step mode, **click** **+** or **−** (small in SLOW, large in FAST) |
| Change LED brightness | **double-click** **M** (10% → 50% → 100%) |

### M button
| Action | Effect |
|---|---|
| Click | toggles **FAST** ↔ **SLOW** (sends the command to the EAF) |
| Double-click | LED brightness: 10% → 50% → 100% |
| Hold ~1 s | toggles **continuous** ↔ **step** (3 white blinks) |

### − / + buttons
| Mode | Click | Hold |
|---|---|---|
| **Continuous** (steady LED) | sends ← / → once | repeated small steps (←\| / \|→); after 2 s, large steps (←\|\| / \|\|→), the "turbo" |
| **Step** (blinking LED) | 1 step: small in SLOW, large in FAST | — (one step per click) |

### LED
| LED | Meaning |
|---|---|
| 🟢 Steady green | FAST, continuous (power-on state) |
| 🔴 Steady red | SLOW, continuous |
| 🟢 / 🔴 slow blinking | step mode (large / small) |
| ⚪ Short white pulse | command sent |
| ⚪ Fast white blinking | holding: small steps |
| 🩵 Fast cyan blinking | turbo: large steps |
| ⚪ 3 white blinks | switched continuous/step |
| 🟣 Magenta 2× / 1× | debug on / off |

## Bill of materials

| Qty | Item | Notes |
|---|---|---|
| 1 | **Waveshare RP2040-Zero** (or clone) | preferably with pin headers already soldered |
| 3 | **12 mm panel push button**, 2 terminals | momentary (non-latching), normally open |
| 1 | **Old stereo headphone cable** (3-pole 3.5 mm TRS plug) | cut it and keep the plug side; alternative: a "3.5 mm male plug to screw terminal" adapter |
| 1 | **Patola PB-060 plastic box**, **29 × 52 × 64 mm** (height × width × length), with mounting tabs | attaches to the focuser body |
| 1 | Wago 221 lever connector (4–5 poles) | joins the GND wires without soldering |
| ~10 | **Dupont jumper wires**, female-female / female-male | connections to the pin headers |
| 1 | 2.54 mm jumper cap | debug mode (optional) |
| 1 | USB-C data cable | only for flashing the firmware and debugging |

<table>
  <tr>
    <td align="center"><img src="img/rp2040-zero.webp" width="180" alt="RP2040-Zero with pin headers"><br><sub>RP2040-Zero</sub></td>
    <td align="center"><img src="img/botao-push-12mm.webp" width="140" alt="Panel push button"><br><sub>Panel push button</sub></td>
    <td align="center"><img src="img/jumpers-dupont.jpg" width="160" alt="Dupont jumper wire kit"><br><sub>Dupont jumper wires</sub></td>
  </tr>
</table>

Optional, to discover or check IR codes: a 38 kHz IR receiver (e.g. VS1838B).

### 3.5 mm cable from an old headphone

1. Cut the headphone cable, leaving about 30–50 cm on the plug side.
2. Strip it. There are usually **3 wires**: left, right and common (shield or uncoloured wire). In many headphones the wires are **enamelled**: scrape or lightly burn the tip to remove the coating before connecting.
3. **Identify them with a multimeter (continuity)**, because colours vary between headphones:
   - plug **tip** → **3V3**
   - **ring** (middle) → **GP8**
   - **sleeve** (base) → **GND**

## Wiring

![Schematic](docs/schematic.svg)

| Connection | RP2040-Zero pin |
|---|---|
| **−** button | **GP2** |
| **+** button | **GP4** |
| **M** button | **GP6** |
| Other terminal of the 3 buttons | **GND** (common) |
| 3.5 mm **tip** (+3.3 V from the EAF) | **3V3** |
| 3.5 mm **ring** (signal to the EAF) | **GP8** |
| 3.5 mm **sleeve** | **GND** |
| Debug jumper | **GP26 ↔ GP27** |

```
            USB-C
  5V  ●  (do not use)     ● GP0  (free: SDA for a future display)
 GND  ● ← common GND      ● GP1  (free: SCL for a future display)
 3V3  ● ← plug tip        ● GP2  ── − button
GP29  ●                   ● GP3
GP28  ●                   ● GP4  ── + button
GP27  ●─┐ debug           ● GP5
GP26  ●─┘ jumper          ● GP6  ── M button
GP15  ●                   ● GP7
GP14  ●                   ● GP8  ── plug ring (signal → EAF)
```

> ⚠️ **Check the jack pinout on your own focuser before connecting.** The pinout above was measured on my Gemini EAF with the IR receiver unplugged: tip = +3.31 V, sleeve = GND, and ring = signal input (it floats, so the multimeter shows an unstable value). The RP2040 pins are **not 5 V tolerant**. If your EAF has 5 V on the jack, use a transistor on the signal line and feed power to the 5V pin instead.
>
> With the 3.5 mm cable connected, **do not plug in USB at the same time** unless there is a Schottky diode (1N5819/BAT85) between the plug tip and the 3V3 pin (diode stripe towards the board).

## Installation

1. **Install CircuitPython** on the RP2040-Zero:
   - download the stable `.uf2` from <https://circuitpython.org/board/waveshare_rp2040_zero/>;
   - hold the **BOOT** button, plug in USB and release the button; an `RPI-RP2` drive appears;
   - drag the `.uf2` onto that drive. The board reboots as `CIRCUITPY`.
2. Copy [`firmware/code.py`](firmware/code.py) to the root of the `CIRCUITPY` drive.
3. Done. No extra libraries are needed: `rp2pio` and `neopixel_write` are built into CircuitPython.

> **Why CircuitPython and not MicroPython?** On my RP2040-Zero (a clone), the generic Pico MicroPython build would not start again after a power cycle, not even with RESET, and only ran right after flashing the `.uf2`. With the board's CircuitPython build, start-up is always reliable.

## Settings

At the top of `code.py`:

```python
LONG_PRESS = 0.8          # s to toggle continuous/step
NIVEIS_BRILHO = [0.10, 0.50, 1.00]   # LED brightness levels
T_DUPLO = 0.3             # double-click window
T_SEGURAR = 0.4           # shorter than this is a click
T_R2 = 2.0                # holding: switch to turbo
INTERVALO_R1 = 0.15       # s between small steps
INTERVALO_R2 = 0.15       # s between large steps
```

The intervals depend on how fast your Gemini executes each step. Use the `console_nec.py` tool (`rajada` command) to find the shortest interval at which no step is lost.

## Debugging

Put the jumper between **GP26 and GP27** (the LED blinks magenta 2×) and open the serial port:

```bash
tio /dev/cu.usbmodem*        # or: screen /dev/cu.usbmodem* 115200
```

Sample output (messages are in Portuguese):
```
DEBUG LIGADO
[  125.10] velocidade: SLOW
[  125.10] TX SLOW  addr=0x80 cmd=0x12
[  127.32] TX R1    addr=0x80 cmd=0x03
[  129.01]    soltou: 12 x R1 + 20 x R2 (5.0 s)
```

## Gemini EAF IR protocol

The original remote uses **NEC** with **address 0x80**. While a button is held, it sends repeat codes every ~108 ms.

| Button | Code | | Button | Code |
|---|---|---|---|---|
| SLOW | `0x12` | | FAST | `0x1A` |
| ← | `0x1E` | | → | `0x01` |
| ←\| | `0x02` | | \|→ | `0x03` |
| ←\|\| | `0x04` | | \|\|→ | `0x05` |

A scan of all other codes (0x00–0xFF) found no additional commands.

The RP2040 generates the **already demodulated** signal, just like the IR receiver's output (idle high, pulses low), using a PIO state machine for exact NEC timing (562.5 µs unit).

## Tools (`ferramentas/`)

| File | Purpose |
|---|---|
| [`captura_ir.py`](ferramentas/captura_ir.py) | reads and decodes an NEC IR remote (IR receiver OUT on GP2) |
| [`teste_controle.py`](ferramentas/teste_controle.py) | asks for each button of the Gemini remote and checks the received code |
| [`console_nec.py`](ferramentas/console_nec.py) | interactive console: sends buttons, arbitrary codes, bursts and scans on GP8 |

To run a tool, open it in Thonny (**CircuitPython** interpreter) and click **Run**. The tools that use the IR receiver take GP2, so disconnect the − button while using them. Tool prompts and messages are in Portuguese.

The schematic is generated by [`docs/gerar_esquematico.py`](docs/gerar_esquematico.py):
`python3 docs/gerar_esquematico.py docs/schematic.svg en` (or `docs/esquematico.svg pt`).

## Disclaimer

Personal project, not affiliated with the maker of the Gemini EAF. Use at your own risk and check your equipment's voltages before connecting anything.

## License

[MIT](LICENSE) © Pablo Fonseca
