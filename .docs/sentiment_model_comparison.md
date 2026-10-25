# Step 3A: Candidate sentiment models

Documentation reviewed: 2026-09-27. Scope: choosing a pretrained sentiment model for English CGA Wikipedia talk-page comments. This is a documentation-based comparison, not a CGA performance evaluation. No models were downloaded or run, and no project data was processed or changed.

## Comparison

The domain and class descriptions below come from the linked official model cards. Advantages and limitations for CGA are our assessment of their fit, not measured results.

| Model and official source | Training / fine-tuning domain | Output classes | Possible continuous polarity score | Main advantage for CGA | Main limitation for CGA |
| --- | --- | --- | --- | --- | --- |
| [cardiffnlp/twitter-roberta-base-sentiment-latest](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest) | RoBERTa-base trained on approximately 124 million tweets from 2018–2021; sentiment fine-tuning on TweetEval. English. | Negative, neutral, positive | `s = p(positive) - p(negative)` | Explicit neutral class accommodates comments without clear positive or negative sentiment; online-language training is relevant to informal discussion. | Twitter differs from Wikipedia discussion: performance on longer, argumentative comments is unverified. |
| [siebert/sentiment-roberta-large-english](https://huggingface.co/siebert/sentiment-roberta-large-english) | RoBERTa-large fine-tuned and evaluated on 15 English datasets from varied sources, including reviews and tweets. | Negative, positive | `s = p(positive) - p(negative) = 2*p(positive) - 1` | Diverse fine-tuning domains make it a plausible candidate for transfer to CGA. | No neutral class: factual or emotionally neutral comments must still be assigned positive/negative probabilities. A score near zero indicates binary uncertainty, not learned neutrality. |
| [nlptown/bert-base-multilingual-uncased-sentiment](https://huggingface.co/nlptown/bert-base-multilingual-uncased-sentiment) | Multilingual uncased BERT fine-tuned on product reviews in six languages, including 150,000 English reviews. | 1, 2, 3, 4 or 5 stars | `s = (sum(k*p(k) for k in 1..5) - 3) / 2` | Five ordered categories offer a graded output that can be mapped to polarity. | Product satisfaction ratings are a poor semantic match for interpersonal discussion; three stars is not necessarily neutral sentiment. Multilingual coverage adds little for English CGA. |

## Meaning of the proposed scores

Here `p` denotes the full softmax probability distribution over classes, not just the winning label's confidence. Each proposed mapping yields a continuous value in `[-1, 1]`.

These formulas are candidate operational definitions, **not scoring rules already specified by the proposal or adopted in code**. They produce model-derived polarity proxies, not validated measurements of emotional intensity. For the star model, the formula additionally assumes equally spaced ratings. For Cardiff, zero can mean high neutral probability or balanced positive/negative probabilities; retaining all class probabilities later would help distinguish these cases.

## Recommendation

Recommend **`cardiffnlp/twitter-roberta-base-sentiment-latest`** for the prototype. Its negative/neutral/positive output is the best conceptual fit among these options for constructing the proposal's turn-level sentiment polarity trajectories. The neutral category is useful for factual discussion turns, while the probability difference offers a simple candidate continuous score. This recommendation prioritizes output suitability; it does not claim superior accuracy on CGA.

This choice concerns only sentiment polarity. The proposal's separate anger intensity trajectory and its four volatility measures remain unchanged. Before implementation, the polarity formula and treatment of empty or overlength comments still need explicit decisions. The Cardiff card's example replaces usernames and URLs; that preprocessing is not adopted here and should not be silently applied to the preserved CGA text.

## Sources

The official model cards linked in the table document each model's domain, classes and intended use. The Cardiff card also demonstrates softmax class probabilities; the score formulas and CGA suitability judgments above are our proposed interpretation. Methodological reference: [bachelor thesis proposal](bachelor_thesis-1.pdf), especially Sections 1.7–1.9.

## Short summary

Use Cardiff's three-class sentiment model as the prototype candidate because it can represent negative, neutral and positive comments. SiEBERT covers more training domains but lacks a neutral class; NLP Town predicts product-review stars, which fit Wikipedia discussions less directly. A possible polarity score is positive probability minus negative probability, but this remains a proposal for a later implementation step. No models were downloaded or run, and no data or methodology was changed.
