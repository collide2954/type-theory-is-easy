# Types as Propositions, Values as Proofs

At the end of Chapter 1, we checked a tiny logical fact using `rustc`: if you have an `A`, then `A` cannot be refuted. That might have left you with an uneasy question. If any function `fn(A) -> B` counts as a proof that `A` implies `B`, what stops someone from writing this?

```rust
enum Void {}

fn prove_anything<T>() -> T {
    panic!("proof left as an exercise")
}
```

Or, without even calling a macro:

```rust
fn prove_anything_quietly<T>() -> T {
    loop {}
}
```

Both compile cleanly in Rust. Both claim to conjure a value of *any* type `T` — including `Void` — out of nothing at all. If Rust were a theorem prover, those two lines would prove that `0 == 1`, that every graph is 2-colorable, and that your production database will never lose a row.

Understanding why Rust allows those functions, and what a proof assistant has to forbid to prevent them, is the real key to the propositions-as-types correspondence.

## The Correspondence, Up Close

Logicians in the mid-twentieth century (most famously Haskell Curry and William Howard) noticed that the rules for checking proofs in intuitionistic logic and the rules for type-checking programs in typed lambda calculus are the same rules written in two different notations.

We already saw the first few entries of the dictionary in Chapter 1:

| Logic | Rust / Apollo Type | Proof / Value |
| --- | --- | --- |
| Truth (`⊤`) | `()` | `()` |
| Falsehood (`⊥`) | `Void` / `!` | *(none)* |
| `A` and `B` (`A ∧ B`) | `(A, B)` | `(a, b)` |
| `A` or `B` (`A ∨ B`) | `Either<A, B>` | `Left(a)` or `Right(b)` |
| If `A` then `B` (`A → B`) | `fn(A) -> B` | `|a| ...` |
| Not `A` (`¬A`) | `fn(A) -> Void` | `|a| ...` |

What makes this dictionary practical is how naturally ordinary programming moves correspond to logical deductions.

Suppose you want to prove **modus tollens**: if `A` implies `B`, and `B` is false, then `A` must be false too. In logic symbols that looks like `(A → B) → ¬B → ¬A`. Translate it through the table into Rust, and ask yourself how you would write a function with that signature:

```rust
fn modus_tollens<A, B>(
    a_implies_b: impl FnOnce(A) -> B,
    not_b: impl FnOnce(B) -> Void,
) -> impl FnOnce(A) -> Void {
    move |a| not_b(a_implies_b(a))
}
```

There is almost nothing to guess. You have an `a: A` in hand, only one function accepts an `A`, its output is a `B`, and only one function accepts a `B`. You wire the pipes together and you are done. When interactive theorem proving is going well, a lot of it feels like this: the types narrow the choices down until the right term almost writes itself.

Try another one: distributing "and" over "or." If you know `A` holds, and you know either `B` or `C` holds, then either (`A` and `B`) holds or (`A` and `C`) holds.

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

We did not even need `A: Clone`. Because `a` moves into whichever arm of the `match` actually runs, it gets used once, which happens to line up cleanly with linear resource tracking.

<figure class="illustration">
  <img src="images/ch02-curry-howard-pipes.svg" alt="Diagram showing modus tollens wired like two pipes from A to B to Void, and distribute moving a into whichever Left or Right arm executes without cloning.">
  <figcaption>Top: wiring modus tollens by matching input and output types. Bottom: distributing a value into one branch of a match uses it once.</figcaption>
</figure>

## Why `rustc` Lets You Cheat

Now come back to `prove_anything` and `prove_anything_quietly`. Why do general-purpose languages let you write them?

Because general-purpose languages allow **partial functions** — functions that might crash, diverge forever, or throw an exception instead of returning a value of their stated type. When `rustc` says `fn foo() -> B`, it really means: *if* `foo()` returns normally, the value it hands back will have type `B`. That "if" is a barn door wide enough to drive any contradiction through.

Infinite recursion opens the exact same door:

```rust
fn circular<T>() -> T {
    circular()
}
```

In logic, that is circular reasoning ("assume `T`, therefore `T`"). A sound theorem prover cannot allow it.

To close the barn door, Apollo's kernel requires proofs to be **total**:

1. **No panics or exceptions.** Every failure mode is an explicit return type (like `Option` or `Result`), never an escape hatch that bypasses the return type.
2. **Exhaustive pattern matching.** You cannot skip an enum variant unless you can prove inside the type system that the variant is uninhabited.
3. **Guaranteed termination.** Recursive functions must make structural progress toward a base case (for example, recursing on a strictly smaller field of an inductive data type) so evaluation always reaches a value.

If you are coming from systems programming, totality sounds restrictive at first, since real programs still need event loops and servers that run indefinitely. The practical answer in languages like Apollo is to keep the proof layer total while modeling long-running IO or state machines explicitly (or isolating them at the Rust boundary). Inside a proof, though, totality is non-negotiable, because without it a green checkmark from the type checker would mean nothing.

<figure class="illustration">
  <img src="images/ch02-barn-door.svg" alt="Comparison diagram showing a partial Rust function with escape hatches for panic, infinite loop, and circular recursion versus a total Apollo proof where every call must exit with a real value of T.">
  <figcaption>General-purpose functions have side exits; a sound proof kernel bolts every side exit shut.</figcaption>
</figure>

## Why You Cannot Prove Excluded Middle for Free

Here is a small puzzle worth trying in your head before moving on. In classical logic, the Law of Excluded Middle says that for every proposition `A`, either `A` is true or `A` is false: `A ∨ ¬A`.

Translate that into a generic function signature:

```rust
fn excluded_middle<A>() -> Either<A, Box<dyn FnOnce(A) -> Void>> {
    // What goes here?
    todo!()
}
```

Stare at the empty function body for a moment. You are given *zero* arguments and *zero* information about what `A` is. `A` might be `()` (which has a value), or `Void` (which does not), or "the Goldbach conjecture holds" (which nobody on Earth knows yet). To return `Either::Left(...)`, you have to hand back a real value of type `A`. To return `Either::Right(...)`, you have to hand back a function turning any `A` into `Void`.

You cannot write that function in Rust without cheating, and you cannot write it in Apollo's constructive kernel without postulating an axiom. A constructive proof of `Either<A, B>` has to be an actual algorithm that decides which branch holds and produces the data for it. When you compile an Apollo program to Rust, that computational content is what lets your code run without guessing.

<figure class="illustration">
  <img src="images/ch02-excluded-middle.svg" alt="Diagram showing excluded_middle receiving zero inputs and an opaque generic type A, unable to decide whether to return Left(a) or Right(A -> Void).">
  <figcaption>Without inputs or knowledge of A, a constructive function has no way to pick Left or Right honestly.</figcaption>
</figure>

## The Same Proof in Apollo

In Apollo, a polymorphic proof like `modus_tollens` takes its type arguments at multiplicity `0` so they vanish during Rust code generation, while the runtime values (if you actually want to run the function at runtime) carry multiplicity `1`:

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
  <img src="images/ch02-apollo-signature.svg" alt="Annotated anatomy of Apollo's modus_tollens signature pointing out 0-multiplicity erased type parameters, 1-multiplicity linear arguments, and the total Void return.">
  <figcaption>The exact same proof in Apollo: 0 marks erased types, 1 marks linear values.</figcaption>
</figure>

Every single piece we used in this chapter — products, sums, `Void`, and ordinary non-dependent functions — already lives in simply typed lambda calculus. It is surprisingly strong, yet it still cannot express universal statements like "for *every* natural number `n`, `n + 0 == n`," because the statement `n + 0 == n` mentions the value `n`.

For that, we need functions whose return type can depend on the value of their input. That is Chapter 3.
