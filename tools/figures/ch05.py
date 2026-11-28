from sketch import BLUE, INK, RED, SOFT, Sketch


def universe_ladder():
    s = Sketch(
        "ch05-universe-ladder",
        720,
        340,
        "The universe ladder",
        "A ladder with four rungs. Bottom: values such as zero, true and pairs. Next: Type 0, holding Nat, Bool "
        "and Option(Nat). Next: Type 1, holding Type 0 and polymorphic function types. Top: Type 2, holding "
        "Type 1. Arrows show each rung living in the one above, and a note says anything on a rung also "
        "fits on every rung above it.",
    )
    s.line(70, 20, 66, 330, INK, 2.2)
    s.line(150, 20, 154, 330, INK, 2.2)
    rungs = [(296, "values", "zero, true, (n, p)"), (220, "Type 0", "Nat, Bool, Option(Nat)"),
             (144, "Type 1", "Type 0, (0 A: Type 0) -> A"), (68, "Type 2", "Type 1")]
    for y, name, items in rungs:
        s.line(68, y, 152, y + s.rng.uniform(-3, 3), INK, 2.0)
        s.code(176, y + 5, name, 15, RED if name != "values" else SOFT)
        s.code(270, y + 5, items, 14)
    for y in (296, 220, 144):
        s.arrow([(166, y - 14), (174, y - 40), (168, y - 62)], SOFT, 1.2)
    s.note(500, 48, "and so on, up forever", SOFT, 14, tilt=-3)
    s.note(478, 290, "anything on a rung fits on\nevery rung above it", BLUE, 14, tilt=-1)
    return s


def paradox_loop():
    s = Sketch(
        "ch05-paradox-loop",
        720,
        300,
        "Two roads into Void",
        "Left: Type : Type drawn as a loop that curls back on itself and drops into Void. Right: enum Bad, whose "
        "constructor takes a function from Bad to Void; the Bad on the left of the arrow is circled and stamped "
        "non-strictly-positive. Both roads end at Void and both are blocked.",
    )
    s.code(40, 52, "Type : Type", 17)
    s.curve([(170, 46), (230, 30), (250, 80), (200, 110), (150, 86), (176, 58)], RED, 1.8, 2)
    s.arrow([(200, 116), (196, 170), (170, 214)], RED, 1.8)
    s.code(124, 238, "Void", 17)
    s.note(40, 140, "Girard, 1972", SOFT, 14, tilt=-3)
    s.cross(240, 160, RED, 16, 2.6)
    s.note(256, 166, "levels", RED, 14)

    s.line(356, 28, 352, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    bad = "Mk(1 f: (1 _: Bad) -> Void)"
    s.code(380, 52, "enum Bad {", 16)
    s.code(400, 82, bad, 15)
    s.code(380, 112, "}", 16)
    s.mark(400, 82, bad, 14, 17, 15, RED)
    s.note(430, 156, "Bad on the left of its\nown arrow", RED, 14, tilt=-1.5)
    s.box(420, 210, 252, 40, RED, 2.0)
    s.code(434, 236, "NonStrictlyPositive", 15, RED)
    return s


def cumulativity_rules():
    s = Sketch(
        "ch05-cumulativity-rules",
        720,
        300,
        "Which floor a type lives on",
        "Three cards. Option(0 A: Type 0) stays in Type 0 because its field val: A lives in Type 0. The type of "
        "the polymorphic id lives in Type 1 because max(1, 0) is 1. struct BoxedType stores a field of type "
        "Type 0, so it must be declared : Type 1.",
    )
    cards = [
        (24, "Option(0 A: Type 0)", "field val: A\nis in Type 0", ": Type 0"),
        (258, "(0 A: Type 0, 1 x: A) -> A", "max(1, 0) = 1", ": Type 1"),
        (492, "struct BoxedType", "stores 0 T: Type 0", ": Type 1"),
    ]
    for x, head, why, floor in cards:
        s.box(x, 50, 206, 170, INK, 1.5)
        s.code(x + 10, 78, head, 12.5 if len(head) > 22 else 14)
        s.note(x + 14, 128, why, SOFT, 14, tilt=-1.5)
        s.note(x + 18, 196, floor, RED, 20, tilt=-3)
    s.note(70, 270, "parameters don't push you up a floor; stored types do", BLUE, 14, tilt=0.5)
    return s


def erased_universes():
    s = Sketch(
        "ch05-erased-universes",
        720,
        260,
        "Universes weigh nothing in Rust",
        "Left: struct BoxedType : Type 1 with fields 0 T: Type 0 and 1 count: Nat. The Type 1 annotation and "
        "the T field are crossed out. Right: the Rust output, pub struct BoxedType with only pub count: u128.",
    )
    s.code(30, 60, "struct BoxedType : Type 1 {", 15)
    s.code(50, 92, "0 T: Type 0,", 15)
    s.code(50, 124, "1 count: Nat,", 15)
    s.code(30, 156, "}", 15)
    s.cut(30, 60, 17, 25, 15)
    s.cut(50, 92, 0, 11, 15)
    s.arrow([(330, 110), (380, 96), (430, 108)])
    s.note(334, 82, "apollo build", SOFT, 13)
    s.code(440, 92, "pub struct BoxedType {", 14)
    s.code(460, 120, "pub count: u128,", 14)
    s.code(440, 148, "}", 14)
    s.note(110, 226, "levels keep the logic honest during check,\nthen they're gone", BLUE, 14, tilt=-1)
    return s


FIGURES = [universe_ladder, paradox_loop, cumulativity_rules, erased_universes]
