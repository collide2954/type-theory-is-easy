# Writing Proofs a Hole at a Time

When you write Rust with rust-analyzer running, you rarely type a function from top to bottom in one go. You write the signature, put `todo!()` in the body, hover over things to see their types, and fill in the pieces the compiler is now happy to tell you about. The editor turns writing code into a conversation.

Proofs work best the same way, maybe more so, because the types carry much more information. This chapter is about the tools Apollo has for that conversation.

## Holes

Write `?` anywhere an expression could go, and Apollo treats it as a **hole**: a part you haven't written yet. Give it a name with `?name` if you have several.

```text
fn double(ω n: Nat) -> Nat {
    match n {
        zero => zero,
        succ(k, ih) => ?step,
    }
}
```

The declaration doesn't check, of course. The hole is missing. But the checker gets all the way to the hole and tells you what belongs there. That's the **goal**:

```text
?step : Nat

  ω n  : Nat
  ω k  : Nat
  ω ih : Nat
```

The first line is the type the hole must have. Below it are the local variables in scope, each with its multiplicity and type. Here you can read off that `ih` is the result for `k`, so the answer is `succ(succ(ih))`.

In the [playground](https://collide2954.github.io/apollo/?example=holes#playground), the **Goals** tab lists every hole in the file. Click one to jump to it. The line under the editor shows the type of whatever is under your cursor.

## Holes in Dependent Code

Goals get more useful the more the types say. Here's a hole in `head` from Chapter 11:

```text
fn head(0 A: Type 0, 0 n: Nat, ω v: Vec(A, succ(n))) -> A {
    match v {
        Vec::Cons(_, h, t) => ?,
    }
}
```

```text
? : A

  0 A : Type 0
  0 n : Nat
  ω v : Vec(A, succ(n))
  ω h : A
  ω t : Vec(A, _)
```

The goal wants an `A`, and `h` is the only `A` in sight. Multiplicities matter here: `n` is erased (`0`), so even though it's in scope, you couldn't return anything computed from it at runtime. The goal shows you that too.

Holes in proofs are where this really pays off. A proof goal is a `Path` type, which tells you *exactly* which equation is still owed:

```text
theorem add_zero_right(0 n: Nat) -> Path(_ => Nat, n + zero, n) {
    match n as |k| Path(_ => Nat, k + zero, k) {
        zero => ?base,
        succ(k, ih) => ?step,
    }
}
```

Look at the `?step` goal and you'll see the equation for `succ(k)`, with `ih` holding the one for `k`. Now it's a short step to `<i> succ(ih @ i)`, or just `auto` (Chapter 13).

## A Working Rhythm

Here's a way of working that holds up well for both programs and proofs:

1. Write the signature, with `?` as the body.
2. Read the goal. Decide what to split on, and write a `match` with `?` in every arm.
3. Read each arm's goal. Fill in the easy ones. Split again where you need to.
4. Repeat until no holes are left.

The checker is with you at every step. You don't have to hold the whole proof in your head, only the next goal.

## Every Error, Not Just the First

Holes would be frustrating if each one stopped the checker cold. It doesn't stop. Apollo checks every declaration in a file and reports every problem in one run:

```text
holes.ap:4:24: error: 'double' has 1 unfilled hole
holes.ap:9:5: error: depends on failed declaration 'double'
holes.ap:13:10: error: unknown identifier 'm'
3 errors in holes.ap
```

The second error is worth a look. `quadruple` uses `double`, and since `double` didn't check, Apollo doesn't pretend to know its type. It marks `quadruple` as depending on a failed declaration and moves on, instead of burying you in errors that would all disappear once `double` is fixed. `typo`, which has nothing to do with `double`, still gets checked and reported on its own.

## Under the Hood

The same machinery powers the playground and Apollo's editor tooling. While it elaborates a file, Apollo records facts for every declaration: what each name refers to, the type of each expression, each goal, how each `match` was compiled, and how many times each variable is really used against how many times its multiplicity allows. Editors read those facts to show goals, jump to definitions, and highlight a linear variable that you used twice.

`docs/tooling.md` in the Apollo repository describes the interface, if you want to build on it.

## Exercises

1. Use holes to write `max(a, b)` for natural numbers. Start from `?`, split on `a`, then on `b`, and read the goals.

   <details>
   <summary>Solution</summary>

   ```apollo
   fn max(ω a: Nat, ω b: Nat) -> Nat {
       match a as |x| (ω _: Nat) -> Nat {
           zero => |ω y| y,
           succ(_, ih) => |ω y| match y {
               zero => succ(ih(zero)),
               succ(z) => succ(ih(z)),
           },
       }(b)
   }
   ```

   The trick is that the induction hypothesis has to work for *any* `b`, so the motive is a function type. Your first goal for the `succ` arm shows `ih : (ω _: Nat) -> Nat`. That's the hint that you can call it on a smaller `b`.

   </details>

2. Put a hole in the `succ` arm of `append` from Chapter 11 and read the goal. What's the type of `ih`, and why does it fit?

   <details>
   <summary>Solution</summary>

   The goal is a `Vec(A, succ(k) + m)`, which Apollo shows in computed form, and `ih : Vec(A, k + m)`. Since `succ(k) + m` computes to `succ(k + m)`, one more `Cons` around `ih` fits exactly.

   </details>

3. Write a file with two unrelated mistakes and one declaration that uses a broken one. Run `apollo check` on it. How many errors do you get, and which ones are "depends on failed declaration"?

   <details>
   <summary>Solution</summary>

   You get one error for each broken declaration, plus one "depends on failed declaration" error for each declaration that uses a broken one. Fix the first two and the third goes away by itself.

   </details>
