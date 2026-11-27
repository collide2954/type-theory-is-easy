# Dependent Pairs and Packing Your Proofs

Every Rust programmer has written a pair of values that are *supposed* to agree with each other, crossed their fingers, and hoped nobody downstream would break the agreement.

```rust
fn parse_header(bytes: &[u8]) -> (usize, Vec<u8>) {
    // Promise: the first field is a valid index into the second field.
    // (The compiler has no idea we made this promise.)
    (0, bytes.to_vec())
}
```

Nothing stops a tired refactoring from returning `(999, vec![10, 20])`. In an ordinary tuple `(A, B)`, the two compartments have a solid wall between them. The type `B` in slot `.1` is fixed up front; it cannot mention the actual value sitting in slot `.0`.

In Chapter 3, we let a function's return type mention its input value, and got dependent functions (`Π`). Now do the exact same thing to tuples. Let the type of the second field mention the value of the first field, and you get a **dependent pair** — also called a **Sigma type**.

<figure class="illustration">
  <img src="images/ch04-tuple-vs-sigma.svg" alt="Comparison showing an ordinary tuple (usize, Vec of u8) where an out-of-bounds index 999 compiles cleanly next to a two-element vector, versus a dependent Sigma pair where slot .0 feeds n = 3 directly into the type [u8; 3] of slot .1.">
  <figcaption>An ordinary tuple walls its fields apart; a dependent pair lets slot .0's value name the type of slot .1.</figcaption>
</figure>

In Apollo, you write a dependent pair type like this:

```apollo
Sigma(1 x: A, B)
```

Read that the same way you read a `fn` parameter list:

- `1` is the multiplicity of the first component (`0` for erased, `1` for linear, `ω` for unrestricted).
- `x: A` gives the first component a name (`x`) and a type (`A`).
- `B` is the type of the second component, and `x` is in scope inside `B`.

When `B` never mentions `x`, you have an ordinary non-dependent pair — `Sigma(1 _: A, B)` is Apollo's spelling of Rust's `(A, B)`. You build a pair with `(a, b)`, and pull its halves out with `p.0` and `p.1`, just like in Rust.

## Why They Are Called Sigma Types (and "There Exists")

In textbooks, dependent pairs wear a giant capital sigma:

```text
Σ(x : A). B(x)
```

Just like `Π` in Chapter 3, the Greek letter is an arithmetic joke hiding in plain sight.

Suppose `x` is a `bool`, `B(false)` has 2 inhabitants (`a` and `b`), and `B(true)` has 3 inhabitants (`1`, `2`, and `3`). How many distinct pairs `(x, y)` can you build?

- If you pick `false` for slot `.0`, you get 2 possible pairs: `(false, a)` and `(false, b)`.
- If you pick `true` for slot `.0`, you get 3 possible pairs: `(true, 1)`, `(true, 2)`, and `(true, 3)`.

You do not multiply `2 * 3` (that was for functions, where you had to supply an answer for *both* `false` and `true`). A single pair picks *one* value of `x` and one partner for it, so the counts *add*: `2 + 3 = 5`. A big indexed sum is capital sigma (`Σ`).

<figure class="illustration">
  <img src="images/ch04-why-sigma.svg" alt="Counting diagram showing a Sigma type over bool adding 2 pairs for false and 3 pairs for true to get 5 total pairs, next to a Rust enum whose discriminant tag selects its payload type.">
  <figcaption>A dependent pair is an indexed sum of types — which means Rust's tagged enums were tiny finite Sigma types all along.</figcaption>
</figure>

Look at the right side of that figure. Every time you define a Rust `enum` with payloads:

```rust
enum Packet {
    Ack(u8),
    Data(u16),
}
```

you are building a finite Sigma type! The hidden discriminant tag is slot `.0`, and the payload is slot `.1` whose type (`u8` or `u16`) depends on the tag. Dependent type theory simply lets slot `.0` be *any* type — a `Nat`, a `Bool`, a `Type 0`, a sorted list — instead of restricting it to a hard-coded list of variant names.

Now flip over to logic via Curry-Howard.

- A dependent function `(x: A) -> P(x)` proves **"for all `x` of type `A`, `P(x)` holds"** (`∀`).
- A dependent pair `Sigma(x: A, P(x))` proves **"there exists an `x` of type `A` such that `P(x)` holds"** (`∃`).

Notice how honest constructive logic forces you to be. You cannot prove "there exists an even prime" by waving your arms and citing a philosophical argument that non-existence would be awkward. To hand back a value of `Sigma(x: Nat, EvenPrime(x))`, you have to put the concrete witness `2` into slot `.0` and a proof that `2` is even and prime into slot `.1`.

## Refinement Types: Shipping a Value With Its Receipt

Rust programmers already rely on a close cousin of Sigma types: the **newtype pattern**.

```rust
pub struct NonZeroPort(u16);

impl NonZeroPort {
    pub fn new(port: u16) -> Option<Self> {
        if port == 0 { None } else { Some(Self(port)) }
    }
}
```

The whole point of `NonZeroPort` is to validate a fact once at the door, staple a mental sticky note to the `u16`, and never re-check `port != 0` inside the rest of your program. The catch in Rust is that the compiler never reads your sticky note. It trusts `NonZeroPort` solely because the inner field is private and you promise you did not slip a `NonZeroPort(0)` past code review inside the same module.

In Apollo, you staple the actual proof to the value using a Sigma type. That pattern is called a **refinement type**: a value paired with a proof about that exact value.

Here is a real example you can check and compile in Apollo right now. Start with natural-number addition and the proof that adding `zero` on the right leaves `n` unchanged (we will unpack `match` motives and `Path` proofs properly in Chapter 7; for now, read `Path(_ => Nat, lhs, rhs)` as "`lhs` equals `rhs`"):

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

Look closely at the return type of `verified_add_zero`:

```apollo
Sigma(1 y: Nat, Path(_ => Nat, add(n, zero), y))
```

It hands back a runtime `Nat` named `y` in slot `.0`, and right beside it in slot `.1` sits a machine-checked receipt proving `add(n, zero) == y`.

And look at the multiplicity on `n` (`1 n: Nat`)! You might wonder how `verified_add_zero` can mention `n` twice — once in slot `.0` and once inside `add_zero_right(n)` — without breaking linearity. Because slot `.1` has type `Path(...)`, the kernel checks it at multiplicity `0`. Mentioning `n` inside a proof costs zero runtime uses, so `1 + 0 = 1`, and linearity is satisfied!

<figure class="illustration">
  <img src="images/ch04-refinement-pack.svg" alt="Three-stage pipeline showing a refinement pair (n, proof) inside Apollo, verified by apollo check in the kernel, and stripped down to a bare u128 in Rust output with 0 bytes of proof overhead.">
  <figcaption>The proof receipt rides alongside the value through apollo check, then gets torn off cleanly before Rust codegen.</figcaption>
</figure>

## Watch the Proof Half Vanish at Extraction

If shipping a proof next to every value doubled your struct sizes at runtime, systems programmers would close this book and walk away. Nobody wants a 16-byte proof object wedged into a hot loop next to every `u128`.

Watch what happens when you hand `Sigma` pairs to `apollo build`. Look at these declarations from `examples/extractable.ap` in the Apollo repository:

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

Run `apollo build` on those five functions, and here is the exact Rust it produces:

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

Look at all three shapes side by side:

1. In `dup`, both halves of `Sigma(1 _: A, A)` are runtime data, so it lowers to an ordinary Rust tuple `(A, A)`.
2. In `refine` and `unrefine`, the second half is a `Path` proof, so `apollo-codegen` erases slot `.1` completely. The return type collapses from `Sigma(1 y: A, Path(...))` to bare `A`, `(x, <i> x)` becomes `x`, and `p.0` becomes `p`.
3. In `erased_first` and `project_erased_first`, the first half is marked `0`, so `apollo-codegen` erases slot `.0` completely. The return type collapses to bare `A`, and `p.1` becomes `p`.

<figure class="illustration">
  <img src="images/ch04-sigma-erasure.svg" alt="Mapping table of three Sigma shapes: Sigma(1 _: A, B) extracts to (A, B); Sigma(1 y: A, Path(...)) erases the second field and extracts to A; Sigma(0 _: Path(...), A) erases the first field and extracts to A.">
  <figcaption>Apollo keeps runtime tuples as Rust tuples and collapses refinement pairs down to the bare underlying type.</figcaption>
</figure>

There is one guardrail that makes this erasure safe: if a Sigma pair marks its first field as `0` — `Sigma(0 x: A, B)` — Apollo forbids you from projecting `p.0` into runtime code. You may mention `p.0` inside types and proofs (at multiplicity `0`), where it vanishes anyway, but trying to return `p.0` from a runtime `fn` fails typechecking with an erased-projection error. Once `apollo build` runs, that field is not there anymore, so the kernel makes sure your program never asks for it.

## What to Keep in Your Pocket

- A **dependent pair** `Sigma(x: A, B)` is a two-field struct where the type of slot `.1` can depend on the value in slot `.0`.
- Counting its inhabitants adds the branch sizes together (`Σ`), just like a Rust `enum` whose discriminant picks a payload type; in logic, it is the constructive existential quantifier **"there exists"** (`∃`).
- Pairing a runtime value with a proof (`Sigma(1 y: A, Path(...))` or `Sigma(0 _: Proof, A)`) gives you machine-checked **refinement types** that erase down to bare `A` with zero bytes of runtime overhead in extracted Rust.

We have now used `Type 0` in two chapters without explaining why there is a `0` sitting next to the word `Type`. It is not decoration. In Chapter 5, we will see the famous paradox that explodes if `Type` has type `Type`, and how Apollo's universe hierarchy keeps the logic completely sound.
