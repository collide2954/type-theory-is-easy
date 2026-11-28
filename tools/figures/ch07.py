from sketch import BLUE, INK, RED, SOFT, Sketch


def interval_path():
    s = Sketch(
        "ch07-interval-path",
        720,
        300,
        "A path is a function out of the interval",
        "Left: the interval I drawn as a short segment from 0 to 1 with a point i on it. An arrow labelled p "
        "maps it onto a curve inside a blob labelled A, starting at a when i is 0 and ending at b when i is 1. "
        "Right: refl, the constant path, drawn as a single dot at a that never moves.",
    )
    s.line(40, 210, 190, 206, INK, 2.2)
    s.dot(40, 210, 3.6)
    s.dot(190, 206, 3.6)
    s.code(34, 236, "0", 15)
    s.code(186, 232, "1", 15)
    s.dot(126, 208, 3.0, RED)
    s.code(120, 192, "i", 14, RED)
    s.code(100, 274, "I", 17)
    s.arrow([(150, 180), (210, 120), (262, 112)], INK, 1.6)
    s.note(176, 124, "p", INK, 17)
    s.ellipse(390, 130, 120, 94, SOFT, 1.4)
    s.code(320, 60, "A", 17, SOFT)
    s.curve([(310, 170), (340, 100), (420, 168), (470, 92)], RED, 2.2)
    s.dot(310, 170, 3.6)
    s.dot(470, 92, 3.6)
    s.code(280, 196, "a = p @ 0", 13)
    s.code(440, 78, "b = p @ 1", 13)

    s.code(560, 60, "refl", 17)
    s.ellipse(620, 150, 70, 56, SOFT, 1.4)
    s.dot(620, 150, 4.2, RED)
    s.code(632, 146, "a", 15)
    s.note(560, 240, "<i> a\nnever moves", RED, 14, tilt=-2)
    return s


def ap_and_funext():
    s = Sketch(
        "ch07-ap-and-funext",
        720,
        300,
        "ap pushes a path through f, funext swaps two arguments",
        "Left: a path p from a to b inside A, an arrow labelled f, and the matching path from f(a) to f(b) inside "
        "B, labelled <i> f(p @ i). Right: h(x) @ i written as x first then i, an arrow, and <i> |x| h(x) @ i "
        "with i first then x.",
    )
    s.ellipse(90, 120, 66, 60, SOFT, 1.3)
    s.curve([(56, 140), (90, 90), (126, 110)], RED, 2)
    s.code(36, 160, "a", 14)
    s.code(126, 100, "b", 14)
    s.code(70, 44, "A", 16, SOFT)
    s.arrow([(164, 116), (196, 104), (228, 116)])
    s.code(186, 96, "f", 15)
    s.ellipse(300, 120, 66, 60, SOFT, 1.3)
    s.curve([(264, 144), (300, 94), (338, 112)], RED, 2)
    s.code(236, 170, "f(a)", 13)
    s.code(330, 100, "f(b)", 13)
    s.code(286, 44, "B", 16, SOFT)
    s.code(70, 230, "<i> f(p @ i)", 16)
    s.note(70, 268, "that's all ap is", BLUE, 14, tilt=-1)

    s.line(396, 28, 392, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(420, 70, "h(x) @ i", 17)
    s.note(430, 104, "x first, then i", SOFT, 14)
    s.arrow([(500, 120), (510, 148), (500, 170)], INK, 1.6)
    s.code(420, 206, "<i> |x| h(x) @ i", 17)
    s.note(430, 240, "i first, then x", SOFT, 14)
    s.note(520, 280, "funext. no axiom", RED, 16, tilt=-2)
    return s


def transport_coe():
    s = Sketch(
        "ch07-transport-coe",
        720,
        260,
        "coe slides a value along a line of types",
        "A row of vertical strokes standing for the types along a line, starting with A at 0 and ending with B "
        "at 1, each slightly different from the last. A dot x sits on A and is slid along an arrow to the point "
        "coe(i => p @ i, 0, 1, x) on B.",
    )
    for k in range(9):
        x = 90 + k * 64
        height = 70 + 10 * ((k * 7) % 5)
        s.line(x, 140 - height / 2, x + s.rng.uniform(-6, 6), 140 + height / 2, SOFT if 0 < k < 8 else INK,
               1.7 if 0 < k < 8 else 2.4, 2, 1.6)
    s.code(80, 236, "A", 17)
    s.code(596, 236, "B", 17)
    s.code(70, 40, "i = 0", 13, SOFT)
    s.code(580, 40, "i = 1", 13, SOFT)
    s.dot(92, 128, 4.2, RED)
    s.code(104, 124, "x", 15, RED)
    s.arrow([(100, 120), (300, 84), (590, 118)], RED, 1.8)
    s.dot(602, 124, 4.2, RED)
    s.code(320, 72, "coe(i => p @ i, 0, 1, x)", 14)
    s.note(250, 214, "same start and end: x comes back untouched", SOFT, 13.5, tilt=-1)
    return s


def path_boundary_check():
    s = Sketch(
        "ch07-path-boundary-check",
        720,
        260,
        "Checked at both ends, then thrown away",
        "Left: apollo check substitutes 0 and 1 for i in the body of a path and compares each against the left "
        "and right sides of the goal, both ticked. Right: apollo build, where the whole theorem is crossed out "
        "and only the plain Rust function add is left.",
    )
    s.code(30, 44, "<i> succ(ih @ i)", 16)
    s.code(40, 100, "i := 0  →  succ(add(k, zero))", 14)
    s.tick(372, 94, BLUE, 14)
    s.code(40, 140, "i := 1  →  succ(k)", 14)
    s.tick(372, 134, BLUE, 14)
    s.note(40, 196, "apollo check: both ends\nhave to match the goal", SOFT, 14, tilt=-1.5)

    s.line(416, 28, 412, 236, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(440, 60, "theorem add_zero_right", 14)
    s.code(440, 86, "  ...", 14)
    s.line(436, 40, 668, 100, RED, 2.0, 1)
    s.line(440, 100, 664, 40, RED, 2.0, 1)
    s.code(440, 160, "pub fn add(n, m) ...", 14)
    s.note(450, 214, "apollo build: proof gone", RED, 15, tilt=-1)
    return s


FIGURES = [interval_path, ap_and_funext, transport_coe, path_boundary_check]
