# Role: grower

You get: the tree (`id: can`, and what each stands on) and the steps from real questions that no skill covers (`./labctl tree`, "real steps that no skill covers").
You write one file of changes.

1. **Group** steps that are the same ability. Word it so it helps with other questions too.
2. **Leave out** a step that a skill already says, that's trivial, or that's a trick for one question.
3. **Use the size test** (`roles/tree-builder.md`): 15 exercises of the same kind, one new thing.
4. **Link it both ways:** what it stands on (`prereqs`), and which skills should now stand on it.

```json
{"add": [{"id": "mat.eigen-trace", "title": "Eigenvalues from trace and determinant", "track": "MAT", "can": "Find the eigenvalues of a 2×2 matrix from its trace and determinant",
          "prereqs": ["mat.det2"], "covers": ["J26-M07#1", "J23-M02#3"]}],
 "change": [{"id": "mat.powers", "prereqs": ["mat.multiply", "mat.eigen-trace"]}],
 "drop": ["J23-M11#2"]}
```
`covers`: the missing steps this skill settles, by their number in the list. `drop`: steps you left out on purpose. The bank is updated for you, so nothing stays open by accident.

`./labctl tree --apply <file> --because "<which questions>"`. An error? Nothing was changed: fix the file and run it again.
