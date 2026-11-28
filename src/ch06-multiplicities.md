# Counting Uses: Zero, One, and Many

If you have written any serious Rust, you already carry a usage counter inside your head. Every time you pass a `String` or a `Vec<T>` into a function, a quiet little voice asks: *wait, did I already move that?* If you want to use it twice, you reach for `.clone()` or `&x`. If you never use it at all, Rust quietly calls `Drop` at the closing brace.

Meanwhile, over in the theorem-prover world, people have fought a completely different-looking headache for forty years: **proof erasure**. If your `sort` function carries a giant induction proof proving that the output is sorted and a permutation of the input, you do not want your CPU allocating proof trees at 3 GHz just to sort a slice of integers.

Quantitative Type Theory (QTT) — invented by Bob Atkey and Conor McBride — is the delightful realization that Rust's ownership problem and theorem proving's erasure problem are the **same problem**. Both are just asking one question about every variable in your program:

*How many times does the compiled machine code touch this binder?*

## The Three-Number Algebra: `0`, `1`, and `ω`

Apollo answers that question with a tiny three-element algebra called a **rig** (a ring without subtraction, because you cannot un-use a value):

- **`0` (Erased)** — touched zero times at runtime. Exists only for type checking and proofs, then vanishes completely before Rust ever sees the file.
- **`1` (Linear)** — touched *exactly once* at runtime. Cannot be duplicated, and cannot be silently dropped.
- **`ω` (Many / Unrestricted)** — touched zero, one, or as many times as you like.

Inside Apollo's kernel (`apollo-kernel::multiplicity`), every binder carries one of these three tags, and every expression reports back a vector of how many times it used each variable in scope.

<figure class="illustration">
  <img src="images/ch06-qtt-semiring.svg" alt="The three-element QTT semiring: 0 (Erased), 1 (Linear), and omega (Many), with addition table, multiplication table, and the sub-usage partial order showing 0 and 1 below omega but incomparable with each other.">
  <figcaption>The entire accounting engine behind both proof erasure and ownership checking fits on one index card.</figcaption>
</figure>

Look closely at two cells in those tables, because they do almost all the heavy lifting:

1. **`1 + 1 = ω`**: use a variable twice, and its usage jumps straight from `1` to `ω`. If the parameter was declared `1 x: A`, Apollo rejects the function on the spot.
2. **`0 × anything = 0`**: anything inside a `0`-annotated position multiplies every usage inside it by zero. Mentioning a runtime `Nat` inside a `Path` proof costs **zero** runtime uses.

And notice the partial order on the right (`fits_in`): both `0` and `1` fit inside `ω` (an unrestricted parameter can safely be dropped or used once), **but `0` does not fit inside `1`, and `1` does not fit inside `0`**. That single asymmetry is what separates linear ownership from Rust's affine moves.

## Linear `1` vs. Rust's Affine Moves

Rust's move semantics are **affine** — "at most once." You can move a `String` once, or you can ignore it and let `Drop` clean it up.

Apollo's `1` is **strictly linear** — "exactly once." Watch what happens if you try to duplicate a `1` parameter:

```apollo
fn bad_dup(0 A: Type 0, 1 x: A) -> Sigma(1 _: A, A) {
    (x, x)
}
```

You can [try this exact snippet live in the Apollo Playground](https://collide2954.github.io/apollo/?example=linearError#playground). Apollo refuses with:

```text
error: in 'bad_dup': binder used with multiplicity ω, expected 1
```

Now try the opposite — ignoring a `1` parameter and returning something else:

```apollo
fn bad_drop(0 A: Type 0, 0 B: Type 0, 1 x: A, 1 y: B) -> A {
    x
}
```

Rust would shrug and drop `y` on the floor. Apollo refuses:

```text
error: in 'bad_drop': binder used with multiplicity 0, expected 1
```

If you *want* a function to drop `y` or duplicate `x`, you say so right in the signature with `ω` (or `omega` if you prefer pure ASCII):

```apollo
fn id(0 A: Type 0, 1 x: A) -> A {
    x
}

fn const_fn(0 A: Type 0, 0 B: Type 0, 1 x: A, ω y: B) -> A {
    x
}

fn dup(0 A: Type 0, ω x: A) -> Sigma(1 _: A, A) {
    (x, x)
}
```

[Open this example in the Apollo Playground](https://collide2954.github.io/apollo/?example=identity#playground) and watch what `apollo build` emits:

```rust
#![no_std]
#![forbid(unsafe_code)]

pub fn id<A>(x: A) -> A {
    x
}

pub fn const_fn<A, B>(x: A, _y: B) -> A {
    x
}

pub fn dup<A: Clone>(x: A) -> (A, A) {
    (x.clone(), x)
}
```

Look at all three signatures side by side:

- `id` takes `1 x: A` and moves it straight out — zero bounds, zero clones.
- `const_fn` takes `ω y: B` and never uses it, so Apollo prefixes `_y` to silence unused-variable warnings and does **not** add `B: Clone` because `y` was never duplicated.
- `dup` takes `ω x: A` and uses it twice, so Apollo infers `A: Clone`, clones on the first use (`x.clone()`), and **moves** on the last use (`x`) instead of wasting a second clone.

<figure class="illustration">
  <img src="images/ch06-affine-vs-linear.svg" alt="Three-column comparison: Rust affine moves allow 0 or 1 uses; Apollo linear 1 requires exactly 1 use and rejects both 0 and 2; Apollo omega allows 0, 1, or more uses and emits Clone with last-use move only when actually duplicated.">
  <figcaption>Strict linearity catches accidental drops at type-check time and maps to zero-clone moves in Rust.</figcaption>
</figure>

## Zero (`0`): The One-Way Firewall

In Chapter 4 we packed a `Nat` together with a proof `0 ok: Path(_ => Nat, val, val)` and watched the proof disappear during extraction. QTT explains *why* that erasure is always mathematically safe.

Whenever Apollo checks a type expression, a `theorem` body, or a `0`-annotated function argument, it flips its checker into **erased mode** (`mode = 0`). Because `0 × 1 = 0` and `0 × ω = 0`, any runtime variable you mention while writing a proof costs zero runtime uses.

Take our `VerifiedNat` constructor from Chapter 5:

```apollo
struct VerifiedNat {
    1 val: Nat,
    0 ok: Path(_ => Nat, val, val),
}

fn mk_verified(1 n: Nat) -> VerifiedNat {
    VerifiedNat { val: n, ok: <i> n }
}
```

Notice `n` appears **twice** in `mk_verified`: once in `val: n` (multiplicity `1`, so usage `1 × 1 = 1`), and once in `ok: <i> n` (multiplicity `0`, so usage `0 × 1 = 0`). Add them up: `1 + 0 = 1`. Linear `n` is completely happy!

Now try sneaking a `0`-multiplicity parameter *out* into a runtime return value:

```apollo
fn leak_erased(0 A: Type 0, 0 x: A) -> A {
    x
}
```

Here `x` is used in runtime mode (`1`), so its usage is `1`, while its declaration promised `0`. Because `1 ≰ 0`, Apollo slams the firewall shut:

```text
error: in 'leak_erased': binder used with multiplicity 1, expected 0
```

<figure class="illustration">
  <img src="images/ch06-erasure-firewall.svg" alt="One-way firewall diagram: runtime bindings (1 and omega) can be referenced freely inside erased 0-multiplicity types and proofs because 0 times 1 equals 0, while erased 0-multiplicity values are blocked from returning to runtime with used 1 expected 0.">
  <figcaption>Runtime values can be talked about in proofs for free; erased proofs can never escape into runtime code.</figcaption>
</figure>

Because the firewall is enforced by the kernel on every single term, `apollo-codegen` never has to guess what is safe to delete. Anything with multiplicity `0` — type parameters, `theorem` declarations, proof fields in structs and enums — is provably unreachable from any runtime computation. Deleting it cannot change program behavior.

## Branches, Loops, and Recursion

Straight-line code just adds usages (`+`). Control flow is slightly sneakier, and QTT handles both cases with two clean rules.

First, **non-recursive `match` expressions** (`Bool`, `Option`, `Point`). At runtime, only *one* branch executes. If you use a linear variable `x` once in the `true` arm and once in the `false` arm, how many times did you use `x`? Once, not twice! So across branches, Apollo does not add — it takes the **least upper bound (`⊔`)**:

- `1 ⊔ 1 = 1` (used once in every arm — still strictly linear!)
- `0 ⊔ 0 = 0` (unused in every arm)
- `1 ⊔ 0 = ω` (used in one arm and dropped in the other — requires `ω`!)

That is why `unwrap_or` declares `ω d: A`:

```apollo
fn unwrap_or(0 A: Type 0, 1 o: Option(A), ω d: A) -> A {
    match o {
        Option::None => d,
        Option::Some(v) => v,
    }
}
```

In `Option::None`, `d` is used `1` time; in `Option::Some(v)`, `d` is used `0` times. Their join is `1 ⊔ 0 = ω`, which fits inside `ω d: A`. And because `d` is never used more than once in any single execution path, Apollo extracts `unwrap_or<A>(o: Option<A>, d: A) -> A` with **zero `Clone` bound**!

Second, **recursive matches** (`Nat`, `List`, `Tree`). A recursive branch (`succ(_, ih)` or `List::Cons(h, t, ih)`) might execute zero times, once, or ten million times depending on the input. Any outer variable captured inside a recursive arm therefore gets **scaled by `ω`**.

Watch that happen in `list_fill`, which replaces every element of a list with a value `v`:

```apollo
enum List(0 A: Type 0) {
    Nil,
    Cons(ω head: A, 1 tail: List(A)),
}

fn list_fill(0 A: Type 0, 1 xs: List(A), ω v: A) -> List(A) {
    match xs {
        List::Nil => List::Nil,
        List::Cons(_, _, ih) => List::Cons(v, ih),
    }
}
```

Inside `List::Cons`, `v` is captured from outside the recursion, so Apollo scales `v`'s usage by `ω` (requiring `ω v: A`). When `apollo build` extracts `list_fill` to Rust, it automatically passes `v: &A` to the local recursive helper, adds `A: Clone`, and emits `v.clone()` inside `List::Cons`. Meanwhile `append` only uses `ys` in the non-recursive `List::Nil` base case, so `append` moves `ys` by value with **no `Clone` bound at all**! You can inspect both side by side in the [Apollo Playground's ADT example](https://collide2954.github.io/apollo/?example=adts#playground).

<figure class="illustration">
  <img src="images/ch06-branch-and-loop-usage.svg" alt="Left panel shows non-recursive match joining branch usages: 1 join 1 equals 1 (valid linear) while 1 join 0 equals omega (requires omega). Right panel shows recursive List::Cons scaling outer capture v by omega and extracting list_fill with A: Clone and v.clone() in Rust.">
  <figcaption>Branches take least upper bounds; recursive arms scale outer captures by ω, telling the Rust extractor exactly when Clone is actually needed.</figcaption>
</figure>

There is one last neat rule for recursive matches: inside `List::Cons(h, t, ih)`, the tail `t` and its induction hypothesis `ih` **share** the multiplicity budget of the `tail` field (`used(t) + used(ih) ≤ mult(tail)`). If `tail` is linear (`1`), you can either return `t` untouched or recurse via `ih`, never both at once — matching Rust's move semantics for `Box<List<A>>` down to the bone.

## What to Keep in Your Pocket

- **Quantitative Type Theory** tags every binder with `0` (erased), `1` (strictly linear), or `ω` (unrestricted) using one tiny 3-element semiring.
- **`0` is a one-way firewall**: `0 × 1 = 0` lets proofs talk about runtime values for free, while `1 ≰ 0` guarantees erased proofs can never leak into runtime code.
- **`1` maps to zero-clone Rust moves**, while `ω` adds `Clone` *only* when a non-`Copy` value is actually duplicated or captured across recursion — and still moves on the final use.
- **Branch joins (`⊔`) and recursive scaling (`× ω`)** keep resource accounting sound across `match` expressions and structural induction.

Now that you know how Apollo counts uses and erases proofs, it is time to open the hood on the proofs themselves. In Chapter 7, we step into **Cubical Type Theory** — why Apollo writes `Path(_ => Nat, a, b)` and `<i> n` instead of a traditional `Eq` type, and why equality as a continuous path makes proofs like function extensionality one-liners.
