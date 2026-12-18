# The Geometry of Memory

Internal ASI working abstract for Phoebe Song and Diya Gupta.

People sometimes remember words they never studied, and language models can report words absent from text they are asked to inspect. In the Deese–Roediger–McDermott paradigm, related study words converge on an unpresented critical lure. We asked which measures of word similarity best predict human false recall and false recognition, and separately examined lure errors in a long-context language model.

We compared directional backward associative strength (BAS), latent semantic analysis, GloVe, bare-word DistilBERT, and phonological similarity. A fixed MINERVA-2-style rule summed cubed study-word-to-lure similarities. We calibrated each representation on 50 lists and predicted the held-out list, repeating this procedure over 51 lists with complete coverage. Published outcomes came from Roediger and colleagues’ false-recall norms and Chang and colleagues’ false-recognition norms collected without a preceding recall task.

BAS had the lowest false-recall prediction error (RMSE 0.15207 versus 0.19127–0.19817 for alternatives). For false recognition, DistilBERT and BAS had RMSEs of 0.11122 and 0.11143, respectively. The paired 95% interval for the BAS-minus-DistilBERT difference spanned zero (−0.01547 to 0.01652). Separately, exploratory NVIDIA Nemotron Lightning tests on three lists found zero exact lure intrusions across 315 recall replies, while digit-filled recognition prompts elicited lure endorsements in 0/9 replies at 128K and 8/9 at 512K. The 12-list extension remains unrun.

Associative norms best predicted held-out recall rates in this sample, while recognition gave similar accuracy for association and contextual-model embeddings. The AI results distinguish prompted endorsement from spontaneous intrusion under visible-text conditions. Aggregate human norms, limited AI stimulus coverage, and differences between tasks constrain mechanistic interpretation.
