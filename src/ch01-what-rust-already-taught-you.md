# What Rust Already Taught You

Say you're writing a small config loader and you reach for two types without much thought:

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

You probably think of `Endpoint` as a record and `Source` as a tagged union. Type theorists call the first a *product* and the second a *sum*, and the names come from counting.

Swap `String` for something small enough to count on your fingers: `bool` has two values and `u8` has 256. A pair `(bool, u8)` then has `2 * 256 = 512` possible values, because every choice for the first field goes with every choice for the second. That's why tuples and structs are products.

An enum works the other way. A value of

```rust
enum Either<A, B> {
    Left(A),
    Right(B),
}
```

is a `bool` *or* a `u8`, never both, so `Either<bool, u8>` has `2 + 256 = 258` values. That's a sum. Once you see this, a good chunk of the standard library turns into primary-school algebra: `Option<T>` is `T + 1` (the `1` is `None`, which carries nothing), and `Result<T, E>` is `T + E`.

It would just be a cute naming scheme if it stopped there, but the same two shapes are also logical connectives. If you are holding an `(A, B)`, you have an `A` *and* a `B`. If you're holding an `Either<A, B>`, you have an `A` *or* a `B`, and the only way to use it is a `match` that deals with both.

<figure class="illustration">
  <img src="images/ch01-product-vs-sum.svg" alt="Sketch: a grid of cells for (bool, u8) with rows false and true and columns 0 to 255, marked 2 × 256 = 512; next to it two bags for Either&lt;bool, u8&gt;, one holding false and true and one holding 0 to 255, marked 2 + 256 = 258.">
  <figcaption>A pair picks a row and a column. An enum picks a bag, then something in it.</figcaption>
</figure>

## One Value, and Then None

Counting gets more interesting at the bottom of the number line.

Rust's unit type `()` has exactly one value, also written `()`. You can make one whenever you like, so learning that a function returned `()` tells you nothing new. A statement that is trivially true behaves the same way, which is why `()` plays the part of Truth.

Now take the count down to zero:

```rust
enum Void {}
```

`Void` has no constructors, so no well-typed program can ever hand you a `Void`. (Infinite loops and `panic!` are the exception. Chapter 2 deals with them, because proof assistants are rightly fussy about both.) Rust's built-in version is `!`, the never type.

A type with no values sounds like a struct someone forgot to finish. But put it in a function's argument list:

```rust
fn from_false<T>(impossible: Void) -> T {
    match impossible {}
}
```

Rust compiles that empty `match` without complaint. There are no variants, so zero arms covers all of them, and the function can promise whatever `T` the caller asks for. Logicians call this *ex falso quodlibet*: from a contradiction, anything follows. In Rust it's a `match` with no arms.

<figure class="illustration">
  <img src="images/ch01-unit-and-void.svg" alt="Sketch: a circle around a single dot for (), and an empty circle for Void with the note nothing in here, above match v {} and the note zero arms covers every case.">
  <figcaption>One value gives you a truth that tells you nothing. No values makes an empty match complete.</figcaption>
</figure>

## Functions and Negation

If you read types as statements and values as evidence for them, a function `fn(A) -> B` says: give me evidence of `A` and I'll give you evidence of `B`. That's implication, "if `A` then `B`."

Negation doesn't need its own feature. To say "`A` is false" you write `fn(A) -> Void`. If anyone ever builds an `A`, your function turns it into a `Void`, which can't exist, so there was never an `A` to begin with.

That's enough to check a small theorem with `rustc` today: if `A` holds, then "not not `A`" holds too.

```rust
fn double_neg<A>(a: A, not_a: impl FnOnce(A) -> Void) -> Void {
    not_a(a)
}
```

We took an `a: A` and somebody's claim that `A` is impossible, called the claim on `a`, and handed back the `Void` it produced.

Now try the converse: a function that takes a `(A -> Void) -> Void` and returns an `A`, for any `A` at all. You'll get stuck right away. Knowing that `A` can't be refuted gives you no way to build an actual `A`. On a whiteboard, classical logic lets you assume double negation elimination as an axiom. In constructive type theory a proof has to build the thing it promises, unless you deliberately opt into classical reasoning.

<figure class="illustration">
  <img src="images/ch01-double-negation.svg" alt="Sketch: on top, a : A goes into not_a(a) and comes out as Void, marked fine; below, an arrow from (A -> Void) -> Void ends at a red question mark, with a : A crossed out and the note nothing to build an A from.">
  <figcaption>One direction is a function call. The other direction has nothing to work with.</figcaption>
</figure>

## Where Rust Runs Out of Room

Rust takes a mainstream type system a long way. Ownership and `FnOnce` even give you a rough form of linear logic, where a value can be used at most once. You hit the ceiling as soon as a type needs to talk about a *value*.

Indexing into a slice is the classic case:

```rust
fn lookup<T>(xs: &[T], idx: usize) -> &T {
    &xs[idx]
}
```

The caller might have checked `idx < xs.len()` three lines earlier, but that fact is gone by the time `lookup` runs. The signature only says "a slice and a `usize`", so `rustc` puts a bounds check in at runtime. The alternative is `get_unchecked` inside `unsafe`, plus a promise that nobody will get the arithmetic wrong in some future refactor.

Dependent types remove that ceiling by letting types mention values. A signature can ask for an index together with evidence that `idx < xs.len()`, and the type checker refuses any call site that can't supply it.

The obvious objection from a systems programmer is that you don't want proof objects in memory or burning cycles at runtime. That's why Apollo pairs dependent types with *multiplicities* from Quantitative Type Theory. Every parameter carries a usage count:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

The `0` on `A` means `A` is erased. It takes part in type checking, but the kernel won't let you return it or branch on it, so the code generator can throw it away. The `1` on `x` means `x` is linear: the body uses it exactly once, no silent drops and no copies. If you want ordinary sharing, you write `ω` instead.

When Apollo extracts `id` to Rust, the `0` parameter is gone and you get the function you'd have written by hand:

```rust
pub fn id<A>(x: A) -> A {
    x
}
```

<figure class="illustration">
  <img src="images/ch01-proof-erasure.svg" alt="Sketch: the signature fn id(0 A: Type 0, 1 x: A) -> A with 0 A circled in red and 1 x circled in blue, an arrow into a shaded kernel box, and pub fn id&lt;A&gt;(x: A) -> A coming out below.">
  <figcaption>The kernel reads the 0 and the 1. Rust only ever sees the generic and the value.</figcaption>
</figure>

The rest of the book builds on these pieces: why proofs are just programs that finish, how dependent functions (`Pi`) and dependent pairs (`Sigma`) work, why `Type` needs a ladder of universe levels, and how cubical paths let you reason about equality without fighting the prover every step of the way.

## Exercises

1. Write `fn from_void(0 A: Type 0, 1 v: Void) -> A`. Why does a function out of `Void` never need a single arm?

   <details>
   <summary>Solution</summary>

   ```apollo
   fn from_void(0 A: Type 0, 1 v: Void) -> A {
       match v {}
   }
   ```

   A `match` needs one arm per constructor, and `Void` has none. The function can never be called, because nobody can hand it a `Void`.

   </details>

2. How many different total functions from `Bool` to `Bool` are there? Write the one that swaps.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn not(1 b: Bool) -> Bool {
       match b {
           true => false,
           false => true,
       }
   }
   ```

   There are four: the identity, `not`, always `true`, and always `false`. Each one picks an output for each of the two inputs, so 2 × 2.

   </details>
