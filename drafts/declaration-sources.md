---
sep: null
title: "Draft SEP: Declaration Sources and Assumption Tracking"
status: Draft
type: Standards Track
authors:
  - Zhan Rongrui
  - Codex
created: 2026-11-28
requires:
  - 0
discussion: "chatgpt-conversation://6b06448c-5cc0-83ea-9da3-46c52d5eea42"
pr: null
superseded_by: null
---

# Draft SEP: Declaration Sources and Assumption Tracking

> **Executive Summary**: A `fn` or `static` declaration can take one source modifier, `axiom` or `primitive`, after its optional visibility. An axiom introduces a typed assumption, while a primitive binds a signature to rules supplied by the theory. Executable builds reject reachable uses that may need an axiom's value after erasure. Missing ordinary definitions are errors, and the diagnostic suggests adding `axiom` only to eligible declarations whose uses are known to be erased.

## Summary

函数和静态值的声明先写可选的可见性，再写可选的 `axiom` 或 `primitive`，然后写 `fn` 或 `static`。例如，`pub axiom fn f(x: A) -> B;` 声明一个公开的公设函数，`axiom static a: A;` 声明一个私有的公设值。普通的 `fn`、`static` 和局部 `let` 可以先声明，所属作用域检查结束时必须有兼容定义。独立定理和引理用普通的 `fn` 或 `static` 给出证明体。

2026-11-29 的 Spore Spec 已将 `G-axiom` 和 `G-primitive` 的修饰符语法同步到文法、CST 和符合性案例。`S-axiom` 和 `S-definition-completeness` 分别规定公设语义和普通声明补全。本草案还规定公设依赖报告、生成可执行代码的错误条件和缺定义时的修复建议。外部函数沿用草案中的 `extern fn` 形式。元数据中的讨论链接指向设计来源，正式 SEP 评审还需要公开讨论链接。

## Motivation

声明 `axiom fn test(x: Bool) -> Bool;` 后，可以谈论 `test(true)` 的性质。检查器知道该项有类型 Bool，归约停在 `test(true)`。要执行 `if test(true) { 1 } else { 0 }`，程序却必须取得一个布尔值才能选分支。如果只给警告，构建会成功，调用者直到运行时才发现这里没有实现。若只是漏写了普通函数体，作者更应在检查声明时就看到错误。

## Guide-level explanation

无体的函数声明以分号结束，有函数体的定义沿用结果块写法。`fn f(x: A) -> B;` 先登记签名，其定义可以稍后出现在同一作用域。一个已通过完整性检查的绑定有以下四种来源。

| 示例 | 来源 | 内核检查与程序执行 |
| --- | --- | --- |
| `axiom fn test(x: Bool) -> Bool;`、`pub axiom static b: Bool;` | Assumed | 可在类型和证明中引用。没有定义归约规则，也没有可执行的实现。 |
| `fn keep_bool(x: Bool) -> Bool { x }` | Defined | 检查 Spore 函数体，依照普通定义的规则归约。 |
| `pub primitive fn negate(x: Bool) -> Bool;`、`primitive static truth: Bool;` | Primitive | 假设示例理论已登记这两个原语。按其规则，`negate(true)` 归约为 `false`，`truth` 归约为 `true`。 |
| `extern fn host_test(x: Bool) -> Bool;` | Extern | 检查时保留符号。目标后端通过外部绑定调用实现。 |

下面的模块里，`==` 形成 Prop 中的 Eq。`keep` 原样返回第一个参数，函数体没有使用第二个参数。分别请求执行两个入口时，草案要求以下结果。

```spore
module sample {
    axiom fn test(x: Bool) -> Bool;
    axiom fn test_id(x: Bool) -> test(x) == x;

    fn keep(x: Bool, _: test(x) == x) -> Bool { x }
    fn certified() -> Bool { keep(true, test_id(true)) }
    fn observed() -> Int { if test(true) { 1 } else { 0 } }
}
```

| 检查对象 | 传递依赖的用户假设 | 作为可执行入口 |
| --- | --- | --- |
| `test_id` | `test`（在类型中）、`test_id`（显式公设） | 此处只作为证明实参使用 |
| `certified()` | `test`、`test_id` | 检查证明后擦除该实参，返回 `true` |
| `observed()` | `test` | 编译错误，分支条件需要 `test(true)` 的值。依赖路径为 `sample.observed → sample.test` |

`test_id(true)` 提供命题等式的证据，并未给 `test` 增加归约规则。若要执行 `observed()`，可以把模块开头的两条公设替换为普通定义。下面保留了 `test` 的前向声明，然后提供函数体。此时 `observed()` 返回 `1`，`certified` 的用户假设集合也变为空集。

```spore
fn test(x: Bool) -> Bool;
fn test(x: Bool) -> Bool { x }
fn test_id(x: Bool) -> test(x) == x { path_to_eq(refl) }
```

## Reference-level explanation

### 修饰符顺序

已有的 `VisibleDecl` 读取最前面的可见性。省略时按现行规则为私有，也可写 `pub` 或受限的 `pub(package.internal)`。`axiom` 和 `primitive` 共用一个可选位置，至多选一个。出现其中任何一个时，后面必须是 `fn` 或 `static` 的完整签名，以分号结束。下列 `ModifiedDecl` 接受带来源的函数或值签名。

```ohm
ModifiedDecl = SourceModifier fnKw NameBinder FunctionSignature ";"   --function
             | SourceModifier staticKw NameBinder ValueSignature ";"  --value
SourceModifier = axiomKw | primitiveKw
FunctionSignature = TypedParams ResultAnnotation<Expr>
ValueSignature = colon Expr
primitiveKw = "primitive" keywordBoundary
```

`axiom static p: P;` 声明一个可按名字引用的值，`axiom fn p() -> P;` 声明一个按 `p()` 调用的零参函数。两种修饰符均不接受初值或函数体。普通定义仍可写成 `static p: P = proof;` 或 `fn p() -> P { proof }`。

### 声明完整性与显式公设

1. 对普通 `fn`、`static` 和 `let`，先在所属作用域内按名字收集声明和定义，再核对类型、参数、层级及可见性。缺少唯一兼容定义是静态错误，未引用和仅用于证明的声明也要检查。内层同名定义不能补全外层声明。签名冲突、重复定义、非法递归和未解目标保留各自的诊断。
2. `axiom fn` 和 `axiom static` 的分号即完成公设声明，检查器记录来源 Assumed。公设可以假定数据、类型或证据存在，例如 `axiom static A: Type@<0>;`。使用公设的项保留逻辑依赖。公设不接受后续同名补全或用户附加的计算规则。要提供实现，应移除 `axiom`，给原 `fn` 写函数体或给原 `static` 写初值。
3. 模块、类型、关联补全体和结果块依照 `S-axiom` 的名字与作用域规则引入公设。局部公设只能在词法作用域内引用。函数参数由调用者提供。`type T;`、`module m;` 和 `case C;` 是完整的空体定义。
4. `field proof: P;` 或无体的 `method` 可以声明实例应满足的成员要求。检查归属时应找到具体成员、合法的默认实现或显式给出的证据。若证据引用公设，依赖进入报告。类型项归属的补全体按原有规则用普通 `static`／`fn` 补全成员。`@{}` 是待解决的目标，按原有规则检查。

### 可执行代码何时拒绝公设

生成代码时，对请求执行的入口和要求生成可调用代码的导出，分析合法擦除之后的可达引用。如果某个引用需要公设的值，或者分析不能排除它在运行时需要该值，编译器必须报错。间接调用、跨模块调用及高阶函数的实参遵循同一规则。只在已擦除的类型注解、已擦除的实参或从这些入口不可达的代码中出现的公设允许保留。仅检查证明或产出类型接口时，可以记录假设和运行依赖，留待请求可执行代码时检查。

### 缺定义时何时建议改成公设

缺定义的主诊断始终指向待补全的普通声明，建议提供函数体或初值。如果原声明是允许引入公设的 `fn` 或 `static`，且检查器能确认它的所有用途都会擦除，才附加“若有意引入逻辑假设，可加 `axiom`”。建议只在 `fn` 或 `static` 前插入 `axiom`，保留已有可见性、名字、参数、类型和分号。例如，满足该条件的 `pub static p: P;` 应提示 `pub axiom static p: P;`。局部 `let` 缺初值只提示补定义。

检查器可以利用签名定位用途。对私有且用途已知的绑定，可以逐一核对其用法。对有外部调用者的绑定，需要由已检查的接口保证擦除。仅在当前入口不可达、没有搜到调用者、返回类型看似证明，都不足以给出这条建议。只要有一个用途可能需要运行时值，就只建议补定义。把待证义务改成假设需要作者显式选择。

### 原语和外部实现

`primitive fn` 按函数签名绑定原语，`primitive static` 按值的类型绑定原语。两者都核对当前理论登记的身份和签名，并按登记的规则计算。未知的原语或不匹配的签名在检查时出错。外部函数使用 `extern fn`，有可见性时写作 `pub extern fn`，声明以分号结束。每个绑定有唯一来源。外部函数把运行契约交给目标后端，定义相等检查不执行宿主代码。宿主效果和未经验证的外部契约也不能成为封闭证明的证据。

若立方理论采用 `transp`，原语登记项需给出带维度的类型规则、使用条件和归约。例如按 Cubical Agda 的规则，类型族 A 必须在指定面 φ 上沿运输维度定义恒定，因而 `transp(A, 1, a) ↦ a` 保持类型。普通运输取 φ = 0，仍依靠各类型构造的计算规则。这里使用数学记号，维度和面沿用 Spore 的专用语法。如果采用原始 `comp`，普通运输可以用空侧面的组合定义。`coe` 可作为派生函数。把规则存放在理论文件中或直接实现在检查器内，都要求内核能够应用或核验用于判等的规则。[Cubical Agda 的 transport](https://agda.readthedocs.io/en/stable/language/cubical.html#transport)

## Human experience impact

读者在声明处即可看到哪些名字由作者假定。漏写函数体时，诊断定位前向声明。执行 `observed()` 时，诊断首先定位 `if` 条件中需要布尔值的调用，再关联到 `test` 的公设声明。报告这两个位置能帮助作者决定在哪里引入实际计算。

## Agent experience impact

工具可以区分“在这些假设下已经赋型”和“已经获得封闭证明”。填洞应交付通过检查的项，并报告它引入的假设。把普通定义改成只留签名和分号会触发完整性错误。给声明加上 `axiom` 会改变依赖它的证明所用的假设，审阅时应显示这项变化，编辑器不自动应用该建议。

## Structured representation / protocol impact

语法树分别保留原声明的种类（`fn` 或 `static`）、可见性和来源修饰符。每个独立的全局值或函数绑定导出来源（Assumed、Defined、Primitive 或 Extern）、限定名和经过检查的签名。普通声明在匹配到定义之前仍是待补义务，不能作为检查完成的接口导出。逻辑依赖从目标的类型和项出发，沿实际引用的声明、隐式实参和检查所用证据传递收集。遇到显式公设，记录其身份并继续检查其类型的依赖。局部公设也按其绑定身份追踪。递归组按集合并集求稳定结果。

每个可执行入口的依赖报告应保留运行时取值的位置、所引用绑定的身份和一条可达路径。分开编译时，接口需要保留足以追踪依赖和判定参数是否擦除的信息。Prop 的证明无关性本身没有规定运行时擦除，Type 中的 Path 可能经 `coe` 参与计算。报告分别列出用户假设、使用的受信原语与规则版本、外部契约和目标绑定。签名、定义体、擦除信息、原语规则或目标绑定变化时，重新核对受影响的结果。

## Diagnostics impact

| 检查场景 | 诊断与结果 |
| --- | --- |
| 在示例中移除 `test_id` 的 `axiom`，保留分号但未给函数体 | **错误**「`test_id` 已声明但缺少定义。请补充函数体。」该函数是私有的，唯一调用位于已确认擦除的实参位置，可附加「若有意引入假设，可写 `axiom fn test_id(x: Bool) -> test(x) == x;`。」 |
| 在示例中移除 `test` 的 `axiom`，保留分号但未给函数体 | **错误**「`test` 已声明但缺少定义。请补充函数体。」`observed` 的分支需要其返回值。 |
| 另一个库只声明 `pub fn callback(x: Bool) -> Bool;`，未知外部调用方式 | **错误**「`callback` 已声明但缺少定义。请补充函数体。」 |
| 保留示例的两条显式公设，分别请求执行两个入口 | `certified()` 正常生成，无警告。`observed()` **错误**「分支条件需要 `test(true)` 的值，但 `test` 是公设，没有计算规则。」附公设声明位置和依赖路径。 |
| 只检查类型或证明 | 允许显式公设，报告所选项的传递假设。若额外请求封闭证明，则要求用户假设集合为空、证明义务已完成且仅依赖理论认可的基础。 |
| 可执行入口需要原语或外部函数 | 必需的原语缺少目标执行支持或 `extern` 缺少目标绑定时，报错并指出入口及相应实现来源。 |

若运行时确实需要一个已声明为公设的值，诊断可以建议把公设替换为普通定义，或将具体实现作为参数传入。在公设后追加同名定义会触发重复定义错误。

## Drawbacks

可执行性检查采用保守分析。一个跨模块回调可能实际从未被调用，但如果导出的运行时接口允许调用它，检查器仍需拒绝依赖公设值的实现。同样，缺少擦除信息会使部分纯证明用途只得到“补充定义”的建议。显式原语还要求理论与实现共同维护内核归约和目标执行行为。

## Alternatives considered

先前草案曾让未补全的普通签名自动成为公设。这会使作者仅仅删掉证明体就能通过类型检查，同时改变所有调用者的逻辑依据。也考虑过在生成可执行代码时只给警告，再让程序执行到公设时中止。这会把构建时已知的缺失实现留给最终调用者。对每处显式公设一律警告则会把数学上有意引入且已擦除的假设也标成问题。

## Prior art

Agda 的 `postulate` 提供带类型但无定义体的项。`primitive` 可以参与内核计算，FFI 通过特定后端的编译指令连接宿主定义。Spore 草案允许 `fn` 和 `static` 各自选择 `axiom` 或 `primitive` 修饰符，外部函数写作 `extern fn`。[Agda Postulates](https://agda.readthedocs.io/en/stable/language/postulates.html) · [Cubical primitives](https://agda.readthedocs.io/en/stable/language/cubical.html#appendix-cubical-agda-primitives) · [Agda FFI](https://agda.readthedocs.io/en/stable/language/foreign-function-interface.html)

Agda 的运行时无关性文档展示了受类型检查约束的擦除位置。Lean 也在要求编译的定义依赖无可执行代码的常量时报错，并给出该依赖的名字。这里采用 Spore 自己的声明与擦除规则。[Agda Run-time Irrelevance](https://agda.readthedocs.io/en/stable/language/runtime-irrelevance.html) · [Lean 可执行代码诊断](https://lean-lang.org/doc/reference/latest/Error-Explanations/About___--dependsOnNoncomputable/)

## Backward compatibility and migration

使用旧版 Spore Spec 独立公设写法的源码需要迁移。函数签名在 `axiom` 后插入 `fn`，值签名在 `axiom` 后插入 `static`。例如，零参函数迁为 `pub axiom fn p() -> P;`，同类型证据的值声明迁为 `pub axiom static p: P;`。保留原来的可见性、层级参数、泛型参数与分号。已补全的普通前向声明和带证明体的函数可直接沿用。只有普通签名的示例仍需补定义，或由作者在确实有意假定时显式加上 `axiom`。

文法验收应覆盖两种修饰符分别配合 `fn` 和 `static`，以及私有、公开和受限公开三种可见性。应拒绝独立使用来源修饰符、把 `pub` 放在来源之后、叠加来源、修饰 `let`、附带实现或省略声明分号。静态与执行检查可用上述模块分别验收逻辑依赖集合、两个入口的执行结果或诊断，以及去掉公设修饰符并补全定义后的行为。缺定义的建议应覆盖已擦除、确定需要值、外部用途未知三种情形。原语签名和外部绑定各按其来源验证。Lab 既有演算格式及历史证据仍按各自版本解释。

## Unresolved questions

接口中如何编码和跨模块验证擦除信息，随擦除方案确定。外部符号名、链接约定、效果签名和具体 ABI 随后端设计确定。立方理论最终采用哪组 Kan 原语仍是独立的设计选择。
