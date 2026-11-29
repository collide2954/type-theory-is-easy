# Matching More Than One Level at a Time

Rust spoils you with patterns. You can write

```rust
match (left, right) {
    (Some(a), Some(b)) => a + b,
    (Some(a), None) | (None, Some(a)) => a,
    (None, None) => 0,
}
```

and the compiler takes the whole tree of patterns apart for you, checks that every case is covered, and warns you about arms that can never match.

Until version 0.15, Apollo made you do that by hand: one `match` per level, nested inside each other. That's how the kernel sees things anyway, since every `match` is an *eliminator* that takes apart exactly one constructor. Now the elaborator does the nesting for you, and the kernel doesn't change at all.

## The Pattern Forms

Here are most of them in one place:

```apollo
enum List(0 A: Type 0) {
    Nil,
    Cons(ω head: A, ω tail: List(A)),
}

fn minus_two(ω n: Nat) -> Nat {
    match n {
        succ(succ(k)) => k,
        _ => zero,
    }
}

fn is_small(ω n: Nat) -> Bool {
    match n {
        zero | succ(zero) => true,
        _ => false,
    }
}

fn second_or(0 A: Type 0, ω xs: List(A), ω fallback: A) -> A {
    match xs {
        List::Cons(_, List::Cons(y, _)) => y,
        _ => fallback,
    }
}

fn both(ω p: Sigma(1 _: Bool, Bool)) -> Bool {
    match p {
        (true, true) => true,
        _ => false,
    }
}
```

Reading top to bottom:

- `succ(succ(k))` is a pattern inside a pattern, just like `Some(Some(x))`.
- `_` matches anything and names nothing. A bare name like `n` matches anything and names it.
- `zero | succ(zero)` matches either alternative. Like in Rust, every alternative must bind the same names.
- `List::Cons(_, List::Cons(y, _))` reaches two levels into a list.
- `(true, true)` takes a `Sigma` pair apart.

Struct patterns nest too: `Point { x: zero, y }` matches points on the y-axis and names their `y`.

All of this is in the [playground's nested patterns example](https://collide2954.github.io/apollo/?example=patterns#playground).

## First Match Wins

Arms are tried from top to bottom, and the first one that matches wins. That's why `minus_two` can end with `_ => zero`: the catch-all only sees the values that `succ(succ(k))` didn't take, which are `zero` and `succ(zero)`.

This makes two kinds of mistake possible, and Apollo reports both.

**A missing case.** Leave out a case and Apollo tells you which value falls through, as a pattern:

```text
fn f(ω n: Nat) -> Nat {
    match n {
        zero => zero,
        succ(zero) => zero,
    }
}
```

```text
error: invalid match: non-exhaustive match: missing pattern 'succ(succ(_))'
```

This message is called a **witness**: a value that no arm covers. Rust shows the same kind of message (``patterns `Some(None)` not covered``), and it's usually exactly the arm you forgot.

**An arm that can never match.** Put the catch-all first and everything after it is dead:

```text
fn f(ω n: Nat) -> Nat {
    match n {
        _ => zero,
        zero => succ(zero),
    }
}
```

```text
error: invalid match: unreachable match arm
```

Rust only *warns* about this. Apollo treats it as an error, on the theory that an arm you wrote and can never reach is almost always a misunderstanding worth fixing.

## What the Elaborator Does

The kernel still only knows one-level eliminators, so the elaborator translates. It lays the arms out as a **pattern matrix**, one row per arm, and splits it one column at a time:

1. Look at the first row. If its patterns are all names or wildcards, that arm wins.
2. Otherwise pick the first column where it has a constructor, and split on that column: one flat `match` arm per constructor, with fresh names for the fields.
3. Each row moves into the arms it can match. A row with `List::Cons(_, List::Cons(y, _))` moves into the `Cons` arm with its sub-patterns as new columns. A row with `_` moves into every arm.
4. Repeat inside each arm.

If some constructor ends up with no rows, the match isn't exhaustive, and the choices made on the way down spell out the witness. If some arm never ends up winning anywhere, it's unreachable.

You can see the result in the extracted Rust, which is just the nested `match` you'd have written yourself:

```rust
pub fn second_or<A>(xs: List<A>, fallback: A) -> A {
    match xs {
        List::Nil => fallback,
        List::Cons(_v2, v3) => match *v3 {
            List::Nil => fallback,
            List::Cons(v5, _v6) => v5,
        },
    }
}
```

The `_ => fallback` arm got copied into both places it covers. That's the price of compiling to plain eliminators: a catch-all's body can show up more than once in the output.

## Patterns and Indexed Families

Nested patterns work with the vectors from the previous chapter, and impossible arms are still filled in for you at every level:

```apollo
enum Vec(0 A: Type 0) : (0 n: Nat) {
    Nil : Vec(A, zero),
    Cons(0 m: Nat, ω head: A, ω tail: Vec(A, m)) : Vec(A, succ(m)),
}

fn second(0 A: Type 0, 0 n: Nat, ω v: Vec(A, succ(succ(n)))) -> A {
    match v {
        Vec::Cons(_, _, Vec::Cons(_, y, _)) => y,
    }
}
```

One arm, two levels, and both `Nil` cases quietly ruled out by the length. The Rust has an `unreachable!()` for each.

## Induction Hypotheses in Nested Patterns

A constructor pattern can still name an induction hypothesis for each recursive field, after the fields, just like a flat match. Here's `last_or`, which needs to know whether the tail is empty:

```apollo
fn last_or(0 A: Type 0, ω xs: List(A), ω d: A) -> A {
    match xs {
        List::Nil => d,
        List::Cons(h, List::Nil) => h,
        List::Cons(_, List::Cons(_, _), ih) => ih,
    }
}
```

The `ih` is attached to the *outer* `Cons`, so it's the result of `last_or` on the tail, which is exactly the answer when the tail isn't empty.

One subtlety: every level of a nested pattern is its own eliminator, so an induction hypothesis belongs to the level where you wrote it. In `succ(succ(k, ih2), ih1)`, `ih1` is the recursion of the outer match on `n`, and `ih2` is the recursion of the inner match on the predecessor. If you want the recursion of your function, name the hypothesis on the outermost pattern.

## Limits Worth Knowing

- Pair patterns use the projections `.0` and `.1`, so they need the pair to be erased (`0`) or unrestricted (`ω`). A linear pair can't be split this way yet.
- A nested pattern doesn't learn index equations that the outer pattern didn't mention. When an inner match needs to know something about an index, write the motive yourself.
- An induction hypothesis of an indexed family can have a type that depends on the length, like "`A` if the length is a `succ`, `Unit` otherwise". Rust has no such type, so extraction refuses those functions for now. Plain lists like `last_or` are fine.

## Exercises

1. Write `fn xor(ω p: Sigma(1 _: Bool, Bool)) -> Bool` with pair patterns and one or-pattern.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn xor(ω p: Sigma(1 _: Bool, Bool)) -> Bool {
       match p {
           (true, false) | (false, true) => true,
           _ => false,
       }
   }
   ```

   </details>

2. This match is rejected. Read the witness and add the missing arm.

   ```text
   fn describe(ω n: Nat) -> Nat {
       match n {
           zero => zero,
           succ(succ(_)) => succ(succ(zero)),
       }
   }
   ```

   <details>
   <summary>Solution</summary>

   Apollo reports `missing pattern 'succ(zero)'`:

   ```apollo
   fn describe(ω n: Nat) -> Nat {
       match n {
           zero => zero,
           succ(zero) => succ(zero),
           succ(succ(_)) => succ(succ(zero)),
       }
   }
   ```

   </details>

3. Write `fn same_shape(0 A: Type 0, ω xs: List(A), ω ys: List(A)) -> Bool` that is `true` when both lists are empty or both are non-empty. You can't match on two scrutinees at once, so pair them up first with `(xs, ys)` and match on the pair.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn same_shape(0 A: Type 0, ω xs: List(A), ω ys: List(A)) -> Bool {
       match ((xs, ys) : Sigma(1 _: List(A), List(A))) {
           (List::Nil, List::Nil) => true,
           (List::Cons(_, _), List::Cons(_, _)) => true,
           _ => false,
       }
   }
   ```

   The annotation tells Apollo the pair's type, because a pair on its own doesn't say which `Sigma` it belongs to.

   </details>
