from sketch import BLUE, INK, RED, SOFT, Sketch


def curry_howard_pipes():
    s = Sketch(
        "ch02-curry-howard-pipes",
        720,
        320,
        "Wiring proofs by matching types",
        "Top: modus tollens drawn as pipe fittings. a of type A goes into a_implies_b, out comes a B, which goes "
        "into not_b, out comes Void. Bottom: distribute sends the value a down whichever arm of the match runs, "
        "Left or Right, so a is used once and needs no Clone.",
    )
    s.note(26, 34, "modus tollens", SOFT, 15, tilt=-2)
    s.code(30, 86, "a : A", 15)
    s.arrow([(86, 80), (112, 74), (138, 80)])
    s.box(146, 58, 128, 36, INK, 1.6)
    s.code(158, 81, "a_implies_b", 13)
    s.arrow([(280, 78), (304, 72), (328, 78)])
    s.code(336, 84, "B", 16)
    s.arrow([(354, 78), (378, 72), (402, 78)])
    s.box(410, 58, 88, 36, INK, 1.6)
    s.code(424, 81, "not_b", 13)
    s.arrow([(504, 78), (528, 72), (552, 78)])
    s.code(560, 84, "Void", 16)
    s.note(460, 128, "only one way the\nshapes fit together", RED, 14, tilt=-2)

    s.line(30, 160, 690, 156, SOFT, 0.9, 1, 0.3, dash="3 8")

    s.note(26, 192, "distribute", SOFT, 15, tilt=-2)
    s.code(30, 244, "(a, b_or_c)", 15)
    s.arrow([(140, 236), (190, 212), (246, 206)])
    s.arrow([(140, 244), (190, 270), (246, 276)])
    s.code(256, 212, "Left((a, b))", 14)
    s.code(256, 282, "Right((a, c))", 14)
    s.mark(256, 212, "Left((a, b))", 6, 7, 14, BLUE, 1.2)
    s.mark(256, 282, "Right((a, c))", 7, 8, 14, BLUE, 1.2)
    s.note(410, 250, "a goes down whichever\narm runs. once. no Clone", BLUE, 14, tilt=1.5)
    return s


def barn_door():
    s = Sketch(
        "ch02-barn-door",
        720,
        300,
        "Partial functions have side exits, proofs do not",
        "Left: a Rust function that promises a T drawn as a box with three gaps in its walls, labelled panic, "
        "loop and calling itself; arrows escape through each gap. Right: an Apollo proof drawn as a closed box "
        "with a single exit on the right labelled a real T.",
    )
    s.code(40, 30, "fn prove_anything<T>() -> T", 14)
    x, y, w, h = 70, 92, 220, 140
    s.line(x, y, x + 80, y)
    s.line(x + 120, y, x + w, y)
    s.line(x + w, y, x + w, y + h)
    s.line(x, y + h, x + 150, y + h)
    s.line(x + 190, y + h, x + w, y + h)
    s.line(x, y, x, y + 50)
    s.line(x, y + 90, x, y + h)
    s.arrow([(x + 100, y + 60), (x + 96, y + 20), (x + 104, y - 26)], RED)
    s.note(x + 116, y - 22, "panic!", RED, 14)
    s.arrow([(x + 40, y + 70), (x - 10, y + 72), (x - 44, y + 66)], RED)
    s.note(20, y + 112, "loop {}", RED, 14, tilt=-4)
    s.arrow([(x + 168, y + 110), (x + 170, y + h + 20), (x + 164, y + h + 44)], RED)
    s.note(x + 182, y + h + 40, "circular()", RED, 14)
    s.note(x + 52, y + 84, "returns T... if\nit returns", SOFT, 14, tilt=-3)

    s.code(410, 40, "theorem in Apollo", 14)
    s.box(430, 76, 200, 150, INK, 2.0)
    s.hatch(430, 76, 200, 150, SOFT, 9, -40, 0.7)
    s.arrow([(530, 150), (600, 148), (676, 152)], INK, 2.0)
    s.note(560, 182, "a real T", INK, 16, tilt=-1)
    s.note(436, 262, "total: no panics, every case,\nalways terminates", BLUE, 14, tilt=-1)
    return s


def excluded_middle():
    s = Sketch(
        "ch02-excluded-middle",
        700,
        280,
        "Excluded middle has nothing to work with",
        "A function excluded_middle with an empty input slot labelled no arguments and a generic A it cannot "
        "look inside. Two possible outputs, Left with a value of A and Right with a function from A to Void, "
        "both marked with question marks.",
    )
    s.code(214, 142, "excluded_middle::<A>()", 15)
    s.box(196, 110, 236, 50, INK, 1.8)
    s.box(46, 116, 90, 40, SOFT, 1.2, 1)
    s.note(40, 186, "no arguments.\nnothing in here", SOFT, 14, tilt=-3)
    s.arrow([(138, 134), (166, 132), (190, 136)], SOFT, 1.2, "4 6")
    s.arrow([(440, 120), (488, 82), (530, 72)])
    s.arrow([(440, 150), (488, 190), (530, 202)])
    s.code(540, 78, "Left(a)", 15)
    s.code(540, 208, "Right(|a| ...)", 15)
    s.text(622, 82, "?", size=28, color=RED)
    s.text(672, 212, "?", size=28, color=RED)
    s.note(232, 64, "A could be (), Void, or\nan open problem in maths", RED, 14, tilt=-1.5)
    s.note(380, 256, "no way to pick a side honestly", INK, 14, tilt=1)
    return s


def apollo_signature():
    s = Sketch(
        "ch02-apollo-signature",
        720,
        300,
        "Reading the Apollo modus_tollens signature",
        "The Apollo signature of modus_tollens written out over several lines. The two type parameters with "
        "multiplicity 0 are circled and labelled gone in Rust. The three value parameters with multiplicity 1 "
        "are underlined and labelled used exactly once. The Void return type is labelled no way out but a "
        "real Void.",
    )
    lines = [
        "fn modus_tollens(",
        "    0 A: Type 0,",
        "    0 B: Type 0,",
        "    1 f: (1 _: A) -> B,",
        "    1 not_b: (1 _: B) -> Void,",
        "    1 a: A,",
        ") -> Void {",
        "    not_b(f(a))",
        "}",
    ]
    for i, text in enumerate(lines):
        s.code(40, 46 + i * 27, text, 15)
    s.mark(40, 73, lines[1], 4, 14, 15, RED)
    s.mark(40, 100, lines[2], 4, 14, 15, RED)
    s.note(256, 86, "types. checked,\nthen gone in Rust", RED, 14, tilt=-2)
    for row in (3, 4, 5):
        s.under(40, 46 + row * 27, lines[row], 4, 5, 15, BLUE, 2)
    s.arrow([(392, 154), (360, 152), (330, 150)], BLUE, 1.3)
    s.note(402, 160, "1 = use exactly once", BLUE, 15, tilt=1)
    s.under(40, 208, lines[6], 5, 9, 15, INK, 1.6)
    s.note(220, 212, "no way out but a real Void", INK, 14, tilt=-1)
    return s


FIGURES = [curry_howard_pipes, barn_door, excluded_middle, apollo_signature]
