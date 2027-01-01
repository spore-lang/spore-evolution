---
sep: null
title: "Draft SEP: Record Refinement and Field Projection"
status: Draft
type: Standards Track
authors:
  - Zhan Rongrui
created: 2026-12-19
requires: []
discussion: "https://github.com/spore-lang/spore-evolution/discussions/2"
pr: "https://github.com/spore-lang/spore-evolution/pull/53"
superseded_by: null
---

> **Executive Summary**: A timestamped reading can stand in for its value, but a value cannot supply the timestamp. Keep `as super = f;` for that one-way projection. Use `refines f;` when the record can also be built from the field and erased witnesses, and replace input-only `from f;` with explicit construction.

# Draft SEP: Record Refinement and Field Projection

## Summary

Given a record `R` with a field `f: A`, can every `R` be used as an `A`? If the caller needs an `R`, is an `A` plus evidence enough to build one?

| Declaration | Basis for `R <: A` | Match `R` with patterns for `A` | Build `R` implicitly from `A` |
| --- | --- | --- | --- |
| Just `field f: A` | None | No | No |
| `type R <: A` | Inherit and satisfy the instance contract of `A` | Not by inheritance | No |
| `as super = f;` | Project `r.f` | Yes | No |
| `refines f;` | The same projection | Yes | With construction access and sufficient evidence |

The table shows what each declaration grants on its own. Refinement introduction is conditional record construction. **It does not establish `A <: R`.**

This draft targets the experimental `--next` design and uses that edition's `Int`, dependent records and `when`. The prototype does not yet parse `refines`. The examples specify proposed behavior, not a change to released syntax or fixed-width literal defaults. [Discussion #2](https://github.com/spore-lang/spore-evolution/discussions/2) covers the type system and refinement design.

## Motivation

The [prototype's `Refined` record](https://github.com/spore-lang/spore/blob/221c4dc12dc9889a4cb62b3fe693f02b5c4b63bd/crates/sporec-stdlib/next/builtin.sp#L243-L248) declares `as super = value;` and `from value;` separately. The first projects an existing field. The second allows the checker to supply other fields, including defaults, when a record is expected.

Consider the [hexadecimal seven](#choose-a-radix-explicitly) below. Under the old pair `as super = n; from n;`, `static d: Digit = hex;` preserves radix 16. Writing `static n: Int = hex; static d: Digit = n;` instead builds a new digit with the default radix 10. Both digits satisfy their range checks. The choice of radix belongs to the caller.

Removing projection as well would lose a useful property: a generic algorithm can compare readings as integers and still return the winning reading, including its timestamp.

## Guide-level explanation

### Compare a field and return the whole record

```spore
type Reading[A: Type] {
    pub field value: A;
    pub field timestamp: Int;
    as super = value;
}

fn larger[T <: Int](a: T, b: T) -> T {
    if a >= b { a } else { b }
}

static a = Reading[Int] { value: 9, timestamp: 10 };
static b = Reading[Int] { value: 15, timestamp: 20 };
static winner = larger(a, b);
static observed = (winner.value, winner.timestamp);  # (15, 20)
```

`T` is `Reading[Int]`. Only `>=` needs the integer view. Calling `larger(a.value, b.value)` instead gives `T = Int` and returns just `15`. Reject `static bad: Reading[Int] = 15;` even if `timestamp` has a default.

### Choose between inheritance and composition

```spore
type Point {
    pub field x: Int;
    pub field y: Int;
    pub method sum() -> Int { self.x + self.y }
}

type ColoredPoint <: Point {
    pub field color: Str;
}

type MarkedPoint {
    pub field point: Point;
    pub field label: Str;
    as super = point;
}

fn sum(p: Point) -> Int { p.sum() }
fn inspect(a: ColoredPoint, b: MarkedPoint) -> (: Int, : Int) {
    (a.sum(), sum(b))
}
```

`ColoredPoint` inherits the instance contract. `MarkedPoint` contains a complete `Point`, so `sum(b)` elaborates to `sum(b.point)`. It does not acquire `b.sum()` or `b.x`. Write `b.point.sum()` and `b.point.x`. Adding a member to `Point` cannot introduce a name into `MarkedPoint` through this projection.

A pattern can inspect the projected field without losing the enclosing record:

```spore
type Token { cases { case Plus; case Minus; } }

type Located[A: Type] {
    pub field value: A;
    pub field line: Int;
    as super = value;
}

fn plus_line(t: Located[Token]) -> Int {
    match t { Token.Plus {} => t.line, Token.Minus {} => 0 }
}
```

If `Located[Token]` should not satisfy `[T <: Token]`, omit the declaration and match `t.value` explicitly.

### Refine a value with evidence

```spore
type Octet {
    pub field raw: Int;
    pub erased field in_range: when (raw >= 0, raw < 256);
    refines raw;

    pub method is_slash() -> Bool { self.raw == 47 }
}

static Count = Int when self >= 0;
static Slash = Octet when (47 = self);

fn checked(x: Int) -> Octet {
    if x >= 0, x < 256 { x } else { 0 }
}
fn widen(b: Octet) -> Count { b }
fn inner(s: Slash) -> Octet { s }

static byte: Octet = 255;
static number: Int = byte;
static slash: Slash = 47;
```

`checked` uses the successful branch's evidence. Neither an unconstrained `x: Int` nor `256` suffices. Integer addition still returns `Int`; the checker chooses no wrapping, truncation or saturation policy.

`widen` projects `b.raw`, extracts the lower bound from `b.in_range` and constructs a `Count`. That does not make `Octet` a valid argument for `[T <: Count]`. In contrast, `inner` projects the existing `Octet` and preserves its `in_range` witness.

### Put identity in the base type

If `UserId` and `OrderId` both refine integers with the same positivity condition, the checker can project one and introduce the other using the same fact. The type author decides whether that substitution makes sense. The checker does not infer a business rule from the names.

For distinct identities, store an already refined value in ordinary records:

```spore
static Positive = Int when self > 0;
type UserId { pub field raw: Positive; }
type OrderId { pub field raw: Positive; }
static user = UserId { raw: 47 };
```

`UserId { raw: 0 }` lacks evidence, and `user` cannot stand in for an `OrderId` or an `Int`. To allow integer use without automatic construction, add `as super = raw;` or inherit the instance contract with `type CustomerId <: Positive;`. Inheritance alone does not grant integer patterns.

The same problem arises with indices. If `Money[c]` directly refines a nonnegative integer, the integer and proof can survive a trip from `Money[978]` to `Money[840]` while the currency changes. Refine a base that already carries the currency instead:

```spore
type Money[c: Int] { pub field cents: Int; }
type NonNegativeMoney[c: Int] {
    pub field raw: Money[c];
    pub erased field ok: when (raw.cents >= 0);
    refines raw;
}
static balance: NonNegativeMoney[978] = Money[978] { cents: 7 };
```

`balance` can be used as `Money[978]`, but not as `Money[840]` or `NonNegativeMoney[840]`. Currency conversion requires an explicit operation.

## Reference-level explanation

### Declarations

In the next-edition grammar, replace the input-field rule `FromFieldDecl` with `RefinesDecl` and remove `fromKw`. Keep `AsDecl`:

```ohm
TypeItem = RefinesDecl | DefaultMatchDecl | AsDecl | VisibleDecl<TypeMember>
AsDecl = asKw (typeKw | fnKw | superKw) ValueSignature? Initializer ";"
superKw = "super" keywordBoundary
refinesKw = "refines" keywordBoundary
RefinesDecl = refinesKw ident ";"
```

`super` and `refines` are contextual. `from` remains an ordinary identifier. Neither projection declaration binds a name or takes a visibility modifier.

1. Only the original body of a record-constructible `type` or leaf `case` may declare a base field. Allow at most one of `as super` and `refines` per view, even if both name the same field.
2. Resolve the bare name `f` after collecting, instantiating and specializing fields. It must be a public, non-erased, independent field with no level parameters of its own. An inherited field that remains independent qualifies. A property, method, `self.f`, `f.g` or call does not.
3. The field type `A` may depend on declaration parameters and the outer environment, not on other fields of this instance. In `as super: A = f;` the annotation must be definitionally equal to the field type. `refines f;` reads the type from the field.
4. For `refines` only, `f` must be the sole non-erased independent field of the complete view. Erased witnesses, derived properties and methods are allowed. `as super` permits additional runtime fields.
5. Transparent aliases preserve the declaration's identity. An ordinary subtype can use the transitive upcast but does not inherit automatic introduction or base patterns.

### Projection and coherence

Both declarations register one relation `R <: A` with conversion `(r: R) => r.f`. The target can be a type parameter, primitive, inductive root or function type. This relation participates in transitivity, generic bounds, checked variance and upward overload matching. It does not import members, default matching, `as fn` or `as type` from `A`.

For every incoming inheritance path to `R`, trace `f` back to an independent field of the source view, optionally followed by a checked upcast. Check every applicable branch of an inductive source. A stored field may have a construction default, but neither a default for an absent field nor a derived member may supply the projection:

```spore
type Reading { pub field raw: Int; as super = raw; }
type Forged <: Reading { pub property raw: Int = 42; }  # Reject
```

All paths with the same instantiated endpoints must agree by definitional equality or checked coherence evidence. A diamond projecting the same field is valid. Two different integers without such evidence are not. Neither path length nor declaration order breaks a tie. Conflicting interpretations remain errors.

### Standard refinement and conditions

Replace the two declarations on `builtin.Refined` with one. Keep the field layout, erasure and universe parameters:

```spore
pub type@<u, v> Refined[A: Type@<u>, P: A -> Type@<v>] {
    pub field value: A;
    pub erased field valid: P(value);
    refines value;
}
```

Postfix `A when C` still expands to `builtin.Refined@<u, 0>[A, self => when (C)]`. Prefix `when (C)` uses the condition's match tree with `Unit` at success and `Empty` at failure. An undecided match stays neutral. Only the postfix expansion needs the identity of `builtin.Refined`. Projection, introduction and patterns use ordinary record declarations.

`P` may be any type family. If `P(a)` remains an unknown family application, even an in-scope `p: P(a)` does not trigger a search for arbitrary data. Write `Refined[A, P] { value: a, valid: p }` explicitly.

### Introduction at a known target

1. Perform ordinary name resolution, interpretation in context and unification. If the target is unknown, retain the source type. Do not enumerate refinements to guess a generic argument or common type.
2. If the term already meets the target `R`, retain it with all its witnesses. Otherwise prefer a checked upcast. Report ambiguity or incoherence rather than falling back to construction.
3. Only if neither applies and `R` itself declares `refines f;`, check permission to construct all fields. Erasure does not grant access to private fields. Check the input against the known type of `f`, passing that context into list literals and unannotated lambdas.
4. Supply the input for `f` and a fresh hole for every other independent field. For one witness `h`, this gives `R { f: t, h: _ }`. Solve in dependency order without using field defaults or unsolved holes as evidence. Explicit record construction keeps its own default and missing-field rules.
5. Check the complete term for typing, purity, termination, safety and erasure. Insert no runtime assertion. For a dynamic check, the program supplies the branch and decides how to handle failure.

Only the supplied input may recursively introduce another refinement at a known inner target. Do not enumerate records, functions or conversion chains for the other holes. For each of projection, introduction and base-pattern expansion, revisiting a declaration requires a normalized instance that is a strict subterm of its previous instance. This permits nested refinements and rejects cycles and growing instances.

Overload selection can use registered upcasts. It cannot try refinement introduction or search for evidence to choose a candidate. Check arguments against parameter types after selecting the callee. A direct call `Int.divide(6, 2)` can succeed even though `2` cannot select an overload requiring `Int.NonZero` by introduction.

### Evidence for a stable subject

Search only for condition evidence, its refutation and `Empty`, including transparent definitions with the same `Unit`/`Empty` decision tree.

1. Use `()` if the goal reduces definitionally to `Unit`. Otherwise try directly matching parameters, local bindings and branch facts first, then direct field evidence.
2. Follow only stable projections used by the goal, including inserted projections. Unfold transparent definitions and pure aliases. For example, `b.raw` can expose `b.in_range` because that public independent field's type depends on `raw`. Do not search unrelated records holding the same integer or evaluate derived members to find candidates.
3. Without a direct solution, combine positive facts or extract independently well-scoped components along the condition tree. Keep dependent facts inside the successful path that binds their inputs. A refutation of a group does not refute each component. For `Empty`, apply a refutation to evidence of that same condition.
4. Use only the finite condition structure of the goal and available evidence. Merge definitionally equal candidates at each priority. Reject distinct solutions at the same priority. For a neutral `x`, deriving `when (x >= 0)` from `when (x > 0)` requires an explicit lemma.

Erased evidence cannot fill a runtime data position. Projecting a newly constructed refinement returns the supplied base value. The reverse trip need not preserve the original witness:

```spore
static Positive = Int when self > 0;
fn keep(p: Positive, erased h: when (p.value > 0)) -> Positive { p }
fn via(p: Positive, erased h: when (p.value > 0)) -> Positive {
    let n: Int = p;
    n
}
```

`keep` preserves `p.valid`. In `via`, the local `h` takes priority over `p.valid`. Both results project to `p.value`, but `refl(p)` cannot in general prove `via(p, h) ~= p`. Supply `p.valid` explicitly or keep `p` to preserve that witness.

`Subsingleton` neither constructs an inhabitant nor makes proofs definitionally equal. Erasure only removes runtime payload. Two `Refined[Int, x => Int]` records with `value: 47` and witnesses `12` and `99` retain the same integer at runtime but differ as complete terms.

### Evaluation, patterns and coverage

Evaluate each reached source expression once. A proof may refer to a saved `Ref.get` result, never replay the read or justify a later read with that result's evidence. Elaboration cannot force a skipped computation or discard effects that produce an erased argument. Axioms and unsolved holes cannot justify executable division or unreachable branches.

At each pattern position, expand transparent aliases and use only the projection declared by the current static view:

- `_` and `let x` apply to the whole record. An explicit pattern for that record takes precedence. Report invalid fields without retrying the pattern against the base.
- Check other numeric, tuple and constructor patterns `p` as `R { f: p, ... }`, recursing at the static type of `f`. Do not rerun the condition or inspect erased payloads.
- `if 47 = b` can use a base pattern. `if b` still requires the current type's own default match.

```spore
type NonEmpty[A: Type] {
    pub field raw: List[A];
    pub erased field ok: when (List[A].Item { ... } = raw);
    refines raw;
}
fn head[A: Type](xs: NonEmpty[A]) -> A {
    match xs { List[A].Item { value: let x, ... } => x }
}
static first = head[Int]([4, 5]);  # 4
```

In the missing empty-list branch, the type of `xs.ok` reduces to `Empty`, so the checker can insert empty elimination. Check each coverage gap separately, in source order. Only a legally accessible direct independent field of the matched record or current pattern binding can discharge a gap this way. Neutral conditions, unrelated facts and runtime assertions do not suffice. This rule also applies to ordinary records without a projection.

### Acceptance criteria

Check syntax, static judgments, complete elaborated terms and runtime results separately. In addition to the examples above:

| Boundary | Accept or preserve | Reject or prevent |
| --- | --- | --- |
| Declarations | Leaf cases, independent inherited fields, matching `as super: A` | Duplicates, private or erased bases, instance-dependent targets, `from f;` |
| Context | `[0, 255]` at `NonEmpty[Octet]`, a lambda checked against its known base arrow | Guessing an unknown target, selecting an overload by proof search |
| Evidence | The original witness on direct use, a local witness on reintroduction | Evidence for another subject, an arbitrary choice between distinct peers |
| Composition | Coherent paths and lifting through declared covariance | `Ref[Octet]` as `Ref[Int]`, fabricated projections, growing cycles |
| Evaluation | One saved read, effects of reached arguments | A second read, an eagerly evaluated skipped argument |

For examples with only a base and condition witnesses, `as super = f; from f;` can serve as a comparison on the prototype. That comparison cannot validate the new grammar, declaration restrictions, removal of old syntax or propagation of expected types into lists and lambdas.

## Human experience impact

A reader can tell whether a call may build a record by looking at the target declaration. A bare integer can still serve as a checked byte, but `decimal(7, (), ())` makes the choice of radix visible. Authors who want separate identities must keep that distinction in the base or in an ordinary wrapper.

## Agent experience impact

A migration tool must inspect the old declarations together and check the specialized field layout before suggesting `refines`. If `widen` is changed to return `b.raw + 0`, explain that the available lower bound concerns `b.raw`, not the sum. Do not repair a missing witness by adding a subtype relation, erasing a runtime field or changing the predicate.

## Structured representation / protocol impact

Preserve the distinction between projection alone and refinement in the parsed declaration. A tool explaining an elaborated use should distinguish retaining the input, projecting a field and constructing a record with witnesses. The reverse construction must not appear in the subtype graph. The kernel checks ordinary records, projections, dependent eliminations and proof terms. No new kernel primitive or wire format is required.

## Diagnostics impact

Report an invalid declaration at its base field and identify the conflicting field or dependency. For missing, ambiguous or cyclic evidence, identify the witness field and instantiated goal. For `ambiguous_evidence`, show the competing terms so the caller can supply one explicitly. Report an incoherent diamond as `E_PATH_COHERENCE`, not as a failed construction. For retired `from f;`, suggest explicit construction unless the author also intends the projection.

## Drawbacks

Input-only wrappers lose implicit calls. A second non-erased independent field rules out `refines` even if unification could determine it uniquely. Projection alone still allows arithmetic on otherwise distinct wrappers that both opt into the same integer view. A round trip through that view can also change which witness appears in a proof.

## Alternatives considered

- **Keep `from f;` or rename it `as input`.** This preserves input-only calls but also lets defaults silently choose runtime data during reconstruction. Renaming it to `refines` without changing its meaning would still not guarantee a projection.
- **Remove standalone `as super`.** Inheriting `A when true` and fixing `valid` can supply a bound, but forces a reading into the refinement layout, adds an unrelated witness and does not grant base patterns.
- **Search for user conversions.** Converting currencies or normalizing a value requires a choice the target type may not express. A named call makes that choice explicit without a global instance search.

## Prior art

The former [SEP-0001](https://github.com/spore-lang/spore-evolution/blob/d06c356942219bc869e4f65d0ab2954ad8f3cc4c/seps/SEP-0001-core-syntax.md) described postfix `when`. [SEP-0002 §4.11](https://github.com/spore-lang/spore-evolution/blob/d06c356942219bc869e4f65d0ab2954ad8f3cc4c/seps/SEP-0002-type-system.md#411-refinement-types--future-vision) explored decidable predicates and interval propagation. This draft uses dependent record fields and local evidence to introduce refinements without an interval solver.

The prototype already exercises [projection paths and generic bounds](https://github.com/spore-lang/spore/blob/221c4dc12dc9889a4cb62b3fe693f02b5c4b63bd/crates/sporec-driver/tests/next/views.rs#L244-L321) and [evidence for saved subjects](https://github.com/spore-lang/spore/blob/221c4dc12dc9889a4cb62b3fe693f02b5c4b63bd/crates/sporec-driver/tests/next/evidence.rs#L18-L101). Those behaviors can be tested independently of `refines`.

## Backward compatibility and migration

| Prototype declaration | Migration |
| --- | --- |
| `as super = f;` alone | Keep it. No construction is implied. |
| Both declarations, only erased witnesses besides `f` | Use `refines f;` if reintroduction through the common base is intended. |
| Both declarations, additional non-erased fields | Keep `as super` and construct explicitly. Check runtime uses before changing any field to `erased`. |
| `from f;` alone | Use a record literal or named function. A mechanical rename would add subtyping. |

Existing uses of postfix `when`, `Int.NonZero` and `os.Byte` keep their spelling. In `os.Path.is_absolute`, the nested pattern `47` still examines the byte's value, while `let b` would bind the complete byte.

### Choose a radix explicitly

```spore
type Digit {
    pub field radix: Int = 10;
    pub field n: Int;
    pub field lower: when (n >= 0);
    pub field upper: when (n < radix);
    as super = n;
}
fn decimal(n: Int, lo: when (n >= 0), hi: when (n < 10)) -> Digit {
    Digit { n: n, lower: lo, upper: hi }
}
static seven = decimal(7, (), ());
static hex = Digit { radix: 16, n: 7, lower: (), upper: () };
```

`seven.radix` is 10 and `hex.radix` is 16. `let n: Int = hex;` still works, but `let d: Digit = n;` fails. The explicit constructor in `decimal` may use the default.

### Infer a dependent field through a function

```spore
type Packed {
    pub field carrier: Type@<0>;
    pub field value: carrier;
}
fn pack[A: Type@<0>](x: A) -> Packed {
    Packed { carrier: A, value: x }
}
static packed = pack(47);  # carrier is Int
```

`static packed: Packed = 47;` no longer works. Neither declaration can project `value` because its type depends on this instance's `carrier`. `pack` preserves inference at the call site.

### Name the unit at construction

```spore
type Seconds { pub field raw: Int when self >= 0; }
type Milliseconds { pub field raw: Int when self >= 0; }
static delay = Milliseconds { raw: 1000 };
```

A parameter of type `Milliseconds` accepts neither `1000` nor `Seconds` directly. The `raw` field still checks nonnegativity. Adding `refines raw;` to both wrappers would also permit conversion between units.

`B.from(a)` can be an ordinary associated function. A future `a.into[B]()` spelling would describe the same explicit `A → B` operation, not its inverse. This draft adds no `into` resolution rule and no implicit calls to conversion functions.

## Unresolved questions

Should `refines` later admit additional non-erased fields uniquely determined by unification? The initial rule excludes them. A motivating example would need to preserve a fixed projection target independent of the instance and avoid implicit choices of runtime defaults.
