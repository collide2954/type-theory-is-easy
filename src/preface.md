# Preface

If you have ever opened a type theory paper out of curiosity, you probably know how the first five minutes go. You are hoping to read about programming languages, and instead you are staring at a page full of Greek letters, turnstiles, and fractions where neither the numerator nor the denominator is a number. Most working programmers quietly close the tab around page two and go back to shipping code.

Which is a shame, because the ideas underneath all that notation are much friendlier than they look. Worse, if you write Rust, you have already learned a surprising amount of them by accident. Every time you reach for an `enum` to make an invalid state unrepresentable, or fight the borrow checker until a value moves cleanly from one owner to the next, you are doing practical type theory. You just learned it from compiler error messages instead of a seminar room.

This book is an attempt to bridge that gap without turning into a textbook. It assumes you know moderate Rust: structs, enums, generics, `Option`, `Result`, traits, and enough ownership semantics that `FnOnce` makes sense even if you still pause before writing a lifetime annotation. It does not assume you have studied formal logic, category theory, or proof assistants before.

We will use [Apollo](https://github.com/collide2954/apollo) as our workbench throughout. Apollo is a theorem prover built in Rust on Quantitative Cartesian Cubical Type Theory, and its main trick is that proofs erase completely when you compile down to Rust. You write the specification, convince Apollo's kernel that your invariants hold, and get ordinary Rust out the other side.

<figure class="illustration">
  <img src="images/preface-bridge.svg" alt="Diagram showing formal paper notation on the left, familiar Rust constructs in the center, and Apollo compiling verified proofs down to plain sound Rust on the right.">
  <figcaption>The paper notation looks fierce, yet the core ideas sit right next to the Rust you already write.</figcaption>
</figure>

A few practical notes on how the chapters are put together:

I introduce concrete Rust code first and save the formal names for after the idea already feels familiar. When a rule looks pedantic (and several of them will, especially around universes and linearity), we will try breaking it so you can see the actual failure mode rather than taking my word for it. And because this book is being written alongside Apollo itself, later chapters will pick up live examples as the parser, cubical kernel, and Rust code generator come online.
