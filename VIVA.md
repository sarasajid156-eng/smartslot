# Viva practice
**What problem do you solve?** Placing 610 classes into days, times and rooms without clashes, with less waiting.

**Hard rule vs soft goal?** A hard rule can never be broken. A soft goal only changes the score.

**Why hardest classes first?** Busy teachers and groups have the fewest choices, so place them while space is free.

**Is this textbook backtracking?** No. Plain "undo the last class" got stuck on all classes. We undo only the classes that block, and count how often.

**What is hill climbing?** Make a small change and keep it only if the cost does not get worse.

**Its weakness?** It can stop at a local optimum (good, but not the best possible).

**What is a random seed?** A fixed starting number, so the random choices repeat.

**How does update mode work?** Keep every valid class. Place new or changed ones. If there is no space, move one blocking class.

**What is TF-IDF?** It turns text into numbers; rarer words get more weight. Letter pieces help with typos.

**What is logistic regression?** A model that gives a probability for each intent.

**Why a keyword baseline?** To check that the model is really better than a simple rule.

**Is your result better than the university's?** Lower on our score only. We do not know all of their rules.
