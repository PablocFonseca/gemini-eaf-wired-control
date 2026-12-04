# Controle com fio para o focalizador Gemini EAF

🇬🇧 [English](README.md) · 🇧🇷 **Português**

Controle físico com 3 botões, feito com um **RP2040-Zero**, que substitui o controle remoto infravermelho do focalizador **Gemini EAF**. Ele se liga na entrada P2 do receptor IR do focalizador, é alimentado por ela e envia os mesmos comandos do controle original (protocolo NEC), só que por fio.

<p align="center"><img src="img/controle-montado.jpg" width="420" alt="Controle montado: caixa Patola PB-060 com três botões azuis e cabo P2"></p>

Autor: **Pablo Fonseca** ([@PablocFonseca](https://github.com/PablocFonseca))

---

## Funcionalidades

- **3 botões**: − (foco ←), + (foco →) e **M** (modo).
- **Sem pilhas e sem IR**: alimentação e sinal pelo mesmo cabo P2.
- **Modo contínuo**: clicar dá um toque; segurar acelera (passos pequenos e, depois de 2 s, passos grandes, o "turbo").
- **Modo passo**: cada toque dá exatamente um passo, pequeno (SLOW) ou grande (FAST).
- **LED RGB** indicando velocidade e modo, com brilho ajustável (10%, 50% e 100%) para uso noturno.
- **Modo debug** com jumper: mensagens pela serial USB.

## Como usar

### Guia rápido

| Quero… | Faça… |
|---|---|
| Mover o foco um pouquinho | **clique** no **+** ou no **−** |
| Mover o foco continuamente | **segure** o **+** ou o **−**: começa com passos pequenos e, depois de 2 s, acelera (LED ciano) |
| Trocar entre FAST e SLOW | **clique** no **M** |
| Entrar ou sair do modo passo | **segure** o **M** por ~1 s, até as 3 piscadas brancas |
| Dar exatamente um passo | no modo passo, **clique** no **+** ou no **−** (pequeno em SLOW, grande em FAST) |
| Mudar o brilho do LED | **duplo clique** no **M** (10% → 50% → 100%) |

### Botão M
| Ação | Efeito |
|---|---|
| Clique | alterna **FAST** ↔ **SLOW** (envia o comando ao EAF) |
| Duplo clique | brilho do LED: 10% → 50% → 100% |
| Segurar ~1 s | alterna **contínuo** ↔ **passo** (3 piscadas brancas) |

### Botões − / +
| Modo | Clique | Segurar |
|---|---|---|
| **Contínuo** (LED fixo) | envia ← / → uma vez | passos pequenos (←\| / \|→) repetidos; depois de 2 s, passos grandes (←\|\| / \|\|→), o "turbo" |
| **Passo** (LED piscando) | 1 passo: pequeno no SLOW, grande no FAST | — (um passo por toque) |

### LED
| LED | Significado |
|---|---|
| 🟢 Verde fixo | FAST, contínuo (estado ao ligar) |
| 🔴 Vermelho fixo | SLOW, contínuo |
| 🟢 / 🔴 piscando devagar | modo passo (grande / pequeno) |
| ⚪ Pulso branco | comando enviado |
| ⚪ Branco piscando rápido | segurando: passos pequenos |
| 🩵 Ciano piscando rápido | turbo: passos grandes |
| ⚪ 3 piscadas brancas | mudou contínuo/passo |
| 🟣 Magenta 2× / 1× | debug ligado / desligado |

## Lista de materiais

| Qtd | Item | Observação |
|---|---|---|
| 1 | **Waveshare RP2040-Zero** (ou clone) | de preferência com barra de pinos já soldada |
| 3 | **Botão push de painel 12 mm**, 2 terminais | momentâneo (sem trava), normalmente aberto |
| 1 | **Cabo de fone de ouvido estéreo velho** (plugue P2 3,5 mm de 3 vias) | corte o cabo e use o lado do plugue; alternativa: adaptador "P2 macho para borne" |
| 1 | **Caixa plástica Patola PB-060**, **29 × 52 × 64 mm** (altura × largura × comprimento), com abas de fixação | para fixar no corpo do focalizador |
| 1 | Conector Wago 221 (4–5 vias) | para juntar os GNDs sem solda |
| ~10 | **Jumpers Dupont** fêmea-fêmea / fêmea-macho | ligações na barra de pinos |
| 1 | Jumper de encaixe 2,54 mm | modo debug (opcional) |
| 1 | Cabo USB-C de dados | só para gravar o firmware e para debug |

<table>
  <tr>
    <td align="center"><img src="img/rp2040-zero.webp" width="180" alt="RP2040-Zero com barras de pinos"><br><sub>RP2040-Zero</sub></td>
    <td align="center"><img src="img/botao-push-12mm.webp" width="140" alt="Botão push de painel"><br><sub>Botão push de painel</sub></td>
    <td align="center"><img src="img/jumpers-dupont.jpg" width="160" alt="Kit de jumpers Dupont"><br><sub>Jumpers Dupont</sub></td>
  </tr>
</table>

Opcional, para descobrir ou conferir códigos IR: um receptor IR de 38 kHz (ex.: VS1838B).

### Cabo P2 a partir de um fone de ouvido

1. Corte o cabo do fone deixando uns 30–50 cm do lado do plugue.
2. Descasque. Normalmente há **3 fios**: esquerdo, direito e comum (malha ou fio sem cor). Em muitos fones os fios são **esmaltados**: raspe ou queime levemente a ponta para tirar o verniz antes de ligar.
3. **Identifique com o multímetro (continuidade)**, porque as cores variam de fone para fone:
   - **ponta** do plugue → **3V3**
   - **anel** (o meio) → **GP8**
   - **corpo** (a base) → **GND**

## Ligações

![Esquemático](docs/esquematico.svg)

| Ligação | Pino do RP2040-Zero |
|---|---|
| Botão **−** | **GP2** |
| Botão **+** | **GP4** |
| Botão **M** | **GP6** |
| Outro terminal dos 3 botões | **GND** (comum) |
| **Ponta** do P2 (+3,3 V vindo do EAF) | **3V3** |
| **Anel** do P2 (sinal para o EAF) | **GP8** |
| **Corpo** do P2 | **GND** |
| Jumper de debug | **GP26 ↔ GP27** |

```
            USB-C
  5V  ●  (não usar)       ● GP0  (livre: SDA p/ display futuro)
 GND  ● ← GND comum       ● GP1  (livre: SCL p/ display futuro)
 3V3  ● ← ponta do P2     ● GP2  ── botão −
GP29  ●                   ● GP3
GP28  ●                   ● GP4  ── botão +
GP27  ●─┐ jumper          ● GP5
GP26  ●─┘ debug           ● GP6  ── botão M
GP15  ●                   ● GP7
GP14  ●                   ● GP8  ── anel do P2 (sinal → EAF)
```

> ⚠️ **Confira a pinagem do P2 no seu focalizador antes de ligar.** A pinagem acima foi medida no meu Gemini EAF, com o receptor IR desconectado: ponta = +3,31 V, corpo = GND e anel = entrada de sinal (fica "flutuando" e o multímetro mostra um valor instável). Os pinos do RP2040 **não aceitam 5 V**. Se o seu EAF tiver 5 V no P2, use um transistor no sinal e ligue a alimentação no pino 5V.
>
> Com o P2 conectado, **não ligue o USB ao mesmo tempo** sem um diodo Schottky (1N5819/BAT85) entre a ponta do P2 e o pino 3V3 (faixa do diodo voltada para a placa).

## Instalação

1. **Instale o CircuitPython** no RP2040-Zero:
   - baixe o `.uf2` estável em <https://circuitpython.org/board/waveshare_rp2040_zero/>;
   - segure o botão **BOOT**, conecte o USB e solte o botão; aparece o disco `RPI-RP2`;
   - arraste o `.uf2` para esse disco. A placa reinicia como `CIRCUITPY`.
2. Copie [`firmware/code.py`](firmware/code.py) para a raiz do disco `CIRCUITPY`.
3. Pronto. Nenhuma biblioteca extra é necessária, porque `rp2pio` e `neopixel_write` já vêm no CircuitPython.

> **Por que CircuitPython e não MicroPython?** No meu RP2040-Zero (clone), o MicroPython genérico do Pico não voltava a funcionar depois de desligar e religar a placa, nem com RESET, e só funcionava logo depois de gravar o `.uf2`. Com o CircuitPython da placa a partida é sempre confiável.

## Ajustes

No início do `code.py`:

```python
LONG_PRESS = 0.8          # s para trocar contínuo/passo
NIVEIS_BRILHO = [0.10, 0.50, 1.00]
T_DUPLO = 0.3             # janela do duplo clique
T_SEGURAR = 0.4           # até aqui é clique
T_R2 = 2.0                # segurando: passa para o turbo
INTERVALO_R1 = 0.15       # s entre passos pequenos
INTERVALO_R2 = 0.15       # s entre passos grandes
```

Os intervalos dependem de quão rápido o seu Gemini executa cada passo. Use a ferramenta `console_nec.py` (comando `rajada`) para achar o menor intervalo em que nenhum passo é perdido.

## Debug

Coloque o jumper entre **GP26 e GP27** (o LED pisca magenta 2×) e abra a serial:

```bash
tio /dev/cu.usbmodem*        # ou: screen /dev/cu.usbmodem* 115200
```

Exemplo de saída:
```
DEBUG LIGADO
[  125.10] velocidade: SLOW
[  125.10] TX SLOW  addr=0x80 cmd=0x12
[  127.32] TX R1    addr=0x80 cmd=0x03
[  129.01]    soltou: 12 x R1 + 20 x R2 (5.0 s)
```

## Protocolo IR do Gemini EAF

O controle original usa **NEC**, com **endereço 0x80**. Quando o botão fica segurado, ele manda códigos de repetição a cada ~108 ms.

| Botão | Código | | Botão | Código |
|---|---|---|---|---|
| SLOW | `0x12` | | FAST | `0x1A` |
| ← | `0x1E` | | → | `0x01` |
| ←\| | `0x02` | | \|→ | `0x03` |
| ←\|\| | `0x04` | | \|\|→ | `0x05` |

Uma varredura de todos os outros códigos (0x00–0xFF) não encontrou nenhum comando adicional.

O RP2040 gera o sinal **já demodulado**, igual ao que sai do receptor IR (repouso em nível alto, pulso em nível baixo), usando uma máquina de estados PIO para ter o timing exato do NEC (unidade de 562,5 µs).

## Ferramentas (`ferramentas/`)

| Arquivo | Para que serve |
|---|---|
| [`captura_ir.py`](ferramentas/captura_ir.py) | lê e decodifica um controle IR NEC (receptor IR com OUT no GP2) |
| [`teste_controle.py`](ferramentas/teste_controle.py) | pede cada botão do controle Gemini e confere o código recebido |
| [`console_nec.py`](ferramentas/console_nec.py) | console interativo: envia botões, códigos arbitrários, rajadas e varreduras pelo GP8 |

Para rodar as ferramentas, abra o arquivo no Thonny (interpretador **CircuitPython**) e clique em **Executar**. As que usam o receptor IR ocupam o GP2, então desconecte o botão − enquanto as usa.

O esquemático é gerado por [`docs/gerar_esquematico.py`](docs/gerar_esquematico.py):
`python3 docs/gerar_esquematico.py docs/esquematico.svg pt` (ou `docs/schematic.svg en`).

## Aviso

Projeto pessoal, sem relação com o fabricante do Gemini EAF. Use por sua conta e risco e confira as tensões do seu equipamento antes de ligar qualquer coisa.

## Licença

[MIT](LICENSE) © Pablo Fonseca
