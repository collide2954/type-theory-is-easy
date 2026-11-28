from sketch import BLUE, INK, RED, SOFT, Sketch


def circle_s1():
    s = Sketch(
        "ch09-circle-s1",
        640,
        260,
        "Unit and the circle",
        "Left: Unit, a single dot labelled (). Right: S1, a single dot labelled Base with a loop drawn from it "
        "and back to it, labelled Loop(i).",
    )
    s.code(60, 40, "Unit", 17)
    s.dot(110, 140, 5)
    s.code(124, 136, "()", 15)
    s.note(60, 220, "one point. that's it", SOFT, 14, tilt=-2)

    s.code(340, 40, "S1", 17)
    s.ellipse(470, 130, 96, 62, RED, 2.0, 2)
    s.dot(374, 132, 5)
    s.code(300, 138, "Base", 15)
    s.head(376, 116, -1.25, RED, 2.0, 11)
    s.code(500, 88, "Loop(i)", 14, RED)
    s.note(370, 230, "a point, and a path\nback to itself", RED, 14, tilt=-1)
    return s


def double_cover_mobius():
    s = Sketch(
        "ch09-double-cover-mobius",
        720,
        320,
        "The double cover of the circle",
        "Below, the circle S1. Above it, two strands labelled true and false that run around with the circle "
        "and swap places once, like a Mobius band. A note says going once around turns true into false.",
    )
    s.ellipse(360, 250, 190, 40, INK, 1.8)
    s.code(560, 300, "S1", 16)
    s.curve([(170, 110), (270, 104), (360, 130), (450, 154), (550, 150)], BLUE, 2.0)
    s.curve([(170, 150), (270, 156), (360, 130), (450, 106), (550, 110)], RED, 2.0)
    s.code(104, 114, "true", 14, BLUE)
    s.code(100, 154, "false", 14, RED)
    s.code(566, 114, "true", 14, RED)
    s.code(566, 154, "false", 14, BLUE)
    s.note(300, 42, "Bool over every point,\ntwisted once by not", SOFT, 14, tilt=-2)
    s.line(360, 130, 360, 208, SOFT, 1.0, 1, 0.3, "3 6")
    s.note(220, 196, "once around: true becomes false", RED, 14, tilt=1)
    return s


def upair_quotient():
    s = Sketch(
        "ch09-upair-quotient",
        720,
        280,
        "UPair glues (a, b) to (b, a)",
        "Two dots labelled Pair(a, b) and Pair(b, a) joined by a curved path labelled Swap(a, b, i). Both dots map "
        "down to the same value a + b. A note says any match on UPair has to give the same answer at both ends of "
        "Swap.",
    )
    s.dot(150, 90, 5)
    s.code(80, 66, "Pair(a, b)", 15)
    s.dot(470, 90, 5)
    s.code(420, 66, "Pair(b, a)", 15)
    s.curve([(154, 94), (300, 150), (466, 94)], RED, 2.2, 2)
    s.code(240, 152, "Swap(a, b, i)", 14, RED)
    s.arrow([(150, 100), (240, 200), (296, 220)], SOFT, 1.3)
    s.arrow([(470, 100), (380, 200), (326, 220)], SOFT, 1.3)
    s.code(286, 246, "a + b", 16)
    s.note(500, 190, "every match has to\nagree at both ends", BLUE, 14, tilt=-2)
    return s


def quotient_erasure():
    s = Sketch(
        "ch09-quotient-erasure",
        720,
        280,
        "Path constructors vanish in Rust",
        "Left: the Apollo declarations of S1 and UPair, with the path constructors Loop and Swap crossed out. "
        "Right: the Rust enums that come out, enum S1 with only Base and enum UPair<A> with only Pair(A, A).",
    )
    s.code(30, 50, "enum S1 {", 14)
    s.code(50, 74, "Base,", 14)
    s.code(50, 98, "Loop(<i>) = ..,", 14)
    s.code(30, 122, "}", 14)
    s.cut(50, 98, 0, 15, 14)
    s.code(30, 170, "enum UPair(0 A) {", 14)
    s.code(50, 194, "Pair(a, b),", 14)
    s.code(50, 218, "Swap(a, b, <i>) = ..,", 14)
    s.code(30, 242, "}", 14)
    s.cut(50, 218, 0, 21, 14)
    s.arrow([(330, 140), (380, 128), (420, 140)])
    s.code(440, 74, "enum S1 { Base }", 14)
    s.code(440, 194, "enum UPair<A> {", 14)
    s.code(460, 218, "Pair(A, A),", 14)
    s.code(440, 242, "}", 14)
    s.note(450, 130, "checked, then dropped", RED, 14, tilt=-2)
    return s


FIGURES = [circle_s1, double_cover_mobius, upair_quotient, quotient_erasure]
