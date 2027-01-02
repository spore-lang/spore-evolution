# Spore glossary

[SEP-0000](seps/SEP-0000-process.md) defines the proposal process.

## Proposal process

- **Pitch** — An idea shared for public feedback before someone writes a formal proposal.
- **Discussion** — The public thread where contributors review a pitch and its alternatives.
- **Spore Enhancement Proposal (SEP)** — A design document that records a proposed change to Spore and the reasoning behind it.

## Language design terminology (English and Simplified Chinese)

Across `spore`, `spore-spec`, `spore-evolution`, and `spore-lang.dev`, use the following bilingual pairs consistently:

- Render `dependently typed` (no hyphen) as **依值类型** in Chinese prose (**依值类型语言**, **依值函数**, **依值对**), keeping **依赖** exclusively for package/dependency graphs, verb dependencies on values/terms, and cubical dependent composition (`依赖合成`) or dependent paths (`依赖路径`).
- Translate `axiom` declarations as **公设** (reserving `公理` only for standard mathematical axioms), `Provider` as **提供者**, `refinement type` as **精化类型**, `reduction` as **归约**, `HostHandle` `generation` as **代次**, and `@{}` holes as **显式洞** or **类型洞** (distinct from `_` **推断占位符**).

### Type theory, universes, and equality

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| dependently typed language | — | 依值类型语言 | No hyphen in `dependently-typed` |
| dependent type / dependent type family | — | 依值类型 / 依值类型族 | Type that depends on a value or term |
| dependent function / dependent pair | `(x: A) -> B(x)` | 依值函数 / 依值对 | Standard MLTT function and Sigma pair |
| universe / universe level | `Type@<u>`, `Level` | 宇宙 / 宇宙层级 | Non-cumulative (`非累积层级`) |
| definitional equality / reduction | `≡` | 定义相等 / 定义归约 | Pure contexts only; spell `归约`, not `` `规约` `` |
| identity type / identity evidence | `~=`, `Id`, `refl` | 同一类型 / 同一性证据 | Works on both Kan and non-Kan carriers |
| cubical path / path type | `~~`, `Path[A, a, b]` | 立方路径 / 路径类型 | Kan carriers only, with endpoint boundaries |
| dimension / face condition / boundary | `@i`, `@[i = 0 => a]` | 维度 / 面条件 / 边界 | Structural context separate from ordinary values |
| Kan type / Kan carrier | `coe`, `hcom`, `com`, `Glue` | Kan 类型 / Kan 载体 | Excludes `~>`, `Ref`, and `HostHandle` |
| transport / univalence / equivalence | `Id.transport`, `Equiv` | 运输 / 单价性 / 等价 | Explicit equivalence and transport operations |
| boolean equality | `==` | 布尔相等 / 值比较 | Returns `Bool`, not a proof type |

### Purity, evaluation, and termination

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| purity / purity lattice | `Purity`, `Pure`, `Runtime` | 纯度 / 纯度格 | Two-point static join semilattice (`Pure <= Runtime`) |
| pure arrow / pure total function | `->` | 纯箭头 / 纯全函数 | No runtime effects, provably terminating |
| runtime arrow / runtime function | `~>` | 运行时箭头 / 运行时函数 | Permits `Ref`, host calls, unbounded recursion |
| purity polymorphism | `[p: Purity]`, `-[p]->` | 纯度多态 | Solved to least upper bound at call sites |
| structural recursion / termination measure | `decreases m` | 结构递归 / 终止度量 | Checked explicitly even when written on `~>` |
| language safety | `S-safety` | 语言安全 | No traps, exceptions, or undefined behavior |

### Records, inductive branches, and subtyping

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| record / record type | `type T { field ... }` | 记录 / 记录类型 | `type T {}` is an empty constructible record |
| inductive branch type / branch | `cases { ... }` | 归纳分支类型 / 分支 | Introductory docs may note similarity to enums |
| instance member / container-side binding | `field`/`method` vs `static`/`fn` | 实例成员 / 容器侧绑定 | Separate namespaces; may share names |
| receiver / member specialization | `self`, `Self` | 接收者 / 成员特化 | Derived `method` and `property` bind `self` |
| subtype relation / path coherence | `<:` | 子类型关系 / 路径一致性 | Declared on the head; all paths must agree |
| upward projection / refinement inheritance | `as super` / `refines` | 向上投影 / 精化继承 | `refines` enables automatic introduction |
| default interpretation | `as type`, `as fn` | 默认解释 | Single-step elaboration at target sites |
| overload set | `overload` | 重载集 | Closed static candidate set, not a first-class value |

### Refinements, holes, and erasure

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| refinement type / refinement condition | `T when P(self)` | 精化类型 / 精化条件 | Prefer `精化`, not `` `细化` `` |
| condition evidence | `if`/`when` | 条件证据 | Synthesized local evidence from guards/branches |
| typed hole / explicit hole | `@{}` | 类型洞 / 显式洞 | Retains open obligation for humans and Agents |
| inference placeholder | `_` | 推断占位符 / 匿名模式 | Unification/synthesis request; distinct from `@{}` |
| erasure / erased parameter | `erased` | 擦除 / 擦除形参 | Checked before runtime removal; order preserved |
| axiom | `axiom` | 公设 | Pure logical assumption; unusable at runtime |
| primitive | `primitive` | 原语 | Registered core library or kernel construct |

### Modules, visibility, and unfolding

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| visibility | `pub`, `pub(...)` | 可见性 | Controls naming access only |
| unfolding / open definition | `open`, `pub open fn` | 展开 / 可展开定义 | Explicit opt-in for cross-module proof unfolding |
| specification / contract | — | 规格 / 契约 | Signatures and proofs exposed to callers |
| conformance suite / observation | `conformance` | 符合性套件 / 实现观察 | Spec sets expectations; compilers emit observations |

### Structured tasks and state machines

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| task / task tree | `task.Task[Req, Reply, A]` | 任务 / 纯任务树 | Pure well-founded data; sugared by `task { ... }` and `await` |
| cleanup | `task.Cleanup[Req, Reply]` | 清理 | Non-cancellable release sequence |
| structured concurrency primitives | `Bracket`, `Race`, `All` | 作用域资源获取 / 竞争 / 并行汇集 | Scoped waiting and cancelling the remaining branch |
| pure state machine | `task.Machine` | 纯状态机 | Long-lived transitions driven via `task.run_machine` |
| driver | `task.Driver` | 驱动 | Runtime callbacks (`submit`, `poll`, `wait_any`, `cancel`) |
| ticket | `task.Ticket` | 凭证 | Unforgeable single-completion token |

### Platforms, hosts, and memory model

| English | Syntax | 中文（简体） | Boundary / Notes |
| --- | --- | --- | --- |
| application / platform / host / launcher | `spore.toml`, `host.toml` | 应用 / 平台 / 宿主 / 启动器 | Separate roles from interface to I/O execution |
| provider | `[provider]`, `ports.Provider` | 提供者 | Supplies platform host operations |
| external function | `pub extern fn` | 外部函数 | Top-level monomorphic `~>` declaration in host module |
| host handle / generation / stale handle | `HostHandle`, `HandleResult` | 宿主句柄 / 代次 / 过期句柄 | Spell `代次`, avoiding `` `代际` `` for slot handles |
| capability / grant | `--allow-*` | 能力 / 授权 | Granted per instance by the launcher, never manifests |
| mutable cell | `Ref[A]` | 可变单元 | Explicit shared acyclic cell (`~>`, instant RC) |
| cyclic type / SCC | `cyclic type`, `rec { ... }` | 循环类型 / 强连通分量 | Immutable cyclic graphs collected as whole SCCs |
| value-semantic byte array | `ByteArray` + `bytes` | 字节数组 | Pure value semantics (`->`) with in-place write when `RC == 1` |
