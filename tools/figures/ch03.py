from sketch import BLUE, INK, RED, SOFT, Sketch


def ordinary_vs_dependent():
    s = Sketch(
        "ch03-ordinary-vs-dependent",
        720,
        300,
        "One return type, or one per input",
        "Left: an ordinary function with three inputs whose arrows all land in the same box B. Right: "
        "format_flag, a dependent function, where true is sent to a String box and false to a u32 box.",
    )
    s.code(40, 38, "fn(A) -> B", 16)
    for i, label in enumerate(["a1", "a2", "a3"]):
        y = 90 + i * 56
        s.code(50, y, label, 14)
        s.arrow([(80, y - 5), (150, y - 6 + (1 - i) * 10), (214, 150 + (i - 1) * 12)])
    s.box(222, 120, 70, 58, INK, 1.8)
    s.code(250, 155, "B", 17)
    s.note(64, 270, "every input, same box", SOFT, 14, tilt=-1.5)

    s.line(356, 28, 352, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.code(392, 38, "(x: Bool) -> T(x)", 16)
    s.code(410, 104, "true", 14)
    s.code(410, 202, "false", 14)
    s.arrow([(458, 98), (510, 86), (560, 92)])
    s.arrow([(466, 196), (514, 208), (560, 202)])
    s.box(568, 70, 110, 44, INK, 1.8)
    s.code(586, 98, "String", 15)
    s.box(568, 180, 110, 44, INK, 1.8)
    s.code(604, 208, "u32", 15)
    s.note(420, 270, "the input picks the box", RED, 15, tilt=1.5)
    return s


def generics_are_pi():
    s = Sketch(
        "ch03-generics-are-pi",
        720,
        280,
        "Rust splits type and value parameters, Apollo does not",
        "Top: Rust's fn id with the type parameter A in angle brackets and the value x in parentheses, labelled "
        "two separate compartments. Bottom: Apollo's fn id with 0 A: Type 0 and 1 x: A in one parameter list, "
        "labelled one list, different multiplicities.",
    )
    rust = "fn id<A>(x: A) -> A"
    s.note(30, 34, "Rust", SOFT, 15, tilt=-2)
    s.code(40, 80, rust, 18)
    s.mark(40, 80, rust, 5, 8, 18, RED)
    s.mark(40, 80, rust, 8, 14, 18, BLUE)
    s.note(400, 66, "types go in < >\nvalues go in ( )", SOFT, 14, tilt=-1.5)

    s.line(30, 130, 690, 126, SOFT, 0.9, 1, 0.3, dash="3 8")

    apollo = "fn id(0 A: Type 0, 1 x: A) -> A"
    s.note(30, 166, "Apollo", SOFT, 15, tilt=-2)
    s.code(40, 212, apollo, 18)
    s.mark(40, 212, apollo, 6, 17, 18, RED)
    s.mark(40, 212, apollo, 19, 25, 18, BLUE)
    s.note(90, 262, "one list. the 0 and 1 tell them apart", INK, 15, tilt=1)
    return s


def why_pi():
    s = Sketch(
        "ch03-why-pi",
        700,
        280,
        "Counting functions out of Bool",
        "A dependent function over Bool must pick one of two values for false and one of three values for true. "
        "Every combination is a different function, so there are 2 times 3, which is 6.",
    )
    s.code(36, 40, "(x: Bool) -> B(x)", 16)
    s.code(52, 112, "false", 15)
    s.arrow([(108, 106), (150, 98), (190, 104)])
    s.ellipse(256, 104, 58, 32)
    s.code(236, 110, "a   b", 15)
    s.code(52, 206, "true", 15)
    s.arrow([(100, 200), (150, 194), (190, 200)])
    s.ellipse(270, 200, 74, 34)
    s.code(240, 206, "1  2  3", 15)
    s.note(370, 108, "pick one", SOFT, 14, tilt=-2)
    s.note(370, 204, "and pick one", SOFT, 14, tilt=1)
    s.note(500, 150, "2 × 3 = 6", RED, 26, tilt=-4)
    s.note(486, 192, "a product, hence Π", RED, 14)
    return s


def apollo_build_pipeline():
    s = Sketch(
        "ch03-apollo-build-pipeline",
        720,
        300,
        "How multiplicities pick the Rust closure trait",
        "Top: apply takes 1 f, a function used once, and extracts to f: impl FnOnce(A) -> B. Bottom: twice "
        "takes ω f, a function called twice, and extracts to f: impl Fn(A) -> A. The type parameters become "
        "plain Rust generics.",
    )
    a = "fn apply(0 A, 0 B, 1 f, 1 x)"
    s.code(30, 70, a, 14)
    s.mark(30, 70, a, 19, 22, 14, BLUE)
    s.arrow([(330, 64), (360, 58), (392, 66)])
    s.code(400, 70, "f: impl FnOnce(A) -> B", 14)
    s.note(410, 104, "called once, may move", BLUE, 14, tilt=-1.5)

    t = "fn twice(0 A, ω f, 1 x)"
    s.code(30, 186, t, 14)
    s.mark(30, 186, t, 14, 17, 14, RED)
    s.arrow([(330, 180), (360, 174), (392, 182)])
    s.code(400, 186, "f: impl Fn(A) -> A", 14)
    s.note(410, 220, "called twice, must be repeatable", RED, 14, tilt=1)

    s.note(40, 272, "the 0 A, 0 B become <A, B>", SOFT, 14, tilt=-1)
    return s


FIGURES = [ordinary_vs_dependent, generics_are_pi, why_pi, apollo_build_pipeline]
