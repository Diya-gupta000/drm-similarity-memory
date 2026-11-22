# The Geometry of Memory

Internal ASI working abstract for Phoebe Song and Diya Gupta.

Humans and language models sometimes report items absent from their inputs. We asked which similarities predict human errors in the Deese–Roediger–McDermott paradigm, where related study words converge on an absent lure. Across 51 lists, we used a fixed MINERVA-2-style cubic echo and leave-one-list-out calibration to predict published human false recall from Roediger et al. and recognition from Chang et al. We compared backward associative strength (BAS), latent semantic analysis, GloVe, DistilBERT, and phonological similarity.

BAS best predicted recall (RMSE 0.15207). For recognition, DistilBERT and BAS yielded RMSEs of 0.11122 and 0.11143, with a paired interval spanning zero. In a separate three-list NVIDIA Lightning exploration, digit-filled prompts yielded lure endorsements in 0/9 replies at 128K and 8/9 at 512K, and 315 archived recall replies contained no exact lure intrusions. The 12-list extension remains unrun. These results characterize differences in predictive accuracy and task behavior, with limited evidence for generalization or a shared mechanism.
