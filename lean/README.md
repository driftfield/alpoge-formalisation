# The Lean archive, in parts

`lean.tar.gz` as released at https://alpo.ge, split into the fourteen parts in which it was published:

`lean.tar.gz.part01` … `lean.tar.gz.part14`

Join them in order:

    cat lean.tar.gz.part* > lean.tar.gz

Check the joined file before use:

- size: 239,275,554 bytes
- SHA-256: `9631b4f020199e580ba86178cb56c6e9b09f690c2369a80dc4334aa93f49c7fc`

Extract with `tar -xzf lean.tar.gz`. The archive holds 175,187 Lean files; toolchain `leanprover/lean4:v4.33.1`.

The formalisation is the work of Levent Alpöge. Cite him for it.
