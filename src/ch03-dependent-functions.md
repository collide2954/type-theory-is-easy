# Functions Whose Return Type Depends on Their Input

Suppose you are writing a small helper in Rust that formats a flag either as a human-readable `String` or as a compact `u32`, depending on a `bool` passed in by the caller. You wish you could write something like:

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

In Rust, you cannot do that directly. Every ordinary function has one fixed return type chosen up front, independent of the runtime values handed to it. So you wrap the result in an `enum`, or split it into two functions, or lean on traits.

Rust actually edges partway across this line with `const` generics. You *can* write:

```rust
fn zeros<const N: usize>() -> [u8; N] {
    [0; N]
}
```

Here the return type `[u8; N]` depends on the value `N`. Pass `3`, and you get `[u8; 3]`. Pass `16`, and you get `[u8; 16]`. Then Rust puts a fence right behind `const` generics: you can only depend on compile-time constants of a handful of primitive types, never on arbitrary values or structs computed at runtime.

Dependent type theory removes the fence. A **dependent function** is a function whose return type is allowed to mention the input value by name.

<figure class="illustration">
  <img src="images/ch03-ordinary-vs-dependent.svg" alt="Comparison showing an ordinary function mapping every input to one fixed output type B versus a dependent function where each input picks its own return type.">
  <figcaption>An ordinary function has one destination box; a dependent function computes a destination box from the input.</figcaption>
</figure>

## Generics Were Dependent Functions in Disguise

Before dependent types start sounding exotic, look closely at a Rust function you have written a hundred times:

```rust
fn id<A>(x: A) -> A {
    x
}
```

Count the inputs to `id`. There are really two of them. The first input is a type `A`, tucked away inside angle brackets. The second input is a value `x`, whose type is `A`. And the return type is also `A`.

Notice what just happened: the type of the second parameter and the return type both *depend on the first parameter*. Rust splits them across two compartments — `<A>` for compile-time types and `(x: A)` for runtime values — which makes generics feel like a separate feature bolted onto functions.

Apollo drops the extra syntax and puts both parameters in the same list:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

Read that left to right:

- `0 A: Type 0` says the first parameter is named `A`, its type is `Type 0` (the universe of ordinary data types), and its multiplicity is `0` (erased at runtime).
- `1 x: A` says the second parameter is named `x`, its type is whatever `A` the caller passed in, and its multiplicity is `1` (used linearly, exactly once).
- `-> A` says the return value also has type `A`.

<figure class="illustration">
  <img src="images/ch03-generics-are-pi.svg" alt="Diagram showing Rust splitting type parameter A and value parameter x into two brackets versus Apollo putting 0 A and 1 x into one unified parameter list.">
  <figcaption>Once types are ordinary values of Type 0, generic functions and dependent functions are the same construct.</figcaption>
</figure>

When you call `id` inside Apollo, you pass both arguments explicitly, `id(A, x)`. Because `A` is marked `0`, the kernel guarantees `id` can never inspect or return `A` at runtime, and `apollo-codegen` erases `A` back into a plain Rust generic parameter `<A>`.

## Why They Are Called Pi Types (and "For All")

If you open a type theory book, you will see dependent function types written with a giant Greek capital pi:

```text
Π(x : A). B(x)
```

That symbol scares off a lot of readers, which is funny because it comes from the same grade-school counting we did in Chapter 1.

Remember why a pair `(A, B)` is called a product? Because the number of values in `(A, B)` is `|A| * |B|`. Now imagine a dependent function `(x: bool) -> B(x)` where `B(false)` has 2 inhabitants and `B(true)` has 3 inhabitants. To define a total function of that type, you must pick one output in `B(false)` *and* one output in `B(true)`. How many distinct functions can you build? `2 * 3 = 6`.

If `A` has ten values, you multiply the sizes of ten output types, one for each `x` in `A`. In math, a big indexed sum uses capital sigma (`Σ`), and a big indexed product uses capital pi (`Π`). A dependent function type is literally an indexed product over its input type.

<figure class="illustration">
  <img src="images/ch03-why-pi.svg" alt="Counting diagram showing a dependent function over bool choosing from 2 options for false and 3 options for true, giving 2 times 3 equals 6 total functions.">
  <figcaption>Choosing one output for every input multiplies the counts together, which is all the Π symbol means.</figcaption>
</figure>

Under Curry-Howard from Chapter 2, this also gives us the universal quantifier **"for all"** (`∀`).

An ordinary function `fn(A) -> B` proves "if `A`, then `B`." A dependent function `(x: A) -> P(x)` proves **"for every `x` of type `A`, the property `P(x)` holds."** Hand the function any specific `x` you care about — `0`, `42`, a slice of length ten thousand — and it computes a proof tailored to that exact `x`. Since the function is total, there is no value of `x` where it can panic, loop, or shrug.

Even polymorphic theorems you can already check in Apollo follow this exact pattern. Take reflexivity of equality (we will unpack `Path` properly in Chapter 7; for now just read `Path(_ => A, x, x)` as "`x` equals `x`"):

```apollo
theorem refl(0 A: Type 0, 0 x: A) -> Path(_ => A, x, x) {
    <i> x
}
```

That signature says: *for every type `A`, and for every value `x` of type `A`, `x` is equal to `x`.*

## Running Dependent Functions in Apollo Today

Apollo can already typecheck dependent functions and extract them into standalone `#![no_std]` Rust. Look at a small slice of `examples/extractable.ap` from the Apollo repository:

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

Check the file with Apollo's kernel first:

```bash
apollo check examples/extractable.ap
```

Every declaration goes through the zero-dependency kernel, checking both types and usage multiplicities. Notice the difference between `apply` and `twice`:

- In `apply`, the function argument `f` has multiplicity `1`. Apollo guarantees `apply` calls `f` once.
- In `twice`, the body evaluates `f(f(x))`, calling `f` twice. If you tried changing `ω f` to `1 f`, Apollo's kernel would reject `twice` with a linear usage error.

Now extract the verified file to Rust:

```bash
apollo build examples/extractable.ap
```

Here is the exact Rust code Apollo emits for those four functions:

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
  <img src="images/ch03-apollo-build-pipeline.svg" alt="Diagram showing Apollo's apply with 1 f extracting to impl FnOnce and twice with omega f extracting to impl Fn in no_std Rust.">
  <figcaption>Multiplicity 1 maps to impl FnOnce; multiplicity ω maps to impl Fn. Erased type parameters turn into ordinary Rust generics.</figcaption>
</figure>

Look at how closely Apollo's multiplicities line up with Rust's own closure traits:

- `1 f: (1 _: A) -> B` becomes `f: impl FnOnce(A) -> B`, so callers can pass closures that move captured values.
- `ω f: (1 _: A) -> A` becomes `f: impl Fn(A) -> A`, because calling `f` more than once requires a repeatable closure.
- In `twice`, `x: A` still has multiplicity `1` and needs **no** `A: Clone` bound, because `x` moves into the inner `f(x)` and its return value moves straight into the outer `f(...)`.
- In `const_fn`, the unused closure parameter `b` is automatically prefixed as `_v1`, so the generated module compiles cleanly under `rustc --edition=2024 --crate-type=lib -D warnings`.

## What Pi Types Still Need a Partner For

Pi types let us state universal properties: "for *every* input `x`, this output or proof holds."

What if you want to go the other direction and state an *existential* property — "there *exists* a value `x` together with a proof that `x` satisfies `P(x)`"? In systems code, that comes up constantly: a non-empty buffer paired with a proof that its length is greater than zero, or a parsed index paired with a proof that it stays in bounds. And of course, you want the proof half of that pair to disappear before Rust ever allocates a byte for it.

That is the job of **dependent pairs** (`Sigma`), which we build in Chapter 4.
