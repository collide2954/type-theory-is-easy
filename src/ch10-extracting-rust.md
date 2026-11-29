# From Apollo Proofs to Sound Rust

There's an old joke about formal verification: "My program is provably correct. It also runs forty times slower than Python, needs a 90 MB runtime, and generates code that looks like a fax machine sneezed."

You don't want that. You write Rust because you care about memory layout, zero-cost abstractions, `#![no_std]` targets, and code a person can read at 2 a.m. during an incident. A prover that hands back unreadable output, or drags in a garbage collector, stays on the shelf.

So this last chapter goes through what `apollo build` actually produces, why each piece of Rust looks the way it does, and how to put the output into a real Cargo project.

## The Pipeline

Whenever you run `apollo build`, in a terminal or in the [browser playground](https://collide2954.github.io/apollo/#playground), your code goes through four stages:

<figure class="illustration">
  <img src="images/ch10-compiler-pipeline.svg" alt="Sketch: four boxes in a row joined by arrows, labelled syntax + elab, kernel (shaded), codegen and rustc, with .ap above the first and .rs, -D warnings above the last, and a note under the kernel: the part you trust, nothing unchecked gets past here.">
  <figcaption>Four stops from source to Rust. The shaded one is the only part you have to trust.</figcaption>
</figure>

1. **`apollo-syntax` and `apollo-elab`** turn source text into core terms. They resolve names, fill in constructor type parameters and `match` motives, and run tactics such as `auto`.
2. **`apollo-kernel`** checks the core terms again, from scratch. It has no crates.io dependencies and is `#![forbid(unsafe_code)]`. A missing base case, a linear variable dropped on one branch, a universe violation, an `hcom` corner that doesn't meet, a broken V-type equivalence, or a HIT `match` that isn't symmetric all stop here. Nothing unchecked reaches code generation.
3. **`apollo-codegen`** walks the checked declarations, erases every proof term, normalizes any cubical operations that touch runtime values, works out ownership (move or `Clone`), adds a `Box` only where a runtime type actually recurses, and prints the Rust source.
4. **`rustc -D warnings`** compiles the resulting `#![no_std]`, `#![forbid(unsafe_code)]` module as part of your crate.

The trusted part is small. If `apollo-elab` has a bug, or `auto` builds a bad proof, the kernel rejects the result before any Rust is written.

## What Stays and What Goes

Quantitative Type Theory (Chapter 6) is what keeps extraction simple. Every binder says how often it's used (`0`, `1`, or `ω`), so `apollo-codegen` never has to *guess* whether something is runtime data or a compile-time proof.

<figure class="illustration">
  <img src="images/ch10-erasure-map.svg" alt="Sketch: two hand-written lists. Under vanishes, struck out in red: theorem ..., 0 A: Type 0, 0 ok: Path(..), coe, hcom, V, and Loop(&lt;i&gt;), Swap(..). Under stays, with arrows: fn to pub fn, Bool, Nat to bool, u128, enum, struct to pub enum, pub struct, 1 f to impl FnOnce, ω f to impl Fn.">
  <figcaption>The left column only exists for the checker. The right column is your program.</figcaption>
</figure>

Every `theorem` goes. Every `0` parameter drops out of the function signature. Every `0` field drops out of the struct or enum layout. `Path`, `V`, `vin`, `vproj`, `coe`, `hcom`, and HIT path constructors all go once they've been normalized and checked.

What's left is the part that computes:

- `fn` declarations become `pub fn` items.
- `Unit`, `Void`, `Bool`, and `Nat` become `()`, `core::convert::Infallible`, `bool`, and `u128`. Recursion on `Nat` turns into a plain `for _ in 0..n` loop, so large numbers don't eat the stack.
- Your `enum` and `struct` declarations become `pub enum` and `pub struct` with only their runtime fields.
- Function parameters marked `1`, `(1 _: A) -> B`, become `impl FnOnce(A) -> B`; ones marked `ω` become `impl Fn(A) -> B`.

## A Real Extraction

Here's a slightly bigger module, `examples/data.ap`, with a generic `Option`, a `struct` that carries an erased proof field (`VerifiedNat`), a recursive `List`, and a few functions:

```apollo
enum Option(0 A: Type 0) {
    None,
    Some(1 val: A),
}

struct VerifiedNat {
    1 val: Nat,
    0 ok: Path(_ => Nat, val, val),
}

enum List(0 A: Type 0) {
    Nil,
    Cons(1 head: A, 1 tail: List(A)),
}

fn mk_verified(1 n: Nat) -> VerifiedNat {
    VerifiedNat { val: n, ok: <i> n }
}

fn unwrap_or(0 A: Type 0, 1 o: Option(A), ω d: A) -> A {
    match o {
        Option::None => d,
        Option::Some(v) => v,
    }
}

fn append(0 A: Type 0, 1 xs: List(A), ω ys: List(A)) -> List(A) {
    match xs {
        List::Nil => ys,
        List::Cons(h, _, ih) => List::Cons(h, ih),
    }
}
```

Run `apollo build examples/data.ap`, or pick **Custom ADTs, Proof Fields, and List** in the [playground](https://collide2954.github.io/apollo/?example=adts#playground), and you get:

```rust
#![no_std]
#![forbid(unsafe_code)]

extern crate alloc;
use alloc::boxed::Box;

#[derive(Clone)]
pub enum Option<A> {
    None,
    Some(A),
}

#[derive(Clone)]
pub struct VerifiedNat {
    pub val: u128,
}

#[derive(Clone)]
pub enum List<A> {
    Nil,
    Cons(A, Box<List<A>>),
}

pub fn unwrap_or<A>(o: Option<A>, d: A) -> A {
    match o {
        Option::None => d,
        Option::Some(v2) => v2,
    }
}

pub fn mk_verified(n: u128) -> VerifiedNat {
    VerifiedNat { val: n }
}

pub fn append<A>(xs: List<A>, ys: List<A>) -> List<A> {
    fn __apollo_rec_0<A>(scrut: List<A>, ys: List<A>) -> List<A> {
        match scrut {
            List::Nil => ys,
            List::Cons(v2, v3) => {
                let v4: List<A> = __apollo_rec_0(*v3, ys);
                List::Cons(v2, Box::new(v4))
            },
        }
    }
    __apollo_rec_0(xs, ys)
}
```

Three details in there are easy to miss:

<figure class="illustration">
  <img src="images/ch10-ownership-clone-box.svg" alt="Sketch: three numbered notes. 1: VerifiedNat { val, ok } with ok struck out, arrowed to VerifiedNat { val: u128 }. 2: None => d, Some(v) => v with the note d used at most once on any path: no Clone bound, just a move. 3: Cons(A, Box&lt;List&lt;A&gt;&gt;) with the Box circled and the note recursive runtime field, so: extern crate alloc.">
  <figcaption>Three things codegen works out for you: dropping proof fields, avoiding Clone, and boxing only real recursion.</figcaption>
</figure>

1. **`VerifiedNat` has only `pub val: u128`.** The `0 ok` proof field is gone. You still had to prove `ok` to build a `VerifiedNat`, but in memory it's one `u128`.
2. **Neither `unwrap_or` nor `append` has an `A: Clone` bound.** `d` and `ys` are `ω` in Apollo, but codegen counts actual uses, and neither is used more than once on any one path, so Rust just moves them. That means both functions work on types that aren't `Clone`. Only when something really is used twice on the same path, as in `dup(0 A: Type 0, ω x: A) -> Sigma(1 _: A, A) { (x, x) }`, does Apollo add `A: Clone` and emit `(x.clone(), x)`, still moving on the last use.
3. **`extern crate alloc` only appears when it's needed.** `List::Cons` has a recursive runtime field, so the tail is boxed and the module pulls in `alloc`. A module with no recursive runtime types, like `examples/arithmetic.ap`, `examples/univalence.ap`, or `examples/hits.ap`, never mentions `alloc`, so it runs on microcontrollers with no heap.

## Using the Output in a Cargo Project

The output has no runtime dependencies, so getting it into a normal Rust project takes three steps:

<figure class="illustration">
  <img src="images/ch10-cargo-integration.svg" alt="Sketch: specs/hits.ap with an arrow labelled apollo build into a box my-verified-core/src/lib.rs, noted no_std, no unsafe, left as generated; a path dependency arrow down to a box app/src/main.rs containing sum_upair(swapped_pair(3, 4)), noted == 7.">
  <figcaption>Keep the generated code in its own small crate, untouched, and depend on it by path.</figcaption>
</figure>

1. Keep your `.ap` specifications in a `specs/` directory next to your code.
2. Check them and write the output into a small crate of its own:

   ```bash
   apollo check specs/hits.ap
   apollo build specs/hits.ap > my-verified-core/src/lib.rs
   ```

   A separate crate is the tidiest setup, because the file starts with `#![no_std]` and `#![forbid(unsafe_code)]` and those are crate-level attributes. In its own crate you can leave the file exactly as generated. (If you'd rather have it as a module, `mod verified;`, inside an existing `std` crate, you'll need to delete the `#![no_std]` line.) Your main crate then depends on it with `my-verified-core = { path = "../my-verified-core" }`.
3. Call the functions like any other Rust:

   ```rust
   use my_verified_core::{UPair, sum_upair, swapped_pair};

   fn main() {
       let p = swapped_pair(3, 4);
       assert_eq!(sum_upair(p), 7);
   }
   ```

If you later edit `specs/hits.ap` and break a proof, an ownership rule, or a quotient's invariant, `apollo build` fails and `my-verified-core/src/lib.rs` is never overwritten with code that hasn't been checked.

## Where to Go From Here

You started Chapter 1 knowing how to argue with the borrow checker. By now you can read and write:

- propositions as types (`Void`, `Unit`, `Sigma`, `Pi`), and why a total function is a constructive proof;
- dependent functions and pairs (`(1 x: A) -> B(x)` and `Sigma(1 x: A, B(x))`), for keeping data and its invariants together;
- universe levels (`Type 0 : Type 1 : Type 2 ...`), which stop self-reference from smuggling in a contradiction;
- multiplicities (`0`, `1`, `ω`), so proofs cost nothing at runtime and resources are used exactly as declared;
- cubical paths, Kan filling, and univalence (`Path`, `coe`, `hcom`, `V`, `vin`, `vproj`, `ua`), so equivalent types really are interchangeable and the result still computes;
- Higher Inductive Types (`S1`, `UPair`, `Trunc`), so a quotient's invariant is enforced by the checker and the runtime type is a plain Rust enum.

That's the core of the language. The next four chapters are about using it day to day: types that remember their shape (Chapter 11), patterns that look inside more than one level (Chapter 12), letting `auto` take the dull proofs (Chapter 13), and writing programs and proofs one hole at a time (Chapter 14).

Type theory isn't a wall of Greek letters reserved for people with chalk on their sleeves. It's the instinct you already use when you design a Rust type so that bad states can't be represented, followed all the way through.

Open the [playground](https://collide2954.github.io/apollo/#playground), pick a preset, break a proof on purpose, fix it, click **Build Rust**, and see what you can prove next.

## Exercises

1. Build `examples/data.ap` and find `mk_verified`. Where did the field `ok` go, and why is that safe?

   <details>
   <summary>Solution</summary>

   The extracted `VerifiedNat` has only `val`. The field `ok` has multiplicity `0`, so it is a proof, and Chapter 6 showed that nothing at runtime can depend on a `0` value. Deleting it can't change what the program does.

   </details>

2. Which Apollo multiplicity becomes a `Clone` bound in Rust, and when?

   <details>
   <summary>Solution</summary>

   `ω`, but only when the value is actually used more than once on some path. An `ω` parameter that is used once, or dropped, gets no `Clone` bound.

   </details>
