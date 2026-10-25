# Preliminary experiment: what I did and found

## What was the goal?

I tested whether emotional scores vary more in derailed conversations than in stable ones. This variation is called **emotional volatility**. It measures how much scores change, not simply how negative or angry a conversation is.

This was a small prototype, not the final thesis analysis.

## What did I do?

I randomly selected 100 conversations from the cleaned CGA dataset:

- 50 stable conversations, which remain civil.
- 50 derailed conversations, which contain personal attacks.

I used a fixed random seed of 42 so the same sample can be selected again.

I used the two already approved models to score each comment. The sentiment model estimates how positive or negative the text is. The anger model gives an anger score. These are model estimates, not human ratings.

There were 635 comments. I scored 629 and skipped 6 empty comments. For 7 long comments, the models read only the first 512 tokens, which are pieces of text. The full original text was kept.

I included personal-attack comments. I kept comments in their original turn order and skipped empty comments when measuring changes. Every conversation had enough scored comments for the analysis.

## How did I measure volatility?

I calculated four measures for both sentiment and anger in each conversation:

| Measure | Simple meaning |
| --- | --- |
| Population standard deviation | How spread out the scores are around their average. |
| Range | The highest score minus the lowest score. |
| Mean absolute turn-to-turn change | The average size of a change between consecutive scored comments. |
| Maximum shift | The largest change between consecutive scored comments. |

I compared the group averages and medians. The median is the middle value. Each conversation had equal weight. I also created plots showing all conversations.

## What did I find?

**Derailed conversations had higher averages and medians for all four measures, for both sentiment and anger.**

For example, the average turn-to-turn change was:

| Score | Stable | Derailed |
| --- | ---: | ---: |
| Sentiment | 0.369 | 0.428 |
| Anger | 0.057 | 0.090 |

The groups still overlap. Some stable conversations also have large changes. These results do not show which measure is best.

## What are the limits?

- This is one sample of 100 conversations. No statistical tests were run.
- Attack comments were included. The results do not show whether changes could predict an attack before it happens.
- Models can misunderstand sarcasm. Anger scores are not probabilities of anger.
- Long comments were only partly read. Skipping empty comments creates gaps between some scored comments.
- Conversation lengths differ, which can affect volatility measures. Sentiment and anger also use different score scales.

## What is the next step?

The suggested next step is to agree on the rules for the main thesis analysis. The main open question is whether to include attack comments or study only comments before the first attack.

Including attacks describes changes across the conversation. Using only earlier comments would focus on changes before derailment. That choice needs approval and clear rules for which turns to compare.

After the main rules are approved, the analysis can be extended to the full cleaned dataset. No further analysis has been started.

## Where are the results?

The [detailed report](preliminary_results.md) contains the full tables and plots. Scores, figures, and run details are saved separately in `reports/preliminary_prototype/`. All 800 volatility values were independently checked. The main data and pipeline were unchanged.

This explanation is saved as `.docs/preliminary_summary.md`.

## Short summary

In this small experiment, derailed conversations showed more variation in sentiment and anger scores on average. This is an early finding, not a final conclusion. The next step is to approve the main analysis rules before using the full dataset.
