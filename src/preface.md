# Preface

If you have ever opened a type theory paper out of curiosity, you know how the first five minutes go. You were hoping to read about programming languages, and instead there is a page of Greek letters, turnstiles, and fractions where neither the top nor the bottom is a number. Most working programmers close the tab somewhere around page two and go back to shipping code. I did, more than once.

That's a shame, because the ideas under the notation are a lot friendlier than they look. And if you write Rust, you have already picked up a fair amount of them by accident. When you reach for an `enum` so that a bad state can't be represented, or argue with the borrow checker until a value moves cleanly from one owner to the next, you are doing type theory. You learned it from compiler errors instead of a seminar room, which is honestly not a bad way to learn it.

This book tries to close that gap without turning into a textbook. It assumes moderate Rust: structs, enums, generics, `Option`, `Result`, traits, and enough ownership that `FnOnce` makes sense, even if you still hesitate before writing a lifetime. It does not assume you have studied logic, category theory, or proof assistants.

We'll use [Apollo](https://github.com/collide2954/apollo) as the workbench. Apollo is a theorem prover written in Rust on top of Quantitative Cartesian Cubical Type Theory (the name gets explained a piece at a time; don't worry about it yet). Its main trick is that proofs disappear when you compile to Rust. You write the specification, convince Apollo's kernel that your invariants hold, and get ordinary Rust out the other end.

<figure class="illustration">
  <img src="images/preface-bridge.svg" alt="Sketch: a typing rule with a fraction bar on the left, a loop drawn around familiar Rust code in the middle, and an Apollo theorem going through the kernel and coming out as plain Rust on the right.">
  <figcaption>The notation on the left is the scary part. The ideas in the middle are things you already use.</figcaption>
</figure>

A few notes on how the chapters work.

Each idea shows up as Rust code first. The formal name comes afterwards, once the thing already feels familiar. Some rules will look fussy, especially around universes and linearity. When they do, we'll break them on purpose and look at what goes wrong, so you don't have to take my word for it.

Every Apollo snippet in the book was checked against the real tool, and most chapters link to the browser playground so you can poke at the examples without installing anything.
