# Universes and Why Type Cannot Have Type Type

In Rust you never have to ask "what's the type of `u32`?", because Rust keeps values and types apart. Values live at runtime (`42: u32`, `true: bool`). Types live somewhere above that (`u32`, `bool`, `Option<A>`). You can mention a type inside angle brackets and that's where it stays. You can't store `u32` in a struct field or return `String` from a function.

In Chapter 3 we took that separation down when we wrote:

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}
```

Once a type like `Nat` can be passed around as an ordinary argument, it needs a type of its own. `zero` has type `Nat`. `Nat` has type `Type 0`.

Which raises the five-year-old's follow-up: fine, so what's the type of `Type 0`?

In Apollo it's `Type 1`. The type of `Type 1` is `Type 2`, and so on, like a ladder where each rung classifies the one below it.

<figure class="illustration">
  <img src="images/ch05-universe-ladder.svg" alt="Sketch: a ladder with rungs labelled values (zero, true, (n, p)), Type 0 (Nat, Bool, Option(Nat)), Type 1 (Type 0 and polymorphic function types) and Type 2 (Type 1), arrows pointing up between rungs, and the note anything on a rung fits on every rung above it.">
  <figcaption>Each rung classifies the one below. Anything that fits on a rung fits on every rung above it.</figcaption>
</figure>

If your first reaction is that this looks like bureaucracy, and that `Type : Type` would be simpler, you're in good company. Per Martin-Löf had the same idea in 1971.

## The Trap: Why `Type : Type` Breaks Everything

Martin-Löf's first draft of dependent type theory did say `Type : Type`. One universe, no numbers, no ladder.

The next year, Jean-Yves Girard showed that it was inconsistent. **Girard's paradox** is the type-theory version of the paradox Bertrand Russell found in set theory in 1901.

You probably know Russell's paradox in its barber form: a town barber shaves everyone who doesn't shave themselves. Who shaves the barber? If he does, he breaks his own rule. If he doesn't, his rule says he must. The less folksy version asks about the catalogue of all catalogues that don't list themselves. Does it list itself? Either answer is a contradiction.

Why should a systems programmer care about a century-old logic puzzle? Because under Curry-Howard a contradiction isn't an embarrassment in a journal. It's a **program of type `Void`** (`core::convert::Infallible`, if you like).

In a language with `Type : Type`, Girard showed how to write a well-typed term that produces a `Void`, by bouncing through a self-referential loop disguised as a valid type. Once you have `boom: Void`, our `from_false` from Chapter 1 gives you a proof of anything:

- `Path(_ => Bool, true, false)`
- `Path(_ => Nat, zero, succ(zero))`
- "this array index is in bounds", when it's 99,000 bytes past the end of the buffer.

A prover that lets you produce a `Void` is a smoke detector with the battery taped so it always reads green.

There's a second way in that looks even more innocent. Suppose you declare an enum whose constructor takes a function *accepting that same enum*:

```apollo
enum Bad {
    Mk(1 f: (1 _: Bad) -> Void),
}
```

It looks like a harmless one-variant enum. Suppose a compiler accepted it:

1. Write `fn self_apply(ω b: Bad) -> Void` that matches `Bad::Mk(f)` and calls `f(b)`.
2. Wrap `self_apply` back up as `Bad::Mk(self_apply)`. That's a value of type `Bad`.
3. Call `self_apply(Bad::Mk(self_apply))`. Its type is `Void`, and at runtime it loops forever.

Putting `Bad` on the *left* of a function arrow inside its own definition is called a **negative occurrence**. It breaks termination and produces a `Void` without going anywhere near `Type : Type`.

<figure class="illustration">
  <img src="images/ch05-paradox-loop.svg" alt="Sketch: on the left, Type : Type with a red loop curling back on itself and dropping to Void, crossed by a red X labelled levels; on the right, enum Bad with the Bad on the left of its own arrow circled, and a red stamp reading NonStrictlyPositive.">
  <figcaption>Two different roads into Void. Apollo's kernel blocks both.</figcaption>
</figure>

So Apollo's kernel has two guards that run before it lets you prove anything:

1. **Predicative universes**, `Type 0 : Type 1 : Type 2 ...`. No universe contains itself.
2. **Strict positivity** for user-defined `enum` and `struct` declarations. A recursive type like `List(A)` or `Tree(A)` can appear as a direct recursive field, but never on the input side of a function arrow.

## Cumulativity, or Why You Rarely Count Levels

If you're worried that every Apollo file turns into `Type 0` / `Type 1` / `Type 2` bookkeeping, you can relax. Nearly all everyday code stays in `Type 0`, for two reasons.

First, Apollo's universes are **cumulative**:

```text
Type 0 ⊆ Type 1 ⊆ Type 2 ⊆ ...
```

Anything in `Type 0` is accepted wherever `Type 1` is expected. You never write a `Lift` wrapper or sprinkle coercions around. The kernel tracks universe inequalities (in `apollo-kernel::level`) and checks cumulativity as part of subtyping.

Second, look at how levels are computed for the two things you write most:

- A **function type** `(x: A) -> B` lives at `max(level(A), level(B))`. For `(1 n: Nat) -> Bool`, both sides are in `Type 0`, so it's `max(0, 0) = 0`. For a polymorphic type like `(0 A: Type 0, 1 x: A) -> A`, the parameter's type `Type 0` itself lives in `Type 1`, so the whole function type lives at `max(1, 0) = 1`.
- A **generic `enum` or `struct`** is as big as its *fields*, not its parameters. Take `enum Option(0 A: Type 0) { None, Some(1 val: A) }`. `Option` takes a parameter `A: Type 0`, but the field stored in `Some` has type `A`, which is in `Type 0`. So `Option(Nat)` stays on the bottom rung: `Option(Nat) : Type 0`.

You only need `: Type 1` on a `struct` or `enum` when a constructor actually stores a type in a field.

<figure class="illustration">
  <img src="images/ch05-cumulativity-rules.svg" alt="Sketch: three cards. Option(0 A: Type 0) with the note field val: A is in Type 0, marked : Type 0. (0 A: Type 0, 1 x: A) -> A with the note max(1, 0) = 1, marked : Type 1. struct BoxedType with the note stores 0 T: Type 0, marked : Type 1.">
  <figcaption>Taking a type as a parameter doesn't move you up a rung. Storing one does.</figcaption>
</figure>

## Watching the Kernel Enforce Both

You can try both guards with `apollo check`.

First, store a `Type 0` field in a struct that's implicitly in `Type 0`:

```apollo
struct TooSmall {
    0 T: Type 0,
    1 count: Nat,
}
```

The kernel refuses:

```text
error: in 'TooSmall': constructor field universe exceeds inductive type universe
```

Give the struct the universe it actually needs:

```apollo
struct BoxedType : Type 1 {
    0 T: Type 0,
    1 count: Nat,
}
```

That checks. Now the negative-recursion trick:

```apollo
enum Bad {
    Mk(1 f: (1 _: Bad) -> Void),
}
```

The kernel stops it before any function can use `Bad`:

```text
error: in 'Bad': inductive type occurs in a non-strictly-positive position
```

And here is `BoxedType` after `apollo build`. The `T` field has multiplicity `0` (and universes are erased at extraction anyway), so none of the universe machinery reaches Rust:

```rust
#![no_std]
#![forbid(unsafe_code)]

#[derive(Clone)]
pub struct BoxedType {
    pub count: u128,
}
```

<figure class="illustration">
  <img src="images/ch05-erased-universes.svg" alt="Sketch: struct BoxedType : Type 1 with fields 0 T: Type 0 and 1 count: Nat, with the Type 1 annotation and the T field struck out in red, an arrow labelled apollo build, and pub struct BoxedType { pub count: u128 } on the right.">
  <figcaption>Universe levels do their job during checking and then cost nothing.</figcaption>
</figure>

That's the end of Part I: functions, pairs, `Void`, `Unit`, `Bool`, `Nat`, your own data types, and the universes that hold them. Part II covers the two features that make Apollo different from a textbook dependent type theory, starting with multiplicities in Chapter 6.

## Exercises

1. This struct is rejected. Add a universe annotation so that it checks.

   ```text
   struct Boxed {
       0 T: Type 0,
       1 n: Nat,
   }
   ```

   <details>
   <summary>Solution</summary>

   ```apollo
   struct Boxed : Type 1 {
       0 T: Type 0,
       1 n: Nat,
   }
   ```

   A field of type `Type 0` lives in `Type 1`, so the struct must too.

   </details>

2. Does `theorem nat_up() -> Type 1 { Nat }` check? Why?

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem nat_up() -> Type 1 {
       Nat
   }
   ```

   Yes. `Nat : Type 0`, and cumulativity lets anything in `Type 0` also count as a `Type 1`.

   </details>
