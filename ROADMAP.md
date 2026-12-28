# Spore roadmap

Spore lets you write a program and its proof in the same language. You can
already check a teammate's or an agent's edit against a fixed proof and build
a native application. The next step is to make the matching tools available
directly from the public registry.

## Milestones

As of 2026-12-29, M1 and M2 are available in the research preview. M3–M5
can proceed in parallel. M6 and M7 are proposals for discussion.

| Milestone | Status | Depends on | Completion check |
| --- | --- | --- | --- |
| [M1 · Check a fill against a law](#m1-check-a-fill-against-a-law) | Released | — | Reject a body that returns the right type but breaks the proof. |
| [M2 · Build a native application](#m2-build-a-native-application) | Released | — | Restore a locked project once, then test and build offline. |
| [M3 · Install compatible tools](#m3-install-compatible-tools) | In progress | M2 | Install from the public index and run the tools offline. |
| [M4 · Support floats and byte buffers](#m4-support-floats-and-byte-buffers) | In progress | — | Pass the new cases in the interpreter and in native code. |
| [M5 · Export functions to WebAssembly](#m5-export-functions-to-webassembly) | In progress | — | Match scalar and batched results, including per-call failures. |
| [M6 · Review related holes together](#m6-review-related-holes-together) | Proposed | M1 | Accept two fills together only when the original laws still hold. |
| [M7 · Upgrade a project across releases](#m7-upgrade-a-project-across-releases) | Proposed | M1, M3 | Recheck a published project, its proof and its HoleReport client across releases. |

## Available in the research preview

These examples use [Spore v0.0.1-alpha.4](https://github.com/spore-lang/spore/releases/tag/v0.0.1-alpha.4)
and the sources at that tag.

### M1. Check a fill against a law

In a copy of [grow.sp](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/examples/grow.sp),
replace just the body of `grow` with `@{}`. Keep the proof of `grow(n) ~= n + 1`.
Use the hole ID from `spore check --json grow.sp` to preview a replacement.
[`spore check-fill`](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/docs/hole-report.md)
rejects `n + 2` and previews a single edit for `n + 1`. After applying the
valid edit, the program prints `42`. An outstanding hole still prevents execution.

### M2. Build a native application

On Unix, `spore new hello-app` includes a lock for `basic-cli@0.0.1-alpha.3`.
Run `spore fetch --locked hello-app` once with network access. Then
[`check`, `test`, `run` and `build`](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/README.md#create-a-unix-project)
work from local sources. The built executable prints `Hello, Spore!`.
The lock already identifies the source commit, so this works before M3.

## In progress

### M3. Install compatible tools

The [registry index](https://github.com/spore-lang/spore-registry/tree/3beb4482730d0a96a9c7e84728c8b2ec6b6d8f43)
lists `basic-cli` through `0.0.1-alpha.2`. All three tools in the index are
at `0.0.1-alpha.1` and use the old syntax.

1. Make [`basic-cli@0.0.1-alpha.3`](https://github.com/spore-lang/spore-registry/pull/15) resolvable while preserving older locks.
2. Index [`semver`, `sprout` and `utf8check` at `0.0.1-alpha.2`](https://github.com/spore-lang/spore-registry/pull/19) with locks that select that platform.
3. Start with an empty package store. Install each tool by name and run it offline. For example, after `spore install semver`, running `spx semver compare 1.0.0 2.0.0` should print `less`.

### M4. Support floats and byte buffers

The [compiler's conformance suite](https://github.com/spore-lang/spore/blob/770ad8a39d4bfdc0a42dc09cff76a6f589e764fc/.github/workflows/ci-conformance.yml)
pins `spore-spec` at `v0.1`. The following cases landed after that tag.
Both compiler changes are in draft pull requests.

- [`F32` and `F64`](https://github.com/spore-lang/spore/pull/271) require explicit conversions between widths and must preserve the specified [rounding bounds](https://github.com/spore-lang/spore-spec/blob/526dff507cf644c221b722dc7601215935df8ffa/spec/conformance/cases/dynamic/ok/float-narrow.sp).
- [`ByteBuffer`](https://github.com/spore-lang/spore/pull/272) must leave the buffer unchanged after a failed write and preserve [earlier snapshots](https://github.com/spore-lang/spore-spec/blob/526dff507cf644c221b722dc7601215935df8ffa/spec/conformance/cases/dynamic/ok/byte-buffer-snapshot.sp) after a successful one.

Finish by pinning a specification tag that includes both sets of cases and
running the Rust interpreter and native observers against it. Both runs
must report zero failed or uncovered claims.

### M5. Export functions to WebAssembly

Two draft pull requests cover this work. Start with [scalar exports](https://github.com/spore-lang/spore/pull/275)
for pure first-order functions with integer inputs. Run the generated module
in a WebAssembly engine and compare values and arithmetic failures with the
[native scalar interface](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/examples/applications.md#export-a-scalar-function-to-c).
Then check [batched calls](https://github.com/spore-lang/spore/pull/281)
against individual calls. An overflow in one row must leave the other rows'
results intact.

## Proposed next steps

### M6. Review related holes together

Today a second outstanding hole prevents a successful fill. A first test for
[multiple holes](seps/SEP-0005-hole-system.md) would give `encode` and `decode`
one hole each and fix the law `decode(encode(x)) ~= x` before either is filled.

Preview just the two replacements against one source snapshot. Recheck the
original proof with both bodies in place. If the snapshot is stale or the
proof fails, leave both functions unchanged.

### M7. Upgrade a project across releases

Choose a small public subset of the language, standard library and HoleReport
protocol. Publish its compatibility rules and a sample project with a locked
dependency and a proof. Check it with two consecutive compatible releases.
Both should build the project and accept the original proof. Introduce the
same hole in a copy of the project and verify that one unchanged client can
read reports from both versions. Document a migration for breaking changes.

## Parallel research

- **Nested cancellation.** The [cancellation example](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/examples/cancellation.sp) produces `(19, 197)` on both backends. Only the second race needs cleanup. The open question is whether the executor follows the [model](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/docs/verification.md#cancellation-and-cleanup) for arbitrary nesting, including replies that arrive during cleanup.
- **Self-hosting.** The [interpreter written in Spore](https://github.com/spore-lang/spore/blob/v0.0.1-alpha.4/bootstrap/README.md) evaluates a subset of checked Core. Rust still parses and checks the source. Measure progress by comparing each newly supported case across this interpreter, the Rust interpreter and native code. Count unsupported cases separately.

## Design history

The [earlier roadmap by subsystem](https://github.com/spore-lang/spore-evolution/blob/d06c356942219bc869e4f65d0ab2954ad8f3cc4c/ROADMAP.md)
preserves the original design targets. See the [SEP index](README.md#sep-status)
for the status of each proposal. Milestones here do not change SEP status.
