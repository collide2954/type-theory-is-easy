from sketch import BLUE, INK, RED, SOFT, Sketch


def preface_bridge():
    s = Sketch(
        "preface-bridge",
        720,
        280,
        "Paper notation, the Rust you know, and Apollo",
        "Left: a scrap of typing-rule notation with a fraction bar. Middle: Rust enum, Option and FnOnce, "
        "labelled as things you already use. Right: an Apollo theorem going into the kernel and coming out "
        "as plain Rust with the proof removed.",
    )
    s.text(28, 58, "Γ, x : A ⊢ b : B", size=19, tilt=-3)
    s.line(30, 74, 196, 70, width=1.8)
    s.text(34, 100, "Γ ⊢ λx. b : Π(x:A). B", size=19, tilt=-2.5)
    s.note(40, 140, "page 2 of the paper.\nmost of us close\nthe tab here", size=14, color=SOFT, tilt=-4)
    s.arrow([(206, 110), (245, 92), (282, 104)], SOFT, 1.4)

    s.code(298, 66, "enum Source { File(..), Default }")
    s.code(298, 96, "Option<T>")
    s.code(298, 126, "impl FnOnce(A) -> B")
    s.code(298, 156, "fn id<A>(x: A) -> A")
    s.ellipse(404, 110, 134, 84, BLUE, 1.4)
    s.note(320, 214, "you already write all of this", color=BLUE, size=15, tilt=1.5)

    s.arrow([(520, 112), (548, 98), (574, 110)], INK, 1.6)
    s.code(582, 62, "theorem ...", 12.5)
    s.code(582, 84, "fn id(0 A, 1 x)", 12.5)
    s.box(578, 104, 118, 34, INK, 1.4)
    s.note(592, 127, "kernel", INK, 15, tilt=0)
    s.arrow([(636, 142), (640, 168), (634, 188)], INK, 1.5)
    s.code(582, 210, "pub fn id<A>(x: A)", 12.5)
    s.note(524, 250, "proof gone, Rust left", RED, 15, tilt=-2)
    return s


def product_vs_sum():
    s = Sketch(
        "ch01-product-vs-sum",
        720,
        330,
        "Products multiply, sums add",
        "Left: a hand-drawn grid with rows false and true and columns 0, 1, 2 up to 255, one cell per pair, "
        "labelled 2 times 256 is 512. Right: two loose bags, one holding false and true, one holding 0 to 255, "
        "with a plus between them, labelled 2 plus 256 is 258. A note says Option of T is T plus 1.",
    )
    s.code(36, 40, "(bool, u8)", 15)
    cols = [96, 148, 200, 270]
    rows = [78, 118]
    for i, label in enumerate(["0", "1", "2", "255"]):
        s.code(cols[i] + 18, 66, label, 12, SOFT, "middle")
    s.code(88, rows[0] + 24, "false", 12, SOFT, "end")
    s.code(88, rows[1] + 24, "true", 12, SOFT, "end")
    for r in rows:
        for c in cols:
            s.box(c, r, 40, 34, INK, 1.2, 1, 2)
    s.text(238, 120, "…", size=20, color=SOFT)
    s.line(92, 76, 92, 156, SOFT, 1.0, 1)
    s.code(116, 101, "f,0", 11)
    s.code(272, 141, "t,255", 11)
    s.note(70, 198, "every row meets every column", SOFT, 14, tilt=-1.5)
    s.note(96, 234, "2 × 256 = 512", RED, 21, tilt=-3)
    s.note(70, 270, "(hold an A and a B)", INK, 14)

    s.line(356, 30, 352, 300, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(392, 40, "Either<bool, u8>", 15)
    s.ellipse(450, 118, 58, 40, INK, 1.5)
    s.code(450, 112, "false", 12, INK, "middle")
    s.code(450, 132, "true", 12, INK, "middle")
    s.note(426, 176, "Left", SOFT, 14)
    s.text(526, 126, "+", size=30, color=RED)
    s.ellipse(618, 118, 72, 46, INK, 1.5)
    s.code(618, 110, "0  1  2", 12, INK, "middle")
    s.code(618, 132, "…  255", 12, INK, "middle")
    s.note(596, 182, "Right", SOFT, 14)
    s.note(436, 234, "2 + 256 = 258", RED, 21, tilt=2)
    s.note(410, 270, "pick a bag, then a value", INK, 14)
    s.note(560, 304, "Option<T> = T + 1", BLUE, 14, tilt=-2)
    return s


def unit_and_void():
    s = Sketch(
        "ch01-unit-and-void",
        640,
        260,
        "Unit has one value, Void has none",
        "Left: a circle around a single dot labelled (), the only value of unit. Right: an empty dashed circle "
        "labelled Void with the note nothing in here, and below it match v with no arms, marked done.",
    )
    s.code(60, 40, "()", 18)
    s.ellipse(150, 112, 70, 56)
    s.dot(146, 114, 4.4)
    s.code(158, 104, "()", 14)
    s.note(60, 206, "one value. free to make,\nso it tells you nothing", SOFT, 14, tilt=-1.5)

    s.code(380, 40, "Void", 18)
    s.ellipse(470, 112, 70, 56, INK, 1.6, 1)
    s.note(436, 108, "nothing\nin here", SOFT, 15, tilt=4)
    s.code(390, 204, "match v {}", 15)
    s.note(392, 238, "zero arms covers every case", RED, 14, tilt=-2)
    return s


def double_negation():
    s = Sketch(
        "ch01-double-negation",
        700,
        270,
        "Double negation goes one way only",
        "Top: a value a of type A goes into not_a and comes out as Void, which works. Bottom: starting from a "
        "function of type (A to Void) to Void there is no road back to a value of A; the arrow ends in a red "
        "question mark.",
    )
    s.code(40, 66, "a : A", 16)
    s.arrow([(112, 60), (160, 52), (204, 60)])
    s.box(212, 38, 138, 38, INK, 1.5)
    s.code(226, 62, "not_a(a)", 15)
    s.arrow([(358, 58), (404, 50), (446, 58)])
    s.code(456, 64, "Void", 16)
    s.note(530, 58, "fine. we built it", INK, 15, tilt=-2)

    s.line(40, 120, 660, 116, SOFT, 0.9, 1, 0.3, dash="3 8")

    s.code(40, 182, "(A -> Void) -> Void", 16)
    s.arrow([(254, 176), (320, 160), (382, 178)], RED, 1.6, "6 6")
    s.text(398, 194, "?", size=40, color=RED)
    s.code(440, 184, "a : A", 16)
    s.strike(436, 178, 500)
    s.note(320, 236, "nothing to build an A from", RED, 15, tilt=1.5)
    return s


def proof_erasure():
    s = Sketch(
        "ch01-proof-erasure",
        720,
        260,
        "Multiplicity 0 is checked and then dropped",
        "An Apollo signature fn id(0 A: Type 0, 1 x: A) goes through the kernel, which checks both "
        "parameters. Out the other side comes pub fn id<A>(x: A), where A is now only a Rust generic and "
        "x is the one value that exists at runtime.",
    )
    sig = "fn id(0 A: Type 0, 1 x: A) -> A"
    s.code(30, 54, sig, 15)
    s.mark(30, 54, sig, 6, 17, 15, RED)
    s.mark(30, 54, sig, 19, 25, 15, BLUE)
    s.note(40, 98, "0: types and proofs.\nchecked, never run", RED, 14, tilt=-2)
    s.note(226, 96, "1: used exactly once", BLUE, 14)

    s.arrow([(360, 72), (408, 108), (432, 140)])
    s.box(410, 140, 120, 42, INK, 1.7)
    s.note(434, 167, "kernel", INK, 16, tilt=0)
    s.hatch(410, 140, 120, 42, SOFT, 7)
    s.arrow([(470, 186), (476, 198), (468, 212)])

    s.code(370, 234, "pub fn id<A>(x: A) -> A", 15)
    s.note(36, 214, "the 0 marks are gone.\nA lives on as a generic", SOFT, 14, tilt=-1.5)
    return s


FIGURES = [preface_bridge, product_vs_sum, unit_and_void, double_negation, proof_erasure]
