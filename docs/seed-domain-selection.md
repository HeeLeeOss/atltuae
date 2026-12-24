# Seed-domain selection for the first bounded cycle

Task: `atltuae-seed-001` · Licence: CC-BY-4.0 · Date: 2026-12-24 · Status: **recommended, awaiting
maintainer approval**

## Decision

**Seed domain: the geology of the Moon.** The first cycle covers three branches: surface units, the
impact record and its dating, and mare (basalt plain) volcanism.

- **Runners-up:** (1) US newspapers and printing to 1930; (2) integer sequences and elementary number
  theory. Section 4 says when to promote each.
- **Risk:** not a health, legal, safety or financial domain. A few neighbouring topics are, and
  section 5 keeps them out.
- **Sources:** 15 candidates with an open licence or public-domain basis were found, against a planning
  size of 12. **The licence evidence comes from web search results, not from opening each page**,
  because this environment blocked direct access. Each licence must be read at the source before
  ingestion, as the licence gate already requires. The listed pages were checked afterwards: see
  *Licence check of the listed sources* below, which **does not pass** the sufficiency test.

`PLAN.md` set 2026-09-30 as the deadline for this choice, so it is late. No partner has asked for this
domain (`verifiedNeed: false`).

## 1. Criteria

Each criterion is scored 0 to 5. The first four come from `PLAN.md` (*Open questions*); the task lists
source volume and open licensing separately, so they are scored separately.

| Criterion | Weight | 5 means | 3 means | 0 or 1 means |
|---|---|---|---|---|
| **S** Source-rich | 20% | Many primary sources of several kinds | Enough, but of one kind | Few sources |
| **R** Low risk | 25% | No high-stakes or contested core | Contested or sensitive parts that can be separated | Health, legal, safety or financial at its core |
| **T** Tractable taxonomy | 20% | Established, bounded branches | Needs a scope we invent | No natural boundary |
| **V** Public value | 15% | Broad use, clear audience | Useful to a narrower audience | Little use |
| **L** Open licences | 20% | Nearly all public domain, CC0 or CC BY | Usable with share-alike handling or many rejections | Mostly closed |

**Floor:** a domain scoring below 3 on R or L cannot be the seed, whatever its total. This stops a good
total from buying past the risk or licence rules.

The weights and scores are one author's judgement, not measurements.

## 2. Scores

| Candidate | S | R | T | V | L | Weighted (of 5) | Floor |
|---|---|---|---|---|---|---|---|
| **A. Geology of the Moon** | 5 | 4 | 5 | 4 | 4 | **4.40** | Pass |
| B. US constitutional amendments | 4 | 2 | 5 | 4 | 5 | 3.90 | **Fails R** |
| C. US newspapers and printing to 1930 | 5 | 3 | 2 | 4 | 5 | 3.75 | Pass |
| D. Integer sequences and elementary number theory | 4 | 5 | 3 | 3 | 3 | 3.70 | Pass |
| E. Malaria | 5 | 0 | 4 | 5 | 4 | 3.35 | **Fails R** |

E is included to show that the floor works on a domain with excellent open literature.

**Why each score**

- **A.** Agency reports, maps, mission data and journal papers all exist. Rock units, time periods and
  processes give ready-made branches. R is 4 because landing safety and resource claims sit next to it.
  L is 4 because some key papers carry non-commercial or no-derivatives licences.
- **B.** Government texts and a very clear structure. But the subject is law and is politically
  contested, so much of it would need expert review that is not secured.
- **C.** The Library of Congress says US newspapers over 95 years old are entirely in the public domain
  [1]. There is no natural boundary, and pages contain named people and offensive period content.
- **D.** The lowest risk. The main reference, OEIS, is CC BY-SA 4.0 [2], so its content would have to be
  isolated from a CC BY synthesis. Most arXiv papers use a default licence that gives no general reuse
  right [3].
- **E.** A large open literature, though PMC warns that not all of it is reusable [4]. It is health
  content throughout.

**Does the result depend on the weights?** With equal weights A still leads (22 of 25; next is B with
20). Among the domains that pass the floor, C overtakes A only if L's weight exceeds R's plus three times
T's, and D only if R's weight exceeds 50% plus half of T's. The order of C and D is close to a tie.

## 3. Why the Moon

1. **It tests the engine properly.** Researchers disagree on real, bounded questions. For example, crater
   counts have suggested volcanism until about 1.2 billion years ago, while returned samples show it at
   about 2.0 billion. The verification layer should record that disagreement, not average it away.
2. **It tests source independence.** Many crater-dating models are calibrated on the same Apollo and Luna
   samples. Several papers can therefore agree without being independent.
3. **It tests the licence gate.** Open and restricted papers sit side by side (section 6).
4. **Errors are cheap.** A wrong unit age misleads a reader but does not put anyone at risk.
5. **It has plausible audiences:** teachers, students, librarians and open-knowledge editors. None has
   been contacted.

**The main argument against it:** `PLAN.md` puts about 80% of effort into hard problems, and this domain
helps them only indirectly. D is closer to that work. The Moon is still preferred because the first
cycle must prove provenance, licensing and the ledger on ordinary prose sources.

### Starting taxonomy

| Branch | Nodes | First cycle? |
|---|---|---|
| 1. Surface units | Highlands; maria; basins; period system | Yes |
| 2. Impact record and dating | Crater counting; sample calibration; change in impact rate | Yes |
| 3. Mare volcanism | Timing; composition; youngest activity | Yes |
| 4. Surface processes | Regolith; space weathering; swirls; scarps | No, frontier |
| 5. Origin and interior | Giant impact; magma ocean; crust, mantle, core | No, frontier |
| 6. Volatiles | Polar ice; water in samples | No, frontier |

That is 10 nodes in the first cycle. Branches 4 to 6 go into the ledger as `unexplored`, so the frontier
is not empty and no final answer can be emitted. No node should be marked `covered` unless it passes the
ledger's quality floor.

## 4. Runner-up alternatives

| Rank | Domain | Promote when | Do first |
|---|---|---|---|
| 1 | C. US newspapers and printing to 1930 | A library or archive partner appears, or the Moon fails its licence check | Narrow to one period and theme; set rules for named people and offensive content |
| 2 | D. Integer sequences and elementary number theory | The share-alike strategy is settled, or the maintainer wants the seed to serve hard problems directly | Pick one family of sequences; check each paper's licence |

B and E are **not** runners-up. Either could be reconsidered only after a credentialed expert is secured
and the domain-risk router is working.

## 5. Risk confirmation

**The geology of the Moon is not a health, legal, safety or financial domain.** Descriptions of rocks,
ages and processes give nobody advice to act on. These neighbouring topics do cross the line:

| Topic | Risk domain | Handling |
|---|---|---|
| Landing-site hazards, slopes, crew operations | Safety | Out of scope for the seed |
| Dust toxicity, radiation exposure | Health | Out of scope for the seed |
| Resource ownership, space law | Legal, civic | Out of scope for the seed |
| Mining value, investment | Financial | Out of scope for the seed |

If such a claim appears anyway, tag it HIGH, label it "informational, not advice" and **withhold it until
a credentialed expert signs off**. No such expert is secured, so in practice it is withheld. The automatic
router (`atltuae-risk-013`) is not built, so the reviewer at the human checkpoint must apply this table in
the first cycle. Rival national programmes are described neutrally, from sources.

## 6. Source availability

**Size assumed:** up to 12 sources, about one per node plus second sources for disputed claims. This is a
planning figure. It is not a budget cap, which governance still has to set.

"Basis" shows where the licence evidence comes from:

- **Item:** a licence or use statement reported for that item.
- **Publisher:** the publisher's or agency's general policy, applied to that item.

| # | Source | Branch | Licence or status | Basis |
|---|---|---|---|---|
| 1 | [Unified Geologic Map of the Moon, 1:5M, 2020](https://astrogeology.usgs.gov/search/map/unified_geologic_map_of_the_moon_1_5m_2020) | 1 | CC0 | Item |
| 2 | [Lunar 5M Geologic Map Renovation, 2013](https://astrogeology.usgs.gov/search/map/lunar_1_5m_geologic_map_renovation_2013) | 1 | Use constraints: none | Item |
| 3 | [Wilhelms, *The Geologic History of the Moon*, USGS PP 1348, 1987](https://pubs.usgs.gov/publication/pp1348) | 1, 2, 3 | US public domain | Publisher [5] |
| 4 | [LOLA spot observations, USGS catalogue](https://stac.astrogeology.usgs.gov/docs/data/moon/lola/) | 1 | CC0 1.0 | Item |
| 5 | [LROC products from the PDS archive only](https://lroc.im-ldi.com/about/terms) | 1, 2 | Public domain | Item |
| 6 | [Ranger photographs and the geology of the Moon, NTRS 19730018112](https://ntrs.nasa.gov/citations/19730018112) | 1 | US Government work, public use permitted | Item |
| 7 | [Marius Hills exploration plan, NTRS 19690017800](https://ntrs.nasa.gov/citations/19690017800) | 3 | US Government work, public use permitted | Item |
| 8 | [*The Moon: Keystone to Understanding Planetary Geological Processes*, NTRS 20020074676](https://ntrs.nasa.gov/citations/20020074676) | 1, 2 | US Government work, public use permitted | Item |
| 9 | [Lunar Timescale Part 1, *Planetary Science Journal*, 2023](https://iopscience.iop.org/article/10.3847/PSJ/acdc15) | 2 | CC BY 4.0 | Publisher [6] |
| 10 | [Lunar Timescale Part 2, *Planetary Science Journal*, 2023](https://iopscience.iop.org/article/10.3847/PSJ/acdc16) | 2 | CC BY 4.0 | Item, publisher [6] |
| 11 | [*Impact Flux on the Moon*, *Space*, 2024](https://spj.science.org/doi/full/10.34133/space.0148) | 2 | CC BY 4.0 | Item |
| 12 | [Crater densities at the Chang'e-5 and Chang'e-6 units, *A&A*, 2026](https://www.aanda.org/10.1051/0004-6361/202558759) | 2, 3 | CC BY 4.0 | Item |
| 13 | [Mare basalt chronology at the Chang'E-5 site, *Remote Sensing*, 2021](https://mdpi.com/2072-4292/13/8/1515) | 3 | CC BY | Publisher [7] |
| 14 | [Geological history of the Chang'e-5 region, *Remote Sensing*, 2021](https://mdpi.com/2072-4292/13/22/4679/htm) | 3 | CC BY | Publisher [7] |
| 15 | [Photometry of lunar swirls, *Planetary Science Journal*, 2025](https://iopscience.iop.org/article/10.3847/PSJ/adafa6/meta) | 4 | CC BY 4.0 | Publisher [6] |

**Conclusion.** Fourteen of the 15 serve the three first-cycle branches, and each branch has at least
four. That is enough for one 12-source cycle, **provided at least 12 of the 14 pass the licence gate**.
If fewer pass, stop and find replacements or cut nodes; do not relax the gate.
The result of that check is in *Licence check of the listed sources* below.

**Not counted: licence unconfirmed.** These look useful and may be open:
[Chang'e-5 volcanism, *Nature*, 2021](https://www.nature.com/articles/s41586-021-04100-2),
[late volcanic surges, *Nature Communications*, 2023](https://www.nature.com/articles/s41467-023-39418-0)
and [calcium and magnesium isotopes, 2023](https://www.nature.com/articles/s43247-023-00974-4).

**Reject: licence too narrow.** Non-commercial and no-derivatives terms do not fit a CC BY 4.0 synthesis:
[polar surface ice, *PNAS*](https://www.pnas.org/doi/10.1073/pnas.1802345115) (CC BY-NC-ND) and
[regolith particle shape, *Nature Communications*, 2026](https://www.nature.com/articles/s41467-026-68824-3)
(CC BY-NC-ND). "Open access" alone is never enough.

**Traps to check**

- US Government status removes copyright inside the United States; reuse elsewhere may differ [8].
- Agency reports can contain contractor or third-party figures. Check each figure, and do not reuse NASA
  logos.
- LROC website images outside the PDS archive are copyrighted.
- MDPI articles may include borrowed figures that MDPI cannot license [7].
- Confirm that each site's terms and robots.txt allow automated fetching.

## Licence check of the listed sources (2026-12-24)

Each source's page was requested directly with a web fetch tool, with its licence or terms page where
one was needed. The tool converts a page to text and reports from it; the quotes are as it returned
them. No refused page was worked around.

**Rule applied.** `PLAN.md` (*Data, licensing & compliance*) allows public-domain works, government
works, CC0, CC BY and CC BY-SA (share-alike honoured), open-access scholarly corpora and openly
licensed datasets. It rejects unknown, closed, paywalled and controlled-access sources, and terms that
forbid automated reuse. It does not mention NC or ND variants; this memo rejects them (section 6).

Every row was read on 2026-12-24. **Open** means confirmed-open; **Conditions** means
open-with-conditions. Numbers are those of the table in section 6.

| # | Source | Page stating the licence | Basis, as the page states it | Covers | Verdict |
|---|---|---|---|---|---|
| 1 | Unified Geologic Map of the Moon | [source page](https://astrogeology.usgs.gov/search/map/unified_geologic_map_of_the_moon_1_5m_2020) | Use constraints: "CC0, but please cite authors"; access constraints: "none" | The map product (edition 2.0, 3 March 2020) | **Open** (read in a browser) |
| 2 | Lunar 1:5M Geologic Map Renovation, 2013 | [source page](https://astrogeology.usgs.gov/search/map/lunar_1_5m_geologic_map_renovation_2013) (the address first listed, on webgis.wr.usgs.gov, no longer resolves; this is the same product in the current USGS catalogue) | Use constraints: "None"; access constraints: "None". A USGS Astrogeology Science Center product (12 March 2013) | The digital renovation of maps I-703, I-1162, I-1062, I-948, I-1047 and I-1034 | **Open** (read in a browser) |
| 3 | Wilhelms, USGS PP 1348 | [source page](https://pubs.usgs.gov/publication/pp1348); [USGS FAQ](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted) | The source page states no licence; it lists the report as a "USGS Numbered Series", Professional Paper 1348 (1987). The FAQ: "USGS-authored or produced data and information are considered to be in the U.S. public domain" | The FAQ says not all material on USGS sites is; figures taken from others are not covered | **Conditions:** a USGS series report, public domain in the US by the general policy; third-party figures need their own check (source page read in a browser) |
| 4 | LOLA spot observations | [source page](https://stac.astrogeology.usgs.gov/docs/data/moon/lola/) | "These data are released under the CC0-1.0 license" | The data; citation is requested | **Open** |
| 5 | LROC products | [terms](https://lroc.im-ldi.com/about/terms) | "Data products available through the LROC Data Node of the PDS or through NASA PDS interfaces are in the public domain" | **Part:** website images, curated products and non-PDS downloads are copyrighted | **Conditions:** PDS products only |
| 6 | Ranger photographs, NTRS 19730018112 | [record](https://ntrs.nasa.gov/citations/19730018112); [NASA STI disclaimers](https://sti.nasa.gov/disclaimers/) | "Work of the US Gov. Public Use Permitted." | The report (listed as a contractor report; author affiliation is the Geological Survey) | **Conditions:** check third-party figures; US public domain may not apply abroad |
| 7 | Marius Hills plan, NTRS 19690017800 | [record](https://ntrs.nasa.gov/citations/19690017800); same disclaimers | "Work of the US Gov. Public Use Permitted." | As for 6 | **Conditions:** as for 6 |
| 8 | *Keystone*, NTRS 20020074676 | [record](https://ntrs.nasa.gov/citations/20020074676); same disclaimers | "Work of the US Gov. Public Use Permitted." | **An abstract only**, with no download and no author or organisation listed | **Conditions:** as for 6; only the abstract can be used |
| 9 | Lunar Timescale Part 1 | [article](https://iopscience.iop.org/article/10.3847/PSJ/acdc15) | "Original content from this work may be used under the terms of the Creative Commons Attribution 4.0 licence." | Original content, not borrowed material | **Open** |
| 10 | Lunar Timescale Part 2 | [article](https://iopscience.iop.org/article/10.3847/PSJ/acdc16) | The same sentence as for 9 | As for 9 | **Open** |
| 11 | *Impact Flux on the Moon* | [article](https://spj.science.org/doi/full/10.34133/space.0148) | "Distributed under a Creative Commons Attribution License 4.0 (CC BY 4.0)"; "Copyright © 2024 Zhiyong Xiao et al." | The article | **Open** (read in a browser) |
| 12 | Chang'e-5 and Chang'e-6 crater densities | [article](https://www.aanda.org/10.1051/0004-6361/202558759) | Not read | Unknown | **Could not confirm:** the page came back empty in a browser, directly and through doi.org |
| 13 | Chang'E-5 mare basalt chronology | [article](https://mdpi.com/2072-4292/13/8/1515); [MDPI policy](https://www.mdpi.com/about/openaccess) | "open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license" | The article; the policy warns that borrowed figures may not be covered | **Open** |
| 14 | Chang'e-5 region geological history | [article](https://mdpi.com/2072-4292/13/22/4679/htm); same policy | The same statement as for 13 | As for 13 | **Open** |
| 15 | Photometry of lunar swirls | [article](https://iopscience.iop.org/article/10.3847/PSJ/adafa6/meta) | The same sentence as for 9 | As for 9 | **Open** |

| Verdict | All 15 | The 14 for branches 1 to 3 |
|---|---|---|
| Confirmed open | 9 (1, 2, 4, 9, 10, 11, 13, 14, 15) | 8 |
| Open with conditions | 5 (3, 5, 6, 7, 8) | 5 |
| Not open | 0 | 0 |
| Could not confirm | 1 (12) | 1 |

**Conclusion.** After the unread sources were tried again in a browser on 2026-12-24, and source 2 was
found at its current address, 8 of the 14 are confirmed open and 5 are open with conditions, which is 13.
The sufficiency test in section 6 needs at least 12 of the 14 to pass, so it is met **if the five
conditional sources are counted and their conditions are kept**: PDS products only for 5; third-party
material and US-only public domain for 3, 6, 7 and 8 (8 is only an abstract). Counting confirmed-open
sources alone, 8 of 14, it is not met.

Source 12 is still not read and should be confirmed or replaced before it is used. This check did not
read robots.txt or automated-access terms, check individual figures or record snapshot hashes.

## 7. Before the first cycle

- [ ] Maintainer approves, changes or rejects this choice. Name, date and reason: ______
- [ ] A person or the licence gate opens each source and records its licence, date and snapshot hash.
- [ ] Governance sets the real caps on tokens, dollars, sources and time.
- [ ] A named reviewer applies the section 5 table at the checkpoint.

Reopen this decision if fewer than 12 sources pass, or if a partner with a real need prefers another
domain that passes the floor.

## References

All were read as search-result excerpts on 2026-12-24, not as full pages. No text, figure or dataset was
copied from them. The scoring criteria and project rules come from `PLAN.md`, `TASKS.md` and
`tasks/atltuae-spec-000.json`.

1. Library of Congress, [Chronicling America, rights and access](https://www.loc.gov/collections/chronicling-america/about-this-collection/rights-and-access/)
2. OEIS Foundation, [licence](https://oeis.org/LICENSE)
3. arXiv, [licence information](https://info.arxiv.org/help/license/) and [reuse requests](https://info.arxiv.org/help/license/reuse.html)
4. PubMed Central, [text-mining collections](https://pmc.ncbi.nlm.nih.gov/tools/textmining/)
5. USGS, [Are USGS reports copyrighted?](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted)
6. American Astronomical Society, [Planetary Science Journal launch and licence](https://aas.org/posts/news/2019/08/aas-dps-launch-gold-open-access-planetary-science-journal)
7. MDPI, [open access policy](https://www.mdpi.com/about/openaccess)
8. US Code, [17 U.S.C. § 105](https://uscode.house.gov/us/usc/t17/s105/)

The dates in section 3 come from the abstracts of sources 12 and 14 and the 2021 *Nature* paper. They
explain the choice of domain and are not synthesis claims.
