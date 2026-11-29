# Dependent Pairs and Packing Your Proofs

Every Rust programmer has returned a pair of values that are *supposed* to agree with each other, and hoped nobody downstream would break the agreement.

```rust
fn parse_header(bytes: &[u8]) -> (usize, Vec<u8>) {
    // Promise: the first field is a valid index into the second field.
    // (The compiler has no idea we made this promise.)
    (0, bytes.to_vec())
}
```

Nothing stops a tired refactor from returning `(999, vec![10, 20])`. In an ordinary tuple `(A, B)` there's a solid wall between the two slots. The type of slot `.1` is fixed in advance and can't mention whatever value ended up in slot `.0`.

In Chapter 3 we let a function's return type mention its input and got dependent functions (`Π`). Do the same thing to tuples: let the type of the second field mention the value of the first. That's a **dependent pair**, also called a **Sigma type**.

<figure class="illustration">
  <img src="images/ch04-tuple-vs-sigma.svg" alt="Sketch: a tuple (usize, Vec&lt;u8&gt;) holding 999 and vec![10, 20] with a thick wall between the slots, noted compiles, still wrong; next to it Sigma(1 n: usize, [u8; n]) holding 3 and [7, 8, 9], with an arrow from the 3 to the type [u8; 3].">
  <figcaption>In a tuple the slots can't see each other. In a dependent pair, slot .0 names the type of slot .1.</figcaption>
</figure>

In Apollo a dependent pair type looks like this:

```apollo
Sigma(1 x: A, B)
```

Read it like a parameter list:

- `1` is the multiplicity of the first part (`0` erased, `1` linear, `ω` unrestricted).
- `x: A` names the first part `x` and gives its type, `A`.
- `B` is the type of the second part, and `x` is in scope inside it.

If `B` never mentions `x`, it's an ordinary pair: `Sigma(1 _: A, B)` is Apollo's spelling of Rust's `(A, B)`. You build a pair with `(a, b)` and take it apart with `p.0` and `p.1`, as in Rust.

## Why They're Called Sigma Types (and "There Exists")

Textbooks write dependent pairs with a large capital sigma:

```text
Σ(x : A). B(x)
```

As with `Π`, the letter is a counting joke.

Suppose `x` is a `bool`, `B(false)` has 2 values (`a` and `b`), and `B(true)` has 3 (`1`, `2`, `3`). How many pairs `(x, y)` are there?

- With `false` in slot `.0` there are 2: `(false, a)` and `(false, b)`.
- With `true` in slot `.0` there are 3: `(true, 1)`, `(true, 2)` and `(true, 3)`.

This time you don't multiply. That was for functions, which have to answer for `false` *and* `true`. A pair picks *one* `x` and one partner for it, so the counts add: `2 + 3 = 5`. A big indexed sum is a capital sigma.

<figure class="illustration">
  <img src="images/ch04-why-sigma.svg" alt="Sketch: the pairs (false, a), (false, b) and (true, 1), (true, 2), (true, 3) with counts 2 and 3 and the note 2 + 3 = 5; beside them enum Packet { Ack(u8), Data(u16) } and a tag box pointing at a payload box u8 / u16.">
  <figcaption>Dependent pairs add, and every Rust enum with payloads is a small one.</figcaption>
</figure>

Look at the right half of that sketch. Whenever you write a Rust enum with payloads,

```rust
enum Packet {
    Ack(u8),
    Data(u16),
}
```

you're building a small finite Sigma type. The hidden discriminant is slot `.0`, and the payload is slot `.1`, whose type (`u8` or `u16`) depends on the tag. Dependent type theory lets slot `.0` be any type at all (a `Nat`, a `Bool`, a `Type 0`, a sorted list) instead of a fixed list of variant names.

Now read it as logic:

- A dependent function `(x: A) -> P(x)` proves "for all `x` of type `A`, `P(x)`" (`∀`).
- A dependent pair `Sigma(x: A, P(x))` proves "there exists an `x` of type `A` with `P(x)`" (`∃`).

Constructive logic is strict about this. You can't prove "there exists an even prime" by arguing that it would be awkward if there weren't one. To produce a value of `Sigma(x: Nat, EvenPrime(x))` you put the actual witness, `2`, in slot `.0`, and a proof that `2` is even and prime in slot `.1`.

## Refinement Types: A Value With Its Receipt

Rust programmers already use a close relative of Sigma types: the newtype pattern.

```rust
pub struct NonZeroPort(u16);

impl NonZeroPort {
    pub fn new(port: u16) -> Option<Self> {
        if port == 0 { None } else { Some(Self(port)) }
    }
}
```

The point of `NonZeroPort` is to check a fact once, at the door, mentally staple a note to the `u16`, and never check `port != 0` again. The catch is that the compiler never reads the note. It trusts `NonZeroPort` because the field is private and you promise nobody in the same module slips a `NonZeroPort(0)` past review.

In Apollo you staple an actual proof to the value with a Sigma type. A value paired with a proof about that value is called a **refinement type**.

Here's a real example you can check and compile in Apollo now. It starts with addition on `Nat` and a proof that adding `zero` on the right leaves `n` alone. We'll unpack the `match` motive and the `Path` in Chapter 7; for now, read `Path(_ => Nat, lhs, rhs)` as "`lhs` equals `rhs`".

```apollo
fn add(1 n: Nat, 1 m: Nat) -> Nat {
    match n {
        zero => m,
        succ(_, acc) => succ(acc),
    }
}

theorem add_zero_right(0 n: Nat) -> Path(_ => Nat, add(n, zero), n) {
    match n as |x| Path(_ => Nat, add(x, zero), x) {
        zero => <i> zero,
        succ(k, ih) => <i> succ(ih @ i),
    }
}

fn verified_add_zero(1 n: Nat) -> Sigma(1 y: Nat, Path(_ => Nat, add(n, zero), y)) {
    (n, add_zero_right(n))
}
```

The return type of `verified_add_zero` is

```apollo
Sigma(1 y: Nat, Path(_ => Nat, add(n, zero), y))
```

so it hands back a `Nat` called `y` in slot `.0`, and next to it in slot `.1` a checked receipt saying `add(n, zero) == y`.

You might wonder about the multiplicity on `n`. It's `1`, but `verified_add_zero` mentions `n` twice: once in slot `.0` and once inside `add_zero_right(n)`. That's fine, because slot `.1` has a `Path` type, and the kernel checks `Path` terms at multiplicity `0`. Mentioning `n` inside a proof costs no runtime uses, so the total is `1 + 0 = 1`.

<figure class="illustration">
  <img src="images/ch04-refinement-pack.svg" alt="Sketch: (n, add_zero_right(n)) with n underlined as the value and the proof circled as the receipt add(n, zero) = n; an arrow into a shaded apollo check box, then n: u128 on its own with the note receipt torn off, 0 bytes at runtime.">
  <figcaption>The receipt travels with the value through apollo check and is torn off before Rust sees it.</figcaption>
</figure>

## Watching the Proof Half Disappear

If carrying a proof next to every value doubled your struct sizes, systems programmers would put this book down. Nobody wants a 16-byte proof object next to every `u128` in a hot loop.

So let's see what `apollo build` does with `Sigma` pairs. These declarations are from `examples/extractable.ap` in the Apollo repository:

```apollo
fn dup(0 A: Type 0, ω x: A) -> Sigma(1 _: A, A) {
    (x, x)
}

fn refine(0 A: Type 0, 1 x: A) -> Sigma(1 y: A, Path(_ => A, y, y)) {
    (x, <i> x)
}

fn unrefine(0 A: Type 0, 1 p: Sigma(1 y: A, Path(_ => A, y, y))) -> A {
    p.0
}

fn erased_first(0 A: Type 0, 0 x: A, 1 y: A) -> Sigma(0 _: Path(_ => A, x, x), A) {
    (<i> x, y)
}

fn project_erased_first(0 A: Type 0, 0 x: A, 1 p: Sigma(0 _: Path(_ => A, x, x), A)) -> A {
    p.1
}
```

And here is the Rust it produces:

```rust
#![no_std]
#![forbid(unsafe_code)]

pub fn dup<A: Clone>(x: A) -> (A, A) {
    (x.clone(), x)
}

pub fn refine<A>(x: A) -> A {
    x
}

pub fn unrefine<A>(p: A) -> A {
    p
}

pub fn erased_first<A>(y: A) -> A {
    y
}

pub fn project_erased_first<A>(p: A) -> A {
    p
}
```

Three shapes are going on:

1. In `dup`, both halves of `Sigma(1 _: A, A)` are runtime data, so it becomes an ordinary Rust tuple `(A, A)`.
2. In `refine` and `unrefine`, the second half is a `Path` proof, so `apollo-codegen` drops slot `.1` entirely. The type shrinks from `Sigma(1 y: A, Path(...))` to plain `A`, `(x, <i> x)` becomes `x`, and `p.0` becomes `p`.
3. In `erased_first` and `project_erased_first`, the first half is marked `0`, so slot `.0` goes instead. The type shrinks to `A`, and `p.1` becomes `p`.

<figure class="illustration">
  <img src="images/ch04-sigma-erasure.svg" alt="Sketch: three rows. Sigma(1 _: A, B) arrows to (A, B), noted both halves run. Sigma(1 y: A, Path(..)) with the Path crossed out arrows to A, noted the proof never did. Sigma(0 _: Path(..), A) with the erased half crossed out arrows to A, noted 0 means gone.">
  <figcaption>Runtime pairs stay tuples. Refinement pairs shrink to the value they refine.</figcaption>
</figure>

One rule keeps this erasure safe. If a pair marks its first field `0`, as in `Sigma(0 x: A, B)`, Apollo won't let you project `p.0` into runtime code. You can mention `p.0` in types and proofs, at multiplicity `0`, where it vanishes anyway. Try to return it from a runtime `fn` and you get an erased-projection error. After `apollo build` that field doesn't exist, so the kernel makes sure nothing ever asks for it.

We've now used `Type 0` for two chapters without explaining the `0`. It matters: if `Type` were allowed to have type `Type`, the logic would fall apart. Chapter 5 shows how, and what Apollo does about it.

## Exercises

1. Write a function that returns a `Nat` together with a receipt proving it equals the input.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn with_receipt(ω n: Nat) -> Sigma(1 m: Nat, Path(_ => Nat, m, n)) {
       (n, <i> n)
   }
   ```

   Build it and look at the Rust: the receipt is gone, and the function returns a plain `u128`.

   </details>

2. Why can't you write `(succ(n), <i> n)` for the same type?

   <details>
   <summary>Solution</summary>

   The second component would need type `Path(_ => Nat, succ(n), n)`, but `<i> n` has type `Path(_ => Nat, n, n)`. A path only connects equal things, so the receipt makes it impossible to return the wrong number.

   </details>
