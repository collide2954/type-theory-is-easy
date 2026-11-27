# Universes and Why Type Cannot Have Type Type

In Rust, you never have to ask "what is the type of `u32`?" because Rust keeps a velvet rope between values and types. Values sit down on the runtime floor (`42: u32`, `true: bool`). Types sit up on the balcony (`u32`, `bool`, `Option<A>`). You can mention a type inside angle brackets, and that is where it stays — you cannot put `u32` inside a struct field or return `String` as the result of a function.

In Chapter 3, we pulled down the velvet rope when we wrote:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

Once a type like `Nat` can be passed as an ordinary argument, it needs a type of its own. `zero` has type `Nat`. `Nat` has type `Type 0`.

Which immediately raises the annoying five-year-old's follow-up question: *okay, so what is the type of `Type 0`?*

In Apollo, the answer is `Type 1`. And the type of `Type 1` is `Type 2`. And the type of `Type 2` is `Type 3`, climbing forever like a ladder of floors where each floor classifies the floor directly beneath it.

<figure class="illustration">
  <img src="images/ch05-universe-ladder.svg" alt="Four stacked floors showing runtime values at the bottom, ordinary types like Nat and Option(Nat) in Type 0, Type 0 and polymorphic function types in Type 1, and Type 1 in Type 2, with upward cumulativity arrows.">
  <figcaption>Each universe classifies the floor below it, and cumulativity lets anything on a lower floor sit comfortably on any higher floor.</figcaption>
</figure>

If your first instinct is "that looks unnecessarily bureaucratic — why not just say `Type : Type` and call it a day?" — congratulations. You just had the exact same idea Per Martin-Löf had in 1971.

## The Trap: Why `Type : Type` Breaks Everything

In his first draft of dependent type theory, Martin-Löf *did* write `Type : Type`. One universe to rule them all, no numbers, no ladder.

Within a year, a young French logician named Jean-Yves Girard broke it completely. **Girard's paradox** is the type-theoretic cousin of Bertrand Russell's famous set-theory paradox from 1901.

You probably know the barbershop version of Russell's paradox: a town barber shaves every resident who does not shave themselves. Who shaves the barber? If he shaves himself, he breaks his own rule; if he does not shave himself, his rule says he must. The more mathematical version asks about *the catalog of all catalogs that do not list themselves*. Does it list itself? Either answer explodes.

You might wonder why a systems programmer should care about a Victorian logic riddle. Here is why: under Curry-Howard, a logical contradiction is not an abstract embarrassment in a math journal. It is a **program of type `Void`** (`core::convert::Infallible`).

In a `Type : Type` language, Girard showed how to write a completely well-typed term that evaluates to an inhabitant of `Void` (by bouncing through an infinite self-referential loop disguised as a valid type). Once you have a value `boom: Void`, our old friend `absurd` from Chapter 1 hands you a proof of *anything*:

- `Path(_ => Bool, true, false)`
- `Path(_ => Nat, zero, succ(zero))`
- "This array index is in bounds" (when it is actually 99,000 bytes past the end of the buffer)

A theorem prover that lets you inhabit `Void` is a smoke detector with the battery taped down so it always reads green.

There is a second, sneakier backdoor into `Void` that looks even more innocent in code. Suppose you write an `enum` whose constructor takes a function *accepting that very enum*:

```apollo
enum Bad {
    Mk(1 f: (1 _: Bad) -> Void),
}
```

At first glance `Bad` looks like a harmless one-variant enum. Watch what happens if a compiler accepts it:

1. Write `fn self_apply(ω b: Bad) -> Void` that matches `Bad::Mk(f)` and calls `f(b)`.
2. Now wrap `self_apply` back inside `Bad::Mk(self_apply)` — that is a value of type `Bad`!
3. Call `self_apply(Bad::Mk(self_apply))`. Its return type is `Void`, and at runtime it loops forever.

Putting `Bad` on the *left* side of a function arrow inside its own definition (a **negative occurrence**) breaks termination and inhabits `Void` without even touching `Type : Type`!

<figure class="illustration">
  <img src="images/ch05-paradox-loop.svg" alt="Two backdoors into Void: left panel shows Type : Type curling into a self-referential loop that inhabits Void; right panel shows enum Bad taking a function from Bad to Void, stopped by Apollo's NonStrictlyPositive check.">
  <figcaption>Both self-containing universes and negative recursion let you forge values of Void, so Apollo's kernel blocks both.</figcaption>
</figure>

That is why Apollo's kernel enforces **two** structural soundness guardrails before it ever lets you prove a theorem:

1. **Predicative universes** (`Type 0 : Type 1 : Type 2 ...`) — no universe ever contains itself.
2. **Strict positivity** on user-defined `enum` and `struct` declarations — a recursive type like `List(A)` or `Tree(A)` may appear as a direct recursive field, never hidden on the input side of a function arrow.

## Cumulativity and Why You Rarely Fight the Numbers

If you are worried that every Apollo file is going to turn into `Type 0` / `Type 1` / `Type 2` accounting, relax. Almost all everyday code sits cleanly in `Type 0`, for two reasons.

First, Apollo's universes are **cumulative**:

```text
Type 0 ⊆ Type 1 ⊆ Type 2 ⊆ ...
```

Anything that lives in `Type 0` is automatically accepted wherever `Type 1` is expected. You never have to call `Lift::new(Nat)` or scatter manual coercions across your types. Apollo's kernel tracks universe inequalities (`apollo-kernel::level`) and checks cumulativity automatically during subtyping.

Second, look at how Apollo computes universe levels for the two constructs you write most often:

- **Function types `(x: A) -> B`** live in `max(level(A), level(B))`. For an ordinary function like `(1 n: Nat) -> Bool`, both sides live in `Type 0`, so `max(0, 0) = 0`. For a polymorphic function like `(0 A: Type 0, 1 x: A) -> A`, `Type 0` itself lives in `Type 1`, so the function's *type* steps up to `max(1, 0) = 1`.
- **Generic `enum` and `struct` types** stay as small as their *fields*, not their type parameters. Look at `enum Option(0 A: Type 0) { None, Some(1 val: A) }`. Even though `Option` takes a parameter `A: Type 0`, the field stored inside `Some` has type `A`, which lives in `Type 0`. So `Option(Nat)` stays right down on floor 0 (`Option(Nat) : Type 0`)!

You only step up to `: Type 1` on a `struct` or `enum` when a constructor *actually stores a type* as a field.

<figure class="illustration">
  <img src="images/ch05-cumulativity-rules.svg" alt="Three rule cards: Option(0 A: Type 0) stays in Type 0 because its field val: A lives in Type 0; polymorphic id's type lives in Type 1 via max(1, 0); and struct BoxedType holding a 0 T: Type 0 field must be annotated : Type 1.">
  <figcaption>Generic data stays on floor 0; only quantifiers over Type 0 or structs that store a Type 0 field step up to floor 1.</figcaption>
</figure>

## Seeing Apollo Enforce Both Guardrails Live

You can watch Apollo's kernel catch both paradox attempts directly using `apollo check`.

First, try storing a `Type 0` field inside a default (`Type 0`) struct:

```apollo
struct TooSmall {
    0 T: Type 0,
    1 count: Nat,
}
```

Run `apollo check`, and the kernel refuses immediately:

```text
error: in 'TooSmall': constructor field universe exceeds inductive type universe
```

Now give the struct its honest universe annotation `: Type 1`:

```apollo
struct BoxedType : Type 1 {
    0 T: Type 0,
    1 count: Nat,
}
```

That checks cleanly! And if you try the negative-recursion backdoor:

```apollo
enum Bad {
    Mk(1 f: (1 _: Bad) -> Void),
}
```

Apollo slams the door before a single function can touch `Bad`:

```text
error: in 'Bad': inductive type occurs in a non-strictly-positive position
```

Best of all, notice what happens when you pass `BoxedType` to `apollo build`. Because `0 T: Type 0` has multiplicity `0` (and universe types are erased at extraction anyway), the entire universe hierarchy vanishes before Rust ever sees the file:

```rust
#![no_std]
#![forbid(unsafe_code)]

#[derive(Clone)]
pub struct BoxedType {
    pub count: u128,
}
```

<figure class="illustration">
  <img src="images/ch05-erased-universes.svg" alt="Pipeline showing BoxedType : Type 1 with field 0 T: Type 0 and 1 count: Nat passing through apollo build and emerging as a plain Rust struct with only pub count: u128.">
  <figcaption>Universes exist purely to keep logic sound during apollo check; they weigh zero bytes in extracted Rust.</figcaption>
</figure>

## What to Keep in Your Pocket

- Every type in Apollo has a type in the **universe ladder** `Type 0 : Type 1 : Type 2 ...`, preventing Girard's paradox from turning `Void` into an inhabited type.
- Apollo's kernel seals **both** paradox backdoors: constructor fields must fit in the declared universe (`UniverseLevelTooHigh`), and recursive types must be **strictly positive** (`NonStrictlyPositive`).
- Thanks to **cumulativity** (`Type 0 ⊆ Type 1 ...`) and parameter-friendly data typing, everyday structs and enums stay in `Type 0`, and universes erase to zero bytes in Rust.

That wraps up Part I — the classical foundations of dependent type theory (`Π`, `Σ`, `Void`, `Unit`, `Bool`, `Nat`, user-defined data types, and universes). Now it is time for the two features that make Apollo *Apollo*. In Part II, we start with Chapter 6: **Quantitative Type Theory** — how `0`, `1`, and `ω` unify proof erasure and Rust-style ownership in one tiny three-element algebra.
