# Spore roadmap

The [research preview](https://github.com/spore-lang/spore) can check a
proof and compile a native program. On the way to Spore 1.0, we want to
write a mathematics textbook, ship a CAD workbench and build the Spore
compiler itself in Spore.

The proposed milestones start with a proof kernel and a toolchain for
working across packages. Type theory and runtime work can proceed in
parallel. The textbook, build tools and compiler test where Spore can
take over work from Lean, Python and Rust, respectively.

| Where Spore is today | Milestone |
| --- | --- |
| [Consistency of a pure core model](https://github.com/spore-lang/spore-spec/blob/main/proofs/Consistency.agda) | [A verified kernel](#a-verified-proof-kernel) checks proofs independently of the compiler. |
| [One hole reported at a time](https://github.com/spore-lang/spore/blob/main/docs/hole-report.md) | [A workspace toolchain](#a-workspace-toolchain-for-programs-and-proofs) tracks proof obligations across packages. |
| [Models of paths and Glue](https://github.com/spore-lang/spore-spec/blob/main/spec/glue.md) | [Computational univalence](#computational-univalence) lets programs compute with equivalences between types. |
| [Tests of nested task cancellation](https://github.com/spore-lang/spore/blob/main/docs/verification.md#cancellation-and-cleanup) | [Verified cancellation](#cancellation-safe-concurrency) guarantees cleanup for every allowed task schedule. |
| [Finite sums and integer matrices](https://github.com/spore-lang/mathlib) | [A linear algebra textbook](#a-linear-algebra-textbook) pairs a theory of matrix rank with a verified algorithm. |
| [Parallel command execution](https://github.com/spore-lang/spore/blob/main/examples/applications.md#sprout) | [Build tools written in Spore](#build-automation-in-spore) replace Python in native packaging jobs. |
| [Native CLI applications](https://github.com/spore-lang/spore/blob/main/examples/applications.md) | [A CAD workbench](#a-native-and-browser-cad-workbench) runs the same geometry engine natively and in the browser. |
| [A Spore interpreter for checked Core](https://github.com/spore-lang/spore/blob/main/bootstrap/README.md) | [A self-hosting compiler](#compiler-self-hosting) rebuilds itself without the original Rust implementation. |

## A verified proof kernel

Export fully elaborated terms with their types, universe levels and
dependencies. A standalone kernel must recheck a library without running
the elaborator, list the assumptions behind each theorem and reject
a forged proof.

Prove that every term the kernel accepts has a typing derivation in the
formal model. For the pure core with universes, dependent functions and
pairs, inductive families and `Id`, machine-check type preservation,
normalization and canonicity. Prove that the kernel's algorithm for
definitional equality terminates and is sound and complete on well-typed
terms. In an empty context without axioms, every Boolean must reduce to
`true` or `false` and the empty type must have no inhabitants.

## A workspace toolchain for programs and proofs

Use the same incremental checker in the CLI, the language server behind
[Hypha](https://github.com/spore-lang/hypha) and the tools for coding agents.
Show the same open goals, local hypotheses and dependencies. Let developers
fill one goal while others remain open. When a library author changes a
lemma, identify the downstream proofs that need repair.

Use the textbook and Spore Mathlib to exercise the full workflow. Navigate
from a broken exercise to the changed lemma, repair the proof and compare
the incremental result with a clean check. Format and test the code,
generate linked API docs, publish the library and rebuild the book from
locked dependencies. An unresolved goal in the library must block publication.

## Computational univalence

For a universe of Kan types, turn an equivalence into a path in Spore
source. Prove that Glue and composition preserve typing and commute with
substitution. Prove that the two conversions between paths and equivalences
are inverse up to paths, and that transport along the resulting path agrees
with the original equivalence.

The simplest executable test has the same type at both ends. Transport
`true` along the path induced by Boolean negation and get `false`. Going
through `Path.to_id` and `Id.transport` must give the same answer, even
after proof erasure in native code.

## Cancellation-safe concurrency

Prove that the executor follows the
[Agda cancellation model](https://github.com/spore-lang/spore-spec/blob/main/proofs/Task/Cancellation.agda)
for arbitrary nesting of `Task.race` and `Task.all`. The host must report
acquisitions accurately and complete cleanup requests.

If a timeout wins just as another task opens a file, the executor must
release the losing task's handle exactly once before the parent resumes.
The guarantee must hold even when more replies arrive during cleanup.
Replay those schedules against the interpreter and native runtime.

## A linear algebra textbook

Publish a textbook that develops finite-dimensional linear algebra over
a field through the rank–nullity theorem. Prove
`rank(AB) ≤ min(rank(A), rank(B))` for compatible matrices. Implement
Gaussian elimination over the rationals and prove that it computes the
rank defined in the book.

To test whether Spore can replace Lean for this course, compare the theorem
statements and assumptions with a Lean formalization. Readers must be able
to check every proof with Spore alone, run the verified algorithm on their
own matrices and follow each theorem to its source. A broken proof must
stop the book build.

## Build automation in Spore

Replace the native packaging and installation checks in
[release.py](https://github.com/spore-lang/spore/blob/main/scripts/release.py)
and [smoke.py](https://github.com/spore-lang/spore/blob/main/scripts/smoke.py).
Provide the standard library APIs to assemble an archive, unpack it in a
temporary directory, run the tools under a timeout and clean up on failure.

Compare archive contents, exit codes and diagnostics with Python on valid
builds, damaged archives and timed-out processes. Switch the native packaging
and smoke checks on Linux and macOS to Spore without a Python fallback.

## A native and browser CAD workbench

Ship a parametric CAD application with one geometry engine written in Spore.
Compile it to a native CLI and to WebAssembly for an offline browser editor.
Both must compute the geometry locally from the same design file.

Move a bolt hole in a mounting plate. Both targets must agree on the
cross-section, volume and exported mesh within the design's tolerance.
Violate the minimum distance to the edge and both must reject the part
before export. Publish the editable designs, an independent mesh checker
and measurements of runtime and peak memory on both targets.

## Compiler self-hosting

Implement parsing, elaboration, type and proof checking, and lowering in
Spore. Document any external code generator, linker and runtime.

1. Use the Rust implementation of Spore to build the compiler written in Spore.
2. Remove the Rust seed. Compile the same source twice, each time with the
   previous build and an empty compilation cache.
3. Require both self-built compilers to pass the
   [conformance suite](https://github.com/spore-lang/spore/blob/main/tools/conformance/README.md).
   Compare accepted programs, rejected proofs and runtime results with the
   independent Rust implementation.
4. Use the self-built compiler by default for Spore development, including
   checking the textbook and building the native tools and CAD workbench.
