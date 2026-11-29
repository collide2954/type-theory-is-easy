# Higher Inductive Types

You know how a Rust `enum` works. You list some variants, `Option::None` and `Option::Some(v)`, and the compiler builds a tagged union where each variant gives a distinct value. Two values are equal exactly when they come from the same variant with equal fields.

That's a fine rule until you want a data structure whose *meaning* doesn't depend on how it was built.

Think of an unordered pair `{a, b}`, a fraction where `2/4 == 1/2`, or a set where insertion order shouldn't matter. In Rust you can write `struct UnorderedPair<T>(T, T)` and put a doc comment on it asking people never to care whether `(3, 4)` or `(4, 3)` came first. Some Tuesday afternoon someone will write `pair.0` anyway, and the compiler will let them.

**Higher Inductive Types** (HITs) deal with this in the type definition. A HIT is an `enum` that can declare **path constructors** next to its ordinary point constructors. You don't ask callers to treat `(a, b)` and `(b, a)` the same; you glue them together with a path in the definition, and the checker rejects any `match` that tells them apart.

## The Simplest HIT: the Circle `S1`

Before using HITs for anything practical, here is the usual first example, the **circle** `S1`.

`Unit` has one point constructor, `()`. Now take one point, `Base`, and add one **path constructor**, `Loop(<i>)`, that starts at `Base` when `i = 0` and comes back to `Base` when `i = 1`:

```apollo
enum S1 {
    Base,
    Loop(<i>) = S1::Base .. S1::Base,
}
```

The second line says:

- `Loop` takes a dimension argument `<i>`, so you write `S1::Loop(i)` with `i : I`.
- `= S1::Base .. S1::Base` fixes both ends:
  - `S1::Loop(0)` reduces to `S1::Base` by definition.
  - `S1::Loop(1)` reduces to `S1::Base` by definition.

<figure class="illustration">
  <img src="images/ch09-circle-s1.svg" alt="Sketch: on the left Unit, a single dot labelled () with the note one point. that's it; on the right S1, a dot labelled Base with a red loop leaving it and coming back, labelled Loop(i), and the note a point, and a path back to itself.">
  <figcaption>Unit is one point. S1 is one point with a path from it back to itself.</figcaption>
</figure>

So `<i> S1::Loop(i)` has type `Path(_ => S1, S1::Base, S1::Base)`:

```apollo
theorem s1_loop() -> Path(_ => S1, S1::Base, S1::Base) {
    <i> S1::Loop(i)
}
```

You should be suspicious at this point. `Unit` also has a path from `()` to `()`, namely `<i> ()`, which is `refl`. How do we know `S1::Loop` is a real loop and not `<i> S1::Base` under another name?

## Telling `S1::Loop` Apart From `refl`

This is where Chapters 8 and 9 meet.

To `match` on `x : S1` you need **two** arms, because `S1` has a point constructor and a path constructor:

1. what to return for `S1::Base`, and
2. a path, with a parameter `i : I`, for `S1::Loop(i)`, whose two ends agree with what the `S1::Base` arm returned.

Now choose the return type to be `Type 0`:

- For `S1::Base`, return `Bool`.
- For `S1::Loop(i)`, we need a path in `Type 0` from `Bool` to `Bool`. Chapter 8 gave us a twisted one: `V(i, Bool, Bool, not_equiv)`.

```apollo
theorem double_cover(1 x: S1) -> Type 0 {
    match x as |_| Type 0 {
        S1::Base => Bool,
        S1::Loop(i) => V(i, Bool, Bool, not_equiv),
    }
}
```

Check both ends of `S1::Loop(i)`:

- At `i = 0`, `V(0, Bool, Bool, not_equiv)` reduces to `Bool`, matching the `S1::Base` arm.
- At `i = 1`, `V(1, Bool, Bool, not_equiv)` reduces to `Bool`, also matching.

Geometrically, that's the **Möbius band**, the double cover of the circle, in four lines.

<figure class="illustration">
  <img src="images/ch09-double-cover-mobius.svg" alt="Sketch: an ellipse labelled S1 at the bottom; above it a blue strand starting at true and a red strand starting at false cross once in the middle, so the blue strand ends in the false position and the red one in the true position, with the note once around: true becomes false.">
  <figcaption>A copy of Bool over every point of the circle, twisted once by not.</figcaption>
</figure>

Now transport `true` once around the loop:

```apollo
theorem loop_flips_true() -> Path(_ => Bool, coe(i => double_cover(S1::Loop(i)), 0, 1, true), false) {
    <i> false
}
```

The proof is `<i> false`, because the checker can compute the answer:

- Transporting `true` along `refl` (`<i> S1::Base`) goes over a constant `Bool` and leaves `true` alone.
- Transporting `true` along `s1_loop` (`<i> S1::Loop(i)`) goes over `V(i, Bool, Bool, not_equiv)` and turns `true` into `false`.

If `S1::Loop` were equal to `refl`, both transports would give the same answer. They don't (one gives `true`, the other `false`), so `S1::Loop` isn't `refl`. The circle is genuinely different from a single point, and we showed it by computation.

## Something Practical: Unordered Pairs

Circles are fun, but HITs are also useful for an everyday problem: making a data structure's invariant part of its type.

Define an **unordered pair** `UPair(A)`, where `Pair(a, b)` and `Pair(b, a)` are glued together by a path constructor `Swap`:

```apollo
enum UPair(0 A: Type 0) {
    Pair(1 a: A, 1 b: A),
    Swap(1 a: A, 1 b: A, <i>) = UPair::Pair(a, b) .. UPair::Pair(b, a),
}
```

`Swap` has fields (`1 a: A, 1 b: A`) and then a dimension `<i>`:

- `UPair::Swap(a, b, 0)` reduces to `UPair::Pair(a, b)`.
- `UPair::Swap(a, b, 1)` reduces to `UPair::Pair(b, a)`.

Now say you want the sum of an unordered pair of `Nat`s. Addition is commutative, so the sum doesn't care which element came first. With a proof `add_comm(0 a: Nat, 0 b: Nat) -> Path(_ => Nat, add(a, b), add(b, a))` in hand, you can write `sum_upair`:

```apollo
fn sum_upair(1 p: UPair(Nat)) -> Nat {
    match p {
        UPair::Pair(a, b) => add(a, b),
        UPair::Swap(a, b, i) => add_comm(a, b) @ i,
    }
}
```

<figure class="illustration">
  <img src="images/ch09-upair-quotient.svg" alt="Sketch: two dots labelled Pair(a, b) and Pair(b, a) joined by a red curved path labelled Swap(a, b, i), with arrows from both dots down to a + b and the note every match has to agree at both ends.">
  <figcaption>Swap glues the two orders together, so a match has to give the same answer for both.</figcaption>
</figure>

Here's what Apollo checks inside `match p`:

- In the `UPair::Pair(a, b)` arm, the runtime code computes `add(a, b)`, using `a` and `b` once each.
- In the `UPair::Swap(a, b, i)` arm:
  - at `i = 0`, `add_comm(a, b) @ 0` reduces to `add(a, b)`, which matches the `Pair(a, b)` arm;
  - at `i = 1`, `add_comm(a, b) @ 1` reduces to `add(b, a)`, which matches the `Pair(b, a)` arm.
  - QTT is doing its job here too. The `Swap` arm is only there to check coherence, so it's checked at multiplicity `0`, and calling the erased theorem `add_comm` from a runtime `fn` is allowed.

I've skipped the proof of `add_comm`. You can write it by induction, using `sym` and `trans` from Chapter 8, and the HIT preset in the playground has a version. You can also write `auto` as its body, and the tactic will find the proof; the kernel then checks that proof like any other. Chapter 13 explains how. The [`auto` preset](https://collide2954.github.io/apollo/?example=auto#playground) has a version of `sum_upair` that does exactly that, using the built-in `+`.

### Breaking It on Purpose

Now try to get an order-dependent function past Apollo, such as returning the first element of a `UPair(Bool)`:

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

At `i = 0` the `Swap` arm gives `a`, which agrees with `Pair(a, b) => a`. At `i = 1` it still gives `a`, but `Pair(b, a)` gives `b`. Apollo notices:

```text
bad_fst.ap:6:1: error: in 'bad_fst': higher inductive path branch does not match endpoint
```

There's no convention to remember and no `debug_assert!` to forget. A function that breaks the invariant doesn't compile.

## Recursive HITs: Propositional Truncation

Path constructors can have **recursive fields** too. The standard example is **propositional truncation**, `Trunc(A)`, which squashes any type `A` down to one where *any* two values are equal:

```apollo
enum Trunc(0 A: Type 0) {
    In(1 x: A),
    Squash(1 x: Trunc(A), 1 y: Trunc(A), <i>) = x .. y,
}
```

In `Trunc(A)`:

- `Trunc::In(x)` puts a value `x : A` in the box.
- `Trunc::Squash(x, y, i)` joins any two boxed values with a path.

Because `Squash` has two recursive fields, a `match` on `t : Trunc(A)` gives you induction hypotheses `ih_x` and `ih_y` just before the dimension `i`. You can only eliminate `Trunc(A)` into a type `B` if you can show that `B` can't tell its values apart either, which is what `prop` says here:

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

In other words, once something is truncated, you can only use it in ways that don't depend on which particular value you had. That's useful any time you want to know *that* something exists without being allowed to depend on *which* one it is.

## Extracting Quotients to Rust

Open the [Higher Inductive Types preset](https://collide2954.github.io/apollo/?example=hits#playground) and click **Build Rust**.

Here is what Apollo emits for `S1`, `UPair`, `sum_upair`, and `swapped_pair` (a function that calls `UPair::Swap(a, b, 1)`):

<figure class="illustration">
  <img src="images/ch09-quotient-erasure.svg" alt="Sketch: the Apollo declarations of enum S1 and enum UPair with the lines for Loop and Swap struck out in red, an arrow, and the Rust enum S1 { Base } and enum UPair&lt;A&gt; { Pair(A, A) } on the right, with the note checked, then dropped.">
  <figcaption>Path constructors do their work in the checker and leave nothing behind in Rust.</figcaption>
</figure>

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

During extraction:

- Every path constructor (`S1::Loop`, `UPair::Swap`, `Trunc::Squash`) is removed from the generated `enum`.
- `Trunc<A>` needs no `Box` and no `extern crate alloc`, even though `Squash` had recursive fields, because none of its *runtime* constructors are recursive.
- Every coherence arm, like `UPair::Swap(a, b, i) => add_comm(a, b) @ i`, disappears once the kernel has checked it.
- Calls that land on an endpoint, like `UPair::Swap(a, b, 1)`, are normalized to `UPair::Pair(b, a)`.

So you get a checked quotient type at compile time and a plain `#![no_std]` Rust `enum` at runtime.

## Things to Try

In the [HIT preset](https://collide2954.github.io/apollo/?example=hits#playground):

1. **Break `sum_upair`.** Replace `add(a, b)` with `a` (and make `UPair`'s fields `ω` so dropping `b` is allowed), then try to make the `Swap` arm check. Every attempt to leak the order is rejected with `higher inductive path branch does not match endpoint`.
2. **Write `and_upair` on `UPair(Bool)`.** Define `and(1 a: Bool, 1 b: Bool) -> Bool`, prove `and_comm`, and write `fn and_upair(1 p: UPair(Bool)) -> Bool`. Build it and look at the extracted function.
3. **Use `Trunc`.** Copy `Trunc` and `trunc_rec` into the playground and check that `Trunc<A>` extracts without `alloc`.

That covers everything Apollo's type theory offers: dependent types, universes, multiplicities, paths, Kan filling, univalence, and HITs. Chapter 10 looks at the last stage of the pipeline, how `apollo-codegen` turns all of it into Rust you'd be happy to read, and how to use that Rust in a real Cargo project.

## Exercises

1. Write `fn s1_to_unit(1 x: S1) -> Unit`. What does the `Loop` arm have to satisfy?

   <details>
   <summary>Solution</summary>

   ```apollo
   enum S1 {
       Base,
       Loop(<i>) = S1::Base .. S1::Base,
   }

   fn s1_to_unit(1 x: S1) -> Unit {
       match x {
           S1::Base => (),
           S1::Loop(i) => (),
       }
   }
   ```

   At `i = 0` and `i = 1` the `Loop` arm must agree with the `Base` arm. Both are `()`, so it does.

   </details>

2. Write `count(p: UPair(Nat)) -> Nat`, which always returns 2. Why is the `Swap` arm easy here?

   <details>
   <summary>Solution</summary>

   ```apollo
   enum UPair(0 A: Type 0) {
       Pair(ω a: A, ω b: A),
       Swap(ω a: A, ω b: A, <i>) = UPair::Pair(a, b) .. UPair::Pair(b, a),
   }

   fn count(1 p: UPair(Nat)) -> Nat {
       match p {
           UPair::Pair(a, b) => succ(succ(zero)),
           UPair::Swap(a, b, i) => succ(succ(zero)),
       }
   }
   ```

   The result doesn't depend on the order of `a` and `b`, so both endpoints of the `Swap` arm are the same constant, and no proof is needed. The fields are `ω` here because `count` ignores the elements, and a linear field must be used.

   </details>
