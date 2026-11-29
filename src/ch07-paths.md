# Equality as a Path

In Rust, asking whether two values are equal means calling `a == b` and getting a `bool`. That `bool` has no memory. Once `PartialEq::eq` returns `true`, the reason the values were equal is gone, and the compiler certainly won't let you use that `true` to treat two types as interchangeable.

The classic dependent type theories (Coq, Lean, Agda without its cubical mode) handle this by defining equality as a tiny inductive type with one constructor:

```text
enum Eq(A, x, y) {
    Refl : Eq(A, x, x)
}
```

That gets you a long way, until you try to prove **function extensionality**:

> If `f(x) == g(x)` for every input `x`, then `f == g`.

With an inductive `Eq` you're stuck. Matching on `Eq` only helps when both sides are already the same variable, and `f` and `g` might be two different algorithms (an iterative `add` and a recursive one, say) that happen to agree everywhere. Those systems end up adding `funext` as an **axiom**, and an axiom doesn't compute: any proof that goes through it gets stuck when you try to evaluate it.

**Cubical type theory** fixes this by changing what equality is.

## Equality Is a Path

Instead of a constructor called `Refl`, Apollo treats a proof that `a` equals `b` in type `A` as a **path**: a function out of an abstract interval `I`, with endpoints `0` and `1`, that gives `a` at `0` and `b` at `1`.

- **`I`** is the abstract interval. It isn't a runtime `f64`; it only exists inside the checker.
- **`0`** and **`1`** are its two endpoints.
- **`Path(_ => A, a, b)`** is the type of paths in `A` from `a` to `b`.

<figure class="illustration">
  <img src="images/ch07-interval-path.svg" alt="Sketch: a short segment I from 0 to 1 with a red point i on it, an arrow labelled p onto a red curve inside a loose blob A that starts at a = p @ 0 and ends at b = p @ 1; on the right, refl drawn as a single red dot at a inside a blob, noted &lt;i&gt; a never moves.">
  <figcaption>A proof that a equals b is a path across the interval. refl is the path that stays put.</figcaption>
</figure>

With that picture, reflexivity is easy. To build a path from `a` to `a`, write a path that ignores `i` and returns `a`:

```apollo
theorem refl(0 A: Type 0, 0 a: A) -> Path(_ => A, a, a) {
    <i> a
}
```

At `i = 0` it's `a`, and at `i = 1` it's `a`.

## Writing and Using Paths: `Path`, `<i>`, and `@`

There are three path primitives, and they mirror ordinary functions (`->`, `|x|`, `f(x)`):

| Ordinary Functions | Cubical Paths |
|---|---|
| `(x: A) -> B` | `Path(i => A, left, right)` |
| `\|x\| body` | `<i> body` |
| `f(arg)` | `p @ r` |

The important property of `p @ r` is that the endpoints compute by definition:

- `p @ 0` reduces to `left`, even when `p` is a variable you know nothing about.
- `p @ 1` reduces to `right`.
- `(<i> body) @ r` substitutes `r` for `i` in `body`.

That's enough to make some classical theorems very short.

**Congruence**, usually called `ap`: if `a == b`, then `f(a) == f(b)`.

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

Check the endpoints: at `i = 0`, `f(p @ 0)` reduces to `f(a)`; at `i = 1`, `f(p @ 1)` reduces to `f(b)`. No `match`, no `J` eliminator, no induction. The whole proof is twelve characters.

**Function extensionality**, the one inductive `Eq` couldn't do without an axiom:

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

The body is `<i> |1 x| h(x) @ i`, and all it does is swap the order of two arguments. `h` takes `x` first and then `i`; the proof takes `i` first and then `x`. At `i = 0` the body is `|1 x| h(x) @ 0`, which reduces to `|1 x| f(x)`, and that's `f` by η-equivalence. At `i = 1` it's `g`. No axiom needed.

<figure class="illustration">
  <img src="images/ch07-ap-and-funext.svg" alt="Sketch: on the left, a red path from a to b inside a blob A, an arrow labelled f, and a matching red path from f(a) to f(b) inside a blob B, with &lt;i&gt; f(p @ i) written underneath; on the right, h(x) @ i noted x first, then i, an arrow, and &lt;i&gt; |x| h(x) @ i noted i first, then x, and funext. no axiom.">
  <figcaption>ap pushes a path through f. funext swaps the order of x and i.</figcaption>
</figure>

## Paths of Types and Transport (`coe`)

You may have wondered about the `_ =>` inside `Path(_ => A, a, b)`. Why is there a binder at all?

Because in cubical type theory the type itself is allowed to change along the interval. Given a line of types `P : I -> Type 0`, you can write a **dependent path** `Path(i => P(i), a, b)` where `a` lives in `P(0)` and `b` lives in `P(1)`.

And given a path between types, `p : Path(_ => Type 0, A, B)`, the coercion primitive **`coe`** moves a value `x : A` from `i = 0` to `i = 1`, giving a value of type `B`:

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

If the start and end are the same, `coe(line, r, r, x)` computes straight back to `x`. So `transport_refl`, the fact that `transport(A, A, <i> A, x) == x`, is also a one-liner.

<figure class="illustration">
  <img src="images/ch07-transport-coe.svg" alt="Sketch: a row of vertical strokes for the types along a line, A at i = 0 on the left and B at i = 1 on the right; a red dot x on A slides along a red arrow to a dot on B, with coe(i => p @ i, 0, 1, x) written above.">
  <figcaption>coe carries a value from one end of a line of types to the other.</figcaption>
</figure>

## Paths in Practice

Here's `add_zero_right` again, now that `<i>` and `@` mean something:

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

In the `succ` arm, `ih` has type `Path(_ => Nat, add(k, zero), k)`. Wrapping it as `<i> succ(ih @ i)` is just `ap` with `succ`:

- At `i = 0`, `succ(ih @ 0)` reduces to `succ(add(k, zero))`, which is what `add(succ(k), zero)` computes to.
- At `i = 1`, `succ(ih @ 1)` reduces to `succ(k)`.

[Try it in the playground](https://collide2954.github.io/apollo/?example=arithmetic#playground), and then try breaking it: change `zero => <i> zero` to `zero => <i> succ(zero)`. The kernel catches the bad endpoint straight away (`error: in 'add_zero_right': path boundary mismatch`).

A side note for later: Apollo can also find simple equalities like this one on its own (Chapter 13 shows how). Writing `auto` as the whole body of `add_zero_right` works, and the kernel checks the proof `auto` builds just as it checks one you wrote by hand. It's still worth writing this one yourself once, because `auto` is assembling the same `<i>`, `@`, and induction pieces you just used.

When you click **Build Rust**, `add_zero_right` vanishes. `Path` proofs are checked in erased mode, so no interval variable, path lambda, or equality witness survives into the `#![no_std]` output.

<figure class="illustration">
  <img src="images/ch07-path-boundary-check.svg" alt="Sketch: &lt;i&gt; succ(ih @ i) with i := 0 giving succ(add(k, zero)) and i := 1 giving succ(k), both ticked and noted apollo check: both ends have to match the goal; on the right, theorem add_zero_right crossed out in red above pub fn add(n, m), noted apollo build: proof gone.">
  <figcaption>The kernel checks both ends of every path, then the build drops the proof.</figcaption>
</figure>

We've used `coe` to move values along a path of types, which leaves an obvious question: how do you build an interesting path between two types in the first place? That's the subject of Chapter 8, along with reversing and composing paths, which turn out to need a second dimension.

## Exercises

1. Prove that functions respect paths: from `p : Path(_ => A, x, y)`, build a path from `f(x)` to `f(y)`.

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem ap(0 A: Type 0, 0 B: Type 0, 0 f: (ω _: A) -> B,
               0 x: A, 0 y: A, 0 p: Path(_ => A, x, y))
       -> Path(_ => B, f(x), f(y)) {
       <i> f(p @ i)
   }
   ```

   </details>

2. Prove `zero + n = n`. Why is this one so much easier than `n + zero = n`?

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem zero_add(0 n: Nat) -> Path(_ => Nat, zero + n, n) {
       <i> n
   }
   ```

   `+` recurses on its first argument, so `zero + n` computes to `n` and both sides are the same. `n + zero` is stuck on the variable `n` and needs induction.

   </details>
