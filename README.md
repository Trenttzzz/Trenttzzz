# Azza Farichi Tjahjono

**ML Systems & Small Language Models** · Student at **Institut Teknologi Sepuluh Nopember**

Currently learning Deep Learning, Machine Learning, and Agentic Systems, building small language models from scratch, low-level GPU inference engines, and local-cloud agentic systems.

<p>
  <a href="https://farichi.dev"><img src="https://img.shields.io/badge/Portfolio-farichi.dev-181717?style=flat-square&logo=googlechrome&logoColor=white" alt="Portfolio"></a>
  <a href="https://huggingface.co/Trentz"><img src="https://img.shields.io/badge/Hugging_Face-Trentz-FFD21E?style=flat-square&logo=huggingface&logoColor=black" alt="Hugging Face"></a>
  <a href="https://www.linkedin.com/in/azza-farichi-465600288/"><img src="https://img.shields.io/badge/LinkedIn-Azza_Farichi-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://kaggle.com/trenttzzz"><img src="https://img.shields.io/badge/Kaggle-trenttzzz-20BEFF?style=flat-square&logo=kaggle&logoColor=white" alt="Kaggle"></a>
</p>

---

## Selected Projects

### Turing SLM Inference Engine
*C++ & CUDA inference engine built from scratch for `Qwen3-0.6B` on a 4 GB GTX 1650 (Turing, no Tensor Cores).*
- Implemented W4A16 GEMV kernels, INT8 KV cache, kernel fusion, split-KV attention, and CUDA Graphs for decode, paired with a web UI for streaming output and live GPU metrics.
- Benchmarked on GTX 1650 at **242.04 tok/s** (sampling) and **236.53 tok/s** (greedy) — see repository for full benchmark configuration and baselines.
- **Links:** [Repo & Benchmarks](https://github.com/Trenttzzz/turing-slm-inference-engine)

### IndoLM
*Small Indonesian language model family trained from scratch.*
- Pretrained **IndoLM-L v0.1** (**148.7M** parameters, **2,048**-token context window), then fine-tuned **IndoLM-L v0.1 Instruct** for single-turn Indonesian instruction following.
- **Links:** [Live Demo](https://indolm.farichi.dev) · [GitHub](https://github.com/Trenttzzz/indolm) · [Base Model](https://huggingface.co/Trentz/IndoLM-L-v0.1) · [Instruct Model](https://huggingface.co/Trentz/IndoLM-L-v0.1-Instruct)

### AgentRelay
*Local-first tool-calling router with automatic escalation to cloud models.*
- Runs agent steps locally first and falls back to a cloud model when tool calls fail validation, actions start repeating, or confidence is low.
- On an 18-task automated tool-calling suite: **18/18** tasks solved in hybrid mode (matching cloud-only vs. **14/18** local-only), executing **43.5%** of steps locally and reducing API cost by **23.4%** (with higher per-step latency when local attempts escalate to cloud).
- **Links:** [Repo, Architecture & Benchmarks](https://github.com/Trenttzzz/agent-relay)

### PantunGPT
*Character-level decoder-only Transformer that takes two sampiran lines and generates two isi lines.*
- **Browser demo:** ONNX model running client-side via ONNX Runtime Web (WASM) with an Astro frontend.
- **AI Club final project:** Beginner Colab exercise covering target shifting for next-character prediction, causal masking, greedy/sampling decoding, and team Gradio demos.
- **Links:** [Web Demo](https://pantun.farichi.dev)

---

## Currently Exploring

- Building an **IndoLM-L** inference engine for **Apple Silicon GPUs** and learning GPU kernel programming on Mac.
- Evaluating when agents should execute tool calls locally versus escalate to the cloud across **task success, cost, and latency**.

---

## GitHub Activity

<div align="center">
  <picture>
    <source
      srcset="./profile-summary-card-output/github_dark/3-stats.svg"
      media="(prefers-color-scheme: dark)"
    />
    <source
      srcset="./profile-summary-card-output/default/3-stats.svg"
      media="(prefers-color-scheme: light), (prefers-color-scheme: no-preference)"
    />
    <img src="./profile-summary-card-output/default/3-stats.svg" alt="GitHub Stats" />
  </picture>

  <picture>
    <source
      srcset="./profile-summary-card-output/github_dark/2-most-commit-language.svg"
      media="(prefers-color-scheme: dark)"
    />
    <source
      srcset="./profile-summary-card-output/default/2-most-commit-language.svg"
      media="(prefers-color-scheme: light), (prefers-color-scheme: no-preference)"
    />
    <img src="./profile-summary-card-output/default/2-most-commit-language.svg" alt="Top Languages" />
  </picture>

  <br />

  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="https://raw.githubusercontent.com/Trenttzzz/Trenttzzz/output/github-contribution-grid-snake-dark.svg"
    />
    <source
      media="(prefers-color-scheme: light)"
      srcset="https://raw.githubusercontent.com/Trenttzzz/Trenttzzz/output/github-contribution-grid-snake.svg"
    />
    <img
      alt="GitHub contribution grid snake animation"
      src="https://raw.githubusercontent.com/Trenttzzz/Trenttzzz/output/github-contribution-grid-snake.svg"
    />
  </picture>
</div>
