# Attention Is All You Need

**Authors:** Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin
**Venue:** NeurIPS 2017  **Organization(s):** Google Brain, Google Research, University of Toronto
**arXiv:** [1706.03762](https://arxiv.org/abs/1706.03762)  **Code:** [tensor2tensor](https://github.com/tensorflow/tensor2tensor)  **Project page:** none

> *Example file. Demonstrates the structure of a `/paper-reading` output. Trimmed to ~1500 words for the example; full readings target 2500–4000.*

## TL;DR and contributions

The paper proposes the **Transformer** — a sequence-transduction architecture that drops recurrence and convolutions entirely and relies only on attention to mix information across positions. On English→German translation it matches or beats the best recurrent / convolutional models of 2017 while training in a fraction of the wall-clock time, because attention is parallelizable across the sequence and recurrent models are not.

**Main contributions:**
- An encoder–decoder built from **multi-head scaled dot-product attention** + position-wise feed-forward layers; no RNN or CNN anywhere.
- Sinusoidal **positional encodings** that let a position-agnostic operator (attention) recover order.
- Demonstrated SOTA on WMT 2014 EN-DE and EN-FR with much shorter training time on 8 GPUs.

**Compared against:** ByteNet, ConvS2S, GNMT, Deep-Att + PosUnk, MoE.
**On datasets:** WMT 2014 EN-DE (4.5M pairs), WMT 2014 EN-FR (36M pairs).
**Headline improvements:** 28.4 BLEU on EN-DE (+2.0 over best prior), 41.8 BLEU on EN-FR — at ~3.5 days training on 8 P100s vs. weeks for the recurrent baselines.

## What matters, what doesn't

- **🎯 Core idea (read carefully):** scaled dot-product attention + multi-head attention + positional encoding. These three together are the entire architectural contribution; the rest is plumbing.
- **🎯 Core idea:** the masking pattern in the decoder's self-attention (the lower-triangular mask) is what makes generation autoregressive. Skim past it and the output structure won't make sense.
- **🔧 Useful in practice:** the residual + LayerNorm + dropout pattern around each sublayer; the warmup-then-inverse-square-root learning-rate schedule; label smoothing. These are why training was stable.
- **📎 Nice to know:** the FLOPs vs. complexity table in §4 — informs when to prefer attention over recurrence (short sequences) vs. when not (very long ones).
- **⚠️ Deprecated / superseded:** the *exact* sinusoidal positional encoding has been largely replaced by learned absolute embeddings (BERT/GPT) or relative/rotary encodings (T5, LLaMA). Read it as historical motivation, not current practice.
- **🔕 Skippable:** the constituency-parsing experiment in §6.3 — a single-paragraph generalization claim that's overshadowed by everything that followed.

## Context and prerequisites

You should be comfortable with the **encoder–decoder framing** of sequence-to-sequence tasks: an encoder reads the source sequence and produces a sequence of vectors; a decoder consumes those vectors and emits the target sequence one token at a time. Before this paper, encoders and decoders were RNNs (LSTM / GRU) or stacked convolutions; the paper replaces both with attention.

You should know what **dot-product attention** is in the loose sense: given a query vector $q$ and a set of key–value pairs $(k_i, v_i)$, attention computes a weighted average of the values where the weight on each value is determined by how similar its key is to the query. The paper's contribution isn't inventing attention — Bahdanau et al. (2014) introduced attention in NMT with an additive scoring function, and dot-product attention was already in use for memory networks. The paper's contribution is making attention the *only* operator.

You should also have a working sense of **softmax** (turns a vector of scores into a probability distribution by exponentiating + normalizing), **layer normalization** (rescales features per-token to zero mean / unit variance, with learned scale and shift), and **residual connections** (output = input + sublayer(input), prevents gradient pathologies in deep stacks).

## Method

### The big picture (layman version)

The Transformer turns the same operation — attention — into the entire backbone of both the encoder and the decoder. Instead of reading a sentence left-to-right with a recurrent state, every token in the encoder gets to look at every other token *simultaneously* and decide how much of each to mix into its own representation. This happens in parallel across the whole sequence, which is why it trains much faster than an RNN. The decoder does the same thing but with two flavors of attention layered together: it attends to its own previously-emitted tokens (with a mask so it can't peek at future ones) *and* it attends to the encoder's output. Stack a handful of these layers, add a feed-forward network and a positional encoding so the model can tell which token is where, and you have a sequence model that hits state-of-the-art translation quality without a single recurrent connection.

### The walkthrough

**Scaled dot-product attention.** The core operation. Given queries $Q \in \mathbb{R}^{n \times d_k}$, keys $K \in \mathbb{R}^{m \times d_k}$, values $V \in \mathbb{R}^{m \times d_v}$:

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V
$$

The $QK^\top$ produces an $n \times m$ matrix of similarity scores between each query and each key; softmax along the rows turns each row into a probability distribution; multiplying by $V$ produces an $n \times d_v$ matrix where row $i$ is a weighted average of the values, weighted by how well key $j$ matched query $i$.

The $1/\sqrt{d_k}$ factor matters more than it looks. For large $d_k$, the dot products grow large in magnitude (variance grows linearly in $d_k$), pushing softmax into regions where its gradient vanishes. Dividing by $\sqrt{d_k}$ keeps the variance roughly constant. This is why it's *scaled* dot-product attention; without scaling, the paper reports it underperforms additive attention at large $d_k$.

**Multi-head attention.** Rather than computing one attention with all $d_\text{model}$ dimensions, project $Q, K, V$ into $h$ different lower-dimensional subspaces (using learned matrices $W_i^Q, W_i^K, W_i^V$), run scaled dot-product attention on each subspace independently, concatenate the results, and project back:

$$
\text{MultiHead}(Q,K,V) = \text{Concat}(\text{head}_1, \ldots, \text{head}_h) W^O
$$

where $\text{head}_i = \text{Attention}(QW_i^Q, KW_i^K, VW_i^V)$. The paper uses $h=8$, $d_k = d_v = d_\text{model}/h = 64$. The intuition: different heads learn to attend to different *kinds* of relationships (one might learn syntactic agreement, another might learn coreference, another lexical similarity) — averaging them in a single head would smear those signals together.

**Positional encoding.** Attention is permutation-equivariant: if you shuffle the input tokens, the output gets shuffled identically. To make order matter, the paper adds a deterministic positional vector to each input embedding before it enters the encoder/decoder:

$$
\text{PE}_{(\text{pos}, 2i)} = \sin(\text{pos} / 10000^{2i/d_\text{model}}), \quad \text{PE}_{(\text{pos}, 2i+1)} = \cos(\text{pos} / 10000^{2i/d_\text{model}})
$$

Different dimensions oscillate at different wavelengths (geometric progression from $2\pi$ to $20000 \pi$), so a linear combination of the dimensions can in principle encode arbitrary position-relative offsets. The paper notes that learned positional embeddings perform similarly; sinusoidal was chosen partly for the (largely unused-in-practice) ability to extrapolate to lengths beyond those seen at training.

**Encoder.** Stack of $N=6$ identical layers. Each layer = multi-head self-attention sublayer + position-wise feed-forward sublayer, each wrapped in `LayerNorm(x + Sublayer(x))` (residual connection then LayerNorm). The feed-forward is two linear layers with a ReLU between them, applied identically to each position; inner dimension $d_{ff} = 2048$, outer $d_\text{model} = 512$.

**Decoder.** Stack of $N=6$ identical layers. Each layer has three sublayers: (1) **masked** multi-head self-attention over the decoder's own previous outputs — the mask zeroes out attention to future positions so the model can't cheat at training time; (2) multi-head cross-attention where queries come from the decoder and keys/values come from the encoder's output; (3) the same position-wise feed-forward as the encoder. Residuals + LayerNorm around each.

**Why it works.** A reader new to this asks: why should removing recurrence work at all? The recurrent state was *the* mechanism for carrying information across positions. The answer is that the recurrent state was *also* a bottleneck — it forced sequential information flow, which limited parallelism and made gradients to early tokens travel through many time steps. Multi-head self-attention replaces "carry information through a state" with "go fetch information directly from any position you need it from", and the positional encoding lets the model still distinguish which token is which.

## Challenges in the field — and what this work addresses

**Recurrent training was sequentially bottlenecked.** RNN training has to compute the hidden state at time $t$ before time $t+1$; this is fundamental, not an implementation issue, and it means longer sequences mean linearly more wall-clock training time even on infinite parallelism. The Transformer dispatches *every* position's representation in a single matrix multiply per layer, which maps cleanly onto GPU/TPU primitives. This isn't just a faster model — it's a model that can use modern accelerators efficiently, which downstream work (BERT, GPT) needed to scale to billions of parameters.

**Long-range dependencies were learned poorly by RNNs.** Backprop through time has to send gradients through every intermediate step; even with LSTM gating, signal degrades over hundreds of steps. Self-attention has a *constant* path length between any two positions — every token can directly attend to every other token in a single layer. This makes long-range syntactic and semantic dependencies easier to learn.

**What this work does NOT address:** scaling to very long sequences. Attention is $O(n^2)$ in sequence length and memory; this is fine for sentence-level translation but breaks at document length or beyond, which set up the next decade of "efficient attention" research (sparse, linear, state-space, etc.).

## Experiments and results

EN-DE: 28.4 BLEU vs. 26.36 (best prior, ConvS2S Ensemble). EN-FR: 41.8 BLEU vs. 41.16. Trained big model: 3.5 days on 8 P100 GPUs. Ablations confirm: removing residuals breaks training; reducing $d_k$ below 64 hurts; many heads beats one head, but past 8 the returns flatten; sinusoidal vs. learned positional encoding is a wash.

## Code highlights

*Inferred from paper; the canonical implementation lives in `tensor2tensor/models/transformer.py` in the official repo (Apache 2.0).*

The reference implementation is closer to what most people use day-to-day than the paper's notation suggests. Key non-obvious details that show up in the code but are easy to miss in the paper:

- **Pre-norm vs. post-norm.** The paper writes `LayerNorm(x + Sublayer(x))` (post-norm). Many later implementations (including most modern Transformers) move LayerNorm *before* the sublayer (pre-norm), which trains much more stably for deep stacks. If you read the paper and the code feels different, this is usually why.
- **Attention masking.** The decoder's lower-triangular mask is implemented by adding a large negative number (`-1e9`) to the masked positions before softmax, not by zeroing the softmax output. Zeroing post-softmax doesn't compose with the attention math.
- **Label smoothing $\epsilon = 0.1$** during training only; not at inference.

## Open questions and limitations

- **$O(n^2)$ in sequence length** in both compute and memory. Scaling to long contexts requires architectural changes the paper doesn't address.
- **Where does each head specialize?** The paper shows visualizations of a few heads attending to interpretable patterns (anaphora, syntactic dependencies), but the analysis is anecdotal. Subsequent work (e.g. Voita et al. 2019) showed many heads are prunable, suggesting redundancy.
- **Position encoding choice has aged.** Sinusoidal absolute encodings are now rare in practice; learned absolute (BERT/GPT) and relative/rotary (T5, LLaMA) encodings dominate. The paper doesn't motivate sinusoidal strongly enough — it's worth knowing this is a place subsequent work moved on from.
