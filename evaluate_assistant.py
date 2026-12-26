"""Compares the keyword baseline with TF-IDF + logistic regression."""
from src.assistant import read_examples, keyword_intent, train_model, predict

texts, truth = read_examples("data/intents_test.csv")
model = train_model()
for name, guess in (("Keyword baseline", keyword_intent),
                    ("TF-IDF + logistic regression", lambda t: predict(model, t))):
    wrong = [(t, i, guess(t)) for t, i in zip(texts, truth) if guess(t) != i]
    right = len(texts) - len(wrong)
    print(f"\n{name}: {right}/{len(texts)} = {100 * right / len(texts):.1f}%")
    for t, i, g in wrong:
        print(f"   wrong: '{t}' should be {i}, got {g}")
