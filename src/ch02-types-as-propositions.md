# Types as Propositions, Values as Proofs

At the end of Chapter 1 we used `rustc` to check a small fact of logic: if you have an `A`, then `A` can't be refuted. That should leave you slightly uneasy. If any function `fn(A) -> B` counts as a proof that `A` implies `B`, what stops someone from writing this?

```rust
enum Void {}

fn prove_anything<T>() -> T {
    panic!("proof left as an exercise")
}
```

Or, without even reaching for a macro:

```rust
fn prove_anything_quietly<T>() -> T {
    loop {}
}
```

Both compile. Both claim to produce a value of *any* type `T`, `Void` included, out of nothing. If Rust were a theorem prover, those few lines would prove that `0 == 1`, that every graph is 2-colourable, and that your production database will never lose a row.

Why Rust allows those functions, and what a proof assistant has to forbid to keep them out, is most of what you need to understand the propositions-as-types idea.

## The Correspondence, Up Close

In the middle of the twentieth century, Haskell Curry and later William Howard noticed that the rules for checking proofs in intuitionistic logic and the rules for type-checking programs in the typed lambda calculus are the same rules in two notations.

Chapter 1 already gave us the start of the dictionary:

| Logic | Rust / Apollo Type | Proof / Value |
| --- | --- | --- |
| Truth (`⊤`) | `()` | `()` |
| Falsehood (`⊥`) | `Void` / `!` | *(none)* |
| `A` and `B` (`A ∧ B`) | `(A, B)` | `(a, b)` |
| `A` or `B` (`A ∨ B`) | `Either<A, B>` | `Left(a)` or `Right(b)` |
| If `A` then `B` (`A → B`) | `fn(A) -> B` | `|a| ...` |
| Not `A` (`¬A`) | `fn(A) -> Void` | `|a| ...` |

What makes the table useful is that ordinary programming moves line up with steps in a proof.

Take **modus tollens**: if `A` implies `B`, and `B` is false, then `A` is false too. In symbols that's `(A → B) → ¬B → ¬A`. Push it through the table and you get a Rust signature. Try writing the body yourself before reading mine:

```rust
fn modus_tollens<A, B>(
    a_implies_b: impl FnOnce(A) -> B,
    not_b: impl FnOnce(B) -> Void,
) -> impl FnOnce(A) -> Void {
    move |a| not_b(a_implies_b(a))
}
```

There isn't much to guess. You have an `a: A`. Exactly one function takes an `A`, and it gives you a `B`. Exactly one function takes a `B`. You plug them together and you're done. On a good day, a lot of interactive theorem proving feels like this: the types narrow things down until the term mostly writes itself.

Here's another: distributing "and" over "or". If `A` holds, and either `B` or `C` holds, then either (`A` and `B`) or (`A` and `C`) holds.

```rust
enum Either<L, R> {
    Left(L),
    Right(R),
}

fn distribute<A, B, C>(input: (A, Either<B, C>)) -> Either<(A, B), (A, C)> {
    let (a, b_or_c) = input;
    match b_or_c {
        Either::Left(b) => Either::Left((a, b)),
        Either::Right(c) => Either::Right((a, c)),
    }
}
```

We didn't need `A: Clone`. Only one arm of the `match` runs, so `a` moves into that arm and gets used once. Keep that in mind; it comes back in Chapter 6.

<figure class="illustration">
  <img src="images/ch02-curry-howard-pipes.svg" alt="Sketch: a : A goes into a box a_implies_b, out comes B, which goes into not_b, out comes Void, with the note only one way the shapes fit together; below, (a, b_or_c) splits into Left((a, b)) and Right((a, c)) with a circled in each.">
  <figcaption>Top: modus tollens, assembled by matching shapes. Bottom: a moves into whichever arm runs.</figcaption>
</figure>

## Why `rustc` Lets You Cheat

Back to `prove_anything` and `prove_anything_quietly`. Why do general-purpose languages accept them?

Because general-purpose languages allow **partial functions**: functions that can crash, run forever, or throw instead of returning a value of their stated type. When `rustc` reads `fn foo() -> B`, what it actually promises is that *if* `foo()` returns normally, the result has type `B`. That "if" is a barn door you can drive any contradiction through.

Recursion that never bottoms out opens the same door:

```rust
fn circular<T>() -> T {
    circular()
}
```

As an argument, that's "assume `T`, therefore `T`". A sound theorem prover can't allow it.

So Apollo's kernel requires proofs to be **total**:

1. No panics or exceptions. Failure has to show up in the return type, as `Option` or `Result` or something like them.
2. Exhaustive matches. You can't skip a variant unless you can show, inside the type system, that it has no values.
3. Termination. Recursion has to make structural progress, for example by recursing on a strictly smaller field of an inductive type, so evaluation always reaches a value.

If you write systems code, this sounds restrictive at first. Real programs have event loops and servers that run forever. The usual answer, and Apollo's, is to keep the proof layer total and model long-running IO or state machines explicitly, or keep them on the Rust side of the boundary. Inside a proof, though, totality isn't optional. Without it, a green check mark from the type checker wouldn't mean anything.

<figure class="illustration">
  <img src="images/ch02-barn-door.svg" alt="Sketch: a box for fn prove_anything&lt;T&gt;() -> T with gaps in its walls and red arrows escaping through them labelled panic!, loop {} and circular(); next to it a closed, shaded box for an Apollo theorem with one exit labelled a real T.">
  <figcaption>A Rust function can leave through the side. A proof has one way out.</figcaption>
</figure>

## Why You Can't Prove Excluded Middle for Free

Here's a small puzzle to try in your head. In classical logic, the law of excluded middle says that for any proposition `A`, either `A` is true or `A` is false: `A ∨ ¬A`.

As a generic function signature:

```rust
fn excluded_middle<A>() -> Either<A, Box<dyn FnOnce(A) -> Void>> {
    // What goes here?
    todo!()
}
```

You have no arguments and know nothing about `A`. It might be `()`, which has a value, or `Void`, which doesn't, or "the Goldbach conjecture is true", which nobody knows yet. Returning `Either::Left(...)` means producing an actual `A`. Returning `Either::Right(...)` means producing a function that turns any `A` into `Void`. You have nothing to build either one from.

You can't write that function in Rust without cheating, and you can't write it in Apollo's kernel without adding an axiom. A constructive proof of `Either<A, B>` is an actual procedure that decides which side holds and produces the data for it. That's also why Apollo code can be compiled to Rust and run: every proof of an `Either` knows which side it's on.

<figure class="illustration">
  <img src="images/ch02-excluded-middle.svg" alt="Sketch: an empty input box labelled no arguments feeding excluded_middle::&lt;A&gt;(), with two outgoing arrows to Left(a) and Right(|a| ...), each followed by a red question mark.">
  <figcaption>No input, and no way to look inside A. There's nothing to base the choice on.</figcaption>
</figure>

## The Same Proof in Apollo

In Apollo, a generic proof like `modus_tollens` takes its type arguments at multiplicity `0`, so they disappear when the code is turned into Rust. The values, if you actually want to run the function, take multiplicity `1`:

```apollo
fn modus_tollens(
    0 A: Type 0,
    0 B: Type 0,
    1 f: (1 _: A) -> B,
    1 not_b: (1 _: B) -> Void,
    1 a: A,
) -> Void {
    not_b(f(a))
}
```

<figure class="illustration">
  <img src="images/ch02-apollo-signature.svg" alt="Sketch: the modus_tollens signature with 0 A: Type 0 and 0 B: Type 0 circled and labelled types, checked, then gone in Rust; the three 1 parameters underlined and labelled 1 = use exactly once; and the Void return underlined.">
  <figcaption>The same proof in Apollo. 0 marks what only the checker sees, 1 marks what runs once.</figcaption>
</figure>

Everything in this chapter (products, sums, `Void`, plain functions) already exists in the simply typed lambda calculus. That's a surprisingly capable system, but it can't state anything like "for *every* natural number `n`, `n + 0 == n`", because that statement mentions the value `n`. For that we need functions whose return type depends on the value passed in, which is Chapter 3.

## Exercises

1. Prove "if A, then (if B, then A)". As a type that's a function taking an `A` and a `B` and returning the `A`.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn keep_first(0 A: Type 0, 0 B: Type 0, 1 a: A, ω b: B) -> A {
       a
   }
   ```

   `b` is `ω` because the proof throws it away, and Chapter 6 explains why dropping a value needs `ω`.

   </details>

2. Prove "A and B implies B and A" with a `Sigma` pair.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn and_swap(0 A: Type 0, 0 B: Type 0, ω p: Sigma(1 _: A, B)) -> Sigma(1 _: B, A) {
       (p.1, p.0)
   }
   ```

   </details>

3. Prove "A implies not-not-A", where "not X" is a function from `X` to `Void`. Can you go the other way, from not-not-A back to A?

   <details>
   <summary>Solution</summary>

   ```apollo
   fn double_negation(0 A: Type 0, ω a: A, ω k: (ω _: A) -> Void) -> Void {
       k(a)
   }
   ```

   The other direction needs excluded middle, which a constructive system doesn't give you for free (see "Why You Can't Prove Excluded Middle for Free" above).

   </details>
