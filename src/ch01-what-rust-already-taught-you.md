# What Rust Already Taught You

Suppose you are writing a small config loader in Rust and you reach for two types without thinking twice:

```rust
struct Endpoint {
    host: String,
    port: u16,
}

enum Source {
    File(String),
    EnvVar(String),
    Default,
}
```

You probably think of `Endpoint` as a plain record and `Source` as a tagged union. Type theorists call the first one a *product* and the second one a *sum*, and the names come from ordinary counting.

If you replace `String` with something finite so we can count on our fingers, say `bool` (two values) and `u8` (256 values), then a pair `(bool, u8)` has `2 * 256 = 512` possible inhabitants. Every choice for the first field can be paired with every choice for the second. That is why tuples and structs are products.

An enum goes the other way. A value of `Either<bool, u8>`:

```rust
enum Either<A, B> {
    Left(A),
    Right(B),
}
```

is *either* a `bool` *or* a `u8`, never both at once, so there are `2 + 256 = 258` inhabitants. That is a sum. Once you see the arithmetic, half of Rust's standard library turns into grade-school algebra: `Option<T>` is `T + 1` (the `1` being `None`, which carries no extra data), and `Result<T, E>` is `T + E`.

What makes this more than a neat naming convention is that the exact same two structures double as logical connectives. If you hold a value of `(A, B)` in your hand, you have a value of `A` *and* a value of `B`. If you hold an `Either<A, B>`, you have a value of `A` *or* a value of `B`, and the only way to do anything with it is a `match` that handles both cases.

<figure class="illustration">
  <img src="images/ch01-product-vs-sum.svg" alt="Side-by-side diagram comparing a product grid (bool, u8) with 2 times 256 equals 512 cells against a sum Either<bool, u8> with 2 plus 256 equals 258 values.">
  <figcaption>Products form a grid (rows × columns); sums stack separate buckets (left + right).</figcaption>
</figure>

## One Value, and Then Zero

Counting gets interesting at the bottom end of the number line.

Rust's unit type `()` has exactly one inhabitant, also written `()`. You can produce a `()` out of thin air whenever you want, which means knowing that a function returned `()` tells you nothing you did not already know. In logic, a statement that is always trivially true works the same way, so `()` plays the role of Truth.

Now drop the count from one to zero:

```rust
enum Void {}
```

There is no constructor inside `Void`, so no well-typed program can ever hand you a `Void` value (barring infinite loops or `panic!`, which we will come back to in Chapter 2 because proof assistants are understandably picky about those). Rust spells this built-in empty type `!`, the never type.

At first glance a type with zero values sounds useless, like a struct you forgot to finish writing. Yet look at what happens when you put `Void` in the argument list of a function:

```rust
fn from_false<T>(impossible: Void) -> T {
    match impossible {}
}
```

Rust happily compiles that empty `match`. Because there are zero variants to check, you have exhaustively handled all of them, and you are free to claim the return type is whatever `T` the caller wants. Logicians have a Latin phrase for this (*ex falso quodlibet*: from a contradiction, anything follows). In Rust it is just a `match` with no arms.

<figure class="illustration">
  <img src="images/ch01-unit-and-void.svg" alt="Diagram contrasting the unit type () holding one single value against the Void type holding zero values with an already-exhaustive empty match.">
  <figcaption>One inhabitant gives you trivial truth; zero inhabitants makes an empty match exhaustive.</figcaption>
</figure>

## Functions and Negation

Once you read types as statements and values as evidence for them, a function `fn(A) -> B` says: hand me evidence of `A`, and I will hand you back evidence of `B`. That is logical implication ("if `A`, then `B`").

Negation does not even need a separate feature in the language. To say "`A` is false," you write `fn(A) -> Void`. If anyone somehow constructs an `A`, your function turns it into a `Void`, which cannot exist, so no `A` could have existed in the first place.

That gives us a small theorem we can actually check with `rustc` right now: if `A` holds, then "not not `A`" holds too.

```rust
fn double_neg<A>(a: A, not_a: impl FnOnce(A) -> Void) -> Void {
    not_a(a)
}
```

We took an `a: A` and someone's supposed proof that `A` is impossible (`FnOnce(A) -> Void`), called it on `a`, and handed back the resulting `Void`.

Try writing the converse, though: a function that takes a proof of `((A -> Void) -> Void)` and returns an `A` for an arbitrary generic `A`. You will get stuck immediately. Knowing that `A` cannot be refuted gives you no way to manufacture a concrete value of `A` out of thin air. In classical logic on a whiteboard you can assume double negation elimination as an axiom; in constructive type theory, every proof has to actually build the thing it promises, unless you explicitly opt into classical reasoning later.

<figure class="illustration">
  <img src="images/ch01-double-negation.svg" alt="Two-lane diagram showing A flowing cleanly into not_a to yield Void on top, and why the reverse direction has no way to fabricate a concrete value of A on the bottom.">
  <figcaption>You can feed an A into a refutation, but a double refutation cannot conjure an A out of thin air.</figcaption>
</figure>

## Where Rust Runs Out of Room

Rust already pushes a mainstream systems type system remarkably far. Ownership and `FnOnce` even give you a rough version of linear logic, where a value can be consumed at most once. Still, you hit a ceiling as soon as a type needs to talk about a *value*.

Take indexing into a slice:

```rust
fn lookup<T>(xs: &[T], idx: usize) -> &T {
    &xs[idx]
}
```

Even if your caller checked `idx < xs.len()` three lines earlier, that fact evaporates by the time `lookup` runs. The type signature only says "`xs` is a slice and `idx` is a `usize`," so `rustc` emits a bounds check at runtime unless you drop into `unsafe` with `get_unchecked` and promise by hand that you will never get the arithmetic wrong during a future refactor.

Dependent type theory removes that wall by letting types mention values directly. A function signature can require an index `idx` together with proof evidence that `idx < xs.len()`, and the type checker refuses to compile any call site that cannot supply that proof.

There is one obvious catch for a systems programmer: you do not want proof objects sitting in memory or burning CPU cycles at runtime. That is why Apollo pairs dependent types with *multiplicities* from Quantitative Type Theory. Every function parameter carries a usage count:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

The `0` on `A` means `A` is erased. It participates in type checking and proofs, and the kernel forbids you from returning it or branching on it at runtime, so the code generator can throw it away completely. The `1` on `x` means `x` is linear: the body must use it exactly once, neither dropping it silently nor duplicating it. (If you want ordinary unrestricted sharing, you mark it with `ω` or leave it unrestricted.)

When Apollo extracts `id` to Rust, the `0`-multiplicity parameter vanishes and leaves behind the plain Rust function you would have written by hand:

```rust
pub fn id<A>(x: A) -> A {
    x
}
```

<figure class="illustration">
  <img src="images/ch01-proof-erasure.svg" alt="Pipeline diagram showing Apollo's id function entering the kernel, where the 0-multiplicity type parameter A is checked and erased while the 1-multiplicity value x passes through to clean Rust.">
  <figcaption>Multiplicity 0 stays in the type checker and vanishes before Rust code generation.</figcaption>
</figure>

Everything in the rest of this book builds out from these pieces: why proofs are just terminating programs, how dependent functions (`Pi`) and dependent pairs (`Sigma`) work, why `Type` needs a hierarchy of universe levels, and how cubical paths let you reason about equality without fighting the prover at every turn.
