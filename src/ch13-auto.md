# Letting Apollo Do the Boring Proofs

Chapter 9 skipped the proof that addition is commutative, and for good reason. By hand it takes two helper lemmas, a `sym`, a `trans`, and a `hcom` hiding inside each of them (the HIT preset in the playground has the whole thing). Writing it once is a good way to learn how paths fit together, and nobody wants to do it twice.

Real proofs are full of steps like that: facts about arithmetic that are obviously true and tedious to spell out. This chapter is about `auto`, Apollo's tactic for exactly those steps.

## One Word

```apollo
theorem add_comm(0 a: Nat, 0 b: Nat) -> Path(_ => Nat, a + b, b + a) {
    auto
}
```

That's the whole proof. Write `auto` anywhere Apollo knows the expected type is a `Path`, and it tries to build the path for you.

It handles messier goals too:

```apollo
theorem shuffle(0 a: Nat, 0 b: Nat, 0 c: Nat)
    -> Path(_ => Nat, (a + succ(b)) + c, succ(c + (b + a))) {
    auto
}
```

## You Don't Have to Trust It

A tactic that searches for proofs is a big, clever piece of code, and big clever code has bugs. So Apollo doesn't take `auto`'s word for anything. `auto` produces an ordinary proof term, built from the same `refl`, `sym`, `trans`, and congruence steps you'd write by hand, and the kernel checks that term exactly as if you had typed it in.

If `auto` had a bug that produced a wrong proof, the kernel would reject it. The worst a broken tactic can do is fail to find a proof. It can't make Apollo believe something false. This is the same split you've seen all along: a small trusted kernel, and everything clever outside it.

## What It Knows

`auto` combines two techniques.

**Arithmetic on `Nat`.** It rewrites both sides of the goal into a normal form, a sorted sum of variables plus a constant, using five little lemmas it proves for itself (`x + zero = x`, associativity, commutativity, and two about `succ`). If both sides land on the same normal form, they're equal.

**Equal things are interchangeable.** It collects the `Path` hypotheses in scope and uses them, including under function applications:

```apollo
theorem under_f(0 A: Type 0, 0 f: (ω _: Nat) -> A,
                0 a: Nat, 0 b: Nat, 0 p: Path(_ => Nat, a, b))
    -> Path(_ => A, f(a + zero), f(b)) {
    auto
}
```

Here `auto` notices that `a + zero` is `a`, that `p` makes `a` equal to `b`, and therefore that `f(a + zero)` equals `f(b)`. The technique is called **congruence closure**, and it's the same idea a compiler uses when it spots that two expressions compute the same value.

## Induction Is Still Your Job

`auto` doesn't do induction. If a goal needs a case split, you write the `match`, and let `auto` finish each case:

```apollo
theorem length_replicate(0 A: Type 0, 0 n: Nat, 0 x: A)
    -> Path(_ => Nat, length(A, n, replicate(A, n, x)), n) {
    match n as |k| Path(_ => Nat, length(A, k, replicate(A, k, x)), k) {
        zero => auto,
        succ(k, ih) => auto,
    }
}
```

In the `succ` arm, the goal computes to `succ(length(..., k, ...)) = succ(k)`, and `ih` says `length(..., k, ...) = k`. That's congruence closure again: equal arguments to `succ` give equal results. Compare it with the hand-written version in `examples/vectors.ap`, which needs `<i> succ(ih @ i)`. Same proof, fewer things to get wrong.

This split is how most real proving goes. You decide the structure (which variable to induct on, which cases matter), and the machine fills in the arithmetic.

## When It Gives Up

When `auto` can't prove a goal, it shows you both sides and their normal forms:

```text
theorem wrong(0 a: Nat, 0 b: Nat) -> Path(_ => Nat, a + b, succ(a)) {
    auto
}
```

```text
error: auto could not prove a + b = succ(a); normal forms are b + (a + zero) and a + succ(zero)
```

Read the normal forms side by side: one has a `b` and the other has a `succ(zero)`. The goal is false (try `b = zero`), and the normal forms point straight at why.

Sometimes the goal is true and `auto` still gives up. The classic case is cancellation:

```text
theorem cancel(0 a: Nat, 0 b: Nat, 0 c: Nat,
               0 p: Path(_ => Nat, a + c, b + c)) -> Path(_ => Nat, a, b) {
    auto
}
```

```text
error: auto could not prove a = b; normal forms are a + zero and b + zero
```

`auto` uses hypotheses to replace equals with equals, but it never subtracts. Getting `a = b` out of `a + c = b + c` needs an induction on `c`, which is your job.

One more limit is easy to trip over. A hypothesis helps when it equates two single terms, like `copy(k) = k` or `a = b`. A hypothesis that equates a term with a *sum*, like `double(k) = k + k`, isn't used to rewrite. When `auto` fails with a hypothesis like that in scope, prove the step by hand.

## Exercises

1. Prove `(a + b) + (c + d) = (d + c) + (b + a)` with one word.

   <details>
   <summary>Solution</summary>

   ```apollo
   theorem swap4(0 a: Nat, 0 b: Nat, 0 c: Nat, 0 d: Nat)
       -> Path(_ => Nat, (a + b) + (c + d), (d + c) + (b + a)) {
       auto
   }
   ```

   </details>

2. Prove `copy(n) = n` for this `copy`, which rebuilds a number one `succ` at a time. You'll need a `match` with `auto` in each arm.

   ```text
   fn copy(ω n: Nat) -> Nat {
       match n {
           zero => zero,
           succ(_, ih) => succ(ih),
       }
   }
   ```

   <details>
   <summary>Solution</summary>

   ```apollo
   fn copy(ω n: Nat) -> Nat {
       match n {
           zero => zero,
           succ(_, ih) => succ(ih),
       }
   }

   theorem copy_id(0 n: Nat) -> Path(_ => Nat, copy(n), n) {
       match n as |k| Path(_ => Nat, copy(k), k) {
           zero => auto,
           succ(k, ih) => auto,
       }
   }
   ```

   In the `succ` case the goal is `succ(copy(k)) = succ(k)`, and `ih` says `copy(k) = k`.

   </details>
3. Why does `auto` fail on `cancel` above, even though the statement is true? Write the proof by induction on `c` instead.

   <details>
   <summary>Solution</summary>

   `auto` only rewrites with hypotheses, it never undoes an addition. By induction on `c`, the `zero` case is `a + zero = b + zero`, which `auto` can turn into `a = b`. The `succ` case needs to peel a `succ` off both sides of a hypothesis, and peeling is exactly the step `auto` doesn't do. Peeling needs a function that undoes `succ`, `pred`, applied along the path. This one is genuinely hard. Come back to it after you've practised with paths in Chapter 7.

   </details>
