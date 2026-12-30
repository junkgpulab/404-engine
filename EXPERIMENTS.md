# What we tried, what it gave, what failed

Two Tesla P100-PCIE-16GB, 175 W a card, 1328 MHz at most, PCIe 3.0 x16 each, driver 580.196.07, CUDA 12.9. Model: Qwen4-35B-A3B UD-Q4_K_XL. 27 and 28 December 2026.

Rules we kept: temperature 0, the same requests for every engine, the power limit read in the same run, and a change only stays when the answers stay the same.

"Window" is one step of the engine. "Rows" is how many words it handles at once: the last one plus the guesses. A window of 3 rows checks 2 guesses.

## Where it started

Scream's Q4E, commit `462854e`, tokens per second inside the engine, 2 guesses, 512 tokens:

| code | prose | reasoning | editing |
|---|---|---|---|
| 190 / 202 / 181 | 145 / 156 / 141 | 198 / 182 | 203 |

A window of 1 / 2 / 3 / 4 / 5 rows took 8.3 / 10.4 / 12.6 / 15.4 / 17.9 ms.

**Two thirds of a step was waiting.** Power stood at 110-173 W, the clock at its maximum, the memory about a third busy. Our math from the measured windows: at 3 rows the memory needs 31 % of the time and the arithmetic 19 %.

## The ladder

One new Python program (the second column of "code"), inside the engine, 512 tokens unless noted:

| Change | tok/s |
|---|---|
| Start | 202 |
| Weights of the next step load early, new kernels for all steps | 276 |
| The mixer as one launch (`mix5`) | 301 |
| One mixer kernel instead of two copies: the code fits | 315 |
| Experts as one list of rows (`moez`) | 322 |
| The guessing layer's input matrix in one launch (`ehw`) | 328 |
| The last mixers through the same kernel (`solo`) | 334 |
| Number of guesses by good tokens per millisecond, up to 7, and the recurrence rewritten (`rec`) | 386 |
| Output matrix in two rounds (`qhead`) | 404 |

The video uses the first code program of the same set. For that one the steps are 190, 260, 282, 295, 302, 307, 313, 334, 338, 356.

A window of 1 / 2 / 3 / 4 / 5 rows now takes 5.5 / 6.3 / 7.2 / 8.3 / 9.4 ms.

## What stayed

**1. Loading before it is needed.** A P100 has 14.3 MB of registers a card, enough to hold the start of the next matrix. So each launch asks for the next step's weights while its own slow part still runs. The launches also hand over without a meeting of all blocks: a result word carries a pattern no sum can have until its real value arrives. Window of 3 rows: 12.6 to 9.2 ms.

**2. Code that fits.** The card keeps 128 KB of code going round. One KB more and every launch fetches its code again: about 0.33 us a KB for simple code and 42 to 65 us for our joined launches (`bench/mb_icap.cu`). One layer's kernels were 45.2 + 45.2 + 31.9 + 19 = 141 KB, because the mixer was compiled twice. Making that a choice at run time gave 96-105 KB, and 281 to 295 tok/s for one small change.

**3. The number of guesses.** Before a row is added, the engine compares the chance that all guesses hold with what the row costs in milliseconds. The guessing layer is too sure of itself (its "0.85" was right 0.59 of the time), so its chances are corrected first. With the new kernels' own times in the rule, longer guesses pay sooner.

**4. The output in two rounds.** Every one of the 248,320 words first gets a rough score from a 4-bit copy, with a bound on how wrong it can be. Only words that can still win get the exact score. The median is 154 words a card at 3 rows. Bench at 3 rows: 562 to 251 us. The bound covers the 4-bit copy; the rounding of the half-precision sums is covered by a measured margin of 5 %, not by a proof. In about 4,170 tokens at five window sizes the winner and its score never differed.

**5. Smaller steps that stayed:** bytes to floats in one issue slot (`i2f`, from 2 rows on), the attention of a short chat in one launch (`att1`), the router with two rows a warp (`routerw`), and one shared noise for the model, the guesses and the sampler at a temperature above 0 (`couple`).

## What we dropped

| Idea | Result |
|---|---|
| Long chats in three launches (`lqsa`) | Right answers, faster at 1-2 rows, slower from 3 on: its code pushes the window over the 128 KB again. Off |
| A second guessing model (DFlash 2) next to the built-in layer | 282 / 302 / 274 on code against 300 / 313 / 292 without it. It costs what it saves |
| Two chains of launches side by side | 51.5 to 50.8 us at best |
| Sending each card its work from a thread of its own (`twohost`) | 0.00 ms |
| Asking for the next rows into the L2 cache while waiting | No gain, or up to 2.8 us slower |
| Mixed-precision multiply-add for the sums | Full speed, but only 17 of 1,048,576 results exact |
| Attention without meetings (`leapatt`) | 0.2 ms slower at every size |
| Two earlier forms of the mixer (`mix2`, `mix3`) | Right answers, no real gain |
| Rows packed in whole 32-byte sectors | 576 against 576 GB/s |
| 3-bit copy for the rough output score | A third of the rows left one time in ten |

## What we learned about the P100

- One SM has one queue to the memory. A small load takes 319 clocks alone and 3,650 behind other rows. Send the small, urgent loads first.
- 5 to 10 KB of loads under way per SM are enough. More only makes the queue longer.
- 8 KB of code lie next to an SM. Straight code that runs once with few threads costs about 0.3 us a KB to fetch.
- A barrier costs about 300 clocks from the last warp's arrival.
- A word that all 56 blocks keep asking for arrives 2.2-3.4 us after it is written. With 8 readers it takes 0.6. So write several copies.
- The compiler moves loads down to their first use. Tie them to something needed earlier, or the early load is not early.
- A bench must go round the data of several layers. With one layer it found its own data in the cache: 22 us in the bench, 29.9 in the engine.

## The final round, through the server

One chat, 64K context, temperature 0, tokens per second:

| Test | Scream's split engine | Scream's Q4E | 404 Engine |
|---|---|---|---|
| code 1 / 2 / 3 | 188 / 212 / 171 | 186 / 191 / 178 | 341 / 380 / 328 |
| prose 1 / 2 / 3 | 131 / 142 / 130 | 143 / 155 / 139 | 248 / 268 / 234 |
| reasoning 1 / 2 | 199 / 184 | 186 / 174 | 372 / 339 |
| HumanEval+, 80 tasks, middle (right) | 248 (75) | 268 (75) | 398 (75) |
| file edit, Python / Markdown | 277 / 296 | 326 / 345 | 391 / 394 |

- All 19 texts and all 80 HumanEval+ answers are the same as the Q4E's, word for word.
- Tools 13 of 13, finding a fact in 4K-32K tokens 12 of 12, logic 12 of 12.
- About 78 % of a HumanEval+ answer repeats the question, and an edit copies most of the file. Those speeds are not the speed of wholly new text.
- A clean install from this page measured 403 in the middle, 429 at the top, and 36 of 80 tasks at 404 or more. A third run gave 401 / 426 / 32.
- Behind 4K to 61K tokens, with a slightly older version: 213-289 tok/s, against 143-180 for the Q4E.
- The goal was 300 everywhere. Prose did not get there.

## 29 December: copying at most 4 words instead of 7

Found by Moez2705, a viewer on YouTube. Same engine, same two cards, 175 W a card, temperature 0, one run of each; only `--lookup` differs.

| Test | `--lookup 7` | `--lookup 4` |
|---|---|---|
| HumanEval+, 80 tasks, middle / top / at 404 or more | 401 / 426 / 32 | 470 / 503 / 79 |
| file edit, Python | 389 | 468 |
| Snake game, first 512 tokens | 383 | 391 |
| story | 225 | 225 |

- All 80 answers and the three other texts are the same, word for word.
- It helps where the answer repeats text. New text hardly changes.

## 29 December: 256K tokens of context, and copying from the whole chat

Both from Moez2705, who tested them first. Same two cards, 175 W a card, temperature 0, `--lookup 4`, one run of each. "Whole chat" is `LOOKUP_SCAN` 1 << 18 instead of 1 << 16.

| Test | 64K | 256K | 256K, whole chat |
|---|---|---|---|
| HumanEval+, 80 tasks, middle / top | 468 / 502 | 461 / 493 | 456 / 490 |
| Python / story | 351 / 229 | 343 / 223 | 338 / 221 |
| the same behind 33K tokens | 288 / 202 | 285 / 200 | 284 / 199 |
| copying a file from ~90K tokens back | - | 330 | 400 |
| reading 34K / 102K / 258K tokens | 2297 / - / - | 2290 / 2229 / 2052 | 2259 / 2214 / 2044 |
| system RAM in use | 22 GB | 29 GB | 29 GB |

- All 80 answers and the other texts are the same in every column, word for word. The copied file is right to the letter.
- Three passwords hidden in 258K tokens: the first two came back in full. The answer was cut off by our own limit of 120 tokens inside the third, which had begun right. Moez2705 got all three back from 243K tokens.
- The small drop from the second to the third column is within what single runs and warmer cards give.

## 30 December: running without P2P

The two-step output head (`qhead`) wrote into the other card's memory without asking whether it can. Without P2P the first request ended in an illegal memory access. Found and fixed by justinbukoski (pull request 3), confirmed on a second machine by Neon-Pumpkin. Two P100s, 175 W a card, temperature 0, 64K, one run of each; without P2P is `Q4E_XCHG=host`.

| | 80 tasks, middle / top | at 404 or more | story |
|---|---|---|---|
| before the fix, P2P | 467 / 501 | 79 | 230 |
| with the fix, P2P | 467 / 501 | 79 | 230 |
| with the fix, no P2P | 337 / 361 | 0 | 164 |

All 80 answers and the story are the same in the three runs, word for word.

## 30 December: pictures and four chats (version 1.1)

Scream-P100 took over our writing kernels on 30 December and made them work with pictures, several chats and contexts in the computer's memory (commit `d333c57`). We took their engine files back, kept our two changes (`--lookup 4`, copying from the last 256K tokens), and measured whether one chat still runs at full speed. Two P100s, 175 W a card, temperature 0, 80 HumanEval+ tasks and one story, one run each.

| Setting | middle / top | at 404 or more | story |
|---|---|---|---|
| version 1.0 with the P2P fix | 467 / 501 | 79 | 230 |
| Scream-P100 as it ships, one chat, 768K, `--lookup 7` | 397 / 421 | 22 | 222 |
| the same with `--lookup 4` | 456 / 495 | 79 | 223 |
| + pictures | 460 / 492 | 79 | 222 |
| + pictures, 256K | 458 / 492 | 79 | 222 |
| + pictures, 64K: **version 1.1** | 468 / 501 | 79 | 230 |
| + pictures, four chats, 768K, one of them busy | 458 / 493 | 78 | 221 |

- All 80 answers and the story are the same in every row, word for word.
- Pictures cost no speed when none is sent. The long context costs about 2 %, so 64K stays the normal setting.
- Four chats share the cards, they do not add up: five short tasks a chat, waiting and reading included, 271 tokens per second for one chat, 220 for two together, 249 for four together.
- Two test pictures, a receipt with coloured shapes and a character: all text, shapes and colours right. The processor looks at the picture, 5.5 and 12 seconds from question to finished answer.
- Installed from scratch in a new folder with the steps on the page: one chat 468 / 502, 79, story 229.
