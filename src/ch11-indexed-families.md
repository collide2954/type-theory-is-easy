# Types That Remember Their Shape

Every Rust programmer has written this line and winced a little:

```rust
let first = items.first().expect("we checked it wasn't empty");
```

You *did* check. Three lines up there's an `if items.is_empty() { return; }`. But the type of `items` is still `Vec<T>`, and `Vec<T>` has forgotten everything you learned about it, so `.first()` has to hand you an `Option` and you have to unwrap a value you already know is there.

Rust has one place where a type does remember a length: arrays. A `[u8; 4]` always has four elements, and `fn head<T: Copy, const N: usize>(xs: [T; N]) -> T` doesn't even compile until you promise `N > 0` in a way the compiler accepts (spoiler: on stable Rust, you can't). The length lives in the type, but you can't compute with it much.

This chapter is about types that remember things about their values *and let you compute with what they remember*. Type theorists call them **indexed families**.

## A List That Knows Its Length

Here is a vector whose length is part of its type:

```apollo
enum Vec(0 A: Type 0) : (0 n: Nat) {
    Nil : Vec(A, zero),
    Cons(0 m: Nat, ω head: A, ω tail: Vec(A, m)) : Vec(A, succ(m)),
}
```

Two different kinds of argument sit in that header:

- `A` is a **parameter**, before the colon. It's the same for every constructor, exactly like the `T` in Rust's `Vec<T>`.
- `n` is an **index**, after the colon. Each constructor gets to choose it, and it says so in its result type after the second colon.

`Nil` builds a `Vec(A, zero)`. `Cons` takes a tail of length `m` and builds a `Vec(A, succ(m))`, one longer. There is no way to build a `Vec(A, 3)` that has two elements, because no constructor would produce that type.

The `0` on both `A` and `n` means they're erased (Chapter 6). The length is bookkeeping for the checker, so it won't cost a single byte at runtime.

## A `head` That Can't Fail

Now the payoff:

```apollo
fn head(0 A: Type 0, 0 n: Nat, ω v: Vec(A, succ(n))) -> A {
    match v {
        Vec::Cons(_, h, _) => h,
    }
}
```

The argument has type `Vec(A, succ(n))`, a vector of length *at least one*. And the `match` has no `Nil` arm. Apollo accepts this, because `Nil` only ever builds `Vec(A, zero)`, and `zero` is never `succ(n)`. The `Nil` case can't occur, so you don't write it.

(The `_` in `Vec::Cons(_, h, _)` skips the erased length field `m` and the tail. We'll meet `_` again in a moment.)

Try asking for the head of an empty vector:

```text
fn oops() -> Nat {
    head(Nat, zero, Vec::Nil)
}
```

```text
error: in 'oops': type mismatch
```

`head` wants a `Vec(Nat, succ(zero))` and `Vec::Nil` is a `Vec(Nat, zero)`. The bug is gone before it can exist.

If you drop the `succ` and promise only `Vec(A, n)`, the missing arm comes back to bite:

```text
error: invalid match: non-exhaustive match on 'Vec': missing 'Nil'
```

That's the whole bargain. Say more in the type, write fewer impossible cases in the code.

## How Apollo Knows

You don't need the details to use indexed families, but it's worth seeing roughly what happens, because it explains the error messages.

When you `match` on `v : Vec(A, succ(n))`, Apollo has to produce a result for every constructor, and each one has its own index. So it builds the **motive**, the type the match returns, as a function of the index. Here it works out something like:

> if the index is `zero`, the result type is `Unit`; if it's `succ(k)`, the result type is `A`.

For the `Nil` case the index is `zero`, so that branch only has to return `()`, which Apollo fills in for you. For `Cons` the index is `succ(m)`, so the branch must return an `A`, and `h` is one. The kernel checks every step of this, including the branch you didn't write.

The kernel also knows that the filled-in `Nil` branch can never run. It checks it in erased mode and leaves it out of the usage count, so a linear vector stays linear even though Apollo quietly added a case.

## What Comes Out in Rust

Build `head` and you get:

```rust
pub enum Vec<A> {
    Nil,
    Cons(A, Box<Vec<A>>),
}

pub fn head<A>(v: Vec<A>) -> A {
    match v {
        Vec::Nil => unreachable!(),
        Vec::Cons(v1, _v2) => v1,
    }
}
```

The length index and the erased `m` field are gone. What's left is an ordinary Rust enum. The `Nil` arm that couldn't happen became `unreachable!()`. It isn't a hope or an `expect`. The kernel proved that no caller can reach it.

## Arithmetic in Types

Lengths can be computed, not just compared. Appending two vectors adds their lengths:

```apollo
fn append(0 A: Type 0, 0 n: Nat, 0 m: Nat, 1 xs: Vec(A, n), ω ys: Vec(A, m)) -> Vec(A, n + m) {
    match xs {
        Vec::Nil => ys,
        Vec::Cons(_, h, _, ih) => Vec::Cons(_, h, ih),
    }
}
```

Look at the two arms and what Apollo needs from each:

- In the `Nil` arm, `xs` has length `zero`, so the result must have type `Vec(A, zero + m)`. Apollo's `+` computes on its first argument, so `zero + m` *is* `m`, and `ys : Vec(A, m)` fits.
- In the `Cons` arm, `xs` has length `succ(k)`, so we need `Vec(A, succ(k) + m)`, which computes to `Vec(A, succ(k + m))`. The induction hypothesis `ih` is the appended tail, `Vec(A, k + m)`, and one more `Cons` makes it `succ(k + m)`.

This is the same reasoning you'd do on paper about the length of `xs ++ ys`, and the checker does it for you. If you'd written `m + n` in the return type, `+` would get stuck on the variable `m` and the arms wouldn't line up. That's a real proof obligation (`n + m = m + n`), and Chapter 13 shows how `auto` discharges equations like it.

## Holes for the Boring Fields

You've seen `_` in constructor calls like `Vec::Cons(_, h, ih)`. The first field of `Cons` is the erased length `m`, and writing it out every time would be tedious and error-prone. A `_` there asks Apollo to work it out from the expected type or from the other arguments:

```apollo
fn pair(0 A: Type 0, ω x: A, ω y: A) -> Vec(A, succ(succ(zero))) {
    Vec::Cons(_, x, Vec::Cons(_, y, Vec::Nil))
}
```

Only erased fields can be `_`. A runtime field has to be written out, because Apollo will never invent data that ends up in your program.

## Two Vectors, One Length

Because both arguments of `zip` share the index `n`, Apollo knows they have the same length:

```apollo
fn zip(0 A: Type 0, 0 B: Type 0, 0 n: Nat, ω xs: Vec(A, n), ω ys: Vec(B, n))
    -> Vec(Sigma(1 _: A, B), n) {
    match xs {
        Vec::Nil => Vec::Nil,
        Vec::Cons(_, a, _, ih) => match ys {
            Vec::Cons(_, b, rest) => Vec::Cons(_, (a, b), ih(rest)),
        },
    }
}
```

The inner `match ys` has no `Nil` arm. Once the outer match has seen a `Cons`, the shared length is a `succ`, and an empty `ys` is impossible. Rust's `Iterator::zip` quietly stops at the shorter input. This version refuses to compile if the lengths could differ.

(The `ih(rest)` is slightly surprising. Apollo turned the rest of `ys` into an argument of the recursion, so the induction hypothesis is a function waiting for the matching tail. In the extracted Rust it becomes a closure.)

You can run all of this in the [playground's vectors example](https://collide2954.github.io/apollo/?example=vectors#playground).

## Exercises

1. Write `fn length(0 A: Type 0, 0 n: Nat, ω v: Vec(A, n)) -> Nat`, which counts the elements. Does it use `n`? Could it?

   <details>
   <summary>Solution</summary>

   ```apollo
   fn length(0 A: Type 0, 0 n: Nat, ω v: Vec(A, n)) -> Nat {
       match v {
           Vec::Nil => zero,
           Vec::Cons(_, _, _, ih) => succ(ih),
       }
   }
   ```

   It doesn't, and it can't: `n` has multiplicity `0`, so it is erased and a runtime result can't depend on it. The function walks the vector and recounts. You can then *prove* that the count agrees with the index, which is a nice follow-up exercise for after Chapter 13.

   </details>
2. Change `head` so that it returns the *second* element of a `Vec(A, succ(succ(n)))`. Which arms can you leave out?

   <details>
   <summary>Solution</summary>

   ```apollo
   fn second(0 A: Type 0, 0 n: Nat, ω v: Vec(A, succ(succ(n)))) -> A {
       match v {
           Vec::Cons(_, _, t) => match t {
               Vec::Cons(_, y, _) => y,
           },
       }
   }
   ```

   Both `Nil` arms are impossible: the outer one because the length is a `succ`, the inner one because `t` has length `succ(n)`.

   </details>

3. Write `fn replicate(0 A: Type 0, ω n: Nat, ω x: A) -> Vec(A, n)`. You'll need an explicit motive, because the result type mentions `n` and Apollo has to know how it changes in each arm.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn replicate(0 A: Type 0, ω n: Nat, ω x: A) -> Vec(A, n) {
       match n as |k| Vec(A, k) {
           zero => Vec::Nil,
           succ(_, ih) => Vec::Cons(_, x, ih),
       }
   }
   ```

   </details>
