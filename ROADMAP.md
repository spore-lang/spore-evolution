# Spore roadmap

By Spore 1.0, teams should be able to maintain a program, its specification
and its proofs across toolchain upgrades. The Spore compiler itself should
be one of those programs.

## Where Spore is today

The [research preview](https://github.com/spore-lang/spore)
can [check a proposed implementation against an existing proof](https://github.com/spore-lang/spore/blob/main/docs/hole-report.md)
and [build a native application](https://github.com/spore-lang/spore/blob/main/README.md#create-a-unix-project).
The language and standard library are experimental. The first
[interpreter written in Spore](https://github.com/spore-lang/spore/blob/main/bootstrap/README.md)
evaluates a subset of already checked Core. Rust still parses the source,
checks the proofs and compiles that interpreter.

## Milestones

Work on these milestones can overlap. Completing self-hosting before the
public interfaces freeze lets the experience of writing the compiler shape
the language and standard library.

| Milestone | What demonstrates it |
| --- | --- |
| [Language foundations](#language-foundations) | The specification and implementation agree on a defined core for programs and proofs. |
| [Independent projects](#independent-projects) | One team can publish a library and another can build an application on its guarantees. |
| [Self-hosting](#self-hosting) | The compiler written in Spore can rebuild itself without the original compiler. |
| [Upgrade testing](#upgrade-testing) | The compiler and independent projects can move to a new toolchain without changing source or proofs. |
| [Stable release](#stable-release) | Users know which programs, proofs and tools will keep working across compatible releases. |

## Language foundations

Make the boundary between proofs and execution predictable. The
[rule catalog](https://github.com/spore-lang/spore-spec/blob/main/spec/rules.toml)
already describes which computations may appear in types, how equality
works, what proofs can unfold across modules and when evidence can be erased.
For rules marked `documented`, an implementation may still report `unknown`.

**Ready when** the specification identifies the supported core and provides
conformance cases for each of its rules. Cover valid programs, invalid proofs
and observable behavior such as the order of cancellation and cleanup. Run the
[conformance suite](https://github.com/spore-lang/spore/blob/main/tools/conformance/README.md)
through the reference interpreter and native compiler with no failed or
uncovered claims. For guarantees that go beyond individual cases, identify
what the [Agda models](https://github.com/spore-lang/spore-spec/tree/main/proofs)
prove and which assumptions the compiler and host still have to satisfy.

## Independent projects

Make Spore practical for independently maintained libraries and applications.
For example, the [UTF-8 decoder](https://github.com/spore-lang/spore/blob/main/examples/formats/text/src/utf8.sp)
proves that splitting the input across two reads preserves the decoder state.
An application should be able to reuse that law without depending on the
decoder's implementation.

**Ready when** a team can publish a library with its laws and a second team
can use the released toolchain to restore dependencies, check proofs, test
and ship an application from a clean machine. Have a person or coding agent
replace the library's private implementation using the editor and command
line. The original laws must still hold and the downstream application and
proofs must build unchanged.

## Self-hosting

Use Spore to implement its own compiler, from parsing and elaboration
through type and proof checking to lowering for code generation. The
backend, linker and runtime may remain external if their roles are documented.

**Ready when** the following build works from clean inputs on a supported host.

1. Use the Rust implementation of Spore as the seed to build the first
   compiler written in Spore.
2. Remove the seed. Have the new compiler compile its own source, then use
   the resulting compiler to repeat the build. Start each build without
   cached compilation results.
3. Run both self-built compilers against the same conformance suite and
   the [independent projects](#independent-projects). Both must pass and
   agree on accepted programs, rejected proofs and runtime results.

Keep the Rust implementation available for independent comparisons. A compiler
can reproduce its own mistakes when it rebuilds itself.

## Upgrade testing

Freeze the proposed public language, standard library, package formats,
platform contracts and interfaces used by editors and agents. Mark any
remaining experiments explicitly. Migrate the compiler, libraries and
applications to this baseline and publish guidance for each breaking change.

**Ready when** the next toolchain can rebuild itself and those migrated
projects without source or proof edits on every supported platform. Compare
diagnostics, runtime behavior, build times and memory use with the baseline.
Resolve compatibility failures and publish known limits before release.

## Stable release

Make a public compatibility commitment. Across compatible toolchain updates,
valid programs using stable interfaces keep their meaning, their proofs still
check and their locked dependencies remain usable. Publish the support policy
for each platform and explain how users can migrate if a checker bug once
allowed an invalid proof.

**Ready when** users can install the self-hosted compiler and independently
reproduce its published conformance results against the matching
[language specification](https://github.com/spore-lang/spore-spec).
Keep the compiler, libraries and applications as a compatibility suite for
future releases.
