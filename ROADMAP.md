# Spore roadmap

The [research preview](https://github.com/spore-lang/spore) can check a
proof and compile a native program. On the way to Spore 1.0, we want a
team starting a new project to be able to choose Spore for everyday
automation, formal mathematics or performance-sensitive native software.

Start with a proof kernel and tools that work across packages. Develop
the type theory and runtime in parallel. The proposed milestones below
distinguish [where teams could adopt Spore](#where-spore-could-replace-another-language)
from [what we plan to build ourselves](#flagship-projects).

| Where Spore is today | Milestone |
| --- | --- |
| [Consistency of a pure core model](https://github.com/spore-lang/spore-spec/blob/main/proofs/Consistency.agda) | [A verified kernel](#a-verified-proof-kernel) checks proofs independently of the compiler. |
| [One hole reported at a time](https://github.com/spore-lang/spore/blob/main/docs/hole-report.md) | [A workspace toolchain](#a-workspace-toolchain-for-programs-and-proofs) tracks proof obligations across packages. |
| [Models of paths and Glue](https://github.com/spore-lang/spore-spec/blob/main/spec/glue.md) | [Computational univalence](#computational-univalence) lets programs compute with equivalences between types. |
| [Tests of nested task cancellation](https://github.com/spore-lang/spore/blob/main/docs/verification.md#cancellation-and-cleanup) | [Verified cancellation](#cancellation-safe-concurrency) guarantees cleanup for every allowed task schedule. |
| [Standalone scripts](https://github.com/spore-lang/spore/blob/main/README.md#run-a-script) and [format libraries](https://github.com/spore-lang/spore/blob/main/examples/formats/README.md) | Teams can choose Spore over Python for [automation and data pipelines](#automation-and-data-pipelines), from one-off scripts to scheduled imports. |
| [Spore Mathlib](https://github.com/spore-lang/mathlib) | Teams can choose Spore over Lean for [formal mathematics and verified algorithms](#formal-mathematics-and-verified-algorithms) that share a growing library of proofs. |
| [Native CLI applications](https://github.com/spore-lang/spore/blob/main/examples/applications.md) | Teams can choose Spore over Rust for [native tools and services](#native-tools-and-services) with strict latency and memory limits. |
| [Integer matrices](https://github.com/spore-lang/mathlib/blob/main/src/matrix.sp) | [A linear algebra textbook](#a-linear-algebra-textbook) pairs a theory of matrix rank with a verified algorithm. |
| [Native compilation](https://github.com/spore-lang/spore/blob/main/README.md#build-for-the-current-machine) | [A CAD workbench](#a-native-and-browser-cad-workbench) runs the same geometry engine natively and in the browser. |
| [A Spore interpreter for checked Core](https://github.com/spore-lang/spore/blob/main/bootstrap/README.md) | [A self-hosting compiler](#compiler-self-hosting) rebuilds itself without the original Rust implementation. |

## Language and toolchain

### A verified proof kernel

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

### A workspace toolchain for programs and proofs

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

### Computational univalence

For a universe of Kan types, turn an equivalence into a path in Spore
source. Prove that Glue and composition preserve typing and commute with
substitution. Prove that the two conversions between paths and equivalences
are inverse up to paths, and that transport along the resulting path agrees
with the original equivalence.

The simplest executable test has the same type at both ends. Transport
`true` along the path induced by Boolean negation and get `false`. Going
through `Path.to_id` and `Id.transport` must give the same answer, even
after proof erasure in native code.

### Cancellation-safe concurrency

Prove that the executor follows the
[Agda cancellation model](https://github.com/spore-lang/spore-spec/blob/main/proofs/Task/Cancellation.agda)
for arbitrary nesting of `Task.race` and `Task.all`. The host must report
acquisitions accurately and complete cleanup requests.

If a timeout wins just as another task opens a file, the executor must
release the losing task's handle exactly once before the parent resumes.
The guarantee must hold even when more replies arrive during cleanup.
Replay those schedules against the interpreter and native runtime.

## Where Spore could replace another language

A team should be able to start a new project with the published Spore
toolchain, libraries and documentation, then maintain it as requirements
change. For each area, compare several independently maintained projects
in both languages. Include a project from outside the Spore organization
that played no part in designing the libraries.

Each Spore implementation must handle the core workload itself, pass the
same acceptance tests and meet the operating limits the maintainers set
in advance. Publish the comparisons, including dependencies, the effort
to make a follow-up change and any work that still needs the other
language. Report which workloads qualify and where the gaps remain.

### Automation and data pipelines

Can someone who uses Python to automate a task start with one file and
grow it into a reliable scheduled job? Make it easy to run a script with
its dependencies, inspect intermediate data and package shared logic.
Provide libraries for files, processes, HTTP, CSV, JSON and databases.

Compare command orchestration, API synchronization and batch reporting.
Measure setup time, the delay from editing to seeing results and the work
to adapt to a changed input schema. Check the output after partial failure.
For example, an import interrupted between committing a page of records
and saving its progress must resume without losing or duplicating rows.

### Formal mathematics and verified algorithms

Can teams that work in Lean build on each other's proofs in Spore across
algebra, combinatorics and computer science? Support library search by type,
induction, rewriting and arithmetic automation. The kernel must check the
proofs that automation produces.

Compare theorem statements and assumptions with Lean. Require complete
proofs without extra axioms. Have another team extend a shared library,
then change a definition and measure proof repair effort and rechecking
time. One test is to reuse a graph library developed for counting arguments
to prove a shortest-path algorithm correct, then run that same algorithm
on user data.

### Native tools and services

Can teams that use Rust for performance-sensitive software control the
cost of I/O, allocation and concurrency in Spore? Provide streaming I/O,
efficient byte buffers, parallel computation and bounded queues. Let
developers profile allocations and trace resource lifetimes.

Compare command-line search, language tooling and long-running network
services on the same hardware, inputs and load. Require matching results
within each application's throughput, tail latency and peak memory budgets.
Search data larger than memory, edit a large project during indexing and
cancel requests from slow clients under load. Check that queues stay
bounded and file and socket counts return to baseline.

## Flagship projects

The textbook, CAD workbench and self-hosting compiler each demonstrate
a specific result. Assess broader adoption separately across the projects
in each application area.

### A linear algebra textbook

Publish a textbook that develops finite-dimensional linear algebra over
a field through the rank–nullity theorem. Prove
`rank(AB) ≤ min(rank(A), rank(B))` for compatible matrices. Implement
Gaussian elimination over the rationals and prove that it computes the
rank defined in the book.

Readers must be able to check every proof with Spore alone, run the
verified algorithm on their own matrices and follow each theorem to its
source. A broken proof must stop the book build.

### A native and browser CAD workbench

Ship a parametric CAD application with one geometry engine written in Spore.
Compile it to a native CLI and to WebAssembly for an offline browser editor.
Both must compute the geometry locally from the same design file.

Move a bolt hole in a mounting plate. Both targets must agree on the
cross-section, volume and exported mesh within the design's tolerance.
Violate the minimum distance to the edge and both must reject the part
before export. Publish the editable designs, an independent mesh checker
and measurements of runtime and peak memory on both targets.

### Compiler self-hosting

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
   checking the textbook and building the CAD workbench.
