# Literature References

**Thesis:** Emotional Volatility and Conversational Stability: A Comparative Analysis of Variability Metrics
**Institution:** TU Darmstadt
**Date compiled:** 2026-11-14

---

## 1. Conversation Derailment and Online Conflict

**Zhang, J., Chang, J. P., Danescu-Niculescu-Mizil, C., Dixon, L., Hua, Y., Taraborelli, D., & Thain, N. (2018).** Conversations Gone Awry: Detecting Early Signs of Conversational Failure. *Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)*, pages 1350--1361, Melbourne, Australia. DOI: [10.18653/v1/P18-1125](https://doi.org/10.18653/v1/P18-1125)
> Original CGA paper; introduces the Wikipedia Talk Page dataset of conversations that derail into personal attacks, with a politeness-based prediction model.

**Chang, J. P. & Danescu-Niculescu-Mizil, C. (2019).** Trouble on the Horizon: Forecasting the Derailment of Online Conversations as they Develop. *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)*, pages 4742--4753, Hong Kong, China. DOI: [10.18653/v1/D19-1481](https://doi.org/10.18653/v1/D19-1481)
> Introduces CRAFT (Conversational Recurrent Architecture for ForecasTing), a model that forecasts derailment dynamically as conversations develop.

**Tran, S. Q., Gangavarapu, T., Chernogor, N., Chang, J. P., & Danescu-Niculescu-Mizil, C. (2025).** Conversations Gone Awry, But Then? Evaluating Conversational Forecasting Models. *arXiv preprint*, arXiv:2507.19470. URL: [https://arxiv.org/abs/2507.19470](https://arxiv.org/abs/2507.19470)
> First uniform evaluation benchmark for CGA; compares thirteen forecasting models under identical conditions and extends the ChangeMyView dataset to 19,578 conversations.

**Kementchedjhieva, Y. & Sogaard, A. (2021).** Dynamic Forecasting of Conversation Derailment. *Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, pages 7915--7919. DOI: [10.18653/v1/2021.emnlp-main.624](https://doi.org/10.18653/v1/2021.emnlp-main.624)
> Applies BERT-based dynamic forecasting to predict derailment at each turn, improving classification F1 and enabling earlier prediction.

**Altarawneh, E., Agrawal, A., Jenkin, M., & Papagelis, M. (2023).** Conversation Derailment Forecasting with Graph Convolutional Networks. *Proceedings of the 7th Workshop on Online Abuse and Harms (WOAH)*, pages 160--169, Toronto, Canada. DOI: [10.18653/v1/2023.woah-1.16](https://doi.org/10.18653/v1/2023.woah-1.16)
> Proposes a GCN-based model that captures dialogue user dynamics and public perception influence, outperforming prior models on CGA and CMV datasets.

**Wang, L. & Cardie, C. (2014).** A Piece of My Mind: A Sentiment Analysis Approach for Online Dispute Detection. *Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers)*, pages 693--699. URL: [https://aclanthology.org/P14-2113/](https://aclanthology.org/P14-2113/)
> Uses sentiment analysis features (including sentiment flow patterns) to detect disputes in Wikipedia Talk page discussions.

**Litchiowong, N. (2026).** Phase Transitions in Affective Meaning Divergence: The Hidden Drift Before the Break. *Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 4: Student Research Workshop)*, ACL 2026. DOI: [10.18653/v1/2026.acl-srw.19](https://doi.org/10.18653/v1/2026.acl-srw.19)
> Applies critical-slowing-down theory from dynamical systems to CGA-Wiki (N=652); shows derailing conversations exhibit rising variance in lexical divergence and affective meaning divergence before the break point.

---

## 2. Emotion Dynamics and Variability Measures (Psychology)

**Jahng, S., Wood, P. K., & Trull, T. J. (2008).** Analysis of Affective Instability in Ecological Momentary Assessment: Indices Using Successive Difference and Group Comparison via Multilevel Modeling. *Psychological Methods*, 13(4), 354--375. DOI: [10.1037/a0014173](https://doi.org/10.1037/a0014173)
> Foundational paper on affective instability indices; compares within-person variance, autocorrelation, MSSD, and probability of acute change; argues MSSD is the preferred index because it captures both variability and temporal dependency.

**Kuppens, P., Allen, N. B., & Sheeber, L. B. (2010).** Emotional Inertia and Psychological Maladjustment. *Psychological Science*, 21(7), 984--991. DOI: [10.1177/0956797610372634](https://doi.org/10.1177/0956797610372634)
> Introduces emotional inertia (resistance to change, measured via AR(1) autocorrelation) as a fundamental property of emotion dynamics linked to psychological maladjustment.

**Kuppens, P., Sheeber, L. B., Yap, M. B. H., Whittle, S., Simmons, J. G., & Allen, N. B. (2012).** Emotional Inertia Prospectively Predicts the Onset of Depressive Disorder in Adolescence. *Emotion*, 12(2), 283--289. DOI: [10.1037/a0025046](https://doi.org/10.1037/a0025046)
> Demonstrates that greater emotional inertia (for both positive and negative emotions) predicts the emergence of clinical depression 2.5 years later.

**Trull, T. J., Lane, S. P., Koval, P., & Ebner-Priemer, U. W. (2015).** Affective Dynamics in Psychopathology. *Emotion Review*, 7(4), 355--361. DOI: [10.1177/1754073915590617](https://doi.org/10.1177/1754073915590617)
> Comprehensive review of affective dynamics measures (mean level, variability, instability, inertia) and their role in psychopathology research.

**Bos, E. H., de Jonge, P., & Cox, R. F. A. (2019).** Affective Variability in Depression: Revisiting the Inertia--Instability Paradox. *British Journal of Psychology*, 110(4), 814--827. DOI: [10.1111/bjop.12372](https://doi.org/10.1111/bjop.12372)
> Demonstrates the mathematical relationship MSSD = 2 * SD^2 * (1 - AR(1)), resolving the paradox of co-occurring high inertia and high instability in depression.

**Eid, M. & Diener, E. (1999).** Intraindividual Variability in Affect: Reliability, Validity, and Personality Correlates. *Journal of Personality and Social Psychology*, 76(4), 662--676. DOI: [10.1037/0022-3514.76.4.662](https://doi.org/10.1037/0022-3514.76.4.662)
> Seminal work on within-person emotional variability (individual SD of affect); establishes that affective variability is a reliable and valid individual-difference construct related to neuroticism.

---

## 3. Sentiment and Emotion Analysis in NLP

**Mohammad, S., Bravo-Marquez, F., Salameh, M., & Kiritchenko, S. (2018).** SemEval-2018 Task 1: Affect in Tweets. *Proceedings of the 12th International Workshop on Semantic Evaluation (SemEval-2018)*, pages 1--17, New Orleans, Louisiana. DOI: [10.18653/v1/S18-1001](https://doi.org/10.18653/v1/S18-1001)
> Shared task that established benchmarks for emotion intensity regression, sentiment intensity, and emotion classification on tweets; the training data underpins many Twitter emotion models.

**Loureiro, D., Barbieri, F., Neves, L., Espinosa Anke, L., & Camacho-Collados, J. (2022).** TimeLMs: Diachronic Language Models from Twitter. *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics: System Demonstrations*, pages 251--260, Dublin, Ireland. DOI: [10.18653/v1/2022.acl-demo.25](https://doi.org/10.18653/v1/2022.acl-demo.25)
> Introduces temporally-updated RoBERTa language models trained on ~124M tweets; the basis for the `cardiffnlp/twitter-roberta-base-sentiment-latest` model used in this thesis.

**Camacho-Collados, J., Rezaee, K., Riahi, T., Ushio, A., Loureiro, D., Antypas, D., Boisson, J., Espinosa-Anke, L., Liu, F., Martinez-Camara, E., et al. (2022).** TweetNLP: Cutting-Edge Natural Language Processing for Social Media. *Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing: System Demonstrations*, pages 38--49, Abu Dhabi, U.A.E. DOI: [10.18653/v1/2022.emnlp-demos.5](https://doi.org/10.18653/v1/2022.emnlp-demos.5)
> Unified NLP toolkit for social media; integrates the Cardiff sentiment and emotion models used in this thesis.

**Barbieri, F., Camacho-Collados, J., Espinosa Anke, L., & Neves, L. (2020).** TweetEval: Unified Benchmark and Comparative Evaluation for Tweet Classification. *Findings of the Association for Computational Linguistics: EMNLP 2020*, pages 1644--1650. DOI: [10.18653/v1/2020.findings-emnlp.148](https://doi.org/10.18653/v1/2020.findings-emnlp.148)
> Benchmark of seven tweet classification tasks including sentiment analysis; the evaluation framework for the Twitter-RoBERTa family of models.

**Hartmann, J., Heitmann, M., Siebert, C., & Schamp, C. (2023).** More than a Feeling: Accuracy and Application of Sentiment Analysis. *International Journal of Research in Marketing*, 40(1), 75--87. DOI: [10.1016/j.ijresmar.2022.05.005](https://doi.org/10.1016/j.ijresmar.2022.05.005)
> Systematic benchmark of sentiment and emotion classifiers; the associated `j-hartmann/emotion-english-distilroberta-base` model predicts Ekman's six basic emotions plus neutral.

**Demszky, D., Movshovitz-Attias, D., Ko, J., Cowen, A., Nemade, G., & Ravi, S. (2020).** GoEmotions: A Dataset of Fine-Grained Emotions. *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics*, pages 4040--4054. DOI: [10.18653/v1/2020.acl-main.372](https://doi.org/10.18653/v1/2020.acl-main.372)
> Largest manually annotated emotion dataset (58k Reddit comments, 27 emotion categories plus neutral); provides training data for fine-grained emotion classification models.

---

## 4. Online Toxicity and Wikipedia

**Wulczyn, E., Thain, N., & Dixon, L. (2017).** Ex Machina: Personal Attacks Seen at Scale. *Proceedings of the 26th International Conference on World Wide Web (WWW 2017)*, pages 1391--1399, Perth, Australia. DOI: [10.1145/3038912.3052591](https://doi.org/10.1145/3038912.3052591)
> Large-scale crowdsourced annotation of personal attacks on Wikipedia Talk pages; provides the attack labels used in the CGA dataset.

**Hanu, L. & Unitary team. (2020).** Detoxify. GitHub repository. URL: [https://github.com/unitaryai/detoxify](https://github.com/unitaryai/detoxify)
> Open-source toxicity classifier trained on the Jigsaw Toxic Comment Classification datasets; predicts toxicity, severe toxicity, obscenity, threat, insult, and identity attack scores.

**Jigsaw / Conversation AI. (2018).** Toxic Comment Classification Challenge. Kaggle. URL: [https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge](https://www.kaggle.com/c/jigsaw-toxic-comment-classification-challenge)
> Kaggle competition dataset of Wikipedia comments labeled for toxicity; training data for the Detoxify model.

---

## 5. Dataset, Toolkit, and Methodology

**Chang, J. P., Chiam, C., Fu, L., Wang, A. Z., Zhang, J., & Danescu-Niculescu-Mizil, C. (2020).** ConvoKit: A Toolkit for the Analysis of Conversations. *Proceedings of the 21st Annual Meeting of the Special Interest Group on Discourse and Dialogue (SIGDIAL 2020)*. DOI: [10.18653/v1/2020.sigdial-1.8](https://doi.org/10.18653/v1/2020.sigdial-1.8)
> Open-source Python toolkit that provides the CGA corpus in structured format; used to obtain and preprocess the dataset for this thesis.

**Cameron, A. C. & Miller, D. L. (2015).** A Practitioner's Guide to Cluster-Robust Inference. *Journal of Human Resources*, 50(2), 317--372. DOI: [10.3368/jhr.50.2.317](https://doi.org/10.3368/jhr.50.2.317)
> Standard reference for cluster-robust standard errors; covers cluster-specific fixed effects, few-clusters corrections, and multiway clustering; motivates the conversation-clustered standard errors used in this thesis.

**Fawcett, T. (2006).** An Introduction to ROC Analysis. *Pattern Recognition Letters*, 27(8), 861--874. DOI: [10.1016/j.patrec.2005.10.010](https://doi.org/10.1016/j.patrec.2005.10.010)
> Standard methodological reference for ROC curves and the AUC metric used to evaluate classification performance in this thesis.

---

## 6. Pre-trained Language Models (Backbone Architecture)

**Liu, Y., Ott, M., Goyal, N., Du, J., Joshi, M., Chen, D., Levy, O., Lewis, M., Zettlemoyer, L., & Stoyanov, V. (2019).** RoBERTa: A Robustly Optimized BERT Pretraining Approach. *arXiv preprint*, arXiv:1907.11692. URL: [https://arxiv.org/abs/1907.11692](https://arxiv.org/abs/1907.11692)
> Describes the RoBERTa architecture (robustly optimized BERT) that underpins both the sentiment and anger models used in this thesis.

**Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019).** BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. *Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies (NAACL-HLT)*, pages 4171--4186. DOI: [10.18653/v1/N19-1423](https://doi.org/10.18653/v1/N19-1423)
> Introduces BERT, the transformer-based masked language model architecture that RoBERTa and the downstream fine-tuned models build upon.
