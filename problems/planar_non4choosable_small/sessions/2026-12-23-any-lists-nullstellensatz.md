# Session: any-lists-nullstellensatz (2026-12-23)

Problem: [Smallest planar graph that is not 4-choosable (beat Mirzakhani's 63)](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

- **Question:** In the apex scheme with ANY lists (not only the palette model), is there a forcing
  disk with at most 16 vertices: a near-triangulated disk Q whose boundary is the link of the
  apex z, such that for some 4-lists on Q, with z precoloured c, no proper colouring exists?
- **Hypotheses:** Same reduction as session 2026-12-20 (G = Q + z a sphere triangulation; a smallest
  forcing disk has boundary degrees >= 3 and interior degrees >= 4 in Q), so G has minimum degree 4
  except possibly deg z = 3. Lists: |L(z)| = 1, |L(v)| = 4 otherwise, colours arbitrary.
- **Why it matters:** PR 93 settled only the palette model; Mirzakhani's 63 could still be beaten in
  the apex scheme by blocks with mixed lists.
- **First experiment:** Combinatorial Nullstellensatz: a nonzero coefficient of a monomial with
  t_z = 0, t_v <= 3 in the graph polynomial of G proves every such list assignment colourable.
  Compute the coefficients from the 4-colourings of Q (Karasev-Petrov formula) mod 2^61 - 1
  (gadget_search/ns_disk.c), for every vertex of every plantri -m4 triangulation on <= 17
  vertices, and every degree-3 vertex z of plantri triangulations on <= 17 vertices whose other
  degrees are >= 4.
- **Falsified if:** the control (Mirzakhani's block plus apex) gets a certificate (impossible for a
  real gadget), or the small cases disagree with an exact polynomial expansion.
- **Stop when:** all sizes up to 17 are done; list any uncertified disks for a separate exact check.
- **Changed since earlier attempts:** first attempt at general lists.

## Outcome

No forcing disk with at most 16 vertices for any lists. ns_disk.c certified all but 19 of
11,828,059 (triangulation, apex) pairs (gadget_search/ns_summary.txt); hubsat.py decided all 19
colourable from every list assignment. They are 4 pairs with 15-vertex disks (one disk up to
isomorphism) and 15 pairs with 16-vertex disks (10 disks up to isomorphism). Controls passed (Mirzakhani's block uncertified and found
bad by hubsat.py; agreement with exact expansion up to 9 vertices). McKay's page was refused by the
machine's network settings again, so plantri came from the GitHub mirror (gadget_search/PLANTRI.md),
with the count check rerun. A plain CEGAR SAT search over lists stalled beyond 4 colours and was
replaced by the hub decomposition. Background runs died once with a worker restart; chunked runs
in /tmp with a done marker per chunk fixed that.

## Next question

Constructions other than the apex scheme: can four forcing pieces share more than an edge, or can
two apex colours be forced by one piece, so that 17-vertex pieces give fewer than 63 vertices?
