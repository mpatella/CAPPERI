# Validity guarantees and current limitations

This document states precisely what the current CAPPERI release validates.

## Definitions

Let the active context be `c`. Let `Anc(c)` contain `c` and all of its ancestors.

An ObjectType or Algorithm is **visible** in `c` if it is declared in a context belonging to `Anc(c)`.

For a current pipeline state with current ObjectType `u`, an Algorithm `a: s -> t` is **locally admissible** if:

1. `a` is visible in the active context;
2. `s = u` under the current exact ObjectType-equality rule.

A sequence of selected Algorithms is **compositionally valid** if every selected Algorithm was locally admissible at the point where it was appended. Repeated ObjectTypes and repeated Algorithms are permitted.

## Local validity is not goal reachability

CAPPERI does not currently perform a global graph search to prove that the selected next step still lies on a path to the requested target ObjectType. A locally valid sequence can therefore end in a state with no admissible outgoing transformation before the target is reached. Such a session is reported as a dead end/stuck state.

This distinction is central to the human-guided design: the system prevents locally invalid operations but does not claim to optimize or globally solve the path-to-goal problem.

## Repetition and cycles

The revised release does not prohibit revisiting an ObjectType or reusing an Algorithm. Such repetitions may be meaningful for iterative preparation. A Pipeline is represented as a finite ordered sequence and is therefore modeled as a **finite typed walk** over the context-scoped transformation graph. The previous API-level visited-ObjectType filter was an unnecessarily conservative restriction and has been removed.

The term *validity* therefore does not mean graph-theoretic acyclicity. It means contextual admissibility plus exact local type compatibility for every appended step. Operational safeguards against unbounded interactive sessions can be introduced independently of this semantic rule.

## Parameterized ObjectTypes

The current runtime ObjectType implementation uses name equality. Parameters are not represented as first-class compatibility constraints in this release. Any parameterization used in example configurations is encoded in distinct ObjectType names/descriptions rather than by a formal parameter-subtyping relation.

Accordingly, semantic subsumption, coercion, range constraints, multi-input/multi-output ports, branching, loops, and exception handling are outside the current implementation scope.

## Pipeline inheritance/reuse

Pipelines saved in a context are visible from a descendant context because retrieval filters saved pipelines by the active context plus its ancestors. Reuse therefore follows the same ancestor-visibility rule as ObjectTypes and Algorithms. The stored pipeline itself is not physically copied into descendants.
