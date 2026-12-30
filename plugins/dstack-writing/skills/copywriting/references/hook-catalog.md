# Hook catalog

Load in hook mode. Every hook pulls 1-2 of five levers to earn sentence 2: (1) Open a gap, (2) Break a prediction, (3) Drop into a scene, (4) Promise a payoff, (5) Borrow weight.

## 1. Type-fit matrix

| Article type | Strong hooks | Avoid |
|---|---|---|
| Technical deep-dive | concrete detail, statistic, contrarian, direct problem | personal confession, scene opener |
| Personal essay | in medias res, personal confession, time anchor, definition reversal | bold claim, direct problem |
| Opinion / contrarian | bold claim, definition reversal, contrarian, quote + disagreement | gentle setup, dictionary opener |
| Tutorial / how-to | direct problem (PAS), promise, conditional | scene opener, historical analogy |
| Reported / investigative | concrete detail, time anchor, in medias res, statistic | bold claim, definition reversal |
| Listicle | curiosity gap, counted stakes, conditional | personal confession, in medias res |
| Longform analysis | historical analogy, statistic, contrarian | direct problem |
| Newsletter issue | personal confession + open loop, conditional, curiosity gap | dictionary opener |

## 2. The 18 hooks

1. Curiosity Gap: honest gap closed in 2-3 sentences (*"How does Shen Yun make any money? Short answer: they don't."* — never clickbait *"You won't believe..."*).
2. Contrarian: challenge consensus with 200-400 words of real proof (*"Prevailing wisdom claims the best way to achieve what we want in life is to set specific, actionable goals."* — no strawmen).
3. Bold Claim / Promise: concrete verifiable outcome upfront (*"At 60 miles an hour the loudest noise in this new Rolls-Royce comes from the electric clock."* — never overpromise).
4. Scene Opener / In Medias Res: drop straight into sensory moment for longform/profiles (*"Frank Sinatra, holding a glass of bourbon in one hand..."* — skip on short tech docs).
5. Surprising Statistic: citable prior-breaking number (*"You have five seconds to get people's attention."* — no unsourced *"90% of people"*).
6. Question: question the reader already carries (*"If you collected lists of techniques for doing great work... what would the intersection look like?"* — ban *"Have you ever wondered / Did you know / What if I told you"*).
7. Quote + Disagreement: real quote twisted (*"Steve Jobs said people don't know what they want until you show it to them. For SaaS, this is exactly backwards."* — zero fake Einstein/Seneca/Confucius/Buddha quotes).
8. Personal Confession: real vulnerability universalized for personal essays/newsletters (*"I cheated on my husband."* — ban corporate bylines and *"I almost didn't write this"*).
9. Concrete Specific Detail: thesis-advancing vivid detail (*"John Laroche is a tall guy, skinny as a stick... missing all his front teeth."*).
10. Pattern Interrupt: rhythm-breaking fragment (*"This is not an article about productivity. It's an article about identity."* — use sparingly).
11. Direct Problem (PAS): real pain + stakes + twist (*"Vos articles ne sont pas lus. 80% des lecteurs décrochent dès le deuxième paragraphe. Et la solution n'est pas celle que vous croyez."*).
12. Promise / Benefit: bounded tutorial payoff (*"By the end of this article, you'll know exactly when to use goroutines and when not to."*).
13. Historical Analogy: dated historical pivot for essays/analysis (*"In 1965, Robert Lucas wrote a four-page paper that broke macroeconomics."* — skip in tutorials/news).
14. Definition Reversal: substantive reframe (*"Procrastination isn't laziness. It's a fight between two parts of your brain."*).
15. Authority Borrow: named figure + concrete action (*"When Steve Jobs returned to Apple in 1997, he killed 70% of the product line in his first year."*).
16. Time Anchor: exact date/place (*"Octobre 2005, Bondy. Trois journalistes installent un blog..."* — ban vague *"recently"*).
17. Conditional: sharp reader self-segmentation (*"If you write for a living, you've probably been taught to start with context. Don't."* — ban broad *"If you've ever felt stuck"*).
18. Open Loop: action with withheld payoff resolved later (*"He pressed Send and waited. Forty-seven seconds later, the company was worth 4 billion dollars less."*).

## 3. Anti-pattern cull, language register, and output format

Rewrite (never show) any candidate matching: *"In today's fast-paced world"* / *"À l'heure du tout-numérique"* / *"À l'ère de l'IA"* / *"Dans un monde en constante évolution"*; *"Have you ever wondered"* / *"Vous êtes-vous déjà demandé"*; straight dictionary definitions; *"In this article, I'll discuss"* / *"Dans cet article, nous allons voir"*; unsourced stats or misattributed quotes; *"I'm not an expert, but..."*; 3 stacked rhetorical questions; vague *"Imagine waking up..."*; *"Hot take:"* / *"Unpopular opinion:"* / *"Voici la vérité..."*; *"At [Company], we believe..."*; undated *"Recently,"*; *"You're not alone."*; EN AI tells (*"It's not just X, it's Y"*, *"Picture this:"*, *"Whether you're a seasoned X..."*, *"In the realm of"*, *"Navigating the landscape"*, *"Unlock the power"*, *"Let's dive in"*, *"Buckle up"*, opener *"Crucially/Notably/Importantly/Essentially"*); FR AI tells (*"Plongez dans"*, *"Découvrez comment"*, *"Par ailleurs,"*, *"Notamment,"*, *"Il est crucial de"*).

Language: match brief language (EN: direct-response for marketing/tutorials, longform for essays/reporting; FR: restrained *attaque journalistique* with dated scenes and *vous*/measured *tu*, never literal US hype translations that trigger *réactance*; bilingual: emit and label both).

```markdown
Working title: [title]

0. Your draft (only if supplied)
   > [unchanged draft]

1..3. [Hook name] ([lever(s)])
   A. > [candidate]
   B. > [distinct-angle candidate]

Which one? Pick a candidate (e.g. 2B), blend two (e.g. "blend 1A and 2B"), or say "more" for different hooks.
```
