# CGA-WIKI inspection (Step 1)

Full official distribution; original records and annotation_year retained unchanged.

## Conversation counts

| Round | Stable | Derailed | Total |
| --- | ---: | ---: | ---: |
| 2018 | 584 | 584 | 1,168 |
| 2019 | 1,510 | 1,510 | 3,020 |
| All | 2,094 | 2,094 | 4,188 |

## Conversation lengths

Both definitions are reported for inspection; no rows are removed from the data.

| Records counted | Group | Total records | Min | Q1 | Median | Q3 | Mean | Max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All utterances | All | 30,021 | 3 | 6 | 7 | 9 | 7.168 | 20 |
| All utterances | Stable | 14,540 | 3 | 6 | 7 | 8 | 6.944 | 19 |
| All utterances | Derailed | 15,481 | 3 | 6 | 7 | 9 | 7.393 | 20 |
| Comments (not headers) | All | 26,188 | 3 | 5 | 6 | 8 | 6.253 | 19 |
| Comments (not headers) | Stable | 12,626 | 3 | 5 | 6 | 7 | 6.030 | 18 |
| Comments (not headers) | Derailed | 13,562 | 3 | 5 | 6 | 8 | 6.477 | 19 |

## Structure and integrity

- Utterance fields: conversation_id, id, meta, reply-to, speaker, text, timestamp.
- Utterance meta fields: comment_has_personal_attack, is_section_header, parsed, toxicity.
- Conversation fields: annotation_year, conversation_has_personal_attack, page_id, page_title, pair_id, pair_verified, split, verified.
- Section headers: 3,833.
- Distinct speakers in utterances: 8,069.
- Conversations with tied timestamps: 2,783.
- Conversations whose raw file order has a timestamp decrease: 1,011.
- Missing reply targets: 1,215.
- Conversation IDs absent from utterance IDs: 314.
- Self-replies: 84.
- Replies timestamped before their parent: 1,338.
- Unique utterance IDs, conversation membership, both annotation rounds, and agreement of conversation/comment attack labels checked successfully.
- Stable = conversation_has_personal_attack false; derailed = true. verified and pair_verified are quality flags, not outcome labels.
- conversation_id joins each utterance to a key in conversations.json. Documentation defines it as the first utterance ID, but that root record is not always present in this release. id identifies an utterance. The raw reply field is spelled reply-to.
- timestamp stores Unix seconds. File position is not a reliable chronological order. Ties are unresolved in this inspection; reply-to supplies additional structure for a future ordering decision.
- Quartiles use Python statistics.quantiles(method='inclusive').

## Example conversations

One short conversation per annotation round and outcome, selected deterministically by ID from conversations with unique timestamps. All records are shown, ordered by timestamp, with headers marked. These examples illustrate structure, not representativeness. Text is displayed verbatim; no cleaning is applied.

### 121303963.2014.2014 — 2018, stable

Page: Talk:Max Payne 2: The Fall of Max Payne

1. 2007-04-09T00:28:12+00:00 | id=121304812.2022.2022 | speaker=Borat55 | reply-to=121303963.2014.2014 | header=False | attack=False

```text
 The removal of Ed the Janitor, Vinnie's Mobsters, Dick Justice, and John Mirra is completely unwarranted. The characters, with the exception of Ed, are extremely important. If one reads the information about them, one should be able to see how important the characters are to the game. John Mirra and Dick Justice give the game a satirical and psychological level. To remove them, is to remove key game elements. Also, when one claims that Vinnie's Mobsters is not an organization, that doesn't matter. Vinnie and his mobsters constitute a main part of the game: the war with Vlad that eventually leads Max to the bottom of the story. Although the game is not a "game guide," the game is supposed to delve into the deeper aspects of the game. When one removes the satirical and psychological elements added by Dick Justice and John Mirra, one defeats the whole purpose of wiki_link.
```

2. 2007-04-09T18:29:38+00:00 | id=121475312.2358.2358 | speaker=Bill | reply-to=121304812.2022.2022 | header=False | attack=False

```text
 Could you provide some sources commenting on the psychological elements. I removed the mods section, but I suggest if you really feel that it's necessary that it focusses on notable mods such as the one which replaces Payne's face with Sam Lake's. Articles need not go into too much depth, usually a sentence or 2 on minor parts of the topic is enough. Also, I've noticed you've reverted 4 times in a 24 hour period, I suggest you read wiki_link before you get yourself blocked. ● |
```

3. 2007-04-10T03:54:36+00:00 | id=121600275.2559.2559 | speaker=09aidepikiw | reply-to=121304812.2022.2022 | header=False | attack=False

```text
 Also, everything about what you said about the "psychological and satirical level," and basically everything else, is wiki_link; click the link for more information.  ♣     §   ♣
```


### 103713917.1219.1219 — 2018, derailed

Page: User talk:Light current

1. 2007-01-27T23:56:46+00:00 | id=103714647.1409.1409 | speaker=Light current | reply-to=103714647.1409.1409 | header=False | attack=False

```text
 SCZs comment No its what you infer that is causing you a problem. You need to grow out of the schoolboy innuendo syndrome. BTW you may have forgotten that I'm blocked. So how else can I make comment except here?
```

2. 2007-01-28T14:51:50+00:00 | id=103842721.2844.2844 | speaker=SCZenz | reply-to=103714647.1409.1409 | header=False | attack=False

```text
 It's not where you make your comments, it's what you say.  And If I am the one with the "schoolboy innuendo syndrome," why is that that I only see inappropriate implications in your comments?
```

3. 2007-01-28T21:14:48+00:00 | id=103918995.2951.2947 | speaker=Light current | reply-to=103714647.1409.1409 | header=False | attack=True

```text
 Cos youre pervertted?
```


### 111036569.15732.15732 — 2019, stable

Page: Talk:The Matrix Online

1. 2007-02-27T02:02:52+00:00 | id=111230328.15923.15923 | speaker=64.85.234.166 | reply-to=111036569.15732.15732 | header=False | attack=False

```text
I tried posting this on the SOE page multiple times, but apparently, some user constantly deleted it. 
```

2. 2007-03-05T17:57:45+00:00 | id=112851564.16181.16181 | speaker=Oni Ookami Alfador | reply-to=111230328.15923.15923 | header=False | attack=False

```text
I can confirm the assertions made in criticism as true, essentially in their entirety (I do not know exact figures myself) as I was an active member on the forums and in the game during the transition.  It would be nice to see direct citing but SOE did their usual stellar job of squashing all complaints on any page they controll.|@
```

3. 2007-03-06T12:22:51+00:00 | id=113048176.16864.16844 | speaker=64.85.234.166 | reply-to=111036569.15732.15732 | header=False | attack=False

```text
I too can confirm the assertions made in criticism as true, as I had played the game since April 2005 (the end of the Nightfall event). These problems are still constantly talked about the forums as of now.  4:22, 6 March 2007 (UTC)
```

4. 2007-05-25T18:00:16+00:00 | id=133462000.17105.17105 | speaker=Rawrfiend | reply-to=111036569.15732.15732 | header=False | attack=False

```text
I'm surprised no one mentioned criticism of the LESIG team and the player moderators who are widely considered to be bias and unfair.
```

5. 2007-07-12T01:17:09+00:00 | id=144088598.19653.19653 | speaker=64.85.234.166 | reply-to=111036569.15732.15732 | header=False | attack=False

```text
Problem is that all of the topics containing these complaints keep getting freaking deleted, and citing the sources is impossible. 
```

6. 2007-07-28T21:33:49+00:00 | id=147729684.19805.19805 | speaker=172.141.169.53 | reply-to=111036569.15732.15732 | header=False | attack=False

```text
Wiki is not the place to stage your personal complaints or squabbles, especially without cited sources. Keep it to places designed for this kind of feedback and out of an encyclopedia. The LESIG program and associated critisms are however valid and will receive a clean up of obvious ranting in due course. 
```


### 11226438.3851.3789 — 2019, derailed

Page: Talk:Unlawful combatant/Archive 3

1. 2005-03-17T23:08:14+00:00 | id=11226656.4045.4045 | speaker=Random account 47 | reply-to=11226438.3851.3789 | header=False | attack=False

```text
'''I strongly disagree with the merge.''' You've done this because of a POV interpretation of the words "unlawful combatant" and it is inaccurate. "Unlawful combatant" is not a concept which you can throw things into. It is a legal definition. Trying to define it as a concept will get you into all sorts of trouble, and, unless you're a member of the Supreme Court, I don't see how you can think you can even begin to do so. It was fine the way it was, with no possibility for POV and inaccuracy. Now there's going to be more fights over the usage because you would like to impose your POV reading of "unlawful combatant" on other people. Leave it as a legal definition and there will be no problems. Try to combine them, and I guarantee you people will start fighting about it (as evidenced by my disagreement here, and other's questioning above and in the archive). 
```

2. 2005-03-17T23:21:32+00:00 | id=11231176.4938.4938 | speaker=PBS | reply-to=11226656.4045.4045 | header=False | attack=False

```text
You state that "It [unlawful combatant] is a legal definition". Please show me an international treaty which uses the term. 
```

3. 2005-03-18T01:28:23+00:00 | id=11231431.5114.5114 | speaker=Random account 47 | reply-to=11231176.4938.4938 | header=False | attack=False

```text
Rewrite the introduction of it is incorrect then. "Unlawful combatant (also illegal combatant or unprivileged combatant) describes a person who engages in combat without meeting the requirements for a lawful belligerent according to the laws of war as specified in the Third Geneva Convention."
```

4. 2005-03-18T01:35:48+00:00 | id=11245748.5434.5434 | speaker=Random account 47 | reply-to=11231176.4938.4938 | header=False | attack=False

```text
This article might give you an idea of why putting these two together is a bad idea until the legality is sorted out . In case you don't check it out, in it, the writer, a law professor at Columbia, writes regarding the question of what an unlawful combatant is, that "the short answer is that a prisoner of war is entitled to the protections set forth in the 1949 Geneva Convention. In contrast, an unlawful combatant is a fighter who does not play by the accepted rules of war, and therefore does not qualify for the Convention's protections."
```

5. 2005-03-18T11:51:42+00:00 | id=11250751.6031.6031 | speaker=PBS | reply-to=11226438.3851.3789 | header=False | attack=False

```text
The first paragraph is correct and it agrees with what the chap is saying. It is GCIII Article 4 which defines this. (and the next sections in Wikipedia article go into great detail about this).
In his article he is using a brief description, which does not explore all the possibilities. For example:
''Did it? To begin, the Taliban has, or at least formerly had, a tighter command structure than al Qaeda, suggesting it might satisfy the first criterion of "being commanded by a person responsible for his subordinates." However, Taliban members did not appear to satisfy the second and third criteria, for they did not wear uniforms that bore a "fixed distinctive sign recognizable at a distance," nor did they invariably "carry arms openly."''
By this argument the British army would have a problem: it has not used "fixed distinctive sign recognizable at a distance;" for more than a century (See khaki). Often many of its senior officers have not born arms. So by his description members of the British army do not qualify as POWs. This is silly because they are covered by GCIII.4.a "Members of the armed forces of a Party to the conflict" not GCIII.4.b "Members of other militias". He is defining Taliban forces as coming under GCIII.4.b but they may be designated under another definition in GCIII (not for us to judge but for"a competent tribunal" (GCIII Article 5 as mentioned in the Wikipedia article)).
However  over all I would say that the reference which you have given and this Wikipedia article are in broad agreement. If you disagree lets get down to specific paragraphs. (You have still not provided an example of an international treaty which defines the term "unlawful combatant").   
```

6. 2005-03-19T23:33:02+00:00 | id=11303511.7795.7795 | speaker=Random account 47 | reply-to=11226438.3851.3789 | header=False | attack=True

```text
They must be kept separate. The two of us are not going to find a resolution. When separate the argument will be separate. Your ''preference'' that they be together is causing conflict. My ''preference'' that they be separate reduces conflict, and you are free to edit that page as much as you wish. The only possible conflict would be "let's move the page". Now, you have introduce a myriad of conflicts such as the definition of "combatant," the definition of "unlawful," the relation between International law and domestic law, the legitimacy of the ""war" on terrorism" and the nature and perspectives of those involved, differences between legal and conceptual definition, article style and flow, arguments over POV regarding implied comparisons and perspectives of concepts, etc. etc. Your '''PREFERENCE''' CAUSES conflict. It does NOT help anything. SEPARATE ARTICLES REDUCES CONFLICT.
Furthermore, whenever you say "Show me an international treaty which..." makes me want to punch the screen. If you are too stupid to understand what the words "unlawful" mean, you are too stupid to edit this article. It is a legal definition the same way as "illegal driving" would be a legal definitionit would mean driving in a manner opposed ''to the written law''. A little more complicated, is that "combatant" would combatting in a manner opposed ''to the written law''. To combat one must have a conflict, and as such that conflict must ALSO be defined by law otherwise participants in ANY conflict in which combat occurs (like say, an illegal street fight) could be considered "unlawful combatants". Either you are trying to start a fight with me (probably) or you need to brush up on your parsing of simple phrases.
I can't write like someone in the Supreme Court, but if your whole argument is based on me not being able to argue my side because you keep missing my points and not be able to weave around all your red herrings and bullshit (like all that crap about the British, that crap about how the lawyer is "right," the point about the opening paragraph going straight over your head somehow, meaning you must have had to duck otherwise it should have hit you square in the face) then maybe you should consider the possibility that your argument to put them together is completely ridiculous, which is my position.
```


## Short summary

We downloaded and inspected the full official CGA-WIKI dataset, containing Wikipedia discussions from both annotation rounds (2018 and 2019). It contains 4,188 conversations: 2,094 labelled stable (no annotated personal attack) and 2,094 labelled derailed (containing an annotated personal attack). The annotation year remains available for every conversation.

There are 30,021 records in total, of which 26,188 are actual comments and the rest are section headings. Conversations contain about 6.3 comments on average, with a median of 6 and a range of 3 to 19. The full report above includes four example conversations.

The main issue to resolve later is turn order: file order is not always chronological, some timestamps are tied, and some reply links are missing or inconsistent. We recorded these issues without changing the data or choosing a repair rule.

The next requested data-handling step will need utterances.jsonl for comment text, IDs, timestamps, reply links and comment flags, plus conversations.json for conversation labels and metadata, including annotation_year. Step 1 is complete; no preprocessing, emotion models or volatility analysis have been performed.
