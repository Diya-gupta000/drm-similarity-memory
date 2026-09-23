# Draft background: gist, similarity, and the limits of neural interpretation

Working draft, 2026-09-22. Empirical findings, theoretical accounts, and project
hypotheses are identified below. The neuroscience subsection is an explicit
literature gap, not a completed neural explanation.

## Source inspection and scope

Repository inspection covered `data/SOURCES.md`, criterion/source READMEs,
`docs/project_plan.md`, `models/SPEC.md`, existing analysis documentation, and
`notes/sanity_memo.md`. There was no existing paper background or reading log.
Roediger et al. (2001) and Chang et al. (2025) are recorded project sources;
Hintzman (1984) is cited in SPEC. The recorded Roediger PDF path is absent in this
checkout. A Stadler (1999) PDF exists under `data/raw/`, but was not needed for
claims in this draft. No local Gallo (2010), Roediger and McDermott (1995), Arndt
and Hirshman (1998), dedicated fuzzy-trace article, or neuroscience collection
was found. A recorded source path is not treated as a paper that was read.

Online verification supplemented the project records: the original 1995 paper's
author-hosted text, accessible Roediger (2001) source text/abstract, Chang's full
publisher text, Hintzman's publisher abstract, Gallo's abstract, and the
Reyna et al. (2016) abstract/theoretical description. Source access and claim
limits are recorded below. No new brain-region claims were added from memory.

## The DRM effect: empirical starting point

Studying associates of an unpresented word can produce both recall of that word
and endorsement of it on a later recognition test. Roediger and McDermott (1995)
demonstrated this with lists such as associates of *sleep*. False recall refers
to producing the absent lure; false recognition refers to accepting it as studied
when it is presented at test. Their experiments also showed that prior recall
can alter subsequent recognition, making test history relevant to interpreting
the two outcomes. These are behavioral findings, not evidence for a unique
retrieval mechanism ([Roediger & McDermott, 1995](https://psychnet.wustl.edu/memory/wp-content/uploads/2018/04/Roediger-McDermott-1995_JEPLMC.pdf)).

The project's 55-list corpus comes from Roediger et al. (2001). That work examined
variation in false recall across lists and highlighted associative strength from
studied words to the lure, alongside veridical recall, as predictors. BAS is thus
a directional association measure, not a pure measure of semantic geometry
([Roediger et al., 2001](https://doi.org/10.3758/BF03196177)).

## Gist-based accounts and fuzzy-trace theory

A gist account proposes that remembering can retain a list's shared meaning,
while failing to preserve enough item-specific information to distinguish an
actually studied word from a related lure. On this interpretation, *sleep* can
seem familiar because it fits the meaning of the studied material. This is a
theoretical explanation of the illusion, not a direct measurement of a gist
trace ([Reyna et al., 2016](https://doi.org/10.1016/j.jarmac.2015.12.003)).

Fuzzy-trace theory distinguishes verbatim representations of specific details
from gist representations of meaning. It proposes separate contributions of the
two to retrieval: gist can support acceptance of meaning-consistent material,
whereas retrieval of appropriate verbatim information can help reject an
unpresented item. Strong gist with insufficient verbatim evidence can therefore
support false memory. This does not mean that gist always produces errors or
that detail memory always succeeds ([Reyna et al., 2016](https://doi.org/10.1016/j.jarmac.2015.12.003)).

Fuzzy-trace theory is one account among others. The DRM literature also considers
associative activation and monitoring; multiple processes may promote or oppose
false remembering. A correlation between a similarity score and false memory
cannot by itself choose among these explanations ([Gallo, 2010](https://doi.org/10.3758/MC.38.7.833)).

The distinction between gist and association is empirically consequential.
Chang et al. (2025) collected recognition norms without prior recall and separate
list-level gist ratings. Gist ratings and BAS were correlated but distinguishable.
In their joint-predictor regressions, gist was the more robust predictor of false
recognition, whereas BAS was the more robust predictor of immediate false recall.
This outcome dependence cautions against selecting only findings favorable to a
gist explanation or treating recall and recognition as interchangeable. It also
does not establish that an embedding cosine measures the same construct as a
human gist rating ([Chang et al., 2025, Studies 1–3, especially Table 4](https://doi.org/10.3758/s13428-025-02681-8)).

## Global matching is related to, but distinct from, fuzzy-trace theory

MINERVA 2 proposes that a retrieval cue contacts stored episodic traces and that
their similarity-dependent responses contribute to a summed retrieval output
([Hintzman, 1984](https://doi.org/10.3758/BF03202365)). The project's specific
adaptation is `E = sum_i s(c, w_i)^3` over 15 studied-word occurrences, with
fixed exponent and native signed similarities. It does not implement separate
gist/verbatim stores, recollection rejection, or a full feature-level MINERVA 2
simulation ([project SPEC](../models/SPEC.md)).

The conceptual connection is that related studied material can support a response
to an absent lure. The mechanisms remain distinct: gist is a theoretical memory
representation, while the present echo is a defined numerical readout. Labeling
an echo score “gist” would require additional validation; the project does not
make that identification ([Reyna et al., 2016](https://doi.org/10.1016/j.jarmac.2015.12.003);
[project SPEC](../models/SPEC.md)).

## Why similarity space matters here: project hypothesis

The project holds the retrieval equation fixed while varying its representation:
published BAS, TASA LSA, GloVe, bare DistilBERT, and phonological similarity. BAS
uses directed associations, vector spaces use their existing cosine definitions,
and phonology uses stress-free phoneme edit similarity. The common-support rule
requires complete observations in all five spaces ([project SPEC](../models/SPEC.md);
[representation definitions](../docs/similarity_spaces.md)).

The hypothesis is that these representations capture different relationships
relevant to false memory. Phonology provides a comparison based on sound structure.
Whether any representation predicts the behavioral outcomes better is an empirical
question, not a premise of the background. Human gist ratings are neither a
substitute for lure-to-word similarity nor an input to the current BAS readout
([project plan](../docs/project_plan.md); [input audit](../docs/model_input_audit.md)).

## Memory-neuroscience grounding: evidence boundary and citation needs

The available project evidence supports a behavioral/computational motivation.
It does not currently justify assigning gist, verbatim memory, or the model's
cubic echo to a particular brain circuit. The audited run uses published
behavioral outcomes and representation artifacts; it has no neural observations
or neural validation objective ([input audit](../docs/model_input_audit.md)).

Before a substantive neuroscience subsection can be finalized, the following
require outside primary-literature research and claim-level verification:

- **Citation needed — semantic/gist coding:** evidence measuring semantic
  relatedness or gist during encoding/retrieval, with task and operational
  definition specified.
- **Citation needed — pattern completion/generalization:** evidence distinguishing
  those processes from an analogy to summed similarity; do not identify echo
  intensity with hippocampal pattern completion without supporting data.
- **Citation needed — hippocampal/cortical contributions:** relevant experiments
  with sufficiently specific contrasts; do not assert a simple region-to-trace
  mapping.
- **Citation needed — familiarity/recollection and neural overlap:** primary
  evidence distinguishing retrieval processes and showing what any overlap
  actually measures, ideally with relevant true/false-memory comparisons.

These are research questions, not claims already supported by the cited behavioral
papers. No location for “gist storage,” hippocampal/cortical division of labor,
or neural equivalence of semantic embeddings is asserted here.

## Discussion caution

For this project, fuzzy-trace theory must remain distinct from the implemented
MINERVA-style readout. BAS is associative; an embedding is a computational
representation rather than a neural measurement. Successful prediction would
support the representation's usefulness under this equation and sample, not prove
that people literally use that embedding or that a correlation identifies a
neural mechanism. These are limits on inference from the present design
([project SPEC](../models/SPEC.md); [input audit](../docs/model_input_audit.md)).

## Transition to the present study

The DRM effect offers a test case in which an unpresented lure can be remembered
because of its relationship to studied material. Associative predictors and gist
measures motivate considering more than one representation, while their different
relationships with recall and recognition discourage collapsing them into a
single construct ([Roediger et al., 2001](https://doi.org/10.3758/BF03196177);
[Chang et al., 2025](https://doi.org/10.3758/s13428-025-02681-8)). The present project
therefore asks a narrower question: with the global-matching retrieval mechanism
held fixed, which representational geometry best captures the similarities that
predict human false memory? This is the project's research question, not a claim
of established superiority or novelty ([project plan](../docs/project_plan.md)).

## References and access notes

- Roediger, H. L., III, & McDermott, K. B. (1995). Creating false memories:
  Remembering words not presented in lists. *Journal of Experimental Psychology:
  Learning, Memory, and Cognition, 21*, 803–814.
  https://doi.org/10.1037/0278-7393.21.4.803. Original author-hosted article text
  verified online; used for its experiments, not a review's retelling.
- Roediger, H. L., III, Watson, J. M., McDermott, K. B., & Gallo, D. A. (2001).
  Factors that determine false recall: A multiple regression analysis.
  *Psychonomic Bulletin & Review, 8*, 385–407.
  https://doi.org/10.3758/BF03196177. Existing project source; repository provenance
  and accessible original source text/abstract checked. Local PDF unavailable;
  no new detailed page-specific claim is inferred from that missing file.
- Chang, M., Brainerd, C. J., Bialer, D. M., & Liu, X. (2025). How gist and
  association affect false memory: False recognition and gist rating norms.
  *Behavior Research Methods*. https://doi.org/10.3758/s13428-025-02681-8.
  Existing project source; publisher full text checked, especially methods and
  joint-predictor results. No recall finding is attributed to its new recognition
  experiment.
- Hintzman, D. L. (1984). MINERVA 2: A simulation model of human memory.
  *Behavior Research Methods, Instruments, & Computers, 16*, 96–101.
  https://doi.org/10.3758/BF03202365. Existing SPEC citation; publisher abstract
  verified for the general retrieval architecture. Exact project equation is
  sourced to SPEC, not presented as a newly verified full-paper derivation.
- Reyna, V. F., Corbin, J. C., Weldon, R. B., & Brainerd, C. J. (2016). How
  fuzzy-trace theory predicts true and false memories for words, sentences, and
  narratives. *Journal of Applied Research in Memory and Cognition, 5*, 1–9.
  https://doi.org/10.1016/j.jarmac.2015.12.003. Added online source by theory
  authors; accessible abstract/theoretical description supports only the broad
  framework used here, not any detailed neural or experimental claim.
- Gallo, D. A. (2010). False memories and fantastic beliefs: 15 years of the DRM
  illusion. *Memory & Cognition, 38*, 833–848.
  https://doi.org/10.3758/MC.38.7.833. Added online review; abstract-level use for
  theoretical plurality only, not for a specific experimental result.

Arndt and Hirshman (1998) was not locally available and is not cited as read.
Neuroscience research remains necessary; all four citation-needed items above
must be resolved or removed before a final manuscript.
