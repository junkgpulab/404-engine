# 404 Engine

**Qwen 4 35B at 404 tokens per second and more, on two Tesla P100 cards from 2016.**

Made by Junk GPU Lab. [Watch how it was built](https://www.youtube.com/watch?v=q1N5hxv9Bo0) · [More tests on old GPUs](https://www.youtube.com/@junkgpulab)

> **This needs two Tesla P100 16 GB cards or two Tesla V100 32 GB cards. It does not run on anything else.** Two P40s? [Scream](https://github.com/Megla123/Scream-P100) has a build for your cards.

404 Engine is the Q4E engine of [Scream-P100](https://github.com/Megla123/Scream-P100) with its writing part rewritten for the P100. The model file stays the same, and so do the answers: at temperature 0 all 80 test answers match the original engine word for word.

**New in 1.1 (30 December): it reads pictures, and it can serve up to four chats at once.** The speed of a single chat stayed the same. These parts come from [Scream-P100](https://github.com/Megla123/Scream-P100), which took over our writing kernels and built them around everything their engine can do. Thank you, Megla123 and everyone there. [How to update](#update-from-10).

## Speed

Two P100s, 175 W a card, one chat, temperature 0, through the server, tokens per second:

| Test | 404 Engine |
|---|---|
| 80 short Python tasks (HumanEval+), middle speed | **470** |
| The same 80 tasks, fastest / how many reach 404 | **503** / 79 |
| Python file edit | **468** |
| Snake game, first 512 tokens / whole game | **391** / 355* |
| New Python program | **341** |
| C++ program | **328** |
| Reasoning | **339-372** |
| Prose | **234-268** |

**29 December:** the engine now copies at most 4 repeated words at a time instead of 7 (`--lookup`). That took the 80 tasks from 401 to 470 and a file edit from 389 to 468, with the same answers word for word. Found by Moez2705, a viewer on YouTube. Thank you. Already installed? Update, then run `profile404.py` again.

*Whole game, Python program, C++, reasoning and prose were measured on 28 December with the old setting. The video and the white paper show the old speeds too.

Answers in the 80 tasks repeat part of the question, and edits copy most of the file, so both run faster than wholly new text. 75 of the 80 tasks are solved correctly.

| Version 1.1, the same 80 tasks | middle | top | 404 or more | story |
|---|---|---|---|---|
| One chat, 64K (`profile-404.json`) | 468 | 502 | 79 | 229 |
| Four-chat setting, one chat busy (`--chats`) | 458 | 492 | 79 | 221 |
| One chat, 256K (`--long`) | 458 | 492 | 79 | 222 |

All 80 answers and the story are the same in the three settings, and the same as in version 1.0, word for word. One run of each; a second run of the normal setting on warmer cards gave 463 / 498.

The same 80 tasks on the same two cards: llama.cpp 45 (standard settings, 28 Dec 2026), Strata 0.1.74 96 (4 Dec), Scream's split engine 248, Scream's Q4E 268, 404 Engine 470. These projects keep improving, so look at their pages for today's numbers.

## What you need

- Two Tesla P100 16 GB (PCIe), each ideally in a PCIe 3.0 x16 slot, with "Above 4G Decoding" on in the BIOS; or two Tesla V100 32 GB PCIe for the V100 build
- P2P is recommended, not required: the engine is fastest when the two cards can reach each other's memory directly. `nvidia-smi topo -p2p r` should say `OK` between them. On a board with two CPUs, put both cards in slots of the same CPU.
- Real airflow: these cards have no fans
- Linux x86-64, 64 GB of RAM, about 45 GB of free disk
- NVIDIA driver 580 (tested on both P100 and V100) and CUDA 12.x (tested: 12.9; CUDA 13 can't build for the P100/V100)
- gcc (tested: 13.3), CMake 3.22+, git, Python 3.10+

## Install

```bash
bash check.sh                                    # checks cards, driver, CUDA, memory; stops if something is missing
bash engine-q4e/build.sh                         # builds the engine
bash setup.sh /data/qwen4-35b                    # downloads the server and the model (37 GB), builds the picture part
python3 profile404.py /data/qwen4-35b            # writes the 404 Engine settings
bash run.sh /data/qwen4-35b --config /data/qwen4-35b/profile-404.json
```

### Tesla V100 32 GB

V100 support was built and tested by [justinbukoski](https://github.com/justinbukoski): 416 tok/s in the middle, 468 at the top, on two 32 GB cards with the ThinkingCap version of Qwen 4. I don't have V100s, so I can't test it myself.

```bash
bash check.sh                                    # checks cards, driver, CUDA, memory
bash engine-q4e/build.sh --v100                  # builds the engine for sm_70 into build-v100/
bash setup.sh /data/qwen4-35b --v100             # downloads the server and the model (37 GB), builds the picture part
python3 profile404.py /data/qwen4-35b            # writes the 404 Engine settings
bash run.sh /data/qwen4-35b --config /data/qwen4-35b/profile-404.json
```

### Pictures

Send them the way the OpenAI API does it, as `image_url` with a `data:image/png;base64,...` address. The processor looks at the picture, the cards write the answer. On our 2016 Xeon a 900x600 picture took 5.5 seconds from question to finished answer, a 1086x1448 one 12 seconds. Don't need pictures? `bash setup.sh /data/qwen4-35b --no-pictures`.

### Four chats at once

```bash
python3 profile404.py /data/qwen4-35b --chats    # writes profile-404-chats.json
bash run.sh /data/qwen4-35b --config /data/qwen4-35b/profile-404-chats.json
```

Up to four chats get their answers at the same time instead of waiting for each other. The cards don't write more in total: with short coding tasks we measured 271 tokens per second for one chat, 218 for two together and 244 for four together, waiting and reading included. If you are the only one using it, stay with the normal setting. This setting used about 43 GB of RAM on our machine, the normal one 24 GB.

### Long chats: 256K tokens

```bash
python3 profile404.py /data/qwen4-35b --long     # writes profile-404-long.json
bash run.sh /data/qwen4-35b --config /data/qwen4-35b/profile-404-long.json
```

256K tokens of context instead of 64K, for about 7 GB more RAM and 2-3 % less speed in short chats. Reading 258,000 tokens took 2 minutes 6 seconds. The answers in our tests were the same, word for word. Installed before 29 December? Update and run `bash engine-q4e/build.sh` again: the engine now looks for text to copy in the whole chat, not only in the last 64K tokens. That took copying a file from about 90,000 tokens back from 330 to 400 tokens per second. The long context and this change come from Moez2705.

### Update from 1.0

```bash
git pull
bash engine-q4e/build.sh                         # the engine changed: build it again
bash setup.sh /data/qwen4-35b                    # adds the picture part, keeps your model files
python3 profile404.py /data/qwen4-35b            # writes the settings again
```

Your old settings are kept as `profile.json.old` and `profile-one.json.old`.

The server speaks the OpenAI API on `http://127.0.0.1:8080/v1`.

## Test your speed

```bash
python3 speedtest.py --port 8080
```

It runs the 80 tasks and prints one line with your cards, power limit, middle speed and top speed. Tell us what you get.

## What makes it fast

1. **Loading before it is needed.** The weights of the next step are on their way while the present step still calculates.
2. **Code that fits.** One layer's kernels were 141 KB, and the card keeps 128 KB of code close by. Now they fit.
3. **The right number of guesses.** Before every step the engine picks how many words to guess by what gives the most good tokens per millisecond, up to 7.
4. **Skipping what can't win.** A rough score rules out nearly all 248,320 words; only a few hundred get the exact one.

Everything we tried, with the numbers and the failures: `EXPERIMENTS.md`. The white paper: https://doi.org/10.5281/zenodo.25764960

## Limits

- This model file only: Qwen4-35B-A3B UD-Q4_K_XL. Tested with Unsloth's UD-Q4_K_XL file from before 28 December. The installer downloads that exact file.
- 12 GB P100s: not tested by us, and `check.sh` stops there. mrjohnk has it running on two of them with the smaller UD-Q3_K_XL file. With version 1.1 that gives 211 tokens per second on mixed work at 150 W a card, and up to 262K of context. [How to do it](https://github.com/junkgpulab/404-engine/issues/1) · [his 1.1 numbers and settings](https://github.com/junkgpulab/404-engine/issues/1#issuecomment-8260575250). Zthomson1999 runs their own modified version on two 12 GB cards without P2P, with the same UD-Q3_K_XL file: 319 tokens per second in the middle on the 80 tasks at a 250 W limit, and a prompt of 520K tokens. [Their report and settings](https://github.com/junkgpulab/404-engine/issues/5).
- 64K tokens of context in the normal setting (256K with `--long`)
- Pictures: tested with single PNG pictures. The first look at a large picture takes seconds, because the processor does it
- Without P2P between the cards it is slower: 337 tokens per second on the 80 tasks instead of 467, prose 164 instead of 230, with the same answers word for word. Until 30 December it crashed there. Found and fixed by justinbukoski, confirmed by Neon-Pumpkin. Installed before that? Update and run `bash engine-q4e/build.sh` again.
- New, for cards without P2P: add `,hostmix` to the end of the `Q4E_ON` line in your profile file. On our two P100s with P2P switched off, that went from 337 to 388 tokens per second on the 80 tasks, and prose from 166 to 193, with the same answers word for word. Made by Zthomson1999.
- Prose stays under 300 tokens per second
- Long chats are slower: 284-293 on code behind 4K to 32K tokens, measured with a slightly older version

## Citing

If you use 404 Engine or its methods, please cite Junk GPU Lab, "404 Engine", version 1.1.0 (2026), and Scream-P100, which it is built on. Details: `CITATION.cff`. White paper: [doi:10.5281/zenodo.25764960](https://doi.org/10.5281/zenodo.25764960).

## Thanks

llama.cpp and ggml, Strata and sFNX, Scream-P100, and Unsloth for the model file. MIT licence. `LICENSE` and `NOTICE.md` say what is whose.
