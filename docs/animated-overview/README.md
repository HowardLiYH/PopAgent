# Financial Risk and Control — animated paper overview

A 58-second introduction to [the completed technical report](../v2/paper_completion/paper.pdf), presented for **Yuhao Li**. The owner requested the same animated, narrated, captioned README treatment used for Learning Allocation. This is a presentation-only addition, not a new experiment or a change to the paper.

[Captioned video](../../assets/financial-risk-control/video/financial-risk-control-animation-captioned.mp4) · [Clean video](../../assets/financial-risk-control/video/financial-risk-control-animation.mp4) · [Transcript](../../assets/financial-risk-control/video/animation-transcript.md) · [WebVTT captions](../../assets/financial-risk-control/video/animation-en.vtt)

![Video poster: better risk forecasts, better portfolio decisions?](../../assets/financial-risk-control/video/animation-poster.png)

## Story and evidence

The video follows the paper's question, architecture, two evaluators, primary uncertainty interval, twelve account outcomes and conclusion. Read the full report for earlier synthetic positive controls and historical comparisons omitted from this short introduction.

| Scene | Evidence | Interpretation retained |
| --- | --- | --- |
| Question | Paper, introduction | Better forecasts, decisions and accounts are separate claims. |
| Architecture | Paper §3.2; `trading_agents/v2/moe_research/model.py` | Shared HAR base plus three bounded log-variance corrections; a context gate weights corrections. Moving dots/line emphasis are illustrative, not fitted routing traces. |
| Two evaluations | Paper §§4–5; frozen PC protocol | Fixed equal BTC/ETH/SOL direction with variable scale is distinct from the inverse-volatility account policy. Same frozen forecasts and common causal correlation; 364 paired dates versus 365 account days in reused 2025 evidence. |
| Primary result | `artifacts/v2/pc-control-001/diagnostic_summary.json`, `primary` | Difference −0.000668; paired 14-day calendar-block 95% interval [−0.003251, +0.001852]. Neither superiority nor equivalence established. Pooled HAR's lowest risk-target point loss is descriptive. Forecast-scale caps do not bind. |
| Account endpoints | `artifacts/v2/pc-control-001/operational.json`, all twelve non-cash rows | Six models × two cost settings; every final equity is below the 10,000 USDT start. Blue is base costs (5 bp fee + 1 bp adverse slippage); orange is stress costs (10 + 2 bp). Funding enters separately. Dot positions show exact saved endpoint equity, not an invented time series or an inferential ranking. |
| Takeaway | Paper §§7–8 | No profitable strategy, reliable router increment, algorithmic originality or deployment readiness is established. Execution assumptions and reused outcomes limit interpretation. |

The result chart and account dots read the saved JSON files directly. No fitting, forecast regeneration, bootstrap, backtest, market request, account query or trading service is invoked. The 13-page paper and supplement remain unchanged. The public presenter credit does not resolve the manuscript's pending authorship review.

## Media and reproduction

- 1920 × 1080, 30 fps, 58 seconds; H.264/YUV420p video and AAC audio, fast-start MP4.
- English synthetic speech using Kokoro **Michael** (`am_michael`), not the author's recorded voice.
- Sentence-level captions use the measured boundaries of separately synthesized sentences. The README uses the captioned MP4, so captions are visible without an external subtitle track.
- Original code-drawn diagrams use the existing Learning Allocation renderer's layout primitives and timing machinery, adapted to this paper. No paper result figure or experimental artifact is overwritten.
- The opening frame contains the title and diagrams, making the native video preview identifiable before playback.

Requirements: Avenir Next font; Python with Kokoro 0.9.4, soundfile and Pillow; FFmpeg and FFprobe on `PATH`. See [build.json](build.json) for the exact tool/font/source hashes used for the published render. Font files and system voice assets are not redistributed. System speech/encoder changes may change output bytes.

From the repository root:

```sh
python3 tools/publication/build_animation.py --prepare --preview --render both
python3 tools/publication/verify_animation.py
```

The builder reads [script.json](script.json), writes [timeline.json](timeline.json), and keeps temporary speech/render previews under `/private/tmp/financial-risk-control-animation`. The verifier decodes both videos, checks duration/format/audio/captions, validates the displayed claims against the frozen results, and verifies that pre-existing research files are unchanged from the presentation baseline.

## Publication and provenance

The pre-video presentation baseline is `da37668` ([previous README](https://github.com/HowardLiYH/financial-risk-control/blob/da37668/README.md)). Its scientific paper/results are preserved. GitHub's native video attachment is used as a bare URL in the root README, because a repository MP4 link or ordinary HTML video element does not provide the same inline README player. The committed MP4 and transcript provide durable fallbacks.

[File and claim verification](verification.json), [decoded media review](media-review.json) and [Michael publication verification](michael-publication.json) accompany this package. Rendering and media inspection are presentation checks, not new scientific evidence or independent replication. Canonical engineering completion remains **78/126** and the research remains complete for author review.

## Michael narration update — 4 December 2026

The owner selected sample 2, **Michael**, for both project videos. The same Kokoro `am_michael` voice and speed 1.04 (a 4% pace increase over the audition to fit the original duration) are used here. Sentence audio is generated locally on CPU from the unchanged scientific script; scene holds and captions are recalculated from measured audio durations, retaining the 58-second video. No music is added.

Install rendering dependencies in an isolated Python environment with `pip install kokoro==0.9.4 soundfile Pillow==11.3.0`. The builder uses the pinned official model revision in `script.json` through `tools/publication/kokoro_narration.py`; set `HF_HOME` to reuse an existing model cache. After the initial model/phonemizer downloads, rendering can run offline. The speech is synthetic, not Yuhao Li's own voice.

The pre-update video remains in Git history. Previous build/verification/publication JSON files are preserved byte-for-byte under `archive-samantha/`; December 2 browser and motion receipts describe that earlier render. Current file hashes and sentence timings are in `build.json`, `verification.json`, and `timeline.json`; the Michael publication receipt identifies the replacement attachment. Research evidence and paper PDFs remain unchanged.
