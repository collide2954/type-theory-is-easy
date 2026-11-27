# What Rust Already Taught You

Before we introduce a single symbol from type theory, let us take inventory of what you already know from Rust. It is more than you think.

## Structs Are Products

Consider a small Rust struct:

```rust
struct Point {
    x: i32,
    y: i32,
}
```

To build a `Point`, you must supply an `i32` **and** another `i32`. To use a `Point`, you can read `p.x` or `p.y`.

In type theory, a tuple `(A, B)` or a struct with fields of type `A` and `B` is called a **product type**, written `A × B`. Why "product"? Count the possible values. If `bool` has 2 values and `u8` has 256 values, then `(bool, u8)` has `2 * 256 = 512` values. Multiplication. Nothing mystical.

Notice the logical reading sitting right underneath the arithmetic one: having a value of `(A, B)` means you have evidence of `A` **and** evidence of `B`.

## Enums Are Sums

Now look at an enum:

```rust
enum Either<A, B> {
    Left(A),
    Right(B),
}
```

To build an `Either<A, B>`, you supply an `A` **or** a `B`, along with a tag saying which one you brought. To consume it, you write a `match` that handles both cases.

Type theorists call this a **sum type**, written `A + B`. Count the values again: `Either<bool, u8>` has `2 + 256 = 258` values. Addition. And logically, holding an `Either<A, B>` means you have evidence of `A` **or** evidence of `B`.

Rust's `Option<A>` is just `A + 1`, where `1` is the unit type `()` with a single value. `Result<A, E>` is `A + E`. Your daily error handling is elementary algebra.

## The Empty Type (`!`) and the Unit Type (`()`)

Two small types sit at the bottom of the whole system:

- `()` has **one** value, `()`. Returning `()` tells the caller nothing surprising happened. Logically, `()` is **Truth** (`Top`): you can always construct it without any premises.
- `!` (the never type, or `enum Void {}`) has **zero** values. You can never hand someone a value of `Void`. Logically, `Void` is **Falsehood** (`Bottom`).

Here is why `Void` is useful: if a function takes a `Void` as an argument, it can promise to return *anything* — an `i32`, a `String`, a freshly minted moon — because nobody can ever call it.

```rust
enum Void {}

fn anything<T>(impossible: Void) -> T {
    match impossible {}
}
```

Rust compiles that empty `match` without complaint. In logic, this is *ex falso quodlibet* — from falsehood, anything follows. In Rust, it is just an exhaustive match with zero arms.

## Functions Are Implications

A function `fn(A) -> B` says: give me an `A`, and I will produce a `B`. Logically, that is **if A then B** (`A -> B`).

Even negation falls out for free. How do you express "not `A`"? As a function `fn(A) -> Void`. If anyone ever hands you an `A`, you can derive a contradiction (`Void`). Therefore, no `A` can exist.

Try checking double negation in your head in Rust:

```rust
fn double_neg<A>(a: A) -> impl FnOnce(Box<dyn FnOnce(A) -> Void>) -> Void {
    move |not_a| not_a(a)
}
```

If you have an `A`, you can refute anyone who claims `A -> Void` by simply calling their function on `a`. Notice we did not prove the reverse direction (`((A -> Void) -> Void) -> A`). In constructive type theory, knowing that `A` is not impossible does not hand you a concrete value of `A` out of thin air. You still have to build one.

## Where Rust Stops and Apollo Starts

Rust's type system is already remarkably expressive, especially once you add `FnOnce` and move semantics. But try writing a function that takes a slice of length `n` and an index strictly less than `n`, and returns the element without a runtime bounds check:

```rust
fn get_checked<T>(xs: &[T], idx: usize) -> &T {
    // Rust cannot see that `idx < xs.len()` in the type alone.
    &xs[idx]
}
```

You know `idx < xs.len()` if your caller already checked it. Rust does not, so the generated machine code checks it again, or you reach for `get_unchecked` and cross your fingers.

In Apollo, types can mention values — lengths, indices, invariants, and proofs about them. Even better, Apollo tracks **how many times** each argument is used:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

That `0` in front of `A` tells Apollo's kernel that `A` exists only at compile time for type checking and proofs, and must vanish completely when emitting Rust. That `1` in front of `x` tells the kernel that `x` is used linearly — once, never dropped silently, never duplicated behind your back.

When Apollo compiles `id` to Rust, the `0`-multiplicity arguments disappear:

```rust
pub fn id<A>(x: A) -> A {
    x
}
```

Zero runtime cost for the proof layer. Linear discipline where you ask for it. Full mathematical proof checking before a single line of Rust is emitted.

In the next chapter, we will look closely at how propositions and types line up, and why a proof is really just a well-typed program that never cheats.
