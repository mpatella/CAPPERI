# User guide

## 1. Select an application context

At startup, select the active application Context. The selected context determines the ObjectTypes, Algorithms, and saved Pipelines that are visible. Elements defined in ancestor contexts are inherited automatically.

## 2. Inspect or extend the catalog

Use the sidebar to inspect:

- **Object Types** — data representations/states available in the selected context;
- **Algorithms** — typed transformations between ObjectTypes;
- **Saved Pipelines** — pipelines defined in the active context or an ancestor.

Catalog elements can be added or removed through the corresponding views.

## 3. Build a pipeline

Open **Pipeline Builder** and select:

- source ObjectType;
- target ObjectType;
- optional pipeline name.

Start a composition session. At each step, the interface displays the current ObjectType, accumulated informational cost, the selected steps, and only the Algorithms returned by the backend as locally admissible.

## 4. Completion and dead ends

A session is complete when the current ObjectType equals the selected target. The pipeline can then be saved.

If no locally admissible Algorithm exists before the target is reached, the interface reports a dead end. This does not indicate that a previous step was invalid; it indicates that local validity does not imply global goal reachability.

## 5. Reuse in descendant contexts

A pipeline saved in a parent context is available in descendant contexts. CAPPERI implements this as visibility through the context hierarchy rather than by duplicating the saved pipeline.
