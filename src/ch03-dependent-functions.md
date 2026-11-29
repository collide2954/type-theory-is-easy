# Functions Whose Return Type Depends on Their Input

Suppose you want a small helper that formats a flag either as a readable `String` or as a compact `u32`, depending on a `bool` the caller passes in. You'd like to write something like this:

```rust
// Not valid Rust, though you have probably wanted it at least once:
fn format_flag(as_text: bool) -> if as_text { String } else { u32 } {
    if as_text {
        String::from("enabled")
    } else {
        1
    }
}
```

Rust won't have it. A function has one return type, fixed up front, no matter what values it's called with. So you wrap the result in an `enum`, or write two functions, or reach for a trait.

Rust does get partway there with `const` generics:

```rust
fn zeros<const N: usize>() -> [u8; N] {
    [0; N]
}
```

The return type `[u8; N]` depends on the value `N`. Ask for `3` and you get `[u8; 3]`; ask for `16` and you get `[u8; 16]`. But that's where it stops. You can only depend on compile-time constants of a few primitive types, never on arbitrary values computed at runtime.

Dependent type theory drops that restriction. A **dependent function** is one whose return type can mention its input by name.

<figure class="illustration">
  <img src="images/ch03-ordinary-vs-dependent.svg" alt="Sketch: on the left, three inputs a1, a2, a3 with arrows all landing in one box B, noted every input, same box; on the right, (x: Bool) -> T(x) with true going to a String box and false going to a u32 box, noted the input picks the box.">
  <figcaption>An ordinary function has one target. A dependent one works its target out from the input.</figcaption>
</figure>

## Generics Were Dependent Functions All Along

Before dependent types start to sound exotic, look at a function you've written a hundred times:

```rust
fn id<A>(x: A) -> A {
    x
}
```

How many inputs does `id` take? Two, really. The first is a type, `A`, tucked into the angle brackets. The second is a value, `x`, whose type is `A`. The return type is `A` as well.

So the type of the second parameter, and the return type, both depend on the first parameter. Rust keeps the two in separate compartments, `<A>` for types and `(x: A)` for values, which makes generics feel like a separate feature attached to functions.

Apollo puts both in one parameter list:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

Reading left to right:

- `0 A: Type 0`: the first parameter is called `A`, its type is `Type 0` (the universe of ordinary data types), and its multiplicity is `0`, so it's erased at runtime.
- `1 x: A`: the second parameter is `x`, its type is whatever `A` the caller passed, and its multiplicity is `1`, so it's used exactly once.
- `-> A`: the result is also an `A`.

<figure class="illustration">
  <img src="images/ch03-generics-are-pi.svg" alt="Sketch: Rust's fn id&lt;A&gt;(x: A) -> A with &lt;A&gt; and (x: A) circled separately and the note types go in angle brackets, values go in parentheses; below it Apollo's fn id(0 A: Type 0, 1 x: A) -> A with both parameters circled in one list.">
  <figcaption>Once types are just values of Type 0, a generic function is a dependent function.</figcaption>
</figure>

When you call `id` in Apollo you pass both arguments, `id(A, x)`. Because `A` is marked `0`, the kernel guarantees `id` can't inspect or return it at runtime, and `apollo-codegen` turns it back into an ordinary Rust generic, `<A>`.

## Why They're Called Pi Types (and "For All")

Type theory books write dependent function types with a large capital pi:

```text
Π(x : A). B(x)
```

The symbol scares people off, which is a bit funny, because it comes from the same counting we did in Chapter 1.

A pair `(A, B)` is called a product because it has `|A| * |B|` values. Now take a dependent function `(x: bool) -> B(x)` where `B(false)` has 2 values and `B(true)` has 3. To write such a function you have to pick one output in `B(false)` *and* one in `B(true)`. That gives `2 * 3 = 6` different functions.

If `A` had ten values, you'd multiply ten output sizes together, one for each `x`. In maths a big indexed sum is written with capital sigma, `Σ`, and a big indexed product with capital pi, `Π`. A dependent function type is an indexed product over its input. That's the whole joke.

<figure class="illustration">
  <img src="images/ch03-why-pi.svg" alt="Sketch: false points to a loop holding a and b, true points to a loop holding 1, 2 and 3, with the notes pick one and and pick one, and the sum 2 × 3 = 6 with the note a product, hence Π.">
  <figcaption>One choice for false, one for true. Count the combinations and you're multiplying.</figcaption>
</figure>

Through the Curry-Howard lens from Chapter 2, this also gives us **"for all"** (`∀`).

A plain function `fn(A) -> B` proves "if `A`, then `B`". A dependent function `(x: A) -> P(x)` proves "for every `x` of type `A`, `P(x)` holds". Give it any particular `x` you care about (`0`, `42`, a slice of length ten thousand) and it produces a proof about that exact `x`. Since the function is total, there's no `x` for which it panics or loops instead.

You can already see this pattern in Apollo. Here is reflexivity of equality (we'll unpack `Path` properly in Chapter 7; for now read `Path(_ => A, x, x)` as "`x` equals `x`"):

```apollo
theorem refl(0 A: Type 0, 0 x: A) -> Path(_ => A, x, x) {
    <i> x
}
```

The signature says: for every type `A`, and every `x` of type `A`, `x` equals `x`.

## Running Dependent Functions in Apollo

Apollo can check dependent functions and extract them into standalone `#![no_std]` Rust today. Here's part of `examples/extractable.ap` from the Apollo repository:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}

fn apply(0 A: Type 0, 0 B: Type 0, 1 f: (1 _: A) -> B, 1 x: A) -> B {
    f(x)
}

fn twice(0 A: Type 0, ω f: (1 _: A) -> A, 1 x: A) -> A {
    f(f(x))
}

fn const_fn(0 A: Type 0, 0 B: Type 0, 1 a: A) -> (ω _: B) -> A {
    |ω b| a
}
```

Check it first:

```bash
apollo check examples/extractable.ap
```

Every declaration goes through the kernel, which checks types and multiplicities together. Compare `apply` and `twice`:

- In `apply`, the function argument `f` has multiplicity `1`, so `apply` calls it once.
- In `twice`, the body is `f(f(x))`, which calls `f` twice. Change `ω f` to `1 f` and the kernel rejects `twice` with a usage error.

Then extract it:

```bash
apollo build examples/extractable.ap
```

This is what comes out for those four functions:

```rust
#![no_std]
#![forbid(unsafe_code)]

pub fn id<A>(x: A) -> A {
    x
}

pub fn apply<A, B>(f: impl FnOnce(A) -> B, x: A) -> B {
    f(x)
}

pub fn twice<A>(f: impl Fn(A) -> A, x: A) -> A {
    f(f(x))
}

pub fn const_fn<A, B>(a: A) -> impl FnOnce(B) -> A {
    move |_v1| a
}
```

<figure class="illustration">
  <img src="images/ch03-apollo-build-pipeline.svg" alt="Sketch: fn apply(0 A, 0 B, 1 f, 1 x) with 1 f circled, arrowed to f: impl FnOnce(A) -> B, noted called once, may move; fn twice(0 A, ω f, 1 x) with ω f circled, arrowed to f: impl Fn(A) -> A, noted called twice, must be repeatable.">
  <figcaption>The multiplicity on a function argument decides which closure trait Rust gets.</figcaption>
</figure>

Apollo's multiplicities line up closely with Rust's own closure traits:

- `1 f: (1 _: A) -> B` becomes `f: impl FnOnce(A) -> B`, so callers can pass closures that move what they capture.
- `ω f: (1 _: A) -> A` becomes `f: impl Fn(A) -> A`, because a closure you call twice has to be callable more than once.
- In `twice`, `x: A` is still `1` and needs no `A: Clone` bound. `x` moves into the inner `f(x)`, and its result moves straight into the outer call.
- In `const_fn`, the unused closure parameter `b` comes out as `_v1`, so the module compiles cleanly under `rustc --edition=2024 --crate-type=lib -D warnings`.

## What Pi Types Can't Do Alone

Pi types let you state universal properties: for *every* input, this output or proof holds.

The other direction comes up just as often. You want to say "there *exists* a value `x`, together with proof that it satisfies `P(x)`". Systems code is full of these: a buffer together with proof that it isn't empty, a parsed index together with proof that it's in bounds. And you want the proof half to disappear before Rust allocates a byte for it.

That's what dependent pairs, `Sigma`, are for. They're Chapter 4.

## Exercises

1. Write a generic `compose` that takes `g`, `f`, and `x` and returns `g(f(x))`.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn compose(0 A: Type 0, 0 B: Type 0, 0 C: Type 0,
              ω g: (ω _: B) -> C, ω f: (ω _: A) -> B, ω x: A) -> C {
       g(f(x))
   }
   ```

   </details>

2. Write a function whose *return type* depends on a `Bool`: `true` gives a `Nat`, `false` gives a `Bool`.

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem pick(ω b: Bool) -> Type 0 {
       match b as |_| Type 0 {
           true => Nat,
           false => Bool,
       }
   }

   fn default_of(ω b: Bool) -> pick(b) {
       match b as |x| pick(x) {
           true => zero,
           false => true,
       }
   }
   ```

   The motive `|x| pick(x)` says the result type follows the scrutinee. Rust can't write this type at all without an enum around the result.

   </details>
