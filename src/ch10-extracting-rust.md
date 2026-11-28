# From Apollo Proofs to Sound Rust

There is an old joke about formal verification: "My program is provably correct — and it only runs forty times slower than Python, needs a 90 MB runtime, and outputs code that looks like a fax machine sneezed."

You do not want that. You write Rust because you care about memory layout, zero-cost abstractions, `#![no_std]` targets, and code a human can read during a 2 a.m. incident. If a theorem prover hands you unreadable garbage or drags in a garbage collector, you will leave it on the shelf.

So in this final chapter, let's walk end-to-end through what `apollo build` actually produces, *why* every Rust construct looks the way it does, and how to drop verified Apollo modules straight into a real Cargo crate.

---

## The pipeline, start to finish

Every time you run `apollo build` (in your terminal or in the [browser playground](https://collide2954.github.io/apollo/#playground)), your code walks through four strict stages:

![The Apollo compilation pipeline from verified proofs to no_std Rust](images/ch10-compiler-pipeline.svg)

1. **`apollo-syntax` and `apollo-elab`** turn surface syntax into core terms, resolving names, type parameters on constructors, and `match` motives.
2. **`apollo-kernel`** independently re-checks the elaborated core terms from scratch. It has **zero external crates.io dependencies** and **`#![forbid(unsafe_code)]`**. If your proof has a missing base case, a linear variable dropped on one branch, a universe violation, an inconsistent `hcom` corner, a broken V-type equivalence, or an asymmetric HIT `match`, the kernel rejects it here. Nothing unverified ever reaches code generation.
3. **`apollo-codegen`** walks the kernel-checked declarations, erases every proof term, normalizes any cubical reductions that touch runtime values, infers Rust ownership (`Move` vs. `Clone`), inserts `Box` only where a runtime data type actually recurses, and formats clean Rust source.
4. **`rustc -D warnings`** compiles the emitted `#![no_std]` `#![forbid(unsafe_code)]` module straight into your crate.

Notice how tiny the trusted computing base is. Even if `apollo-elab` had a bug, `apollo-kernel` catches it before a single line of Rust is emitted.

---

## The erasure map: what stays and what vanishes

Quantitative Type Theory (Chapter 6) is what makes extraction feel like magic instead of a chore. Because every binder carries an explicit multiplicity (`0`, `1`, or `ω`), `apollo-codegen` never has to *guess* whether an argument is a runtime value or a compile-time proof.

![What survives into Rust versus what vanishes during proof erasure](images/ch10-erasure-map.svg)

Every `theorem` vanishes completely. Every `0`-multiplicity parameter vanishes from the Rust function signature. Every `0`-multiplicity struct or enum field vanishes from the Rust type layout. Every `Path`, `V`, `vin`, `vproj`, `coe`, `hcom`, and HIT path constructor vanishes after normalization and coherence checking.

What survives into Rust is purely the computational skeleton:
- `fn` declarations become `pub fn` items.
- `Unit`, `Void`, `Bool`, and `Nat` map to `()`, `core::convert::Infallible`, `bool`, and `u128` (with `Nat` recursion lowered into flat `for _ in 0..n` loops so large numbers never blow the call stack!).
- User-defined `enum` and `struct` declarations become `pub enum` and `pub struct` items containing only their surviving runtime fields.
- Linear function parameters `(1 _: A) -> B` become `impl FnOnce(A) -> B`, while unrestricted function parameters `(ω _: A) -> B` become `impl Fn(A) -> B`.

---

## Walking through a real extraction

Let's look at a non-trivial Apollo module — `examples/data.ap` — combining a generic `Option`, a `struct` with an erased proof field (`VerifiedNat`), a generic `Point`, a recursive `List`, and a doubly-recursive `Tree`.

Here are the Apollo definitions:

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

Run `apollo build examples/data.ap` (or select **Custom ADTs, Proof Fields, and List** in the [Apollo Playground](https://collide2954.github.io/apollo/?example=adts#playground)), and look at the exact Rust that comes out:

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

Look closely at three details in that output — they are easy to miss and worth appreciating:

![How Apollo derives Rust moves, Clone bounds, and conditional Box allocation](images/ch10-ownership-clone-box.svg)

1. **`VerifiedNat` has only `pub val: u128`.** The `0 ok: Path(_ => Nat, val, val)` proof field is completely gone at runtime. At compile time, you still had to prove `ok` to construct a `VerifiedNat`. In memory, it is a single `u128`.
2. **Neither `unwrap_or` nor `append` adds `A: Clone`!** Even though `d` and `ys` have multiplicity `ω` in Apollo, `apollo-codegen`'s ownership pass counts actual runtime uses. Neither `d` nor `ys` is duplicated along any single execution path, so Rust moves them directly — meaning `unwrap_or` and `append` work on non-`Clone` types! Only when a variable is genuinely used more than once on the same path (like `dup(0 A: Type 0, ω x: A) -> Sigma(1 _: A, A) { (x, x) }`) does Apollo add `A: Clone` and emit `(x.clone(), x)` (still moving the final use!).
3. **`extern crate alloc` is conditional.** Here `List::Cons` has a recursive runtime field, so Apollo emits `extern crate alloc;` and wraps the tail in `alloc::boxed::Box<List<A>>`. If your module has no recursive runtime data types — like `examples/arithmetic.ap`, `examples/univalence.ap`, or `examples/hits.ap` — Apollo omits `extern crate alloc;` entirely, so your code runs on bare-metal microcontrollers with no heap allocator at all.

---

## Using Apollo output in a real Cargo project

Integrating verified Apollo code into a normal Rust project takes three lines and zero runtime dependencies:

![Integrating an Apollo-extracted Rust module into a standard Cargo project](images/ch10-cargo-integration.svg)

1. Keep your `.ap` specification files in a `specs/` directory alongside your Rust crate.
2. Extract them with the CLI (or grab the output from the browser playground):

   ```bash
   apollo check specs/hits.ap
   apollo build specs/hits.ap > src/verified.rs
   ```

   Because `src/verified.rs` starts with `#![no_std]` and `#![forbid(unsafe_code)]`, when you embed it as a submodule inside a `std` crate (`mod verified;`), simply strip the crate-level `#![no_std]` header (or put it in its own workspace crate `my-verified-core/src/lib.rs` untouched!). Putting it in a tiny dedicated workspace crate is the cleanest setup of all: it preserves `#![no_std]` and `#![forbid(unsafe_code)]` verbatim, and your main crate just depends on it with `my-verified-core = { path = "../my-verified-core" }`.
3. Call the extracted functions like ordinary idiomatic Rust:

   ```rust
   use my_verified_core::{UPair, sum_upair, swapped_pair};

   fn main() {
       let p = swapped_pair(3, 4);
       assert_eq!(sum_upair(p), 7);
   }
   ```

And if you ever edit `specs/hits.ap` and accidentally break a proof, an ownership rule, or a quotient invariant, `apollo build` fails before `src/lib.rs` is even updated.

---

## Where to go from here

You started this book in Chapter 1 knowing how to argue with Rust's borrow checker. Look at what you can read and write now:

- **Propositions as types** (`Void`, `Unit`, `Sigma`, `Pi`) and why every total function is a constructive proof.
- **Dependent functions and dependent pairs** (`(1 x: A) -> B(x)` and `Sigma(1 x: A, B(x))`) for packing data together with machine-checked invariants.
- **Stratified universes** (`Type 0 : Type 1 : Type 2 ...`) so self-reference can never sneak a contradiction into the logic.
- **Quantitative multiplicities** (`0`, `1`, `ω`) so proofs erase to zero bytes while resources obey linear ownership.
- **Cartesian cubical paths, Kan filling, and Computational Univalence** (`Path`, `coe`, `hcom`, `V`, `vin`, `vproj`, `ua`) so equivalent types are genuinely interchangeable and compute at compile time.
- **Higher Inductive Types** (`S1`, `UPair`, `Trunc`) so quotient invariants are enforced by the typechecker and erased to plain Rust enums at runtime.

Type theory is not a wall of Greek letters reserved for people with chalk dust on their elbows. It is the same instinct you already use every time you design a Rust type to make invalid states unrepresentable — just carried all the way to its logical conclusion.

Open the [Apollo Playground](https://collide2954.github.io/apollo/#playground), pick a preset, break a proof on purpose, fix it, click **Build Rust**, and see what you can prove next.
