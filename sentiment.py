from transformers import AutoTokenizer
from transformers import AutoModelForSequenceClassification
import torch
import pandas as pd
from pathlib import Path

MODEL = "LorenzoAleCon29/roberta-base-ecb-hawkish-dovish"

token = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()

LABELS = []
for i in range(len(model.config.id2label)):
    LABELS.append(model.config.id2label[i].lower())
print("Label order:", LABELS)       # dovish -- 0, hawkish -- 1, neutral -- 2

df_ecb = pd.read_json("data/raw/ecb_transcripts.json")

# keep only the monetary policy conferences after 2007-03-30
after_start = df_ecb["date"] >= pd.Timestamp("2007-03-30")
mp_after_start = after_start & df_ecb["is_monetary_policy"]
df = df_ecb[mp_after_start].reset_index(drop=True)
print("conferences:", len(df))

# count the tokens of every intro text
intro_tokens = []
for text in df["intro_full_text"]:
    ids = token(text, add_special_tokens=False)["input_ids"]
    intro_tokens.append(len(ids))
df["intro_tokens"] = intro_tokens


def make_sentences(text):
    text = text.replace("\n", " ")  # remove line breaks
    parts = text.split(". ")  # cut the text where sentence ends
    sentences = []
    for part in parts:
        if len(part.split()) >= 5:  # skip fragments shorter than 5 words
            sentences.append(part.strip())
    return sentences


hawk = LABELS.index("hawkish")   # position of hawkish in the model label order
dove = LABELS.index("dovish")    # position of dovish
neutral = LABELS.index("neutral")  # position of "neutral" in the label order


def score_probs(sentences, batch_size=16):
    all_probs = []   #one list of 3 probabilities per sentence
    for start in range(0, len(sentences), batch_size):
        batch = sentences[start : start + batch_size]       # the next 16 sentences
        inputs = token(batch, return_tensors="pt", padding=True, truncation=True, max_length=512)
        with torch.no_grad():
            logits = model(**inputs).logits
        probs = logits.softmax(dim=1)
        for p in probs:
            all_probs.append(p.tolist())     # .tolist() turns the tensor into a normal list
    return all_probs


CACHE = Path("data/processed/sentence_scores.parquet")

if CACHE.exists():      # load from cahce if the file exists else:....
    scores_table = pd.read_parquet(CACHE)
    print("loaded from cache:", scores_table.shape)
else:
    rows = []
    for i in range(len(df)):
        sentences = make_sentences(df["intro_full_text"][i])
        probs = score_probs(sentences)
        for k in range(len(sentences)):
            rows.append({"date": df["date"][i],
                            "section": "intro",
                            "sentence_nr": k,
                            "p_dovish": probs[k][dove],
                            "p_hawkish": probs[k][hawk],
                            "p_neutral": probs[k][neutral],
                            "sentence": sentences[k]})

    scores_table = pd.DataFrame(rows)
    scores_table.to_parquet("data/processed/sentence_scores.parquet", index=False)
    print(scores_table.shape)

print(scores_table.head())
