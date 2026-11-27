# Preface

Most introductions to type theory begin with turnstiles, horizontal inference bars, and a faint air of disappointment that you did not study proof theory in college.

This book starts with Rust.

If you have written moderate Rust — structs, enums, generics, `Option<T>`, `Result<T, E>`, `FnOnce`, traits, and enough borrow-checker arguments to know when the compiler is right even when you wish it were not — you already carry around a surprisingly large chunk of modern type theory. Mathematicians gave forty-dollar Greek names to ideas you have been fighting with since Tuesday.

The goal of this book is plain: teach the foundations of dependent, quantitative, and cubical type theory clearly enough that you can use [Apollo](https://github.com/collide2954/apollo) to prove real properties about your programs and compile them into clean, sound Rust with zero proof overhead left behind.

A few ground rules before we begin:

- Every idea gets grounded in Rust first, then generalized.
- Greek letters show up only after you already know what they do.
- Nothing gets waved away as "obvious" or "trivial." If a rule exists for a subtle reason — like why `Type` cannot have type `Type` without turning the whole logic into a pretzel — we will break it on purpose and watch what falls out.
- The chapters grow alongside Apollo itself. As Apollo's parser, cubical kernel, and Rust extractor land, examples in these pages become live-checked and interactive.

If you have ever typed `unreachable!()` in Rust and felt a quiet itch at the back of your neck because you knew the invariant held, and you knew the compiler did not, you are in the right place.
