# Spore roadmap to 1.0

By 1.0, a team should be able to maintain a program, its specification and its
proofs in Spore across toolchain upgrades. The Spore compiler itself should be
one of those programs.

## Milestones

| Stage | Goal | What demonstrates it |
| --- | --- | --- |
| [Now](#research-preview) | Research preview | Write a program and its proof in one language and run it natively. |
| [0.1](#01-language-foundations) | Language foundations | The specification and implementation agree on a defined core for programs and proofs. |
| [0.2](#02-independent-projects) | Independent projects | A team can ship a library and another team can build an application on its published guarantees. |
| [0.3](#03-self-hosting) | Self-hosting | The compiler written in Spore can rebuild itself without the original compiler. |
| [1.0 beta and RC](#10-beta-and-rc) | Stability testing | Projects migrated to the beta build unchanged with the release candidate. |
| [1.0](#10-stable-release) | Stable release | Users know which programs, proofs and tools will keep working across compatible releases. |

The stages after the preview are proposed targets. The numbers refer to
Spore toolchain releases. The [language specification](https://github.com/spore-lang/spore-spec)
has its own version history. Work can overlap, but self-hosting comes before
the 1.0 freeze so that writing the compiler can still influence the language.

## Research preview

[Spore 0.0.1-alpha.4](https://github.com/spore-lang/spore/releases/tag/v0.0.1-alpha.4)
can [check a proposed implementation against an existing proof](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/docs/hole-report.md)
and [build a native application](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/README.md#create-a-unix-project).
The language and standard library are experimental. The first
[interpreter written in Spore](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/bootstrap/README.md)
evaluates a subset of already checked Core. Rust still parses the source,
checks the proofs and compiles that interpreter.

## 0.1 Language foundations

Make the boundary between proofs and execution predictable. The
[rule catalog](https://github.com/spore-lang/spore-spec/blob/v0.1/spec/rules.toml)
already describes which computations may appear in types, how equality
works, what proofs can unfold across modules and when evidence can be erased.
For rules marked `documented`, an implementation may still report `unknown`.

**Ready when** the specification identifies the supported core and provides
conformance cases for each of its rules. Cover valid programs, invalid proofs
and observable behavior such as the order of cancellation and cleanup. Run the
[conformance suite](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/tools/conformance/README.md)
through the reference interpreter and native compiler with no failed or
uncovered claims. For guarantees that go beyond individual cases, identify
what the [Agda models](https://github.com/spore-lang/spore-spec/tree/v0.1/proofs)
prove and which assumptions the compiler and host still have to satisfy.

## 0.2 Independent projects

Make Spore practical for independently maintained libraries and applications.
For example, the [UTF-8 decoder](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/examples/formats/text/src/utf8.sp)
proves that splitting the input across two reads preserves the decoder state.
An application should be able to reuse that law without depending on the
decoder's implementation.

**Ready when** a team can publish a library with its laws and a second team
can use the released toolchain to restore dependencies, check proofs, test
and ship an application from a clean machine. Have a person or coding agent
replace the library's private implementation using the editor and command
line. The original laws must still hold and the downstream application and
proofs must build unchanged.

## 0.3 Self-hosting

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
   the projects from 0.2. Both must pass and agree on accepted programs,
   rejected proofs and runtime results.

Keep the Rust implementation available for independent comparisons. A compiler
can reproduce its own mistakes when it rebuilds itself.

## 1.0 beta and RC

Freeze the proposed public language, standard library, package formats,
platform contracts and interfaces used by editors and agents. Mark any
remaining experiments explicitly. Use the beta to migrate the compiler,
libraries and applications and publish guidance for each breaking change.

**Ready when** a release candidate can rebuild itself and those migrated
projects without source or proof edits on every supported platform. Compare
diagnostics, runtime behavior, build times and memory use with the beta.
Resolve compatibility failures and publish known limits before release.

## 1.0 Stable release

Make a public compatibility commitment. Across compatible toolchain updates,
valid programs using stable interfaces keep their meaning, their proofs still
check and their locked dependencies remain usable. Publish the support policy
for each platform and explain how users can migrate if a checker bug once
allowed an invalid proof.

**Ready when** users can install the self-hosted compiler and independently
reproduce its published conformance results against the matching specification.
Keep the 1.0 compiler, libraries and applications as a compatibility suite
for future releases.

The [specification's version policy](https://github.com/spore-lang/spore-spec/blob/v0.1/README.md#规范版本)
applies separately. From `v1`, specification minor releases are limited to
compatible correctness fixes. New features and incompatible changes require
a new specification major version.

## Design history

The [earlier roadmap by subsystem](https://github.com/spore-lang/spore-evolution/blob/d06c356942219bc869e4f65d0ab2954ad8f3cc4c/ROADMAP.md)
preserves the original design targets. The [SEP index](README.md#sep-status)
tracks proposal decisions separately.
