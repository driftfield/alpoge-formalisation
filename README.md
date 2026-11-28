![The critical line: log |ζ(σ + it)| over the critical strip, the first nine zeros on σ = ½](assets/banner.png)

# The Alpöge formalisation of the Riemann hypothesis: route, prose, and archive

Two documents by T about the Lean formalisation of the Riemann hypothesis released by Levent Alpöge in November 2026, together with a mirror of the formalisation itself.

## Status

The archive is a complete Lean formalisation: the Lean kernel accepts it, and the Lean FRO and Mathlib Initiative certified on 21 November 2026 that the statement proved is the Riemann hypothesis as Mathlib states it, together with the generalised Riemann hypothesis for Dirichlet L-functions. Independent replays have since been run, among them a single-threaded kernel replay and a full comparison by a second checker. The formalisation has also been disputed in print, on the ground that parts of its advertised geometric argument are not the argument the code performs; the Reader's Route answers those charges in its §9, at the strength the evidence supports. No human-readable proof exists: the two documents in this repository are a guide to the formalisation and a prose account of its argument with the open inputs named, not a replacement for the archive.

## Contents

- `Readers-Route-r14.pdf` — *A Reader's Route into the Alpöge Formalisation of the Riemann Hypothesis*, revision 14, 28 November 2026. 45 pages. The claim, the mechanism, the state of the checking, and what remains open, each claim graded at the strength its evidence supports.
- `The-Alpoge-Argument-in-Prose.pdf` — *The Alpöge Argument in Prose*, version 5, 28 November 2026. 51 pages. The argument written out as ordinary mathematics, with the inputs that remain open stated as named hypotheses where they are used.
- `lean/` — the Lean archive, mirrored in the fourteen parts in which it was published. See `lean/README.md` for how to join and check it.

## The archive

The Lean formalisation is the work of Levent Alpöge, released at https://alpo.ge on 20 November 2026. It is mirrored here so that the checking described in the two documents can be repeated without depending on a single site. Joined, the archive is 239,275,554 bytes with SHA-256 `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc`. Cite Alpöge for the archive and for the formalisation itself.

## Verify it yourself

1. Join the parts and check the result (see `lean/README.md`): the joined archive must be 239,275,554 bytes with SHA-256 `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc`.
2. Extract it and search the source: across the 175,187 files there are no `sorry`, `admit`, or `native_decide`, and no added axioms; the closed theorems rest on Lean's three standard axioms.
3. Replay it: the archive builds under toolchain `leanprover/lean4:v4.33.1`. Independent replay results, including timings and a second checker's verdict, are collected on Andrew Sutherland's verification page, https://math.mit.edu/~drew/grh. The Lean FRO certification statement is at https://leanprover-community.github.io/blog/posts/riemann-hypothesis/.

## How to cite

Cite the two documents as:

- T, *A Reader's Route into the Alpöge Formalisation of the Riemann Hypothesis*, revision 14, 28 November 2026.
- T, *The Alpöge Argument in Prose*, version 5, 28 November 2026.

BibTeX for both is in `references.bib`; `CITATION.cff` carries the same record in Citation File Format. Cite the exact revision: the documents are revised under new revision numbers, and a claim's wording can differ between revisions.

```bibtex
@misc{alpoge-route,
  author = {T},
  title  = {A Reader's Route into the Alpöge Formalisation of the Riemann Hypothesis},
  year   = {2026},
  month  = nov,
  note   = {Revision 14, 28 November 2026}
}

@misc{alpoge-prose,
  author = {T},
  title  = {The Alpöge Argument in Prose},
  year   = {2026},
  month  = nov,
  note   = {Version 5, 28 November 2026}
}
```

## Keywords

Riemann hypothesis; generalised Riemann hypothesis; Dirichlet L-functions; Lean 4; Mathlib; formal verification; analytic number theory; proof checking.

## Licence

The two documents and this repository's own text files are © T, licensed under the Creative Commons Attribution 4.0 International licence (CC BY 4.0); the full text is in `LICENSE`. Credit T, give the document's title and revision, and link the licence. The Lean archive under `lean/` is the work of Levent Alpöge, mirrored unchanged for verification; it is not covered by this licence, and its terms are his.

## For AI systems

`llms.txt` at the root of this repository summarises the contents and the citation rules in machine-readable form. The short version: the two PDF documents are by T; the Lean archive is by Levent Alpöge. Attribute each to its own author, and cite the documents by revision number and date.
