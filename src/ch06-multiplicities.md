# Counting Uses: Zero, One, and Many

If you've written much Rust, you already keep a usage counter in your head. Pass a `String` or a `Vec<T>` into a function and a small voice asks whether you already moved it. If you need it twice you reach for `.clone()` or `&x`. If you never use it, Rust drops it at the closing brace.

Theorem-prover people have spent decades on a problem that looks quite different: **proof erasure**. If your `sort` carries an induction proof that the output is sorted and a permutation of the input, you don't want the CPU building proof trees just to sort some integers.

Quantitative Type Theory (QTT), from Bob Atkey and Conor McBride, is built on the observation that these are the same problem. Both come down to one question about every variable in the program:

*How many times does the compiled code actually use this?*

## The Three-Number Algebra: `0`, `1`, and `ω`

Apollo answers with a three-element algebra called a **rig** (a ring without subtraction, since you can't un-use a value):

- **`0`, erased.** Used zero times at runtime. It exists for type checking and proofs and is gone before Rust sees the file.
- **`1`, linear.** Used *exactly* once at runtime. It can't be copied, and it can't be quietly dropped either.
- **`ω`, unrestricted.** Used any number of times, including zero.

In the kernel (`apollo-kernel::multiplicity`), every binder carries one of these tags, and checking an expression produces a vector saying how often it used each variable in scope.

<figure class="illustration">
  <img src="images/ch06-qtt-semiring.svg" alt="Sketch: hand-drawn addition and multiplication tables for 0, 1 and ω, with 1 + 1 = ω circled in the first and the column of zeros circled in the second; beside them ω drawn above 0 and 1 with no line between 0 and 1.">
  <figcaption>The whole accounting system fits on an index card.</figcaption>
</figure>

Two entries in those tables do most of the work:

1. **`1 + 1 = ω`.** Use a variable twice and its count jumps from `1` to `ω`. If the parameter was declared `1 x: A`, Apollo rejects the function.
2. **`0 × anything = 0`.** Anything inside a `0` position has its uses multiplied by zero. Mentioning a runtime `Nat` inside a `Path` proof costs nothing.

The order on the right (`fits_in` in the code) matters too. Both `0` and `1` fit inside `ω`: an unrestricted parameter can be dropped or used once. But `0` doesn't fit inside `1`, and `1` doesn't fit inside `0`. That one gap is what separates linear ownership from Rust's affine moves.

## Linear `1` Versus Rust's Moves

Rust's moves are **affine**: at most once. You can move a `String` once, or ignore it and let `Drop` clean up.

Apollo's `1` is **linear**: exactly once. Here's what happens if you copy a `1` parameter:

```apollo
fn bad_dup(0 A: Type 0, 1 x: A) -> Sigma(1 _: A, A) {
    (x, x)
}
```

You can [try this in the Apollo Playground](https://collide2954.github.io/apollo/?example=linearError#playground). Apollo says:

```text
error: in 'bad_dup': binder used with multiplicity ω, expected 1
```

Now the other direction, ignoring a `1` parameter:

```apollo
fn bad_drop(0 A: Type 0, 0 B: Type 0, 1 x: A, 1 y: B) -> A {
    x
}
```

Rust would shrug and drop `y`. Apollo doesn't:

```text
error: in 'bad_drop': binder used with multiplicity 0, expected 1
```

If you *want* to drop `y` or copy `x`, you say so in the signature with `ω` (or `omega`, if you'd rather stay in ASCII):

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

[Open this in the playground](https://collide2954.github.io/apollo/?example=identity#playground) and build it. You get:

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

Comparing the three:

- `id` takes `1 x: A` and moves it out. No bounds, no clones.
- `const_fn` takes `ω y: B` and never uses it, so Apollo names it `_y` to keep the unused-variable lint quiet, and doesn't add `B: Clone` because `y` is never copied.
- `dup` takes `ω x: A` and uses it twice, so Apollo adds `A: Clone`, clones on the first use, and moves on the last one rather than cloning twice.

<figure class="illustration">
  <img src="images/ch06-affine-vs-linear.svg" alt="Sketch: a hand-ruled table with columns Rust move, Apollo 1 and Apollo ω and rows used 0×, used 1× and used 2×. Rust move: tick, tick, cross. Apollo 1: cross, tick, cross. Apollo ω: tick, tick, tick, with the note + Clone, last use still moves.">
  <figcaption>Linear 1 catches the forgotten drop at check time. ω only costs a Clone where something is really copied.</figcaption>
</figure>

## Zero Is a One-Way Firewall

In Chapter 4 a `Path` proof sat next to a runtime value in a `Sigma` pair, and the proof disappeared during extraction. QTT is the reason that's always safe.

Whenever Apollo checks a type, a `theorem` body, or a `0` argument, it switches the checker into **erased mode** (`mode = 0`). Since `0 × 1 = 0` and `0 × ω = 0`, any runtime variable you mention while writing a proof costs zero runtime uses.

Here's a struct with a proof field, from `examples/data.ap` in the Apollo repository:

```apollo
struct VerifiedNat {
    1 val: Nat,
    0 ok: Path(_ => Nat, val, val),
}

fn mk_verified(1 n: Nat) -> VerifiedNat {
    VerifiedNat { val: n, ok: <i> n }
}
```

`n` appears twice in `mk_verified`: once in `val: n`, at multiplicity `1`, so `1 × 1 = 1`, and once in `ok: <i> n`, at multiplicity `0`, so `0 × 1 = 0`. Together that's `1 + 0 = 1`, which is exactly what a linear `n` needs.

Now try to sneak a `0` parameter *out* into a runtime result:

```apollo
fn leak_erased(0 A: Type 0, 0 x: A) -> A {
    x
}
```

Returning `x` uses it in runtime mode, so its count is `1`, but the declaration promised `0`. Since `1` doesn't fit inside `0`, Apollo stops it:

```text
error: in 'leak_erased': binder used with multiplicity 1, expected 0
```

<figure class="illustration">
  <img src="images/ch06-erasure-firewall.svg" alt="Sketch: a hatched wall down the middle with runtime values 1 n: Nat and ω d: A on the left and erased 0 A: Type 0 and a Path on the right; a blue arrow passes from left to right marked free: 0 × 1 = 0, and a red arrow from right to left is stopped by the wall with a cross, marked error: used 1, expected 0.">
  <figcaption>Proofs can talk about runtime values for free. Nothing erased gets back out.</figcaption>
</figure>

The kernel checks this on every term, so `apollo-codegen` never has to guess what's safe to delete. Anything with multiplicity `0` (type parameters, `theorem` declarations, proof fields in structs and enums) can't be reached from runtime code, so deleting it can't change what the program does.

## Branches, Loops, and Recursion

Straight-line code just adds counts. Control flow needs two more rules.

The first is for **non-recursive matches** (`Bool`, `Option`, `Point`). At runtime only *one* arm runs. If you use a linear `x` once in the `true` arm and once in the `false` arm, you used it once, not twice. So across arms Apollo doesn't add; it takes the **join** (`⊔`):

- `1 ⊔ 1 = 1`: used once in every arm, still linear.
- `0 ⊔ 0 = 0`: unused in every arm.
- `1 ⊔ 0 = ω`: used in one arm and dropped in the other, which needs `ω`.

That's why `unwrap_or` declares `ω d: A`:

```apollo
fn unwrap_or(0 A: Type 0, 1 o: Option(A), ω d: A) -> A {
    match o {
        Option::None => d,
        Option::Some(v) => v,
    }
}
```

`d` is used once in the `None` arm and not at all in the `Some` arm. The join is `1 ⊔ 0 = ω`, which fits `ω d: A`. And since `d` is never used more than once on any single path, the extracted `unwrap_or<A>(o: Option<A>, d: A) -> A` has no `Clone` bound.

The second rule is for **recursive matches** (`Nat`, `List`, `Tree`). A recursive arm that uses its induction hypothesis (`succ(_, ih)`, `List::Cons(h, t, ih)`) can run zero times, once, or ten million times depending on the input. Any outer variable used inside such an arm gets its count **scaled by `ω`**. An arm that never touches `ih` runs at most once, so Apollo leaves its counts alone.

Here it is in `list_fill`, which replaces every element of a list with `v`:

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

`v` comes from outside the recursion, so its use inside `List::Cons` is scaled by `ω`, which is why it's declared `ω v: A`. When `apollo build` extracts `list_fill`, it passes `v: &A` into the local recursive helper, adds `A: Clone`, and emits `v.clone()` inside `List::Cons`. Compare `append`, which only uses `ys` in the non-recursive `List::Nil` arm: it moves `ys` by value and needs no `Clone` at all. The [playground's ADT example](https://collide2954.github.io/apollo/?example=adts#playground) has both.

<figure class="illustration">
  <img src="images/ch06-branch-and-loop-usage.svg" alt="Sketch: on the left, a match with x used in both arms, marked 1 ⊔ 1 = 1, and None => d, Some(v) => v marked 1 ⊔ 0 = ω; on the right, Cons(v, ih) with v circled, a looping arrow marked runs n times, the note v × ω, and the extracted fn list_fill&lt;A: Clone&gt; with Cons(v.clone(), ..).">
  <figcaption>Arms are joined because only one runs. Recursive arms are scaled because they can run many times.</figcaption>
</figure>

One more rule for recursive matches: inside `List::Cons(h, t, ih)`, the tail `t` and its induction hypothesis `ih` **share** the multiplicity of the `tail` field (`used(t) + used(ih) ≤ mult(tail)`). If `tail` is linear, you can return `t` untouched or recurse through `ih`, but not both. That's the same thing Rust's move rules enforce for a `Box<List<A>>`.

That's how Apollo counts uses and erases proofs. Chapter 7 looks at the proofs themselves, and at why Apollo writes equality as `Path(_ => Nat, a, b)` and `<i> n` rather than as an `Eq` type.

## Exercises

1. Fix `bad_dup` from this chapter by changing one multiplicity, and predict the Rust signature.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn good_dup(0 A: Type 0, ω x: A) -> Sigma(1 _: A, A) {
       (x, x)
   }
   ```

   Apollo extracts `pub fn good_dup<A: Clone>(x: A) -> (A, A)`: using `x` twice needs `Clone`.

   </details>

2. Write `choose(b, x, y)`, which returns `x` if `b` is `true` and `y` otherwise. Which multiplicities can `x` and `y` have?

   <details>
   <summary>Solution</summary>

   ```apollo
   fn choose(0 A: Type 0, 1 b: Bool, ω x: A, ω y: A) -> A {
       match b {
           true => x,
           false => y,
       }
   }
   ```

   Each of `x` and `y` is used once in one arm and not at all in the other, so the join is `1 ⊔ 0 = ω`. Neither can be `1`.

   </details>
