from sketch import BLUE, INK, RED, SOFT, Sketch


def _table(s, x, y, op, cells):
    labels = ["0", "1", "ω"]
    s.code(x + 8, y + 22, op, 17, RED)
    for i, lab in enumerate(labels):
        s.code(x + 52 + i * 38, y + 22, lab, 15, SOFT)
        s.code(x + 10, y + 60 + i * 34, lab, 15, SOFT)
    s.line(x + 36, y + 2, x + 36, y + 150, INK, 1.4, 1)
    s.line(x, y + 32, x + 150, y + 32, INK, 1.4, 1)
    for r in range(3):
        for c in range(3):
            s.code(x + 52 + c * 38, y + 60 + r * 34, cells[r][c], 15)


def qtt_semiring():
    s = Sketch(
        "ch06-qtt-semiring",
        720,
        300,
        "The whole rig on an index card",
        "Hand-drawn addition and multiplication tables for 0, 1 and ω. In the addition table 1 plus 1 is ω, "
        "circled. In the multiplication table everything times 0 is 0, circled. To the right, the order: "
        "ω at the top with 0 and 1 below it, and no line between 0 and 1.",
    )
    _table(s, 30, 40, "+", [["0", "1", "ω"], ["1", "ω", "ω"], ["ω", "ω", "ω"]])
    s.ellipse(124, 129, 16, 15, RED, 1.4, 1)
    s.note(70, 234, "use it twice:\nno longer linear", RED, 13.5, tilt=-2)
    _table(s, 230, 40, "×", [["0", "0", "0"], ["0", "1", "ω"], ["0", "ω", "ω"]])
    s.ellipse(286, 130, 16, 58, RED, 1.4, 1)
    s.note(272, 234, "inside a proof,\neverything costs 0", RED, 13.5, tilt=1.5)

    s.code(570, 66, "ω", 22)
    s.code(510, 186, "0", 22)
    s.code(630, 186, "1", 22)
    s.line(564, 76, 522, 164, INK, 1.6)
    s.line(584, 76, 630, 164, INK, 1.6)
    s.line(532, 180, 618, 180, SOFT, 1.0, 1, 0.3, dash="3 6")
    s.cross(576, 180, RED, 11)
    s.note(486, 236, "0 and 1 don't fit\ninside each other", BLUE, 14, tilt=-1.5)
    return s


def affine_vs_linear():
    s = Sketch(
        "ch06-affine-vs-linear",
        720,
        280,
        "How many uses each rule allows",
        "A table with three columns: Rust moves, Apollo 1 and Apollo ω, and three rows: used 0 times, once and "
        "twice. Rust allows 0 and 1 but not 2. Apollo 1 allows only exactly 1. Apollo ω allows all three, adding "
        "a Clone only for the actual duplicate.",
    )
    heads = [("Rust move", 210), ("Apollo 1", 370), ("Apollo ω", 530)]
    for text, x in heads:
        s.note(x - 30, 46, text, INK, 16, tilt=-1)
    rows = [("used 0×", 104), ("used 1×", 156), ("used 2×", 208)]
    for text, y in rows:
        s.code(40, y, text, 15, SOFT)
    s.line(30, 64, 650, 60, INK, 1.4, 1)
    s.line(140, 24, 138, 236, INK, 1.4, 1)
    grid = [[True, False, True], [True, True, True], [False, False, True]]
    for r, (_, y) in enumerate(rows):
        for c, (_, x) in enumerate(heads):
            if grid[r][c]:
                s.tick(x, y - 6, BLUE if c == 2 and r == 2 else INK, 14)
            else:
                s.cross(x, y - 6, RED, 12)
    s.note(560, 236, "+ Clone, last\nuse still moves", BLUE, 13, tilt=-2)
    s.note(300, 262, "1 catches the forgotten drop at check time", RED, 14, tilt=0.5)
    return s


def erasure_firewall():
    s = Sketch(
        "ch06-erasure-firewall",
        720,
        280,
        "Zero is a one-way firewall",
        "A hatched wall down the middle. Left of the wall: runtime values with multiplicity 1 and ω. Right: "
        "erased types and proofs with multiplicity 0. An arrow from runtime into the proof side passes, labelled "
        "0 times 1 is 0. An arrow from the proof side back into runtime hits the wall and is crossed out, "
        "labelled used 1, expected 0.",
    )
    s.box(336, 30, 44, 220, INK, 1.8)
    s.hatch(336, 30, 44, 220, INK, 7, -55, 1.0)
    s.note(40, 50, "runtime", INK, 18, tilt=-2)
    s.code(50, 90, "1 n: Nat", 15)
    s.code(50, 120, "ω d: A", 15)
    s.note(450, 50, "erased", INK, 18, tilt=2)
    s.code(440, 90, "0 A: Type 0", 15)
    s.code(440, 120, "Path(_ => Nat, n, n)", 14)
    s.arrow([(170, 166), (260, 150), (330, 160), (470, 156)], BLUE, 1.8)
    s.note(420, 196, "free: 0 × 1 = 0", BLUE, 15, tilt=-1)
    s.arrow([(560, 236), (480, 230), (390, 226)], RED, 1.8)
    s.cross(406, 226, RED, 16, 2.6)
    s.note(110, 236, "error: used 1, expected 0", RED, 15, tilt=1)
    return s


def branch_and_loop_usage():
    s = Sketch(
        "ch06-branch-and-loop-usage",
        720,
        300,
        "Branches join, loops scale",
        "Left: a match with two arms. When x is used once in each arm the join is 1, still linear. When it is used "
        "once in one arm and not at all in the other, the join is ω. Right: in list_fill the outer value v is used "
        "inside the recursive Cons arm, drawn as a loop, so its use is scaled by ω and the Rust output clones it.",
    )
    s.code(30, 40, "match b {", 14)
    s.code(50, 66, "true  => .. x ..", 14)
    s.code(50, 92, "false => .. x ..", 14)
    s.code(30, 118, "}", 14)
    s.note(210, 80, "1 ⊔ 1 = 1", BLUE, 17, tilt=-2)
    s.code(30, 176, "None    => d,", 14)
    s.code(30, 202, "Some(v) => v,", 14)
    s.note(200, 190, "1 ⊔ 0 = ω", RED, 17, tilt=1.5)
    s.note(40, 256, "only one arm runs, so\nwe join instead of add", SOFT, 13.5, tilt=-1)

    s.line(356, 28, 352, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(380, 60, "Cons(_, _, ih) =>", 14)
    s.code(400, 88, "Cons(v, ih)", 14)
    s.mark(400, 88, "Cons(v, ih)", 5, 6, 14, RED)
    s.curve([(560, 54), (650, 40), (670, 90), (620, 120), (560, 96)], SOFT, 1.4)
    s.head(560, 96, 3.6, SOFT, 1.4)
    s.note(590, 146, "runs n times", SOFT, 13.5)
    s.note(400, 150, "v × ω", RED, 20, tilt=-3)
    s.code(390, 224, "fn list_fill<A: Clone>", 14)
    s.code(400, 250, "Cons(v.clone(), ..)", 14)
    return s


FIGURES = [qtt_semiring, affine_vs_linear, erasure_firewall, branch_and_loop_usage]
