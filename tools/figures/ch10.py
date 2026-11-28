from sketch import BLUE, INK, RED, SOFT, Sketch


def compiler_pipeline():
    s = Sketch(
        "ch10-compiler-pipeline",
        720,
        260,
        "From source to Rust in four stops",
        "Four boxes in a row: syntax and elab, then the kernel, shaded and labelled the part you trust, then "
        "codegen, then rustc with -D warnings. Arrows run between them. A note under the kernel says nothing "
        "unchecked gets past this point.",
    )
    stops = [(24, "syntax + elab"), (200, "kernel"), (374, "codegen"), (548, "rustc")]
    for i, (x, label) in enumerate(stops):
        s.box(x, 86, 148, 56, INK, 2.2 if label == "kernel" else 1.6)
        if label == "kernel":
            s.hatch(x, 86, 148, 56, SOFT, 8)
        s.note(x + 14, 120, label, INK, 16, tilt=0)
        if i < 3:
            s.arrow([(x + 154, 112), (x + 166, 106), (x + 176, 114)])
    s.note(196, 186, "the part you trust.\nnothing unchecked\ngets past here", RED, 14, tilt=-2)
    s.note(40, 60, ".ap", SOFT, 15)
    s.note(560, 60, ".rs, -D warnings", SOFT, 14)
    return s


def erasure_map():
    s = Sketch(
        "ch10-erasure-map",
        720,
        300,
        "What vanishes and what stays",
        "Two hand-written lists. Vanishes, crossed out: theorems, 0 parameters, 0 fields, Path, coe, hcom, V, "
        "and HIT path constructors. Stays: fn becomes pub fn, Bool becomes bool, Nat becomes u128, enum and "
        "struct stay, 1 f becomes impl FnOnce and ω f becomes impl Fn.",
    )
    s.note(40, 40, "vanishes", RED, 18, tilt=-2)
    gone = ["theorem ...", "0 A: Type 0", "0 ok: Path(..)", "coe, hcom, V", "Loop(<i>), Swap(..)"]
    for i, text in enumerate(gone):
        y = 84 + i * 40
        s.code(50, y, text, 15)
        s.cut(50, y, 0, len(text), 15, RED, 1.6)

    s.line(330, 28, 326, 282, SOFT, 1.0, 1, 0.4, dash="2 7")

    s.note(360, 40, "stays", BLUE, 18, tilt=1)
    kept = [("fn", "pub fn"), ("Bool, Nat", "bool, u128"), ("enum, struct", "pub enum, pub struct"),
            ("1 f", "impl FnOnce"), ("ω f", "impl Fn")]
    for i, (src, dst) in enumerate(kept):
        y = 84 + i * 40
        s.code(370, y, src, 14)
        s.arrow([(484, y - 5), (500, y - 9), (516, y - 5)], SOFT, 1.1)
        s.code(526, y, dst, 14)
    return s


def ownership_clone_box():
    s = Sketch(
        "ch10-ownership-clone-box",
        720,
        300,
        "Three things codegen works out for you",
        "Three notes. One: VerifiedNat loses its proof field and becomes a single u128. Two: d and ys are used at "
        "most once on any path, so no Clone bound is added. Three: List has a recursive runtime field, so the tail "
        "is boxed and extern crate alloc appears; modules without one never mention alloc.",
    )
    s.note(30, 40, "1", RED, 20)
    s.code(60, 40, "VerifiedNat { val, ok }", 14)
    s.cut(60, 40, 19, 21, 14)
    s.arrow([(296, 34), (320, 30), (344, 36)], SOFT, 1.2)
    s.code(354, 40, "VerifiedNat { val: u128 }", 14)

    s.note(30, 128, "2", RED, 20)
    s.code(60, 128, "None => d,  Some(v) => v", 14)
    s.note(70, 166, "d used at most once on any path:\nno Clone bound, just a move", BLUE, 14, tilt=-1)

    s.note(30, 236, "3", RED, 20)
    s.code(60, 236, "Cons(A, Box<List<A>>)", 14)
    s.mark(60, 236, "Cons(A, Box<List<A>>)", 8, 20, 14, RED)
    s.note(360, 230, "recursive runtime field, so:\nextern crate alloc", RED, 14, tilt=-1.5)
    return s


def cargo_integration():
    s = Sketch(
        "ch10-cargo-integration",
        720,
        280,
        "Dropping extracted code into a Cargo workspace",
        "specs/hits.ap goes through apollo check and apollo build into my-verified-core/src/lib.rs, a small no_std "
        "crate. The application crate depends on it by path and calls sum_upair(swapped_pair(3, 4)), which "
        "returns 7.",
    )
    s.code(30, 60, "specs/hits.ap", 15)
    s.arrow([(166, 54), (200, 44), (236, 54)])
    s.note(170, 32, "apollo build", SOFT, 13)
    s.box(244, 30, 210, 56, INK, 1.8)
    s.code(256, 54, "my-verified-core/", 14)
    s.code(270, 76, "src/lib.rs", 14)
    s.note(474, 52, "no_std, no unsafe,\nleft as generated", SOFT, 14, tilt=-1.5)
    s.arrow([(350, 94), (352, 128), (346, 160)], INK, 1.6)
    s.note(366, 132, "path dependency", SOFT, 13)
    s.box(244, 166, 250, 56, INK, 1.8)
    s.code(256, 190, "app/src/main.rs", 14)
    s.code(256, 212, "sum_upair(swapped_pair(3, 4))", 12)
    s.note(510, 206, "== 7", RED, 18, tilt=-3)
    return s


FIGURES = [compiler_pipeline, erasure_map, ownership_clone_box, cargo_integration]
