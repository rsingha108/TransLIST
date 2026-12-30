"""Make the embedding files that training and testing need.

The characters, bigrams and words come from a released TransLIST model. Each one gets a random
starting vector, as in embedding_gen.py. The vectors are learned during training, and a trained
model carries its own, so they do not affect the test scores of a released model.

Run it from the main TransLIST folder, after setup.sh:
    python make_embeddings.py V0/saved_models/best_sighum_shr2 SIGHUM_embeds
    python make_embeddings.py V0/saved_models/best_hack_shr2 Hackathon_data/embeds
"""
import os
import sys

import torch

if len(sys.argv) < 3:
    sys.exit(__doc__)

sys.path.insert(0, os.getcwd())
model_path, out_dir = sys.argv[1], sys.argv[2]
torch.manual_seed(int(sys.argv[3]) if len(sys.argv) > 3 else 0)

vocabs = torch.load(model_path, map_location="cpu").vocabs
os.makedirs(out_dir, exist_ok=True)


def write(name, key):
    tokens = [w for w, _ in vocabs[key] if w not in ("<pad>", "<unk>")]
    vectors = torch.randn(len(tokens), 50)
    path = os.path.join(out_dir, name)
    with open(path, "w", encoding="utf-8") as f:
        for token, vec in zip(tokens, vectors.tolist()):
            f.write(token + " " + " ".join("%.6f" % v for v in vec) + "\n")
    print("%s: %d entries" % (path, len(tokens)))
    return path


chars = write("skt.char.vec", "char")
write("skt.bigram.vec", "bigram")
words = write("skt.word.vec", "word")

# Same order as embedding_gen.py: words longer than one character, then the characters
with open(os.path.join(out_dir, "skt_word_char_mix.txt"), "w", encoding="utf-8") as out:
    with open(words, encoding="utf-8") as f:
        for line in f:
            if len(line.split(" ", 1)[0]) != 1:
                out.write(line)
    with open(chars, encoding="utf-8") as f:
        out.writelines(f)
