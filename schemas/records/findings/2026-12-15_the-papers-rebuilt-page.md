# The paper's page rebuilt on 2026-11-29: dead citations, and two statements that changed

What was found on 2026-12-15, reading the ontology of buffer-stock models against the paper's published page,
<https://llorracc.github.io/BufferStockTheory/>, as rebuilt on 2026-11-29 (its last modification 16:59:02 UTC). The
earlier publications compared are the commits of the paper's public repository's `gh-pages` branch of 2026-11-14
(ed85f40), 2026-11-16 (6410b47) and 2026-11-21 (a4cc50a).

## Dead citations on the fork's main

- **The rebuild changed the page's anchors.** Leaving out the ids a build generates (ten random characters with a
  capital, `fnref-*`, `headlessui-*`), the page of 2026-11-21 had 508 anchors and the rebuilt page has 413: 219 dropped
  and 124 added.
- **On the fork's main (b9f577d), 32 of the ontology's 235 links to the page are dead:** 14 anchors, cited in 30 rows.
  Every one of the 14 is present in all three earlier publications, so each was live when its row was written.
- **Why the ontology's tests did not see it:** they check each citation against `bst-anchors.txt`, the list of the
  page's anchors kept beside the ontology, and that list was older than the rebuild.
- **The repair**, made on the fork's local branch for the next shared work, reaches main with that branch (on main since
  2026-12-19, by #51 [model-side]):
  - `bst-anchors.txt` rewritten from the rebuilt page: 413 anchors, capitals kept;
  - the anchor pattern in the source schema widened to admit capitals, since the page now writes two citation anchors
    with them;
  - a new test that each citation links to an anchor of the list in the anchor's own case;
  - the 32 citations remapped as below, by reading what each row cites in both publications.

| anchor dropped | now cited as |
|---|---|
| `wric` | `ass-wric` |
| `fvac` | `ass-fvac` |
| `ric` | `rpfacdefn`, or `ass-ric` in `mst-stationary-distribution` |
| `apfac` | `eq-apfac` |
| `limiting-mpcs` | `lemm-mpc` |
| `sufficient-conditions-for-non-degenerate-solution` | `thm-convgtobellman` |
| `growth-impatience-implies-harmenberg-impatience`, `claim-gicimpliesharmimp` | `sec-appxharmimpgic` |
| `vafacdefn` | `subsec-gictheorysetup`, and for `fvac-implies-fvac-pf` also `table-comparison` |
| `claim-pfconspc` | `subsec-pfuncon`, `pfbproofs` |
| `collective-stability` | `balgrostablesolve`, `fn-a-third-stable` |
| `cite-mstincfluct` | `cite-mstIncFluct` |
| `cite-ma2022`, `cite-maunboundeddp` | `cite-maUnboundedDP` |

After the repair every link the generator writes resolves against the rebuilt page's ids, and the ontology's tests
pass. No cited anchor of the ontology moved silently, to a place that says something else.

**Outside the fork:** an experiment of the buffer-stock repository, `restrained-limit/2`, cites
`the-liquidity-constrained-solution-as-a-limit`, which still exists but is now a heading in an appendix; the main
text's section is `subsubsec-deatonislimit`. That repository's session was told.

## Two statements of the paper that changed

A sentence-by-sentence and word-by-word comparison of the two publications found two changes of substance that the
ontology on main does not follow. The rest were changes of wording, or consistent with the ontology: the iid
assumption now stated in Assumption I.1, the text on bounded support, and Lemma 2 extended.

- **Proposition 2, the perfect-foresight model with a liquidity constraint.** Without the RIC, a non-degenerate solution
  now exists if and only if the FVAC-PF holds, the GIC then implied. Before, the condition was the GIC. On main:
  - `pf-constrained-without-ric` (BSM_0000186), which assumes the RIC fails and the GIC holds, no longer follows;
  - the note of BSM_0000116, and two lines of the ontology's README, state the old condition;
  - the note of BSM_0000187, "the limiting consumption function is zero", fails at the knife-edge where the growth
    patience factor equals one, where the limit is min(m, 1).
- **The footnote on the target for the log of m.** It now defines the target by E_t[log m_{t+1}] = log m_t, exists
  under the GIC in Szeidl's form, lies below m̂, and lies below or above m̌ depending on the parameters (below it at the
  paper's baseline). Before, it was defined by E_t[log 𝐦_{t+1}] = log 𝒢𝐦_t, with m̌ < m̃ < m̂, and the page no longer
  writes the macro `\mBalLog`. On main, BSM_0000099's definition and written form, and the order stated in BSM_0000111's
  note, follow the old footnote.

**Since 2027-01-01** the log target follows the page on main, by #70 [targets]: BSM_0000099's definition and
BSM_0000111's note, with tests that find it on either side of m̌. Proposition 2 still waits for the owner's word.

**Status as of 2026-12-15:** the corrections were proposed to the owner on 2026-12-15, to be made on the same local
branch, and wait for his word: for Proposition 2, BSM_0000186 to assume the FVAC-PF in place of the GIC, two new rows
(without the RIC or the FVAC-PF the solution is degenerate; the FVAC-PF without the RIC implies the GIC), the two notes
and the README's lines; for the log target, BSM_0000099's definition with its written form dropped, and BSM_0000111's
note.

## What this does not establish

- That the rebuilt page will keep these anchors: the list is a reading of one publication, and the test checks the list,
  not the live page.
- Anything about the paper's other changes beyond the two above; the comparison was of the text, not the math's proofs.
