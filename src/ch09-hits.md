# Higher Inductive Types

In Rust, you know how an `enum` works. You list a few variants — `Option::None`, `Option::Some(v)` — and the compiler generates a tagged union where every variant produces a distinct value. Two values of an `enum` are equal if and only if they were built by the same variant with equal fields.

That is a wonderful rule right up until you want a data structure whose *meaning* does not care about how you constructed it.

Think about an unordered pair `{a, b}`, a rational number `2/4 == 1/2`, or a set where insertion order does not matter. In Rust, you can write a `struct UnorderedPair<T>(T, T)` and tell your teammates in a doc comment, "Please never write code that cares whether `(3, 4)` or `(4, 3)` came first." And on Tuesday afternoon someone will write `pair.0` anyway, and the compiler will smile and let it through.

**Higher Inductive Types** — HITs for short — fix that problem at the root. A Higher Inductive Type is an `enum` that can declare **path constructors** right alongside ordinary point constructors. You do not merely *hope* callers treat `(a, b)` and `(b, a)` identically; you glue them together by a path inside the type definition itself, and the typechecker refuses to compile any `match` that tries to tell them apart.

---

## The simplest HIT in the universe: the circle `S1`

Before we build quotients for practical Rust code, let's meet the hello-world of Higher Inductive Types: the **circle `S1`**.

An ordinary unit type `Unit` has one point constructor `()`. Now add one **path constructor** `Loop(<i>)` that starts at `Base` (when `i = 0`) and comes right back to `Base` (when `i = 1`):

```apollo
enum S1 {
    Base,
    Loop(<i>) = S1::Base .. S1::Base,
}
```

Read that second line slowly:
- `Loop` takes a dimension argument `<i>` (so you call it as `S1::Loop(i)` with `i : I`).
- The `= S1::Base .. S1::Base` clause pins its two endpoints:
  - `S1::Loop(0)` reduces **definitionally** to `S1::Base`.
  - `S1::Loop(1)` reduces **definitionally** to `S1::Base`.

![Comparing Unit and the Circle S1](images/ch09-circle-s1.svg)

That means `<i> S1::Loop(i)` immediately has type `Path(_ => S1, S1::Base, S1::Base)`:

```apollo
theorem s1_loop() -> Path(_ => S1, S1::Base, S1::Base) {
    <i> S1::Loop(i)
}
```

Now pause for a skeptical question. Wait: `Unit` ALSO has a path from `()` to `()` — namely `<i> ()` (`refl`). How do we know `S1::Loop` is actually a *real* loop and not just `<i> S1::Base` in disguise?

---

## Proving `S1::Loop != refl` with Univalence

Here is where Chapter 8 and Chapter 9 click together like two halves of a puzzle.

Suppose you want to `match` on a value `x : S1`. Because `S1` has both a point constructor `Base` and a path constructor `Loop(i)`, your `match` must provide **two** arms:
1. What to return on `S1::Base`.
2. A path (parametrized by `i : I`) for `S1::Loop(i)` whose endpoints at `i = 0` and `i = 1` **match** what your `S1::Base` arm returned!

Now pick the return type **`Type 0`**!
- On `S1::Base`, return **`Bool`**.
- On `S1::Loop(i)`, we need a path in `Type 0` from `Bool` to `Bool`. We built a *twisted* one in Chapter 8 using a V-type and `not_equiv`: **`V(i, Bool, Bool, not_equiv)`**!

```apollo
theorem double_cover(1 x: S1) -> Type 0 {
    match x as |_| Type 0 {
        S1::Base => Bool,
        S1::Loop(i) => V(i, Bool, Bool, not_equiv),
    }
}
```

Check the coherence condition at both ends of `S1::Loop(i)`:
- At `i = 0`, `V(0, Bool, Bool, not_equiv)` reduces to `Bool` — matching the `S1::Base` arm.
- At `i = 1`, `V(1, Bool, Bool, not_equiv)` reduces to `Bool` — matching the `S1::Base` arm.

Geometrically, you just built the **Möbius strip** (the double cover of the circle) in four lines of Apollo!

![The Mobius double cover over S1](images/ch09-double-cover-mobius.svg)

Now watch what happens when you transport `true : Bool` once around the loop `S1::Loop(i)`:

```apollo
theorem loop_flips_true() -> Path(_ => Bool, coe(i => double_cover(S1::Loop(i)), 0, 1, true), false) {
    <i> false
}
```

The proof is literally **`<i> false`**!
- Transporting `true` along `refl` (`<i> S1::Base`) goes across a constant `Bool` fiber and leaves `true` unchanged (`true`).
- Transporting `true` along `s1_loop` (`<i> S1::Loop(i)`) goes across `V(i, Bool, Bool, not_equiv)` and **flips `true` to `false`**.

Because `true` and `false` are distinct, `S1::Loop` **cannot** equal `refl`. A four-line `enum` plus Univalence just distinguished the circle from a single point — by direct computation!

---

## Practical HITs: unordered pairs as a quotient type

Geometry is fun, and now let's put HITs to work on an everyday systems problem: **enforcing a representation invariant on a data structure**.

Define an **unordered pair** `UPair(A)` where `Pair(a, b)` and `Pair(b, a)` are identified by a path constructor `Swap`:

```apollo
enum UPair(0 A: Type 0) {
    Pair(1 a: A, 1 b: A),
    Swap(1 a: A, 1 b: A, <i>) = UPair::Pair(a, b) .. UPair::Pair(b, a),
}
```

Notice that `Swap` has fields (`1 a: A, 1 b: A`) *and* a trailing dimension `<i>`:
- `UPair::Swap(a, b, 0)` reduces definitionally to `UPair::Pair(a, b)`.
- `UPair::Swap(a, b, 1)` reduces definitionally to `UPair::Pair(b, a)`.

Now suppose we want to compute the sum of an unordered pair of `Nat`s. Addition is commutative (`add(a, b) == add(b, a)`), so the sum does not care which element came first. Once we prove `add_comm(0 a: Nat, 0 b: Nat) -> Path(_ => Nat, add(a, b), add(b, a))`, we can write `sum_upair`:

```apollo
fn sum_upair(1 p: UPair(Nat)) -> Nat {
    match p {
        UPair::Pair(a, b) => add(a, b),
        UPair::Swap(a, b, i) => add_comm(a, b) @ i,
    }
}
```

![Unordered pair quotient UPair enforces symmetry on every match](images/ch09-upair-quotient.svg)

Watch what Apollo checks inside `match p`:
- On the `UPair::Pair(a, b)` arm: runtime code computes `add(a, b)`, respecting linear ownership (`1 a`, `1 b`).
- On the `UPair::Swap(a, b, i)` arm:
  - At `i = 0`, `add_comm(a, b) @ 0` reduces to `add(a, b)`, which matches the `Pair(a, b)` arm.
  - At `i = 1`, `add_comm(a, b) @ 1` reduces to `add(b, a)`, which matches the `Pair(b, a)` arm.
  - And notice QTT working quietly in the background: the `Swap` arm is checked at multiplicity `0` (proof-only coherence), so calling the erased theorem `add_comm` inside a runtime `fn` is completely legal!

### Break it on purpose

Now try to sneak an order-dependent function past Apollo — say, returning the first element of an `UPair(Bool)`:

```apollo
enum UPair(0 A: Type 0) {
    Pair(ω a: A, ω b: A),
    Swap(ω a: A, ω b: A, <i>) = UPair::Pair(a, b) .. UPair::Pair(b, a),
}

fn bad_fst(1 p: UPair(Bool)) -> Bool {
    match p {
        UPair::Pair(a, b) => a,
        UPair::Swap(a, b, i) => a,
    }
}
```

At `i = 0`, the `Swap` arm gives `a`, matching `Pair(a, b) => a`. At `i = 1`, the `Swap` arm still gives `a`, while `Pair(b, a)` gives `b`. Apollo catches the asymmetry immediately:

```text
bad_fst.ap:6:1: error: in 'bad_fst': higher inductive path branch does not match endpoint
```

No convention, no code-review prayer, no runtime `debug_assert!`. If a function breaks the quotient invariant, it does not compile.

---

## Recursive HITs: propositional truncation (`Trunc`)

Path constructors can even take **recursive fields** of the HIT itself! The classic example is **propositional truncation** `Trunc(A)`, which squashes any type `A` down to a "mere proposition" where *every* two inhabitants are equal:

```apollo
enum Trunc(0 A: Type 0) {
    In(1 x: A),
    Squash(1 x: Trunc(A), 1 y: Trunc(A), <i>) = x .. y,
}
```

In `Trunc(A)`:
- `Trunc::In(x)` puts a value `x : A` into the box.
- `Trunc::Squash(x, y, i)` connects any two boxed values `x` and `y` by a path!

Because `Squash` has two recursive fields `x` and `y`, matching on `t : Trunc(A)` hands you **induction hypotheses** `ih_x` and `ih_y` right before the dimension `i`. You can only eliminate `Trunc(A)` into a type `B` if you supply a witness `prop : (0 x: B, 0 y: B) -> Path(_ => B, x, y)` proving that `B` itself cannot distinguish between different witnesses:

```apollo
fn trunc_rec(
    0 A: Type 0,
    0 B: Type 0,
    1 f: (1 _: A) -> B,
    0 prop: (0 x: B, 0 y: B) -> Path(_ => B, x, y),
    1 t: Trunc(A),
) -> B {
    match t {
        Trunc::In(x) => f(x),
        Trunc::Squash(x, y, ih_x, ih_y, i) => (prop(ih_x, ih_y)) @ i,
    }
}
```

That gives you a compiler-enforced "don't leak which secret/witness you picked" boundary — famous in cryptography proofs and constructive mathematics alike.

---

## Zero-overhead Rust extraction for quotients

Now click **Build Rust** on the [Higher Inductive Types preset in the Apollo Playground](https://collide2954.github.io/apollo/?example=hits#playground).

What does Apollo emit for `S1`, `UPair`, `sum_upair`, and `swapped_pair` (which calls `UPair::Swap(a, b, 1)`)?

![Quotient HITs erase path constructors into plain zero-overhead Rust enums](images/ch09-quotient-erasure.svg)

```rust
#![no_std]
#![forbid(unsafe_code)]

#[derive(Clone)]
pub enum S1 {
    Base,
}

#[derive(Clone)]
pub enum UPair<A> {
    Pair(A, A),
}

pub fn sum_upair(p: UPair<u128>) -> u128 {
    match p {
        UPair::Pair(v1, v2) => add(v1, v2),
    }
}

pub fn swapped_pair(a: u128, b: u128) -> UPair<u128> {
    UPair::Pair(b, a)
}
```

Look at what happened during extraction:
- Every path constructor (`S1::Loop`, `UPair::Swap`, `Trunc::Squash`) is **completely erased** from the generated Rust `enum`.
- Even `Trunc<A>` — whose `Squash` path constructor had recursive fields — emits **no `alloc::boxed::Box` and no `extern crate alloc`** because none of its *runtime* point constructors are recursive!
- Every path coherence arm (`UPair::Swap(a, b, i) => add_comm(a, b) @ i`) vanishes after the kernel verifies it.
- Even concrete endpoint calls like `UPair::Swap(a, b, 1)` normalize straight to `UPair::Pair(b, a)`.

You get a mathematically verified quotient type at compile time, and a plain, zero-overhead `#![no_std]` Rust `enum` at runtime.

---

## Try it yourself

Open the [Higher Inductive Types preset in the Apollo Playground](https://collide2954.github.io/apollo/?example=hits#playground) and experiment:

1. **Try breaking `sum_upair`.** Replace `add(a, b)` with `a` (and switch `UPair`'s fields to `ω` so QTT allows dropping `b`), and try to make the `Swap` arm check. Watch `higher inductive path branch does not match endpoint` block every attempt to leak pair order.
2. **Write `and_upair` on `UPair(Bool)`.** Define boolean `and(1 a: Bool, 1 b: Bool) -> Bool`, prove `and_comm`, and write `fn and_upair(1 p: UPair(Bool)) -> Bool`. Click **Build Rust** to inspect the extracted `#![no_std]` function.
3. **Wrap a `Trunc(A)` value.** Copy `Trunc` and `trunc_rec` from this chapter into the playground and verify that `Trunc<A>` extracts cleanly without `alloc`.

---

## One chapter left

We have walked the whole road from Rust's ownership rules to dependent types, universes, QTT multiplicities, cubical paths, Kan filling, Computational Univalence, and Higher Inductive Types.

In Chapter 10 — **From Apollo Proofs to Sound Rust** — we pull the curtain back on the final stage of the pipeline: how `apollo-codegen` erases every proof, tracks ownership and `Clone` bounds, handles recursion with `Box` only when needed, and drops verified `#![no_std]` `#![forbid(unsafe_code)]` Rust modules straight into a real Cargo project.
