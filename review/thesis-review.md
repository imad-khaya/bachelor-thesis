# Scientific Thesis Review Board Report

**Project:** Emotional Volatility and Conversational Stability: A Comparative Analysis of Variability Metrics
**Author:** Imad Khaya
**Institution:** TU Darmstadt, Computer Science / Fraunhofer SIT
**Supervisors:** Prof. Dr. Martin Steinebach, Shiying Fan
**Submission date:** May 11, 2026
**Review date:** October 25, 2026

---

## 1. Project Overview

This bachelor thesis measures emotional volatility in online conversations using the Conversations Gone Awry (CGA-WIKI) dataset from Cornell. The pipeline scores 3,342 Wikipedia talk-page conversations (1,665 stable, 1,677 derailed) with two pretrained RoBERTa models: one for sentiment polarity, one for anger intensity. Four variability measures are computed on each signal's trajectory (population SD, range, mean absolute consecutive change, maximum absolute consecutive change), yielding eight volatility values per conversation.

Three research questions guide the work:

- **RQ1:** How can emotional volatility in online conversations be defined using time-series-based variability measures?
- **RQ2:** Do stable and derailed conversations exhibit different patterns of emotional volatility?
- **RQ3:** Which volatility measure best distinguishes between stable and derailed discussions?

**Current progress:** The entire analytical pipeline (Steps 1-9) is complete. All three RQs have been answered. A supervisor presentation dashboard exists. Key findings: all eight mean differences are significant after Holm correction; anger range has the highest observed AUC (0.7938). However, no written thesis manuscript (`.tex`, `.docx`) has been found in the project directory.

---

## 2. Individual Judge Reports

### 2.1 Academic Judge

#### A. Proposal Summary

The thesis investigates whether emotional volatility -- defined as variation in model-derived sentiment and anger scores across conversational turns -- differs between stable and derailed Wikipedia talk-page discussions. Using the CGA dataset (3,342 retained conversations), the author scores each turn with two pretrained RoBERTa models, computes four variability measures per signal, and statistically compares these eight measures between groups. The analytical pipeline (Steps 1-9) is fully completed.

#### B. Strengths

1. **Methodological discipline.** The AGENTS.md workflow rules and step reports show exceptional process control for a bachelor thesis. Every methodological decision is explicitly documented, approved before implementation, and never silently changed.

2. **Honest limitation reporting.** The step_9_interpretation.md report explicitly distinguishes supported findings from interpretations, notes that attack-turn inclusion prevents claims about prediction, acknowledges model calibration limits, and flags that the highest AUC is an observed point estimate without confidence intervals. This intellectual honesty is unusual and commendable.

3. **Reproducibility.** Pinned model revisions, SHA-256 hashes, fixed random seeds, version-locked dependencies, and independent numerical verification of all 26,736 volatility values (step_7_volatility.md).

4. **Data handling transparency.** The filtering of 846 conversations with questionable ordering is documented with exact counts and reasons (step_2a). The 173 empty turns, 332 truncated inputs, and 134 gap-bridging pairs are tracked throughout all subsequent steps.

5. **Appropriate statistical approach.** Recognizing page-level dependence and using clustered standard errors with finite-sample correction (step_8b) shows genuine engagement with the data structure.

#### B2. Completed Work Assessment

The completed work is thorough and well-documented. Every step from data inspection through interpretation has a corresponding report, script, and output. The verification infrastructure (independent recomputation, hash checks, precision checks) exceeds typical bachelor-level standards. The supervisor presentation dashboard is complete and functional.

#### C. Issues

**Issue 1: RQ1 is definitional, not investigative**
- **Source:** Proposal
- **Location:** RQ1 (step_9_interpretation.md, lines 9-27)
- **Severity:** Moderate
- **Justification:** RQ1 asks "how can emotional volatility be defined" and is answered by listing the four chosen measures. This is a methods description, not a research question that produces empirical findings. A research question should be answerable through investigation, not by definition.
- **Recommendation:** Reframe RQ1 as a methodological objective ("We operationalize emotional volatility as...") and reserve the RQ label for empirically testable questions.
- **Confidence:** High

**Issue 2: RQ3 lacks statistical comparison between AUCs**
- **Source:** Completed Work
- **Location:** step_8b_statistical_evaluation.md, step_9_interpretation.md
- **Severity:** Major
- **Justification:** RQ3 asks which measure "best distinguishes" but the analysis provides no statistical comparison between AUCs (no bootstrap CIs, no DeLong test). The answer is based solely on the highest observed point estimate. Without uncertainty quantification, it is impossible to know whether anger range's AUC of 0.794 is significantly higher than anger maximum shift's 0.756.
- **Recommendation:** Add bootstrap confidence intervals and/or pairwise AUC comparison tests, or explicitly downgrade the RQ3 answer to "we cannot determine a statistically best measure; we report the highest observed AUC."
- **Confidence:** High

**Issue 3: Attack-turn inclusion limits interpretive value**
- **Source:** Completed Work
- **Location:** Step 7 methodology; step_9_interpretation.md limitations
- **Severity:** Major
- **Justification:** The analysis cannot distinguish whether derailed conversations are more volatile *before* the attack or only *because of* the attack event itself. The entire separation could be driven by the attack turn. For a thesis about "conversational stability," establishing whether volatility precedes or merely coincides with derailment is central.
- **Recommendation:** Add a secondary analysis excluding the attack turn to test whether the volatility difference persists.
- **Confidence:** High

**Issue 4: No domain validation of emotion models**
- **Source:** Completed Work
- **Location:** sentiment_model_comparison.md; Steps 3B and 4
- **Severity:** Major
- **Justification:** Both models were tested on hand-written examples (8 for sentiment, 6 for anger), not on CGA data with human annotations. Without at least a small-scale human validation, the construct validity of all downstream volatility measures is uncertain.
- **Recommendation:** Conduct a small human annotation study on a sample of CGA turns comparing human-rated sentiment/anger with model scores.
- **Confidence:** High

**Issue 5: Conversation length not controlled**
- **Source:** Both
- **Location:** step_9_interpretation.md limitations; step_8a_descriptive_comparison.md
- **Severity:** Moderate
- **Justification:** Longer conversations have more opportunities for extreme scores, larger ranges, and larger maximum shifts. If derailed conversations are systematically longer or shorter, length could confound the volatility comparison.
- **Recommendation:** Report mean/median conversation lengths by group. Add conversation length as a covariate in the OLS models if they differ.
- **Confidence:** High

**Issue 6: Literature engagement unclear**
- **Source:** Proposal
- **Location:** Throughout all documents
- **Severity:** Major
- **Justification:** The step reports contain zero citations to related work. The PDF proposal references Zhang et al. and mentions "emotional dynamics research" generically but no specific citations were visible in extracted text (Section 1.6 is brief). The thesis must engage with the conversation derailment and affective dynamics literature.
- **Recommendation:** Ensure the final thesis text explicitly connects findings to prior work. Cite specific papers on CGA, emotion dynamics, and affective variability measures.
- **Confidence:** Medium (PDF text extraction was limited)

**Issue 7: 20% data exclusion may introduce selection bias**
- **Source:** Completed Work
- **Location:** step_2a_ordering_quality.md
- **Severity:** Moderate
- **Justification:** 846 of 4,188 conversations (20.2%) were excluded. The impact on external validity is acknowledged but not quantified.
- **Recommendation:** Report descriptive statistics for excluded vs. retained conversations to check for systematic differences.
- **Confidence:** Medium

#### D. Missing Information

1. Does the PDF proposal contain a substantial literature review? What specific papers are cited?
2. What are the mean/median conversation lengths for stable vs. derailed groups?
3. Was a pre-attack analysis ever considered?
4. Does the thesis need to follow specific TU Darmstadt structural requirements?
5. Was the open robustness check (second sentiment model) pursued?

#### E. Overall Assessment

**Ready with revisions.** The analytical pipeline is thorough, well-documented, and methodologically careful. The work substantially exceeds typical bachelor-level standards in reproducibility and intellectual honesty. However, three issues should be addressed: (1) the attack-turn inclusion problem needs a supplementary pre-attack analysis; (2) RQ3 needs either statistical comparison of AUCs or explicit downgrading; and (3) model construct validity needs some form of evidence.

#### F. Top Three Priorities

1. Conduct a pre-attack volatility analysis excluding the personal-attack turn.
2. Address RQ3 with proper uncertainty quantification for AUC estimates.
3. Provide minimal construct validity evidence for the emotion models on CGA data.

---

### 2.2 Methodology Judge

#### A. Methodology Summary

The methodology proceeds in a clear pipeline: (1) Data filtering retains 3,342 reliably ordered CGA conversations from 4,188; (2) Two pretrained RoBERTa models score each turn for sentiment polarity and anger intensity; (3) Four variability measures are computed per signal; (4) RQ2 uses OLS with page-clustered standard errors and Holm correction; (5) RQ3 reports pooled AUC and rank-biserial descriptively. Attack turns are included throughout.

#### B. Strengths

1. **Exceptional reproducibility discipline** (all step reports, run JSONs, scripts): Every step records exact model revisions, library versions, SHA-256 hashes, random seeds, and reproduction commands.

2. **Independent verification at every step** (Steps 7 and 8B scripts): Volatility values independently recomputed with NumPy; clustered SEs verified with scalar formula and p-values checked at 70-digit precision via mpmath.

3. **Careful dependence analysis** (step_8b_dependence_review.md): Thorough review of matched pairs, page clustering, and unmatched conversations. Page-clustered inference is well-justified.

4. **Honest limitation reporting** (Steps 7, 8A, 8B, 9): Reports consistently distinguish significance from practical importance and avoid overclaiming.

5. **Conservative ordering filter** (Step 2A): Excluding conversations with ambiguous ordering is sound for a study relying on sequential measures.

6. **Transparent decision-making** (AGENTS.md, observations.md): All decisions surfaced and approved before implementation.

#### B2. Completed Work Assessment

The implementation is faithful to the proposed methodology. Scripts are defensive (refuse to overwrite, validate inputs, check hashes). The scoring function is reused consistently across steps. Verification infrastructure is thorough. The statistical approach (page-clustered OLS) is more sophisticated than what most bachelor theses attempt.

#### C. Issues

**Issue 1: Attack-turn inclusion conflates cause and effect**
- **Source:** Completed Work
- **Location:** Step 7 methodology; step_9 lines 65-66
- **Severity:** Major
- **Justification:** The attack turn likely contributes disproportionately to range and maximum shift, inflating apparent differences. Without a pre-attack sensitivity analysis, it is impossible to know how much separation is driven by the attack turn versus preceding dynamics.
- **Recommendation:** Run supplementary analysis excluding the attack turn and compare resulting AUCs/effect sizes.
- **Confidence:** High

**Issue 2: No control for conversation length**
- **Source:** Both
- **Location:** Step 7 limitations; step_9 line 68
- **Severity:** Major
- **Justification:** Range and maximum shift are mechanically influenced by sequence length. If derailed conversations are systematically longer, observed volatility differences may partly reflect length differences.
- **Recommendation:** Report conversation length distributions by group. Add length as a covariate in OLS or present length-stratified results.
- **Confidence:** High

**Issue 3: No model validation on CGA domain**
- **Source:** Completed Work
- **Location:** sentiment_model_comparison.md; Steps 3B and 4
- **Severity:** Major
- **Justification:** Models tested only on 8+6 hand-written examples. The sarcasm misclassification and anger baseline illustrate domain transfer risks. Functionality checks do not establish measurement validity.
- **Recommendation:** Acknowledge as a threat to construct validity. If feasible, validate on a small manually annotated CGA subset.
- **Confidence:** High

**Issue 4: AUC comparison for RQ3 lacks uncertainty**
- **Source:** Completed Work
- **Location:** Step 8B RQ3; step_9 RQ3
- **Severity:** Moderate
- **Justification:** Differences between top anger AUCs (0.794 vs 0.786) could be within sampling variability. Without bootstrap CIs or DeLong test, the ranking is not reliable.
- **Recommendation:** Add page-clustered bootstrap CIs for AUC, or state the ranking is tentative.
- **Confidence:** High

**Issue 5: Nonrandom exclusion of 846 conversations**
- **Source:** Completed Work
- **Location:** Step 2A; step_9 line 70
- **Severity:** Moderate
- **Justification:** 20% exclusion is not random. Conversations with ordering problems could be systematically different.
- **Recommendation:** Compare basic properties of excluded vs. retained conversations.
- **Confidence:** Medium

**Issue 6: No standardized effect sizes for RQ2**
- **Source:** Completed Work
- **Location:** Step 8B RQ2
- **Severity:** Minor
- **Justification:** Mean differences are in raw score units only. A standardized effect size (Cohen's d) would aid interpretation across scales.
- **Recommendation:** Report Cohen's d alongside mean differences.
- **Confidence:** Medium

**Issue 7: Population SD vs sample SD**
- **Source:** Completed Work
- **Location:** Step 7 methodology; calculate_cga_volatility.py
- **Severity:** Minor
- **Justification:** Population SD (dividing by n) underestimates variability for short conversations (minimum 2 turns). Both groups are treated identically so bias is unlikely, but the choice is non-standard.
- **Recommendation:** Note the rationale and verify results are robust to using sample SD.
- **Confidence:** Medium

#### D. Missing Information

1. Conversation length by group (mean/median scored turns for stable vs derailed).
2. Was excluding the attack turn discussed with the supervisor?
3. Were speaker-level trajectories considered?
4. Was the second sentiment model robustness check pursued?

#### E. Overall Assessment

**Ready with revisions.** The methodology is fundamentally sound and implemented with unusual care. The statistical approach is appropriate. Three substantive issues should be addressed: pre-attack sensitivity analysis, conversation-length controls, and uncertainty quantification for RQ3.

#### F. Top Three Priorities

1. Report length distributions by group and control for length in OLS.
2. Run a pre-attack sensitivity analysis excluding the attack turn.
3. Add uncertainty to RQ3 measure ranking (bootstrap CIs or explicit downgrade).

---

### 2.3 Skeptical Judge

#### A. Summary

The thesis measures "emotional volatility" by computing variability in NLP model scores across conversation turns, then compares stable and derailed groups. All eight measures show significantly higher means for derailed conversations. Anger range achieves the highest AUC (0.7938). All anger measures outperform all sentiment measures on AUC. Attack turns are included in all analyses.

#### B. Strengths

1. **Rigorous self-awareness of limitations.** Step 9 and step 8B consistently distinguish between statistical significance and practical usefulness, between observed AUC rankings and established superiority, and between descriptive findings and causal claims.

2. **Transparent methodology pipeline.** Every decision was documented and approved before implementation with exact versions and seeds.

3. **Independent verification at every step.** All 26,736 volatility values independently recomputed. Statistical results verified at 70-digit precision.

4. **Appropriate statistical approach.** The dependence review correctly identified that naive tests would be inappropriate. Page-clustered OLS is well-justified.

5. **Honest treatment of the anger baseline.** Observation 6 documents the ~0.35 baseline and reports note anger scores are not probabilities.

#### B2. Completed Work Assessment

The completed work is methodologically sound and its claims are well-qualified. The main concern is not with what the thesis claims, but with what remains untested -- specifically whether the results survive removal of attack turns.

#### C. Issues

**Issue 1: Attack-turn inclusion undermines "early detection" framing**
- **Source:** Both
- **Location:** Step 9 throughout; step 7 methodology; observations 10, 15
- **Severity:** Major
- **Justification:** The strongest signal may simply be that conversations containing attacks have at least one extreme anger score, inflating range, max shift, and SD. The fact that anger measures uniformly outperform sentiment measures is consistent with the alternative explanation that the anger model detects attack language better than the sentiment model -- making this a measurement artifact rather than a finding about "volatility." The thesis acknowledges this as one interpretation among others without testing it.
- **Recommendation:** Run a supplementary analysis excluding attack turns. If infeasible, at minimum quantify what fraction of derailed conversations have their maximum anger score on the attack turn.
- **Confidence:** High

**Issue 2: Conversation length as uncontrolled confound**
- **Source:** Completed Work
- **Location:** Step 9 limitations; step 8A; observations 10, 13
- **Severity:** Major
- **Justification:** Range and maximum shift are mechanically related to sequence length. If derailed conversations tend to be longer, this alone could explain higher volatility.
- **Recommendation:** Report mean/median length by group. If they differ, add length as covariate or report sensitivity analysis.
- **Confidence:** High

**Issue 3: 846 excluded conversations may introduce selection bias**
- **Source:** Completed Work
- **Location:** Step 2A; step 9 limitations; observation 14
- **Severity:** Moderate
- **Justification:** 20% exclusion, not random. Outcome balance looks roughly preserved (429 stable, 417 derailed excluded), which is reassuring, but systematic differences in length or topic are not examined.
- **Recommendation:** Report basic descriptive statistics for excluded vs. retained conversations.
- **Confidence:** Medium

**Issue 4: Domain validation missing**
- **Source:** Completed Work
- **Location:** Steps 3B, 4; observations 6-7; step 9
- **Severity:** Moderate
- **Justification:** If models systematically misread Wikipedia discussion conventions (formal disagreement, policy citations, templated warnings), volatility measures may reflect model confusion rather than emotional dynamics. The 8+6 test cases are insufficient.
- **Recommendation:** Acknowledge more explicitly. Consider spot-checking 20-30 CGA turns with human judgment.
- **Confidence:** Medium

**Issue 5: "Emotional volatility" risks circularity**
- **Source:** Proposal
- **Location:** Step 9 RQ1; proposal RQ1
- **Severity:** Minor
- **Justification:** "Emotional volatility" implies a psychological construct, but what is measured is variation in NLP model outputs. The thesis is careful to qualify this but could be more explicit. For a bachelor thesis, this is acceptable if clearly stated.
- **Recommendation:** Add a brief paragraph stating "emotional volatility" as used here is a technical operationalization, not a validated psychological construct.
- **Confidence:** Medium

**Issue 6: No uncertainty for AUC comparisons**
- **Source:** Completed Work
- **Location:** Step 8B; step 9 RQ3
- **Severity:** Minor
- **Justification:** The thesis explicitly states this limitation and does not overstate the finding. The gap between sentiment AUCs (0.52-0.56) and anger AUCs (0.70-0.79) is large enough to likely survive a test, but the within-anger ranking is untested.
- **Recommendation:** Add bootstrap CIs if feasible; the current honest framing is adequate if not.
- **Confidence:** High

**Issue 7: Sentiment mean absolute change barely survives Holm correction**
- **Source:** Completed Work
- **Location:** Step 8B table; step 9; observation 16
- **Severity:** Minor
- **Justification:** Holm-adjusted p = 0.0455, barely below 0.05, with AUC of only 0.5232. The thesis handles this well. Worth flagging: the "all 8 significant" claim is fragile for this measure.
- **Recommendation:** In the thesis text, note this measure's marginal status.
- **Confidence:** High

#### D. Missing Information

**Critical unknowns:**
1. Mean/median conversation lengths by group.
2. How much anger volatility advantage survives if attack turns are excluded?

**Nice-to-haves:**
3. Descriptive statistics for excluded vs. retained conversations.
4. Small human validation of model scores on CGA text.
5. Speaker-level effects (prolific editors appearing across pages).

#### E. Overall Assessment

**Ready with revisions.** The core argument holds: methodology is sound, statistical approach is appropriate, limitations are honestly documented, and claims are carefully qualified. However, the attack-turn confound and the length confound are substantive threats to interpretability. Both need either empirical investigation or more prominent qualification.

#### F. Top Three Priorities

1. Investigate the attack-turn confound empirically.
2. Address the conversation-length confound.
3. Strengthen domain validity discussion.

---

### 2.4 Feasibility Judge

#### A. Scope Summary

The analytical pipeline (Steps 1-9) is fully complete: data inspection, ordering assessment, clean dataset creation, model selection/testing, sample scoring, full scoring (20,850 turns), volatility calculation, descriptive comparison, statistical evaluation, and interpretation. A supervisor presentation dashboard exists. The submission deadline was May 11, 2026 -- over five months ago.

#### B. Strengths

1. **Complete analytical pipeline.** All nine steps are finished with detailed reports, reproducibility metadata, and independent numerical verification.

2. **Disciplined methodology governance.** AGENTS.md and observations.md demonstrate systematic tracking of every decision with explicit approval.

3. **Strong documentation.** Each step has a Markdown report with results, limitations, and plain-language summary.

4. **Verification at every stage.** Step 8B includes independent scalar-formula checks, 70-digit precision verification, hash checks, and CSV round-trip validation.

5. **Presentation ready.** A supervisor dashboard with embedded figures, validated against browser rendering.

6. **Clearly scoped research questions.** Three focused RQs with concrete operationalizations.

#### B2. Completed Work Assessment

All analytical work is complete and well-documented. The project contains 13 Python scripts, 4 processed data files, 15+ step reports, and a complete presentation. Every step has been verified independently. The analytical foundation is solid enough that thesis writing should be straightforward.

#### C. Issues

**Issue 1: No thesis manuscript exists**
- **Source:** Remaining Work
- **Location:** Project-wide
- **Severity:** Critical
- **Justification:** No `.tex`, `.docx`, or similar thesis document exists in the project directory. The submission deadline was May 11, 2026 (over 5 months ago). If the thesis has not been submitted, the written document is missing entirely.
- **Recommendation:** Clarify whether the thesis was submitted. If not, determine with the supervisor whether a late submission or extension is possible.
- **Confidence:** High
- **Verification needed:** Yes -- confirm whether a thesis document exists outside this directory.

**Issue 2: One open observation remains**
- **Source:** Remaining Work
- **Location:** observations.md, open points
- **Severity:** Minor
- **Justification:** "Consider whether a second sentiment model should later be used as a robustness check" remains unresolved. This is phrased as optional.
- **Recommendation:** Either conduct the check or explicitly close it as out of scope.
- **Confidence:** High

**Issue 3: Pre-attack analysis never conducted**
- **Source:** Remaining Work
- **Location:** step_9 limitations
- **Severity:** Moderate
- **Justification:** Acknowledged throughout but never performed. A reader or examiner may find practical value reduced.
- **Recommendation:** Consider adding a pre-attack analysis or discussion as future work.
- **Confidence:** Medium

#### D. Missing Information

1. Has the thesis been submitted? Is there a written document stored elsewhere?
2. Was an extension granted?
3. Is a defense required? What is its status?

#### E. Overall Assessment

**Ready with revisions.** The analytical work is complete, well-documented, and reproducible. The only feasibility concern is the written thesis document. If it does not exist, writing it is the sole remaining task. The step reports contain nearly all content needed for results, discussion, and limitations chapters.

#### F. Top Three Priorities

1. Confirm submission status and determine whether a thesis document needs to be written.
2. Write the thesis document if not done (step reports provide the foundation).
3. Close the remaining open observation.

---

### 2.5 Domain Judge

#### A. Summary

The thesis operationalizes emotional volatility using two pretrained RoBERTa models applied to CGA-WIKI Wikipedia talk page discussions. Four variability measures on sentiment polarity and anger intensity trajectories yield eight features per conversation. Page-clustered OLS and descriptive AUC compare stable and derailed groups, finding anger-based measures (especially anger range, AUC=0.794) discriminate substantially better than sentiment-based measures (AUC 0.52-0.56).

#### B. Domain and Expertise Statement

**Domains:** NLP (sentiment analysis, emotion detection, transfer learning), computational social science (conversation dynamics, online moderation), applied statistics for text-derived features.

High-confidence areas: model selection and transfer concerns, polarity/regression score formulations, volatility operationalization, statistical methodology, CGA dataset usage. Boundary areas: specific calibration properties of the garrettbaber anger model and fine-grained SemEval-2018 EI-reg task details.

#### C. Strengths

1. **Exceptionally careful documentation and self-awareness of limitations.** Step 9 distinguishes significance from practical usefulness, acknowledges attack-turn confounds, avoids causal claims.

2. **Sound statistical methodology.** Page-clustered SEs with finite-sample correction are appropriate for CGA's pair/page structure. Holm correction is conservative and appropriate.

3. **Rigorous implementation verification.** Independent numerical verification at every step, SHA-256 integrity checks, defensive scripts.

4. **Correct polarity formulation.** P(positive) - P(negative) from three-class softmax is standard. Documentation notes zero-polarity ambiguity.

5. **Correct anger score usage.** Raw regression output from SemEval EI-reg model used as continuous intensity signal. Nonzero baseline and unbounded range correctly noted.

6. **Appropriate dataset usage.** CGA-WIKI is the standard corpus for studying conversation derailment. Ordering quality filter shows careful data handling.

#### C2. Completed Work Assessment

Implementations are technically correct and verified. The scoring function is reused consistently. The statistical approach exceeds what most bachelor theses attempt. Model usage is appropriate for the thesis's goals. The anger model's strong AUC results suggest it captures something meaningful despite limited documentation.

#### D. Issues

**Issue 1: Pre-attack analysis missing**
- **Source:** Completed Work
- **Location:** step_9 "Sentiment versus anger" section; sentiment_model_comparison.md
- **Severity:** Major
- **Justification:** In the CGA literature (e.g., Zhang et al. 2018), the key question is whether signals are detectable *before* the attack. Without this analysis, the contribution may reduce to "attack turns contain angry language."
- **Recommendation:** Run secondary analysis excluding the attack turn from derailed conversations.
- **Confidence:** High

**Issue 2: Twitter-to-Wikipedia domain mismatch not empirically assessed**
- **Source:** Completed Work
- **Location:** sentiment_model_comparison.md; step_3b_sentiment_test.md
- **Severity:** Moderate
- **Justification:** Wikipedia talk pages are longer, more formal, and more argumentative than tweets. The near-chance sentiment AUCs (0.52-0.56) may partly reflect poor model fit rather than sentiment being uninformative.
- **Recommendation:** Acknowledge more prominently. Ideally, manually annotate 50 turns for validation.
- **Confidence:** High

**Issue 3: Conversation length not controlled**
- **Source:** Completed Work
- **Location:** step_9 limitations; calculate_cga_volatility.py
- **Severity:** Moderate
- **Justification:** Standard confound in time-series variability analysis. Range and max shift are mechanically larger for longer conversations.
- **Recommendation:** Report length distributions by group. Consider length-normalized measures or length as covariate.
- **Confidence:** High

**Issue 4: Volatility measures not connected to affective dynamics literature**
- **Source:** Both
- **Location:** calculate_cga_volatility.py; step_9 RQ1
- **Severity:** Moderate
- **Justification:** The field of affective dynamics (Kuppens et al., 2010; Houben et al., 2015) has established operationalizations of emotional variability, instability, and inertia. The thesis measures overlap with these but the connection is not drawn. SD maps to "emotional variability"; mean absolute consecutive change maps to "emotional instability" / MSSD.
- **Recommendation:** Cite the affective dynamics literature and map measures to established constructs.
- **Confidence:** Medium (references flagged for verification)

**Issue 5: Anger model provenance limited**
- **Source:** Completed Work
- **Location:** step_4_anger_model_test.md; observations.md item 6
- **Severity:** Minor
- **Justification:** The garrettbaber model card is sparse. Training details and validation performance of this specific checkpoint are not fully documented. The thesis uses it as a relative signal, which mitigates this.
- **Recommendation:** Note in the thesis that the checkpoint's training details are not fully documented.
- **Confidence:** Medium

**Issue 6: No text preprocessing for Wikipedia markup**
- **Source:** Completed Work
- **Location:** score_sample.py lines 78-83; step_5_sample_scoring.md
- **Severity:** Minor
- **Justification:** Cardiff model card recommends username/URL replacement. CGA text may contain wiki markup. The decision not to preprocess is defensible and documented, but wiki markup could inject noise.
- **Recommendation:** Briefly justify in the thesis and note as a minor limitation.
- **Confidence:** Medium

#### E. Missing Information

1. Conversation length distribution by group.
2. Pre-attack analysis results.
3. How does this work relate to Zhang et al. (2018) CGA findings? Does volatility add information?
4. Connection to affective dynamics literature (MSSD, inertia)?
5. Worked example showing what a 0.13 vs 0.22 anger range looks like in actual scores?

#### F. Overall Assessment

**Ready with revisions.** The thesis is technically sound, carefully executed, and unusually honest about limitations. Implementations are correct and verified. Main weaknesses: (1) absence of pre-attack analysis limits practical significance, (2) missing conversation-length controls, (3) insufficient connection to affective dynamics literature.

#### G. Top Three Priorities

1. Conduct pre-attack sensitivity analysis excluding the attack turn.
2. Report and control for conversation length differences.
3. Connect volatility measures to established affective dynamics constructs (emotional variability, MSSD, inertia).

---

## 3. What Is Good

The five judges unanimously agree on several strengths:

1. **Outstanding reproducibility and verification.** Every step includes pinned model revisions, SHA-256 hashes, fixed random seeds, version-locked dependencies, and independent numerical verification. All 26,736 volatility values were independently recomputed. Statistical p-values were verified at 70-digit precision. This exceeds what is expected of a bachelor thesis.

2. **Exceptional intellectual honesty.** The step reports consistently distinguish between statistical significance and practical importance, avoid causal claims, acknowledge model limitations, and flag that AUC rankings are point estimates without uncertainty. This level of epistemic discipline is unusual and commendable.

3. **Complete analytical pipeline.** All nine planned steps are finished. Every step has a Markdown report, a script, and output files. The work answers all three research questions.

4. **Careful methodology governance.** The AGENTS.md workflow rules enforced a discipline where every decision was surfaced, discussed, and approved before implementation. No silent methodological changes were made.

5. **Appropriate statistical approach.** The page-clustered OLS with finite-sample correction and Holm adjustment is more sophisticated than typical bachelor theses. The dependence review that led to this choice demonstrates genuine engagement with the data structure.

6. **Thorough data handling.** The ordering quality filter, empty-turn handling, truncation tracking, and gap-bridging are all documented with exact counts and consistently applied across steps.

---

## 4. What Is Wrong

### Critical

| Problem | Where | Why It Matters | How to Fix |
|---------|-------|---------------|------------|
| **No thesis manuscript exists** | Project-wide | The submission deadline was May 11, 2026. No `.tex` or `.docx` file was found. If the thesis was not submitted, all analytical work lacks its deliverable. | Clarify submission status. If not submitted, write the thesis document using the existing step reports as foundation. |

### Major

| Problem | Where | Why It Matters | How to Fix |
|---------|-------|---------------|------------|
| **Attack-turn inclusion confounds results** | Step 7 methodology; step_9 interpretation | The entire volatility difference may be driven by the attack turn itself rather than pre-attack dynamics. Anger range (highest AUC) is especially susceptible -- a single high-anger attack turn mechanically inflates range. This undermines any "early detection" or "conversational dynamics" interpretation. | Run a supplementary analysis excluding the attack turn. At minimum, report what fraction of derailed conversations have their peak anger on the attack turn. |
| **No model validation on CGA domain** | Steps 3B, 4; sentiment_model_comparison.md | Both Twitter-trained models were tested only on 8+6 hand-written examples. The construct validity of all downstream measures is unverified. The near-chance sentiment AUCs (0.52-0.56) may reflect poor domain fit. | Manually annotate 50-100 CGA turns and compare with model scores. Even a rough correlation check would provide evidence. |
| **RQ3 answer lacks uncertainty quantification** | Step 8B; step_9 RQ3 | The "best measure" claim is based on a point estimate (anger range AUC = 0.794) without confidence intervals or statistical comparison to other measures. The ranking may not be reliable. | Add bootstrap CIs or DeLong test, or explicitly downgrade to "highest observed AUC." |
| **Conversation length uncontrolled** | Step 9 limitations; step 8A | Range and maximum shift are mechanically larger for longer conversations. If groups differ in length, this confounds the comparison. Length distributions by group are never reported. | Report length by group. Add length as OLS covariate or present length-stratified results. |
| **Literature engagement unclear** | Proposal Section 1.6; all step reports | The step reports cite no related work. The proposal's literature section is brief. The thesis must engage with CGA literature (Zhang et al. 2018) and affective dynamics (Kuppens et al. 2010, MSSD). | Ensure the written thesis connects findings to prior work. Map measures to established constructs. |

### Moderate

| Problem | Where | Why It Matters | How to Fix |
|---------|-------|---------------|------------|
| **20% data exclusion may bias results** | Step 2A | 846 conversations excluded, not randomly. All 554 unmatched partners were lost through this filter. Systematic differences are unexamined. | Compare descriptive statistics of excluded vs. retained conversations. |
| **RQ1 is definitional, not investigative** | Proposal RQ1; step_9 RQ1 | RQ1 is answered by the author's own choices rather than empirical investigation. It reads as a methods description. | Reframe as a methodological objective or add a construct validity component. |
| **Twitter-to-Wikipedia domain mismatch** | Steps 3B, 4; sentiment_model_comparison.md | Wikipedia text is longer, more formal, and more argumentative than tweets. Transfer assumptions are untested. | Acknowledge more prominently. Manual spot-check on CGA text would help. |
| **Volatility measures not connected to affective dynamics** | step_9 RQ1; calculate_cga_volatility.py | Established literature on emotional variability (SD), instability (MSSD), and inertia exists but is not cited. | Map measures to established constructs and cite the literature. |

### Minor

| Problem | Where | Why It Matters | How to Fix |
|---------|-------|---------------|------------|
| No standardized effect sizes for RQ2 | Step 8B RQ2 | Raw score differences are hard to interpret across scales | Report Cohen's d alongside mean differences |
| Population SD vs sample SD non-standard | Step 7 | Underestimates variability for short conversations | Note rationale; verify robustness |
| Sentiment MAC barely survives Holm correction | Step 8B | Holm-adjusted p = 0.0455; "all 8 significant" is fragile | Note marginal status in thesis |
| "Emotional volatility" construct validity gap | Step 9 RQ1 | Term implies psychological construct but measures NLP model variation | Add explicit paragraph acknowledging this |
| Anger model checkpoint provenance limited | Step 4 | Sparse model card, training details unclear | Note in thesis |
| No Wikipedia markup preprocessing | Steps 5-6 | Wiki markup could inject noise into model scores | Justify and note as limitation |
| Open robustness check not resolved | observations.md | Second sentiment model consideration left open | Close as out of scope or conduct |

---

## 5. Research Questions

### RQ1: How can emotional volatility be defined using time-series-based variability measures?

**Status:** Answered, but definitionally rather than empirically.

- The **Academic Judge** rates this as Moderate severity: RQ1 is answered by listing the chosen measures, which is a methods description, not a research finding. It recommends reframing as a methodological objective.
- The **Skeptical Judge** flags that "emotional volatility" risks circularity: the term implies a psychological construct, but what is measured is NLP model output variation. The thesis is careful to qualify this, making the issue Minor.
- The **Domain Judge** recommends connecting the measures to established affective dynamics constructs (MSSD, emotional variability, inertia) to strengthen theoretical grounding.

**Recommendation:** Keep the RQ but strengthen it by (1) mapping measures to established constructs, and (2) adding a brief construct validity discussion. This would not affect completed work.

### RQ2: Do stable and derailed conversations exhibit different patterns of emotional volatility?

**Status:** Answered with strong statistical evidence, but with important caveats.

- All five judges agree the statistical approach is sound and the results are honestly presented.
- All five judges flag the **attack-turn confound** as a major issue. The results may reflect the attack event itself rather than conversational dynamics.
- Four judges flag the **conversation-length confound** as important. Length distributions by group are never reported.
- The answer is valid for what it claims ("mean differences exist") but the interpretive value depends on whether the differences survive attack-turn removal.

**Recommendation:** The RQ itself is fine. The answer needs supplementary evidence (pre-attack analysis, length controls) to be fully convincing.

### RQ3: Which volatility measure best distinguishes between stable and derailed discussions?

**Status:** Partially answered. Anger range has the highest observed AUC, but this is a point estimate without uncertainty.

- The **Academic Judge** and **Methodology Judge** rate this as Major: no statistical comparison between AUCs means the ranking could be unreliable.
- The **Skeptical Judge** and **Domain Judge** rate it as Minor because the thesis honestly qualifies the claim.
- All judges agree that the anger-vs-sentiment gap is large and likely real, but the within-anger ranking is uncertain.

**Recommendation:** Add bootstrap CIs for AUC, or explicitly reframe the answer as "highest observed, not established best."

---

## 6. Completed Work Assessment

### What is good

- **Data pipeline (Steps 1-2B):** Thorough inspection, conservative ordering filter, clean dataset creation. All well-documented with exact counts.
- **Model setup (Steps 3-4):** Appropriate model selection with documented rationale. Correct polarity and anger score formulations. Limitations (sarcasm, anger baseline) honestly documented.
- **Scoring (Steps 5-6):** Consistent scoring function reused across steps. Empty turns and truncation handled properly. Full dataset scored with resume capability.
- **Volatility calculation (Step 7):** All 26,736 values independently verified. Formulas correctly applied.
- **Statistical evaluation (Steps 8A-8B):** Page-clustered OLS is sophisticated and appropriate. Dependence review is thorough. Holm correction properly applied.
- **Interpretation (Step 9):** Restrained and honest. Distinguishes significance from practical usefulness. Acknowledges all major limitations.
- **Verification infrastructure:** Independent recomputation, hash checks, precision checks at every step.

### What is questionable

- **Attack-turn inclusion:** Approved and consistently applied, but the interpretive value of the results hinges on whether differences exist before the attack.
- **No domain validation:** Models were tested on hand-written examples only, never on actual CGA text with human annotations.
- **No length analysis:** Length distributions by group never reported despite being a known confound.
- **Literature grounding:** Step reports contain no citations. The analytical work is methodologically strong but disconnected from the research literature.

### What needs checking

- **Sentiment AUCs (0.52-0.56):** May reflect poor domain fit rather than sentiment being uninformative. A small human validation could distinguish these explanations.
- **Whether the 846 excluded conversations differ systematically** from the retained 3,342.
- **Whether the thesis manuscript exists** outside the project directory.

---

## 7. Judge Disagreements

### Attack-turn severity

All five judges agree this is important. However:
- **Academic, Methodology, and Skeptical Judges** rate it **Major** and recommend a supplementary pre-attack analysis as a top priority.
- **Feasibility Judge** rates it **Moderate** because the limitation is honestly acknowledged and the analysis is valid for what it claims.
- **Domain Judge** rates it **Major** specifically because the CGA literature (Zhang et al. 2018) is about *early warning* signals.

**Verdict:** Major. The pre-attack analysis should be conducted if feasible.

### RQ3 uncertainty severity

- **Academic Judge** and **Methodology Judge** rate the missing AUC uncertainty as **Major** -- RQ3 is not properly answered without it.
- **Skeptical Judge** and **Domain Judge** rate it **Minor** -- the thesis honestly qualifies the claim and the anger-vs-sentiment gap is large.

**Verdict:** Moderate. The within-anger ranking is uncertain, but the main finding (anger >> sentiment) is robust. Adding CIs would strengthen the claim; honest qualification is the minimum acceptable.

### Model validation severity

- **Academic Judge** rates missing validation as **Major** and recommends human annotation.
- **Methodology Judge** rates it **Major**.
- **Skeptical Judge** and **Domain Judge** rate it **Moderate** -- domain mismatch is a concern but the thesis acknowledges it.
- **Feasibility Judge** does not flag it.

**Verdict:** Major for the thesis quality, but potentially Moderate in practice given the honest limitations discussion. Some form of validation (even 50 turns) would substantially strengthen the work.

### RQ1 nature

- **Academic Judge** sees this as a **Moderate** issue -- RQ1 is definitional and should be reframed.
- **Skeptical Judge** sees it as **Minor** -- acceptable for a bachelor thesis with proper qualification.
- **Domain Judge** focuses on the missing connection to affective dynamics literature rather than the RQ itself.

**Verdict:** Minor to Moderate. Reframing would improve clarity but is not essential if well-qualified in the thesis text.

---

## 8. What You Should Do Next

Prioritized list based on cross-judge consensus:

### Priority 1: Confirm thesis submission status
- **Urgency:** Immediate
- **What:** Determine whether you have submitted your thesis document or whether writing remains. The deadline was May 11, 2026.
- **Why:** All analytical work is done, but no thesis manuscript was found in the project.

### Priority 2: Conduct a pre-attack sensitivity analysis
- **Urgency:** High
- **What:** Recompute volatility measures for derailed conversations excluding the attack turn (where `comment_has_personal_attack=True`). Compare the resulting mean differences and AUCs to the full-conversation results.
- **Why:** All five judges flag this. It is the single most important addition for the thesis's interpretive contribution. If anger volatility differences survive without the attack turn, the finding is much stronger. If they collapse, the thesis still has an honest negative result worth reporting.
- **Impact on completed work:** Does not invalidate existing results. Adds a supplementary analysis alongside them. Existing Step 7-8B results remain valid for what they claim (full-conversation comparison).

### Priority 3: Report conversation length by group
- **Urgency:** High
- **What:** Calculate mean/median number of scored turns for stable vs. derailed groups. If they differ, add length as a covariate in the OLS model.
- **Why:** Four of five judges flag this as a major or moderate issue. Range and max shift are mechanically larger for longer conversations.
- **Impact on completed work:** Does not change existing results. Adds a control variable or supplementary table.

### Priority 4: Add AUC uncertainty for RQ3
- **Urgency:** Medium
- **What:** Compute bootstrap confidence intervals for the eight AUC values (respecting page clustering). Alternatively, explicitly reframe RQ3's answer as "highest observed, not established best."
- **Why:** The "best measure" claim rests on a point estimate. The anger-vs-sentiment gap is likely real, but the within-anger ranking is uncertain.
- **Impact on completed work:** Adds supplementary analysis. Does not change existing RQ3 descriptive results.

### Priority 5: Conduct minimal model validation
- **Urgency:** Medium
- **What:** Manually annotate 50-100 CGA turns for sentiment and anger. Compare with model scores (correlation, rank agreement).
- **Why:** Three judges flag this. The entire analysis rests on unverified model accuracy on CGA text.
- **Impact on completed work:** Does not change existing results. Adds a validation section.

### Priority 6: Strengthen literature engagement
- **Urgency:** Medium (for thesis writing)
- **What:** In the written thesis, connect volatility measures to the affective dynamics literature (Kuppens et al. 2010, MSSD, emotional variability/instability). Engage with Zhang et al. 2018 (CGA) and position your contribution relative to their pragmatic/rhetorical features.
- **Why:** Two judges flag this. The analytical work is strong but disconnected from established literature.
- **Impact on completed work:** Writing-only change. No methodological impact.

### Priority 7: Check excluded conversations for systematic bias
- **Urgency:** Low
- **What:** Report descriptive statistics (length, outcome proportion) for the 846 excluded vs. 3,342 retained conversations.
- **Why:** Three judges flag this as moderate. The outcome balance is roughly preserved, which is reassuring, but other differences are unexamined.
- **Impact on completed work:** Adds a brief check. Does not change existing results.

### Priority 8: Close remaining open observation
- **Urgency:** Low
- **What:** Either conduct the second-sentiment-model robustness check or explicitly mark it as out of scope.
- **Why:** Feasibility Judge flags this. It is a loose end.
- **Impact on completed work:** Minimal.

---

## 9. Questions for You

1. **Has your thesis been submitted?** No thesis manuscript (`.tex`, `.docx`) was found in the project directory. The submission deadline was May 11, 2026. Do you have a written thesis document stored elsewhere, or does the writing still need to happen?

2. **Pre-attack analysis approval:** All five judges recommend a supplementary analysis excluding the attack turn. This would not change your existing results but would add a new analysis alongside them. Do you approve this addition?

3. **Conversation length data:** Would you approve reporting mean/median conversation lengths by group and, if they differ, adding length as a covariate in the OLS model?

4. **AUC uncertainty:** Would you prefer (a) adding bootstrap confidence intervals for AUCs or (b) explicitly reframing RQ3's answer as "highest observed, not established best"?

5. **Model validation scope:** Three judges recommend validating the models on actual CGA text. Would you be willing to manually annotate 50-100 turns for sentiment and anger, or would you prefer to acknowledge this as a limitation only?

6. **University requirements:** Are there TU Darmstadt formatting or structural requirements for the thesis document that should guide the writing?

7. **Supervisor feedback:** Has your supervisor provided feedback on the analytical results or the presentation dashboard? Are there specific concerns to address?

8. **Literature:** The proposal mentions GoEmotions and SemEval-2018 as potential supporting datasets. Were these intentionally dropped, or should they be revisited?

9. **Contribution point 4:** The proposal promises "a discussion of whether emotional volatility detection can support online harm detection and whether language coverage is a limitation." Has this discussion been drafted?
