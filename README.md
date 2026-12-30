# TransLIST: A Transformer-Based Linguistically Informed Sanskrit Tokenizer

Official code for the paper [TransLIST: A Transformer-Based Linguistically Informed Sanskrit Tokenizer](https://arxiv.org/abs/2210.11753) (Findings of EMNLP 2022). TransLIST splits a Sanskrit sentence written with sandhi into its separate words. If you use this code, please [cite our paper](#citation).

**Contents:** [What do you want to do?](#what-do-you-want-to-do) · [Install](#1-install) · [Get the files](#2-get-the-files) · [Test our models](#3-test-our-trained-models) · [Train](#4-train-your-own-model) · [Try your own sentence](#5-try-your-own-sentence) · [Problems](#common-problems) · [Citation](#citation)

## What do you want to do?

| Goal | What to follow |
|---|---|
| Get the paper's results with our trained models | Steps 1, 2 and 3. No GPU needed |
| Train TransLIST yourself, for example as a baseline | Steps 1, 2 and 4. GPU needed |
| Split your own sentence | Steps 1, 2 and 5 |

There are two kinds of model, each on two datasets, so four settings:

| Setting | Setup script | Trained model | Path ranking |
|---|---|---|---|
| SIGHUM, SHR (best) | `set_sighum_shr.sh` | `best_sighum_shr2` | yes |
| SIGHUM, n-gram | `set_sighum_ngram.sh` | `best_sighum_ngram2` | no |
| Hackathon, SHR | `set_hack_shr.sh` | `best_hack_shr2` | yes |
| Hackathon, n-gram | `set_hack_ngram.sh` | `best_hack_ngram2` | no |

* **SHR** uses candidate words from the [Sanskrit Heritage Reader](https://sanskrit.inria.fr/). **N-gram** needs no outside tool.
* **Path ranking** is the paper's PRCP module, which corrects the model's output using the sentence graphs. The code calls it constrained inference (`constrained_inference.py`).

## 1. Install

You need Linux and conda. The code uses **Python 3.7, PyTorch 1.5.0 and fastNLP 0.5.0**. Newer versions will not work.

```bash
git clone https://github.com/rsingha108/TransLIST
cd TransLIST
conda create -n tlat0 -c conda-forge python=3.7 pip
conda activate tlat0
pip install -r requirements.txt
```

Then replace four fastNLP files with our versions. Give the folder that holds your conda environments:

```bash
bash requirements.sh ~/anaconda3/envs
```

This copies `tester.py`, `dataset.py`, `metrics.py` and `crf.py` from `fastnlp-copy` into the installed fastNLP. `tlat0.yml` lists the exact environment that we used in 2022.

## 2. Get the files

Put the zip files in the main `TransLIST` folder. Do not unzip them yourself.

| File | Where | Needed for |
|---|---|---|
| `sktWS.zip` | [our Drive folder](https://drive.google.com/drive/folders/1SCU_MwzePYai0ymAE3B5xuC8JhBZlxMd?usp=sharing) | everything (train, dev and test sentences) |
| `saved_models.zip` | our Drive folder | everything (the four trained models) |
| `SIGHUM_SHR_Lattices.zip` | our Drive folder | SIGHUM, SHR |
| `SIGHUM_Ngram_Lattices.zip` | our Drive folder | SIGHUM, n-gram |
| `Hack_Lattices.zip` | our Drive folder | Hackathon |
| `skt.zip` (651 MB) | [the SIGHUM dataset on Zenodo](https://zenodo.org/records/803508) | path ranking on SIGHUM (the sentence graphs) |

Then run these two commands:

```bash
bash setup.sh
python make_embeddings.py V0/saved_models/best_sighum_shr2 SIGHUM_embeds
```

For Hackathon, also run:

```bash
python make_embeddings.py V0/saved_models/best_hack_shr2 Hackathon_data/embeds
```

**About the embeddings.** `make_embeddings.py` takes the original list of characters, bigrams and words from a trained model and gives each one a random starting vector. The 2022 embedding files are no longer in the Drive folder. They were also started at random (see `embedding_gen.py`) and learned during training, so there is no pretrained vector file to look for. Our trained models carry their own weights, so these random vectors do not affect their test scores.

**About the Hackathon graphs.** The graphs for path ranking on Hackathon (`Hackathon_data.zip`) are not in the Drive folder at the moment. You can test and train both Hackathon models without them, but not run path ranking on Hackathon.

## 3. Test our trained models

These are the steps for the best model, **SIGHUM, SHR**:

```bash
# from the main TransLIST folder
bash set_sighum_shr.sh ~/anaconda3/envs

cd V0
python flat_main_bigram.py --status test --test_model best_sighum_shr2 --device cpu
cd ..

python constrained_inference.py --dataset sighum
```

The first Python command prints the scores before path ranking, and the second prints them after it. Each takes roughly 15 minutes on a CPU. For a GPU, use `--device 0` in place of `--device cpu`.

For another setting, change the setup script and the model name using the table at the top. Skip `constrained_inference.py` for the n-gram models.

### Scores to expect

| Setting | Precision | Recall | F1 | Perfect match |
|---|---:|---:|---:|---:|
| SIGHUM, n-gram | 96.98 | 96.78 | 96.88 | 86.52 |
| SIGHUM, SHR, before path ranking | 97.79 | 97.46 | 97.62 | 88.86 |
| **SIGHUM, SHR, after path ranking** | **98.81** | **98.93** | **98.87** | **93.98** |
| Hackathon, n-gram | 96.69 | 95.74 | 96.21 | 79.29 |
| Hackathon, SHR, before path ranking | 96.63 | 95.70 | 96.16 | 78.94 |
| Hackathon, SHR, after path ranking | 97.78 | 97.44 | 97.61 | 85.48 |

The code calls the last column accuracy: the share of sentences that are fully correct. Your scores can differ by about 0.1, because Python orders words differently on each run. Put `PYTHONHASHSEED=0` before a command to get the same result every time.

We re-ran the three SIGHUM rows in December 2026 with the steps above, and F1 matched within 0.05.

## 4. Train your own model

Run the setup script for your setting from the main folder, then train from `V0`:

```bash
bash set_sighum_shr.sh ~/anaconda3/envs
cd V0
python flat_main_bigram.py --status train --batch 8 --device 0
```

| Setting | Setup script | Batch size |
|---|---|---|
| SIGHUM, SHR | `set_sighum_shr.sh` | `--batch 8` |
| SIGHUM, n-gram | `set_sighum_ngram.sh` | `--batch 4` |
| Hackathon, SHR | `set_hack_shr.sh` | `--batch 8` |
| Hackathon, n-gram | `set_hack_ngram.sh` | `--batch 4` |

The trained model is saved in `V0/saved_models`. Rename it, then test it as in step 3 with its new name after `--test_model`. Scores vary a little from one training run to the next.

**What the setup scripts do,** in case you want to do it by hand: they copy the dataset into `sktWS`, copy the embeddings into the main folder, and set `setting` on line 310 of the installed `fastNLP/core/dataset.py` to `sighum-shr`, `sighum-ngram`, `hack-shr` or `hack-ngram`.

## 5. Try your own sentence

This gets the candidate words for your sentence from the Sanskrit Heritage Reader website, so it needs an internet connection. Write the sentence in [SLP1](https://en.wikipedia.org/wiki/SLP1).

```bash
cd V0
python interactive_module.py --sentence="ahaM sOBapateH senAm AyasEr BujagEr iva"
```

```
Final Segmentation :  aham sOBa pateH senAm AyasEH BujagEH iva
```

## Common problems

| What you see | What to do |
|---|---|
| `skt.char.vec` or another `.vec` file is not found | Run `make_embeddings.py` (step 2), then the setup script again |
| A `.graphml` file is not found | Put `skt.zip` in the main folder and run `bash setup.sh` again |
| A `.lat` file is not found | The lattice zip for your setting is missing, or you ran the setup script for another setting |
| Scores far below the table | Run the setup script again. It must match the model you test |
| CUDA errors on a new GPU | PyTorch 1.5.0 does not support recent GPUs. For testing, use `--device cpu` |

If something else goes wrong, please open an issue with the command you ran and the full error.

## Datasets

* [SIGHUM](https://zenodo.org/records/803508)
* [Hackathon](https://sanskritpanini.github.io/dataset.html)

## Citation
If you use our tool, we'd appreciate if you cite our paper:
```
@misc{sandhan_TransLIST,
  doi = {10.48550/ARXIV.2210.11753},
  url = {https://arxiv.org/abs/2210.11753},
  author = {Sandhan, Jivnesh and Singha, Rathin and Rao, Narein and Samanta, Suvendu and Behera, Laxmidhar and Goyal, Pawan},
  keywords = {Computation and Language (cs.CL), FOS: Computer and information sciences, FOS: Computer and information sciences},
  title = {TransLIST: A Transformer-Based Linguistically Informed Sanskrit Tokenizer},
  publisher = {arXiv},
  year = {2022},
  copyright = {Creative Commons Attribution 4.0 International}
}
```


## License
This project is licensed under the terms of the `Apache license 2.0`.


## Acknowledgements
We build our system on top of the codebase released by [Flat-Lattice](https://github.com/LeeSureman/Flat-Lattice-Transformer).
