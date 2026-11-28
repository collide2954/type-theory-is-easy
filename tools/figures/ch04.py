from sketch import BLUE, INK, RED, SOFT, Sketch


def tuple_vs_sigma():
    s = Sketch(
        "ch04-tuple-vs-sigma",
        720,
        300,
        "A tuple walls its fields apart, a dependent pair does not",
        "Left: the tuple (usize, Vec<u8>) holding 999 next to a two-element vector, with a thick wall between "
        "the slots and the note compiles, still wrong. Right: a dependent pair where the 3 in slot .0 is drawn "
        "flowing into the type [u8; 3] of slot .1.",
    )
    s.code(30, 40, "(usize, Vec<u8>)", 15)
    s.box(40, 80, 90, 56, INK, 1.6)
    s.box(150, 80, 150, 56, INK, 1.6)
    s.line(140, 72, 140, 146, INK, 3.2, 2)
    s.code(66, 114, "999", 16)
    s.code(164, 114, "vec![10, 20]", 14)
    s.note(56, 190, "compiles.\nstill wrong.", RED, 16, tilt=-3)
    s.note(176, 178, "slot .1 can't see\nslot .0", SOFT, 14, tilt=1)

    s.line(356, 28, 352, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(392, 40, "Sigma(1 n: usize, [u8; n])", 14)
    s.box(400, 80, 70, 56, INK, 1.6)
    s.box(500, 80, 170, 56, INK, 1.6)
    s.code(428, 114, "3", 18)
    s.code(514, 114, "[7, 8, 9]", 15)
    s.code(536, 172, "[u8; 3]", 15)
    s.arrow([(440, 142), (470, 186), (528, 172)], BLUE, 1.6)
    s.arrow([(580, 160), (584, 150), (582, 140)], SOFT, 1.2)
    s.note(410, 240, "the value in .0 names\nthe type of .1", BLUE, 15, tilt=-1.5)
    return s


def why_sigma():
    s = Sketch(
        "ch04-why-sigma",
        720,
        300,
        "Dependent pairs add, and Rust enums are small ones",
        "Left: pairs over Bool. With false you get two pairs, (false, a) and (false, b). With true you get three, "
        "(true, 1), (true, 2) and (true, 3). Two plus three is five. Right: enum Packet with Ack(u8) and Data(u16), "
        "where the hidden tag picks which payload type follows.",
    )
    s.code(30, 40, "Sigma(x: Bool, B(x))", 15)
    s.code(40, 96, "(false, a)  (false, b)", 14)
    s.code(40, 150, "(true, 1)  (true, 2)  (true, 3)", 14)
    s.note(260, 100, "2", SOFT, 18)
    s.note(320, 154, "3", SOFT, 18)
    s.note(70, 214, "pick one x, then one partner:\n2 + 3 = 5", RED, 16, tilt=-2)

    s.line(370, 28, 366, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(400, 40, "enum Packet {", 15)
    s.code(420, 66, "Ack(u8),", 15)
    s.code(420, 92, "Data(u16),", 15)
    s.code(400, 118, "}", 15)
    s.box(420, 176, 60, 40, INK, 1.6)
    s.code(434, 202, "tag", 14)
    s.box(492, 176, 110, 40, INK, 1.6)
    s.code(506, 202, "u8 / u16", 14)
    s.arrow([(452, 222), (480, 252), (536, 222)], BLUE, 1.4)
    s.note(456, 280, "the tag picks the payload", BLUE, 14, tilt=1)
    return s


def refinement_pack():
    s = Sketch(
        "ch04-refinement-pack",
        720,
        280,
        "A value and its receipt, until extraction",
        "Left: the pair (n, add_zero_right(n)) with the value half and the proof half. Middle: apollo check "
        "looks at both. Right: in the Rust output only n: u128 is left; the proof half is torn off and costs "
        "zero bytes.",
    )
    pair = "(n, add_zero_right(n))"
    s.code(30, 92, pair, 15)
    s.under(30, 92, pair, 1, 2, 15, BLUE)
    s.mark(30, 92, pair, 4, 21, 15, RED)
    s.note(40, 140, "the value", BLUE, 14)
    s.note(150, 140, "the receipt:\nadd(n, zero) = n", RED, 14, tilt=-2)
    s.arrow([(250, 196), (300, 206), (346, 190)])
    s.box(352, 160, 130, 46, INK, 1.8)
    s.hatch(352, 160, 130, 46, SOFT, 8)
    s.note(366, 190, "apollo check", INK, 15, tilt=0)
    s.arrow([(490, 184), (530, 170), (560, 120)])
    s.code(540, 96, "n: u128", 17)
    s.note(520, 236, "receipt torn off.\n0 bytes at runtime", RED, 15, tilt=-2)
    return s


def sigma_erasure():
    s = Sketch(
        "ch04-sigma-erasure",
        720,
        260,
        "Three pair shapes and what they become in Rust",
        "Three rows. Sigma(1 _: A, B) becomes the Rust tuple (A, B). Sigma(1 y: A, Path(...)) loses its proof "
        "half and becomes plain A. Sigma(0 _: Path(...), A) loses its erased first half and also becomes A.",
    )
    rows = [
        ("Sigma(1 _: A, B)", "(A, B)", None),
        ("Sigma(1 y: A, Path(..))", "A", (14, 22)),
        ("Sigma(0 _: Path(..), A)", "A", (6, 18)),
    ]
    for i, (src, dst, cut) in enumerate(rows):
        y = 62 + i * 70
        s.code(36, y, src, 16)
        if cut:
            s.cut(36, y, cut[0], cut[1], 16)
        s.arrow([(300, y - 6), (360, y - 14), (420, y - 6)])
        s.code(440, y, dst, 17)
    s.note(520, 60, "both halves run", SOFT, 14)
    s.note(500, 130, "the proof never did", RED, 14, tilt=-2)
    s.note(500, 200, "0 means gone", RED, 14, tilt=1)
    return s


FIGURES = [tuple_vs_sigma, why_sigma, refinement_pack, sigma_erasure]
