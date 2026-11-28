# Equality as a Path

In Rust, asking whether two values are equal means calling `a == b` and getting back a `bool`. That `bool` is an amnesiac. Once `PartialEq::eq` returns `true`, it throws away *why* the two values were equal, and the Rust compiler certainly will not let you use that `true` to convince the type checker that two types are interchangeable.

Classical dependent type theories (Coq, Lean, Agda without cubical mode) fix that by defining equality as a tiny one-constructor inductive type:

```text
enum Eq(A, x, y) {
    Refl : Eq(A, x, x)
}
```

That gets you remarkably far — until the day you try to prove **function extensionality**:

> If `f(x) == g(x)` for every input `x`, then `f == g`.

With inductive `Eq`, you are completely stuck. Pattern matching on `Eq` only works when both sides are *already* identical variables, and `f` and `g` might be two different algorithms (say, iterative `add` and recursive `add`) that happen to agree on every input. Classical provers have to bolt `funext` on as an unprovable **axiom** — which immediately breaks computation whenever a proof hits that axiom.

**Cubical Type Theory** solves this by changing what equality *is*.

## Equality Is a Continuous Path

Instead of an inductive tag `Refl`, Apollo models an equality between `a` and `b` in type `A` as a **path**: a function out of an abstract unit interval `I` (with endpoints `0` and `1`) that starts at `a` when `i = 0` and lands at `b` when `i = 1`.

- **`I`** is the abstract interval (not a runtime `f64` — it exists only inside the proof checker!).
- **`0`** and **`1`** are the two endpoints of `I`.
- **`Path(_ => A, a, b)`** is the type of paths in `A` from `a` to `b`.

<figure class="illustration">
  <img src="images/ch07-interval-path.svg" alt="Left panel shows the interval I from 0 to 1 mapping via path p into a curve in type A with endpoints p @ 0 = a and p @ 1 = b. Right panel shows refl = <i> a as the constant flat path that stays at a for every i.">
  <figcaption>A proof of a = b is a path across the interval I; reflexivity is just the constant path that never moves.</figcaption>
</figure>

Look at reflexivity under this view. How do you build a path from `a` to `a`? Write a path lambda that ignores `i` and returns `a`:

```apollo
theorem refl(0 A: Type 0, 0 a: A) -> Path(_ => A, a, a) {
    <i> a
}
```

At `i = 0`, `a` is `a`. At `i = 1`, `a` is `a`. Done!

## Reading and Writing Paths: `Path`, `<i>`, and `@`

Apollo gives you exactly three path primitives, and they mirror ordinary functions (`->`, `|x|`, `f(x)`):

| Ordinary Functions | Cubical Paths |
|---|---|
| `(x: A) -> B` | `Path(i => A, left, right)` |
| `\|x\| body` | `<i> body` |
| `f(arg)` | `p @ r` |

The one superpower of `p @ r` is **definitional endpoint computation**:

- `p @ 0` reduces immediately to `left` — even if `p` is an unknown variable!
- `p @ 1` reduces immediately to `right`!
- `(<i> body) @ r` substitutes `r` for `i` inside `body`!

Watch how absurdly short classical theorems become when you have `<i>` and `@`.

First, **congruence (`ap`)** — if `a == b`, then `f(a) == f(b)`:

```apollo
theorem ap(
    0 A: Type 0,
    0 B: Type 0,
    0 f: (1 _: A) -> B,
    0 a: A,
    0 b: A,
    0 p: Path(_ => A, a, b),
) -> Path(_ => B, f(a), f(b)) {
    <i> f(p @ i)
}
```

Check the endpoints in your head: at `i = 0`, `f(p @ 0)` reduces to `f(a)`. At `i = 1`, `f(p @ 1)` reduces to `f(b)`. No `match`, no `J`-eliminator, no induction — one 12-character expression!

Now watch **function extensionality (`funext`)** — the theorem classical type theory cannot even prove without an axiom:

```apollo
theorem funext(
    0 A: Type 0,
    0 B: Type 0,
    0 f: (1 _: A) -> B,
    0 g: (1 _: A) -> B,
    0 h: (0 x: A) -> Path(_ => B, f(x), g(x)),
) -> Path(_ => (1 _: A) -> B, f, g) {
    <i> |1 x| h(x) @ i
}
```

Read that body again: **`<i> |1 x| h(x) @ i`**.

All you did was swap the order of two arguments! Given `x` first and `i` second (`h(x) @ i`), you take `i` first and `x` second (`<i> |1 x| h(x) @ i`). At `i = 0`, `|1 x| h(x) @ 0` reduces to `|1 x| f(x)`, which by η-equivalence *is* `f`. At `i = 1`, it *is* `g`. No axioms!

<figure class="illustration">
  <img src="images/ch07-ap-and-funext.svg" alt="Left panel shows ap carrying a path p from a to b in A through function f to a path from f(a) to f(b) in B. Right panel shows funext flipping the argument order of x and i to turn pointwise paths into a path of functions.">
  <figcaption>With paths as interval functions, congruence is composition and function extensionality is just swapping two binders.</figcaption>
</figure>

## Heterogeneous Paths and Transport (`coe`)

Did you notice the `_ =>` inside `Path(_ => A, a, b)`? Why is there a binder there at all?

Because in Cubical Type Theory, the type itself is allowed to vary along the interval `i`! Given a line of types `P : I -> Type 0`, you can write a **dependent (heterogeneous) path** `Path(i => P(i), a, b)` where `a` lives in `P(0)` and `b` lives in `P(1)`.

And whenever you have a path of types `p : Path(_ => Type 0, A, B)`, Apollo's coercion primitive **`coe`** lets you slide a value `x : A` smoothly from `i = 0` to `i = 1` to get a value of type `B`:

```apollo
fn transport(
    0 A: Type 0,
    0 B: Type 0,
    0 p: Path(_ => Type 0, A, B),
    1 x: A,
) -> B {
    coe(i => p @ i, 0, 1, x)
}
```

And if the start and end dimensions are the same (`coe(line, r, r, x)`), `coe` computes straight back to `x` without doing a thing — which makes `transport_refl` (`transport(A, A, <i> A, x) == x`) a one-liner too!

<figure class="illustration">
  <img src="images/ch07-transport-coe.svg" alt="Fibered bundle diagram showing type A at i=0 morphing across line p @ i into type B at i=1, with coe sliding x in A into coe(i => p @ i, 0, 1, x) in B.">
  <figcaption>Coercion slides a value smoothly across a line of types from dimension 0 to dimension 1.</figcaption>
</figure>

## Paths in Action — and Zero Bytes in Rust

Remember our verified `add_zero_right` theorem from earlier? Look at it again now that you know how `<i>` and `@` work:

```apollo
fn add(1 n: Nat, 1 m: Nat) -> Nat {
    match n {
        zero => m,
        succ(_, acc) => succ(acc),
    }
}

theorem add_zero_right(0 n: Nat) -> Path(_ => Nat, add(n, zero), n) {
    match n as |k| Path(_ => Nat, add(k, zero), k) {
        zero => <i> zero,
        succ(_, ih) => <i> succ(ih @ i),
    }
}
```

Look at that `succ` branch: `ih` has type `Path(_ => Nat, add(k, zero), k)`. Wrapping it in `<i> succ(ih @ i)` is literally `ap` with `succ`!

- At `i = 0`: `succ(ih @ 0)` reduces to `succ(add(k, zero))`, which equals `add(succ(k), zero)`.
- At `i = 1`: `succ(ih @ 1)` reduces to `succ(k)`.

[Try `add_zero_right` live in the Apollo Playground](https://collide2954.github.io/apollo/?example=arithmetic#playground) — and try sabotaging `zero => <i> zero` into `zero => <i> succ(zero)`! Apollo's kernel immediately catches the bad endpoint (`error: in 'add_zero_right': path boundary mismatch`).

And when you click **Build Rust**, `add_zero_right` vanishes completely. Because `Path` proofs live in erased mode (`0`), not a single interval variable, path lambda, or equality witness ever survives into your `#![no_std]` Rust output.

<figure class="illustration">
  <img src="images/ch07-path-boundary-check.svg" alt="Left box shows apollo check verifying body[0/i] == lhs and body[1/i] == rhs in mode 0; right box shows apollo build erasing the theorem completely so only clean Rust remains.">
  <figcaption>Apollo verifies both path endpoints in the kernel, then erases every byte of path machinery before Rust codegen.</figcaption>
</figure>

## What to Keep in Your Pocket

- In Cubical Apollo, an equality proof `Path(i => A, a, b)` is a **continuous path** over the abstract interval `I` with endpoints `0` and `1`.
- **`<i> body`** constructs a path (checked at both `0` and `1`), and **`p @ r`** applies a path (computing `p @ 0 ↦ a` and `p @ 1 ↦ b` definitionally).
- **`ap`** (`<i> f(p @ i)`) and **`funext`** (`<i> |1 x| h(x) @ i`) require zero axioms and zero pattern matching.
- **`coe`** transports values across lines of types (`Path(_ => Type 0, A, B)`), and all `Path` proofs erase to zero bytes in extracted Rust.

We just saw how `coe` transports values across a path of types `Path(_ => Type 0, A, B)` — which begs the biggest question in modern type theory: *how do you actually construct a nontrivial path between two types `A` and `B`?* In Chapter 8, we unlock **Kan composition (`hcom`), V-types, and Computational Univalence (`ua`)**, where an equivalence between `Bool` and `Bool` becomes a real path of types that actually computes `not` in zero-overhead Rust!
