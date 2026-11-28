from sketch import BLUE, INK, RED, SOFT, Sketch


def open_box_hcom():
    s = Sketch(
        "ch08-open-box-hcom",
        720,
        330,
        "trans as filling an open box",
        "A square with i running left to right and j running upward. The bottom edge is p, from x to y. The left "
        "wall is the constant x. The right wall is q, climbing from y to z. The top edge is dashed and marked "
        "with a question mark: hcom fills it in, giving a path from x to z.",
    )
    x0, y0, side = 170, 270, 200
    s.line(x0, y0, x0 + side, y0, RED, 2.4)
    s.line(x0, y0, x0, y0 - side, INK, 2.0)
    s.line(x0 + side, y0, x0 + side, y0 - side, BLUE, 2.4)
    s.line(x0, y0 - side, x0 + side, y0 - side, SOFT, 1.6, 1, 1, "6 7")
    for px, py, lab in [(x0, y0, "x"), (x0 + side, y0, "y"), (x0, y0 - side, "x"), (x0 + side, y0 - side, "z")]:
        s.dot(px, py, 3.8)
        s.code(px + (-22 if px == x0 else 10), py + (20 if py == y0 else -8), lab, 15)
    s.note(x0 + 84, y0 + 30, "p", RED, 18)
    s.note(x0 - 40, y0 - 96, "x", SOFT, 15)
    s.note(x0 + side + 14, y0 - 96, "q", BLUE, 18)
    s.text(x0 + 88, y0 - side - 14, "?", size=26, color=RED)
    s.arrow([(40, 300), (80, 302), (118, 298)], SOFT, 1.2)
    s.code(124, 304, "i", 14, SOFT)
    s.arrow([(40, 300), (38, 262), (42, 226)], SOFT, 1.2)
    s.code(34, 214, "j", 14, SOFT)
    s.note(430, 70, "the lid is what\nhcom gives back:\na path from x to z", RED, 15, tilt=-2)
    s.code(420, 200, "hcom(A, 0, 1,", 14)
    s.code(440, 224, "[i = 0 => <j> x,", 14)
    s.code(440, 248, " i = 1 => <j> q @ j],", 14)
    s.code(440, 272, "p @ i)", 14)
    return s


def cofibration_faces():
    s = Sketch(
        "ch08-cofibration-faces",
        640,
        300,
        "The faces of a square, named by equations",
        "A square with its four sides labelled i = 0, i = 1, j = 0 and j = 1, and a dashed diagonal labelled "
        "i = j. A note says Cartesian cubes have no reversal, minimum or maximum on dimensions, only equations "
        "combined with and and or.",
    )
    x0, y0, side = 130, 250, 180
    s.box(x0, y0 - side, side, side, INK, 2.0)
    s.line(x0, y0, x0 + side, y0 - side, BLUE, 1.6, 1, 1, "5 7")
    s.code(x0 - 70, y0 - 84, "i = 0", 14, RED)
    s.code(x0 + side + 12, y0 - 84, "i = 1", 14, RED)
    s.code(x0 + 64, y0 + 28, "j = 0", 14, RED)
    s.code(x0 + 64, y0 - side - 12, "j = 1", 14, RED)
    s.code(x0 + 110, y0 - 120, "i = j", 14, BLUE)
    s.note(380, 80, "no ~i\nno i ∧ j, no i ∨ j", SOFT, 15, tilt=-2)
    s.note(380, 170, "just equations,\njoined with ∧ and ∨", INK, 15, tilt=1)
    return s


def vtype_bridge():
    s = Sketch(
        "ch08-vtype-bridge",
        720,
        280,
        "V glues two equivalent types along the interval",
        "At i = 0 a blob labelled A, at i = 1 a blob labelled B, and between them a band labelled V(i, A, B, e) "
        "joining the two. Arrows f and g run between A and B, standing for the equivalence e. Notes say V at 0 is "
        "A and V at 1 is B.",
    )
    s.ellipse(110, 140, 64, 82)
    s.code(100, 146, "A", 20)
    s.ellipse(600, 140, 64, 82)
    s.code(592, 146, "B", 20)
    s.curve([(170, 92), (350, 70), (540, 92)], SOFT, 1.4, 2)
    s.curve([(170, 190), (350, 212), (540, 190)], SOFT, 1.4, 2)
    s.hatch(240, 96, 230, 92, SOFT, 11, -70, 0.7)
    s.code(270, 146, "V(i, A, B, e)", 16)
    s.arrow([(190, 40), (350, 22), (520, 44)], BLUE, 1.5)
    s.code(340, 22, "f", 14, BLUE)
    s.arrow([(520, 248), (350, 266), (190, 244)], BLUE, 1.5)
    s.code(340, 276, "g", 14, BLUE)
    s.note(40, 260, "V(0, ..) = A", RED, 15, tilt=-2)
    s.note(560, 260, "V(1, ..) = B", RED, 15, tilt=2)
    return s


def univalence_to_rust():
    s = Sketch(
        "ch08-univalence-to-rust",
        720,
        280,
        "What is left of univalence after extraction",
        "A chain written left to right: not_equiv, ua, bool_flip_path and coe across it. Every proof-level step "
        "is crossed out. At the end, the only thing left is the Rust function if b { false } else { true }.",
    )
    steps = [(30, 60, "not_equiv"), (190, 60, "ua(..)"), (310, 60, "bool_flip_path"), (90, 140, "coe(i => .. @ i, 0, 1, b)")]
    for x, y, text in steps:
        s.code(x, y, text, 15)
        s.cut(x, y, 0, len(text), 15, RED, 1.6)
    s.arrow([(130, 54), (156, 48), (182, 54)], SOFT, 1.2)
    s.arrow([(254, 54), (280, 48), (304, 54)], SOFT, 1.2)
    s.arrow([(400, 70), (380, 104), (340, 122)], SOFT, 1.2)
    s.arrow([(260, 160), (300, 196), (340, 206)], INK, 1.6)
    s.code(350, 216, "if b { false } else { true }", 16)
    s.note(380, 254, "that's all Rust ever sees", RED, 15, tilt=-1.5)
    return s


FIGURES = [open_box_hcom, cofibration_faces, vtype_bridge, univalence_to_rust]
