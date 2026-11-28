# Cubes, Kan Filling, and Univalence

At the end of Chapter 7, we pulled off a suspiciously tidy trick. We wrote `refl`, `ap`, and `funext` in one line each, and then we wrote `transport` using `coe`. Every single one of those worked on the first try.

If you were paying attention, though, two awkward questions should have been tapping you on the shoulder:

1. How do you **reverse** a path (`sym`) or **glue two paths end-to-end** (`trans`) when all you have is the interval `I` with endpoints `0` and `1`?
2. How do you ever produce a **nontrivial** path between two types `Path(_ => Type 0, A, B)` so that `coe` actually has something interesting to transport across?

Both answers come from the same geometric idea. A single interval variable `i : I` gives you a line segment. Two interval variables `i, j : I` give you a **square**. Three give you a **cube**. Once your types know how to fill open boxes in every dimension, symmetry, transitivity, and full **Computational Univalence** fall right out of the kernel.

---

## Why a single line is not enough

Try to write `trans` — given `p : Path(_ => A, x, y)` and `q : Path(_ => A, y, z)`, build `Path(_ => A, x, z)` — using only `<i>` and `@`.

You get stuck immediately. Inside `<i> ...`, you have a single dimension variable `i` running from `0` to `1`. You can sample `p @ i` (which goes from `x` to `y`), or you can sample `q @ i` (which goes from `y` to `z`). You cannot write `if i < 0.5` because `I` is not the real numbers — it has no midpoint, no comparison operator, and no `match`.

So how do you stitch `p` and `q` together? You step up one dimension.

Instead of trying to cram both paths onto one line, lay `p` along the bottom of a square (as `i` goes from `0` to `1`), pin the left edge at `x`, and stand `q` up along the right wall (as a second dimension `j` goes from `0` to `1`). Look at the three sides you just built:

![Homogeneous composition as filling an open box](images/ch08-open-box-hcom.svg)

You have built an **open box** — a square with its bottom cap and both vertical walls filled in, and its top lid missing. Now ask the type `A` to fill the box from `j = 0` to `j = 1`. Whatever lands on the top edge at `j = 1` starts at `x` (the top of the left wall) and ends at `z` (the top of the right wall).

That operation is **homogeneous composition**, written `hcom`.

---

## Reading `hcom` without squinting

In Apollo, homogeneous composition looks like this:

```text
hcom(A, r, s, [φ₁ => <j> u₁, φ₂ => <j> u₂, ...], cap)
```

Five ingredients, and every one maps straight to a piece of that cardboard box:

- **`A`** — the type you are working inside. ("Homogeneous" means the type stays fixed as `j` moves; `coe` handles the case where the type itself changes.)
- **`r` and `s`** — the starting and target faces along the filling direction (`0` to `1` in our diagram).
- **`[φ₁ => <j> u₁, ...]`** — the **tube** (the side walls). Each branch gives a **cofibration** `φ` (a condition saying *which* wall you are on, such as `i = 0` or `i = 1`) and a term `<j> u` describing that wall as `j` moves from `r` to `s`.
- **`cap`** — the bottom of the box at `j = r`.

Here is `trans` in Apollo, word for word from [`examples/prelude.ap`](https://github.com/collide2954/apollo/blob/main/examples/prelude.ap):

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

Check the endpoints by substituting `i = 0` and `i = 1` in your head:

- When **`i = 0`**, the first tube wall `i = 0 => <j> x` activates. Because `hcom` ends at `j = 1`, it evaluates `<j> x` at `j = 1`, which is `x`.
- When **`i = 1`**, the second wall `i = 1 => <j> q @ j` activates. At `j = 1`, `q @ 1` reduces to `z`.
- And why does the kernel trust that the walls meet the cap cleanly? Because at `j = 0`:
  - on the left (`i = 0`), the wall `<j> x` gives `x`, and the cap `p @ 0` gives `x`. Match.
  - on the right (`i = 1`), the wall `<j> q @ j` gives `q @ 0 = y`, and the cap `p @ 1` gives `y`. Match.

Now try **symmetry** (`sym : Path(_ => A, x, y) -> Path(_ => A, y, x)`). Same open box, different walls:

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

Pause and admire that trick for a second. We put the constant `x` on the bottom cap, put `p @ j` climbing up the **left** wall (`i = 0`), and put constant `x` on the **right** wall (`i = 1`).
- At `j = 0`: left wall is `p @ 0 = x` (matches cap `x`), right wall is `x` (matches cap `x`).
- At `j = 1`: left top corner is `p @ 1 = y`, right top corner is `x`.

So the top lid runs from `y` to `x`. We reversed a path without ever needing a `1 - i` negation operator on the interval!

---

## Cofibrations: why Cartesian cubical skips De Morgan algebra

If you have read anything about Cubical Agda, you may have seen interval operations like `~i` (reversal), `i ∧ j` (minimum), and `i ∨ j` (maximum). That flavor is **De Morgan cubical type theory**.

Apollo implements **Cartesian cubical type theory** instead (in the tradition of Angiuli, Favonia, Harper, and `cooltt`). In Cartesian cubical type theory, the interval `I` has **no** `~`, `∧`, or `∨` operations on dimensions at all. Instead, boundary conditions are expressed by **cofibrations** — tiny logical formulas built from equalities between dimensions:

![Cartesian cofibrations on a unit square](images/ch08-cofibration-faces.svg)

A cofibration can be:
- `r = s` — two dimensions agree (including `i = 0`, `i = 1`, or even the diagonal `i = j`),
- `φ /\ ψ` — intersection (both equations hold),
- `φ \/ ψ` — union (at least one equation holds),
- `top` or `bot` — always true or always false.

Whenever you write an `hcom`, Apollo's kernel checks two sanity conditions automatically:
1. **Cap agreement**: on every wall `φ`, evaluating the wall at `j = r` must match `cap` under the equations in `φ`.
2. **Wall-to-wall agreement**: wherever two walls `φ₁` and `φ₂` overlap (their intersection `φ₁ /\ φ₂` is satisfiable), both walls must agree on that overlap.

You cannot cheat the box. If a corner does not meet up, the kernel refuses to compile the proof.

### Break it on purpose

Let's test that promise. Take `trans` and sabotage the right wall so it starts at `x` instead of `y` — say, replace `q @ j` with `x`:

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

When `i = 1` and `j = 0`, the right wall says `x`, while the bottom cap `p @ 1` says `y`. Feed that to Apollo and the kernel stops you cold:

```text
bad_trans.ap:1:1: error: in 'bad_trans': composition boundary mismatch
```

No hand-waving, no "assume the corners match". The checker restricts the environment to each face (`i = 1`), normalizes both the tube and the cap at `j = 0`, and rejects the box the instant they disagree.

---

## Equivalences: when two types are "the same"

Now for the second big question from Chapter 7: how do we build a real path between two types, `Path(_ => Type 0, A, B)`, that is not just `<i> Bool`?

In Rust, suppose someone hands you `bool` and `enum Switch { On, Off }`. They are distinct types as far as `rustc` is concerned, yet they carry the exact same information. You can convert `bool -> Switch` and `Switch -> bool`, and doing a round trip in either direction lands you right back where you started.

In type theory, a pair of inverse functions with round-trip proofs is an **equivalence** (specifically, a quasi-equivalence — and for any types, it packages up cleanly as a nested dependent pair):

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

Four fields inside a `Sigma` telescope:
1. `f : (1 _: A) -> B` — the forward conversion.
2. `g : (1 _: B) -> A` — the backward conversion.
3. `sec : (0 b: B) -> Path(_ => B, f(g(b)), b)` — proving `f` undoes `g`.
4. `ret : (0 a: A) -> Path(_ => A, g(f(a)), a)` — proving `g` undoes `f`.

Notice the multiplicities! The conversions `f` and `g` take `1` (runtime linear values), while the round-trip proofs `sec` and `ret` are `0` (completely erased before Rust extraction).

Even better: a type can be equivalent to *itself* in a nontrivial way. Boolean negation `not : (1 _: Bool) -> Bool` is its own inverse:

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

That `not_equiv` is an equivalence from `Bool` to `Bool` that is definitely *not* the identity function — it flips `true` and `false`.

---

## V-types and Computational Univalence (`ua`)

In Vladimir Voevodsky's original Homotopy Type Theory, **Univalence** was added as an *axiom*: "equivalent types are equal." The trouble with an axiom is that axioms do not compute. If you transported `true` along `ua(not_equiv)`, the evaluator just got stuck on a symbolic blob `coe(ua(not_equiv), true)` and shrugged.

Cartesian cubical type theory fixes that permanently with a single primitive type former: the **V-type** (short for *Voevodsky* type).

Given a dimension `r : I`, two types `A` and `B`, and an equivalence `e : Equiv(A, B)`, Apollo lets you write:

```text
V(r, A, B, e)
```

Look at what `V(r, A, B, e)` reduces to at the two ends of the interval:

- When **`r = 0`**, `V(0, A, B, e)` reduces **definitionally** to **`A`**.
- When **`r = 1`**, `V(1, A, B, e)` reduces **definitionally** to **`B`**.

![The V-type bridges two equivalent types along the interval](images/ch08-vtype-bridge.svg)

That means **Univalence is not an axiom in Apollo — it is a one-line theorem**:

```apollo
theorem ua(
    0 A: Type 0,
    0 B: Type 0,
    0 e: Equiv(A, B),
) -> Path(_ => Type 0, A, B) {
    <i> V(i, A, B, e)
}
```

Read that again! Because `V(0, A, B, e) = A` and `V(1, A, B, e) = B`, wrapping `V(i, A, B, e)` in `<i>` immediately has type `Path(_ => Type 0, A, B)`. No magic axiom, no trust-me escape hatch.

To inhabit and eliminate `V(r, A, B, e)` in the middle of the interval, Apollo gives you two matching primitives:

- **`vin(r, a, b)`** — builds a value of `V(r, A, B, e)` from `a : A` and `b : B`, as long as `b` agrees with `f(a)` in `B` (where `f` is the forward map of `e`). At `r = 0` it computes to `a`; at `r = 1` it computes to `b`.
- **`vproj(r, A, B, e, v)`** — projects a value `v : V(r, A, B, e)` into `B`. At `r = 0` it computes `f(v)`; at `r = 1` it computes `v`; on `vin(r, a, b)` it computes `b`.

And what happens when you **coerce** (`coe`) a value across `i => V(i, A, B, e)`?

- `coe(i => V(i, A, B, e), 0, 1, a)` **computes `f(a)`**!
- `coe(i => V(i, A, B, e), 1, 0, b)` **computes `g(b)`**!
- `coe(i => V(i, A, B, e), 0, j, a)` **computes `vin(j, a, f(a))`**!

Watch it happen on `not_equiv`:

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

Look closely at `flip_true_computes`. Its proof is literally **`<i> false`** — reflexivity! The typechecker did not need a single lemma to prove that transporting `true` across `bool_flip_path` equals `false`. It ran `coe` over the V-type, applied `not(true)`, got `false`, and saw that `false` equals `false` by definition.

And if you try to lie to `vin` — say, `<i> vin(i, true, true)` when `not(true)` is `false`:

```apollo
theorem bad_vin() -> Path(i => bool_flip_path @ i, true, true) {
    <i> vin(i, true, true)
}
```

Apollo rejects it immediately:

```text
bad_vin.ap:22:1: error: in 'bad_vin': V-type introduction boundary mismatch at dim 0
```

The bridge only glues values that actually correspond under the equivalence.

---

## Wait — does univalence actually run in Rust?

Here is the payoff that makes all the geometry worth it.

Take `bool_flip_path` — a path in the universe `Type 0` built from a four-tuple equivalence and a cubical V-type — and use it inside a **runtime** `fn`:

```apollo
fn flip_via_univalence(1 b: Bool) -> Bool {
    coe(i => bool_flip_path @ i, 0, 1, b)
}

fn flip_back_via_univalence(1 b: Bool) -> Bool {
    coe(i => bool_flip_path @ i, 1, 0, b)
}
```

You can run this whole file right now in the [Apollo Playground (Univalence preset)](https://collide2954.github.io/apollo/?example=univalence#playground) and click **Build Rust**.

What comes out of `apollo build`?

![Computational univalence reduces to zero-overhead Rust](images/ch08-univalence-to-rust.svg)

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

Not a single `V`, `vin`, `vproj`, `coe`, `Path`, `Sigma`, or `Equiv` survives into the generated Rust! Every `theorem` (`not_not`, `Equiv`, `not_equiv`, `ua`, `bool_flip_path`, `flip_true_computes`) is erased at compile time. During extraction, Apollo normalizes `coe(i => bool_flip_path @ i, 0, 1, b)` straight down to `if b { false } else { true }`.

You proved an equivalence in cubical type theory, turned it into a path in `Type 0` via univalence, transported a runtime boolean across that path, and shipped a 3-line `#![no_std]` `#![forbid(unsafe_code)]` Rust function that compiles to a single `xor` instruction.

---

## Try it yourself

Open the [Univalence preset in the Apollo Playground](https://collide2954.github.io/apollo/?example=univalence#playground) and try these three experiments:

1. **Build your own equivalence between two *different* types.** Define `enum Switch { On, Off }`, write `to_switch : (1 _: Bool) -> Switch` and `to_bool : (1 _: Switch) -> Bool`, prove both round trips, package them into `Equiv(Bool, Switch)`, and coerce a `Bool` into a `Switch` using `ua`. Click **Build Rust** and watch `coerce_switch` extract cleanly to `if b { Switch::On } else { Switch::Off }`.
2. **Compose a double-flip.** Add `fn double_flip(1 b: Bool) -> Bool { flip_via_univalence(flip_via_univalence(b)) }` and prove `theorem double_flip_id(0 b: Bool) -> Path(_ => Bool, double_flip(b), b)` by matching on `b`.
3. **Sabotage a corner.** Change `<i> vin(i, true, false)` to `<i> vin(i, true, true)` and watch Apollo catch the boundary mismatch at dimension `0` on the spot.

---

## Where this leaves us

With `hcom`, cofibrations, and V-types in place, our type theory can now:
- compose and invert paths by filling open boxes (`hcom`),
- verify boundary agreement mechanically via Cartesian cofibrations, and
- turn any equivalence between two representations into a real, computable path of types (`ua`) that vanishes completely during Rust extraction.

So far, every inductive type we have built (`Bool`, `Nat`, `enum`, `struct`) only had **point constructors** — values like `true`, `zero`, or `Some(x)`. What happens when a data type is allowed to have **path constructors** too — gluing two values together by definition, the way you build a circle, a quotient set, or an unordered pair?

That is the subject of Chapter 9: **Higher Inductive Types**.
