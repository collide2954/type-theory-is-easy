# Cubes, Kan Filling, and Univalence

Chapter 7 went suspiciously smoothly. `refl`, `ap`, and `funext` were one line each, and `transport` was a single `coe`.

But two questions were left hanging:

1. How do you **reverse** a path (`sym`), or **join two paths end to end** (`trans`), when all you have is an interval with endpoints `0` and `1`?
2. How do you build an interesting path between two *types*, `Path(_ => Type 0, A, B)`, so that `coe` has something worth transporting along?

Both answers come from the same geometric idea. One interval variable `i` gives you a line segment. Two, `i` and `j`, give you a **square**. Three give you a cube. If every type knows how to fill in an open box, then symmetry, transitivity, and computational univalence all follow.

## Why One Line Isn't Enough

Try writing `trans` with only `<i>` and `@`: given `p : Path(_ => A, x, y)` and `q : Path(_ => A, y, z)`, produce `Path(_ => A, x, z)`.

You get stuck quickly. Inside `<i> ...` there's one dimension variable, `i`, running from `0` to `1`. You can sample `p @ i`, which runs from `x` to `y`, or `q @ i`, which runs from `y` to `z`. You can't write `if i < 0.5`, because `I` isn't the real numbers. It has no midpoint, no comparison, and no `match`.

So you go up a dimension.

Don't try to fit both paths on one line. Lay `p` along the bottom of a square as `i` goes from `0` to `1`. Pin the left side at `x`. Stand `q` up along the right side as a second variable, `j`, goes from `0` to `1`. That gives you three sides of a square:

<figure class="illustration">
  <img src="images/ch08-open-box-hcom.svg" alt="Sketch: a square with i to the right and j upward; the bottom edge p in red runs from x to y, the left side is the constant x, the right side q in blue climbs from y to z, and the dashed top edge has a red question mark and the note the lid is what hcom gives back: a path from x to z; the hcom call for trans is written beside it.">
  <figcaption>trans as an open box. The bottom and both walls are given, and hcom fills in the lid.</figcaption>
</figure>

That's an **open box**: a square with its bottom and both sides filled in and the top missing. Now ask the type `A` to fill the box from `j = 0` to `j = 1`. Whatever ends up along the top starts at `x` (the top of the left side) and ends at `z` (the top of the right side).

That operation is **homogeneous composition**, `hcom`.

## Reading `hcom`

In Apollo it looks like this:

```text
hcom(A, r, s, [φ₁ => <j> u₁, φ₂ => <j> u₂, ...], cap)
```

Each piece corresponds to part of the box:

- **`A`**: the type you're working in. "Homogeneous" means it stays fixed as `j` moves; `coe` is for when the type itself changes.
- **`r` and `s`**: where the filling starts and ends along `j` (`0` and `1` in the sketch).
- **`[φ₁ => <j> u₁, ...]`**: the walls, also called the tube. Each one has a **cofibration** `φ`, a condition saying which wall it is (like `i = 0` or `i = 1`), and a term `<j> u` describing that wall as `j` goes from `r` to `s`.
- **`cap`**: the bottom of the box, at `j = r`.

Here is `trans`, as written in [`examples/prelude.ap`](https://github.com/collide2954/apollo/blob/main/examples/prelude.ap):

```apollo
theorem trans(
    0 A: Type 0,
    0 x: A,
    0 y: A,
    0 z: A,
    0 p: Path(_ => A, x, y),
    0 q: Path(_ => A, y, z),
) -> Path(_ => A, x, z) {
    <i> hcom(A, 0, 1, [i = 0 => <j> x, i = 1 => <j> q @ j], p @ i)
}
```

Check the ends by setting `i` to `0` and then `1`:

- At `i = 0` the first wall, `i = 0 => <j> x`, applies. `hcom` finishes at `j = 1`, and `<j> x` at `j = 1` is `x`.
- At `i = 1` the second wall applies. At `j = 1`, `q @ 1` reduces to `z`.

The kernel also checks that the walls meet the bottom, at `j = 0`:

- On the left (`i = 0`), the wall `<j> x` gives `x`, and the cap `p @ 0` gives `x`.
- On the right (`i = 1`), the wall `<j> q @ j` gives `q @ 0 = y`, and the cap `p @ 1` gives `y`.

**Symmetry**, `sym : Path(_ => A, x, y) -> Path(_ => A, y, x)`, is the same box with different walls:

```apollo
theorem sym(
    0 A: Type 0,
    0 x: A,
    0 y: A,
    0 p: Path(_ => A, x, y),
) -> Path(_ => A, y, x) {
    <i> hcom(A, 0, 1, [i = 0 => <j> p @ j, i = 1 => <j> x], x)
}
```

This one took me a while to see. The cap is the constant `x`. The left wall (`i = 0`) is `p @ j`, climbing from `x` to `y`. The right wall (`i = 1`) is the constant `x`.

- At `j = 0`: the left wall gives `p @ 0 = x` and the right wall gives `x`, both matching the cap.
- At `j = 1`: the top left corner is `p @ 1 = y` and the top right corner is `x`.

So the lid runs from `y` to `x`, and we've reversed a path without any `1 - i` operation on the interval.

## Cofibrations: Why Cartesian Cubes Skip the De Morgan Operations

If you've read about Cubical Agda, you've seen interval operations like `~i` (reversal), `i ∧ j` (minimum), and `i ∨ j` (maximum). That style is **De Morgan cubical type theory**.

Apollo uses **Cartesian cubical type theory** instead, in the line of work by Angiuli, Favonia, Harper, and the `cooltt` implementation. The interval has **no** `~`, `∧`, or `∨` on dimensions. Boundary conditions are written as **cofibrations**: small formulas built from equations between dimensions.

<figure class="illustration">
  <img src="images/ch08-cofibration-faces.svg" alt="Sketch: a square with its sides labelled i = 0, i = 1, j = 0 and j = 1 in red and a dashed blue diagonal labelled i = j, with the notes no ~i, no i ∧ j, no i ∨ j and just equations, joined with ∧ and ∨.">
  <figcaption>Every face of the square is named by an equation. There's no arithmetic on dimensions.</figcaption>
</figure>

A cofibration is one of:

- `r = s`: two dimensions are equal (including `i = 0`, `i = 1`, or the diagonal `i = j`),
- `φ /\ ψ`: both hold,
- `φ \/ ψ`: at least one holds,
- `top` or `bot`: always or never.

Whenever you write an `hcom`, the kernel checks two things:

1. **Walls meet the cap.** On every wall `φ`, the wall at `j = r` must match `cap`, under the equations in `φ`.
2. **Walls meet each other.** Wherever two walls overlap (`φ₁ /\ φ₂` can hold), they must agree there.

If a corner doesn't line up, the proof is rejected.

### Breaking It on Purpose

Let's test that. Take `trans` and spoil the right wall so it starts at `x` instead of `y`, by replacing `q @ j` with `x`:

```apollo
theorem bad_trans(
    0 A: Type 0,
    0 x: A,
    0 y: A,
    0 p: Path(_ => A, x, y),
) -> Path(_ => A, x, x) {
    <i> hcom(A, 0, 1, [i = 0 => <j> x, i = 1 => <j> x], p @ i)
}
```

At `i = 1`, `j = 0` the right wall says `x` but the cap `p @ 1` says `y`. The kernel says so:

```text
bad_trans.ap:1:1: error: in 'bad_trans': composition boundary mismatch
```

It restricts to the face `i = 1`, normalizes the wall and the cap at `j = 0`, and rejects the box when they differ.

## Equivalences: When Two Types Are "the Same"

Now the second question from Chapter 7: how do we build a real path between two types, `Path(_ => Type 0, A, B)`, that isn't just `<i> Bool`?

In Rust, suppose someone gives you `bool` and `enum Switch { On, Off }`. To `rustc` they're different types, but they hold the same information. You can convert `bool -> Switch` and `Switch -> bool`, and a round trip in either direction gets you back where you started.

In type theory, a pair of inverse functions with proofs of both round trips is an **equivalence** (strictly, a quasi-equivalence). It packs neatly into nested dependent pairs:

```apollo
theorem Equiv(0 A: Type 0, 0 B: Type 0) -> Type 0 {
    Sigma(
        0 f: (1 _: A) -> B,
        Sigma(
            0 g: (1 _: B) -> A,
            Sigma(
                0 sec: (0 b: B) -> Path(_ => B, f(g(b)), b),
                (0 a: A) -> Path(_ => A, g(f(a)), a)
            )
        )
    )
}
```

Four parts:

1. `f : (1 _: A) -> B`, the forward conversion.
2. `g : (1 _: B) -> A`, the backward conversion.
3. `sec : (0 b: B) -> Path(_ => B, f(g(b)), b)`, proof that `f` undoes `g`.
4. `ret : (0 a: A) -> Path(_ => A, g(f(a)), a)`, proof that `g` undoes `f`.

The conversions take their argument at `1`, as ordinary runtime functions. The round-trip proofs are `0` and get erased before extraction.

A type can also be equivalent to itself in a non-obvious way. Boolean negation is its own inverse:

```apollo
fn not(1 b: Bool) -> Bool {
    match b {
        true => false,
        false => true,
    }
}

theorem not_not(0 b: Bool) -> Path(_ => Bool, not(not(b)), b) {
    match b as |x| Path(_ => Bool, not(not(x)), x) {
        true => <i> true,
        false => <i> false,
    }
}

theorem not_equiv() -> Equiv(Bool, Bool) {
    (not, (not, (not_not, not_not)))
}
```

`not_equiv` is an equivalence from `Bool` to `Bool` that isn't the identity. It swaps `true` and `false`.

## V-Types and Computational Univalence (`ua`)

In Voevodsky's original Homotopy Type Theory, **univalence**, "equivalent types are equal", was an *axiom*. Axioms don't compute. If you transported `true` along `ua(not_equiv)`, evaluation got stuck on an opaque `coe(ua(not_equiv), true)` and went no further.

Cartesian cubical type theory fixes that with one extra type former, the **V-type** (V for Voevodsky).

Given a dimension `r : I`, two types `A` and `B`, and an equivalence `e : Equiv(A, B)`, Apollo lets you write

```text
V(r, A, B, e)
```

and it reduces at the two ends of the interval:

- `V(0, A, B, e)` is **`A`**, by definition.
- `V(1, A, B, e)` is **`B`**, by definition.

<figure class="illustration">
  <img src="images/ch08-vtype-bridge.svg" alt="Sketch: a blob A on the left and a blob B on the right joined by a hatched band labelled V(i, A, B, e); blue arrows f and g run between A and B above and below, and the notes V(0, ..) = A and V(1, ..) = B sit in the bottom corners.">
  <figcaption>V joins two equivalent types along the interval: A at one end, B at the other.</figcaption>
</figure>

So in Apollo univalence isn't an axiom. It's a one-line theorem:

```apollo
theorem ua(
    0 A: Type 0,
    0 B: Type 0,
    0 e: Equiv(A, B),
) -> Path(_ => Type 0, A, B) {
    <i> V(i, A, B, e)
}
```

Since `V(0, A, B, e) = A` and `V(1, A, B, e) = B`, the body `<i> V(i, A, B, e)` has type `Path(_ => Type 0, A, B)` directly.

To build and take apart values of `V(r, A, B, e)` in the middle of the interval, there are two more primitives:

- **`vin(r, a, b)`** builds a value of `V(r, A, B, e)` from `a : A` and `b : B`, provided `b` agrees with `f(a)` in `B`, where `f` is the forward map of `e`. At `r = 0` it computes to `a`; at `r = 1`, to `b`.
- **`vproj(r, A, B, e, v)`** sends a `v : V(r, A, B, e)` into `B`. At `r = 0` it computes `f(v)`; at `r = 1`, `v`; and on `vin(r, a, b)` it gives `b`.

And here is what happens when you **coerce** along `i => V(i, A, B, e)`:

- `coe(i => V(i, A, B, e), 0, 1, a)` computes to `f(a)`.
- `coe(i => V(i, A, B, e), 1, 0, b)` computes to `g(b)`.
- `coe(i => V(i, A, B, e), 0, j, a)` computes to `vin(j, a, f(a))`.

With `not_equiv`:

```apollo
theorem bool_flip_path() -> Path(_ => Type 0, Bool, Bool) {
    ua(Bool, Bool, not_equiv)
}

theorem flip_true_computes() -> Path(_ => Bool, coe(i => bool_flip_path @ i, 0, 1, true), false) {
    <i> false
}

theorem flip_inv_computes() -> Path(_ => Bool, coe(i => bool_flip_path @ i, 1, 0, false), true) {
    <i> true
}

theorem flip_dep_path() -> Path(i => bool_flip_path @ i, true, false) {
    <i> vin(i, true, false)
}

theorem vproj_computes() -> Path(_ => Bool, vproj(0, Bool, Bool, not_equiv, true), false) {
    <i> false
}
```

The proof of `flip_true_computes` is `<i> false`, which is reflexivity. The checker needed no lemma to see that transporting `true` along `bool_flip_path` gives `false`. It ran `coe` over the V-type, applied `not(true)`, got `false`, and compared `false` with `false`.

If you lie to `vin`, say with `<i> vin(i, true, true)` when `not(true)` is `false`:

```apollo
theorem bad_vin() -> Path(i => bool_flip_path @ i, true, true) {
    <i> vin(i, true, true)
}
```

Apollo rejects it:

```text
bad_vin.ap:22:1: error: in 'bad_vin': V-type introduction boundary mismatch at dim 0
```

The V-type only glues values that actually correspond under the equivalence.

## Does Univalence Run in Rust?

This is what all the geometry pays for.

Take `bool_flip_path`, a path in `Type 0` built from an equivalence and a V-type, and use it in a **runtime** function:

```apollo
fn flip_via_univalence(1 b: Bool) -> Bool {
    coe(i => bool_flip_path @ i, 0, 1, b)
}

fn flip_back_via_univalence(1 b: Bool) -> Bool {
    coe(i => bool_flip_path @ i, 1, 0, b)
}
```

You can run the whole file in the [playground's univalence preset](https://collide2954.github.io/apollo/?example=univalence#playground) and click **Build Rust**. This is the output:

<figure class="illustration">
  <img src="images/ch08-univalence-to-rust.svg" alt="Sketch: not_equiv, ua(..), bool_flip_path and coe(i => .. @ i, 0, 1, b) written in a chain and each struck out in red, with an arrow down to if b { false } else { true } and the note that's all Rust ever sees.">
  <figcaption>Every proof-level step is erased. What's left is the function you'd have written yourself.</figcaption>
</figure>

```rust
#![no_std]
#![forbid(unsafe_code)]

pub fn not(b: bool) -> bool {
    if b { false } else { true }
}

pub fn flip_via_univalence(b: bool) -> bool {
    if b { false } else { true }
}

pub fn flip_back_via_univalence(b: bool) -> bool {
    if b { false } else { true }
}
```

None of `V`, `vin`, `vproj`, `coe`, `Path`, `Sigma`, or `Equiv` survives. Every `theorem` (`not_not`, `Equiv`, `not_equiv`, `ua`, `bool_flip_path`, `flip_true_computes`) is erased, and during extraction Apollo normalizes `coe(i => bool_flip_path @ i, 0, 1, b)` down to `if b { false } else { true }`.

To spell out what happened: you proved an equivalence, turned it into a path between types with univalence, moved a runtime boolean along that path, and got a three-line `#![no_std]` Rust function out.

## Things to Try

Open the [univalence preset](https://collide2954.github.io/apollo/?example=univalence#playground) and try these:

1. **An equivalence between two different types.** Define `enum Switch { On, Off }`, write `to_switch : (1 _: Bool) -> Switch` and `to_bool : (1 _: Switch) -> Bool`, prove both round trips, package them as `Equiv(Bool, Switch)`, and coerce a `Bool` into a `Switch` with `ua`. Build it and check that `coerce_switch` comes out as `if b { Switch::On } else { Switch::Off }`.
2. **A double flip.** Add `fn double_flip(1 b: Bool) -> Bool { flip_via_univalence(flip_via_univalence(b)) }` and prove `theorem double_flip_id(0 b: Bool) -> Path(_ => Bool, double_flip(b), b)` by matching on `b`.
3. **A bad corner.** Change `<i> vin(i, true, false)` to `<i> vin(i, true, true)` and watch Apollo report the mismatch at dimension `0`.

So far every inductive type we've seen (`Bool`, `Nat`, `enum`, `struct`) has only **point constructors**: values like `true`, `zero`, or `Some(x)`. Chapter 9 asks what happens when a data type can also have **path constructors**, which glue two of its values together by definition. That's how you get a circle, a quotient, or an unordered pair.

## Exercises

1. Transport `true` along the constant line `i => Bool`. What does it compute to? Prove it.

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem coe_const() -> Path(_ => Bool, coe(i => Bool, 0, 1, true), true) {
       <i> true
   }
   ```

   Transport along a line that doesn't move is the identity, and the kernel computes it, so `<i> true` works.

   </details>

2. In your own words, why does `flip_via_univalence` extract to a plain `if`?

   <details>
   <summary>Solution</summary>

   The path `bool_flip` is built from a V-type, and `coe` along a V-type line computes by applying the forward map of the equivalence, `not`. After computation there's no cubical structure left, only `not(b)`, and that's what Rust gets.

   </details>
