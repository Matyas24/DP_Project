from transformers import AutoTokenizer
from transformers import AutoModelForSequenceClassification
import torch
import pandas as pd

MODEL = "ProsusAI/finbert"
TEST = [
    # A. "raised" in a clearly good corporate context
    "The company raised its profit forecast for the year.",
    # B. same verb, central bank context
    "The ECB raised interest rates to fight inflation.",
    # C. hawkish, no "raised" in it
    "Inflation remains far too high and the Governing Council will tighten policy decisively.",
    # D. dovish
    "The ECB cut interest rates to support growth and employment.",
    # E. dovish, with cautious language
    "Policy will remain accommodative for as long as necessary to support the recovery.",
    # F. clearly bad economic news
    "The euro area economy is sliding into recession and defaults are rising.",
    # G. clearly good economic news
    "Euro area growth accelerated strongly and unemployment fell to a record low.",
    # H. neutral, procedural
    "The Governing Council met today and will meet again in six weeks.",
]

token = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()

LABELS = []
for i in range(len(model.config.id2label)):
    LABELS.append(model.config.id2label[i].lower())
print("Label order:", LABELS)                           # positive -- 0, negative -- 1, neutral -- 2


test_tokenizer_pytorch = token(TEST, return_tensors="pt", padding=True)     # runs the token on the text with tensors and splits the text into batches with padding
print(test_tokenizer_pytorch)
print(test_tokenizer_pytorch["input_ids"].shape)

with torch.no_grad():                                   # no_grad makes sure it is not saving the track of it into my pc

    outputs = model(**test_tokenizer_pytorch)           # logits sum the importance of the labels
    print(outputs)
    print(f"shape of logits: {outputs["logits"].shape}")

    probabilities = outputs["logits"].softmax(dim=1)    # calculates the probabilities 1 = 100%
    print(probabilities)

pos = LABELS.index("positive")   # find positions from the model's label order
neg = LABELS.index("negative")   # instead of hardcoding 0 and 1

rows = []
for sentence, probs in zip(TEST, probabilities):
    highest_prob = probs.argmax().item()     # index of the highest probability
    rows.append({
        "sentence": sentence[:50],           # shortened so the table stays readable
        "label": LABELS[highest_prob],
        "top_prob": round(probs[highest_prob].item(), 3),
        "net_tone": round((probs[pos] - probs[neg]).item(), 3),
    })

results = pd.DataFrame(rows)
print(results)
