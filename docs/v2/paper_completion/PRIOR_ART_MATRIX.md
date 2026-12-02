# Prior-art matrix and reading-depth register

Verified December 2, 2026. Primary sources only. `Text` means the listed sections, not every proof. Abstract, indexed extract and metadata are intentionally distinct. Unknown splits/costs are not reconstructed from inference. None of these papers was independently replicated. Machine-readable details: [register](literature_register.json); bibliography: [BibTeX](references.bib).

## jacobs1991: Adaptive Mixtures of Local Experts

Jacobs, Robert A. and Jordan, Michael I. and Nowlan, Steven J. and Hinton, Geoffrey E. (1991), Neural Computation. DOI `10.1162/neco.1991.3.1.79`. [Primary locator](https://www.cs.toronto.edu/~fritz/absps/jjnh91.pdf). **Access/status:** Published; introductory text.

Vowel discrimination; input-gated independent neural experts; classical specialization. Detailed split and comparators not inspected; financial costs not applicable.

**Relationship:** Establishes conditional gating; no novelty claim for MR gate.

## jordan1994: Hierarchical Mixtures of Experts and the EM Algorithm

Jordan, Michael I. and Jacobs, Robert A. (1994), Neural Computation. DOI `10.1162/neco.1994.6.2.181`. [Primary locator](https://doi.org/10.1162/neco.1994.6.2.181). **Access/status:** Published; metadata; related 1993 conference introduction only.

Hierarchical mixture/EM background. The accessible hme.pdf is the earlier conference paper, not this journal text. Journal sample, baselines and results not audited; financial costs not applicable.

**Relationship:** Hierarchy is established; do not infer journal details from the conference version.

## shazeer2017: Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer

Shazeer, Noam and Mirhoseini, Azalia and Maziarz, Krzysztof and Davis, Andy and Le, Quoc and Hinton, Geoffrey and Dean, Jeff (2017), ICLR. [Primary locator](https://arxiv.org/abs/1701.06538v1). **Access/status:** ICLR; v1 abstract.

Language modeling/translation; sparse expert activation. Full training/evaluation splits and cost accounting not read. Financial costs not applicable.

**Relationship:** True conditional computation differs from merely zeroing already evaluated outputs; no CPU speed guarantee.

## dai2024: DeepSeekMoE: Towards Ultimate Expert Specialization in Mixture-of-Experts Language Models

Dai, Damai and Deng, Chengqi and Zhao, Chenggang and Xu, R.X. and Gao, Huazuo and Chen, Deli and Li, Jiashi and Zeng, Wangding and Yu, Xingkai and Wu, Y. and Xie, Zhenda and Li, Y.K. and Huang, Panpan and Luo, Fuli and Ruan, Chong and Sui, Zhifang and Liang, Wenfeng (2024), ACL. DOI `10.18653/v1/2024.acl-long.70`. [Primary locator](https://aclanthology.org/2024.acl-long.70/). **Access/status:** Published; abstract/metadata.

Language models; finely divided routed experts plus shared experts; GShard/dense comparators. Detailed corpora/splits not read; financial costs not applicable.

**Relationship:** Always-on shared experts are established; LLM results do not establish financial gains.

## finemoe2026: FineMoE: Fine-grained Load Balancing for Mixture-of-Experts with Token Scheduling

Zhao, Chenqi and Wu, Wenfei and Song, Linhai and Xu, Yuchen and Yuan, Yitao (2026), arXiv preprint. [Primary locator](https://arxiv.org/html/2511.16947v2). **Access/status:** Preprint v2, 2026-01-15; PDF cover/intro.

GPU token scheduling/load balancing; systems task, not financial forecasting. Detailed workload and baseline results not audited; financial costs not applicable.

**Relationship:** Use v2 PDF title: arXiv abstract metadata still shows older Linear Programming title. Different from FinMoE; no scheduler imported.

## finmoe2025: FinMoE: A MoE-based Large Chinese Financial Language Model

Zhang, Xuanyu and Yang, Qing (2025), FinNLP. DOI `10.18653/v1/2025.finnlp-1.4`. [Primary locator](https://aclanthology.org/2025.finnlp-1.4/). **Access/status:** Published; abstract.

Chinese financial language tasks and expert specialization; exact corpus/splits/comparator scores not inspected. No native risk/control test.

**Relationship:** Disambiguation only; does not establish variance prediction or execution benefit.

## moirai2025: Moirai-MoE: Empowering Time Series Foundation Models with Sparse Mixture of Experts

Liu, Xu and Liu, Juncheng and Woo, Gerald and Aksu, Taha and Liang, Yuxuan and Zimmermann, Roger and Liu, Chenghao and Li, Junnan and Savarese, Silvio and Xiong, Caiming and Sahoo, Doyen (2025), ICML, PMLR 267. [Primary locator](https://proceedings.mlr.press/v267/liu25an.html). **Access/status:** Published; abstract.

General time series; token routing versus frequency specialization; 39 evaluation datasets stated. Detailed training splits/costs not inspected.

**Relationship:** Specialization need not align with a fixed asset label; not a required CPU baseline.

## li2025: Theory on Mixture-of-Experts in Continual Learning

Li, Hongbo and Lin, Sen and Duan, Lingjie and Liang, Yingbin and Shroff, Ness B. (2025), ICLR. [Primary locator](https://arxiv.org/abs/2406.16437v3). **Access/status:** ICLR Spotlight per arXiv; v3, 2025-02-19; abstract and prior repo methods audit.

Overparameterized linear regression tasks and sparse routing/forgetting; paper recommends stopping router updates under its convergence conditions. Current review does not reverify every theorem or experimental split.

**Relationship:** Structured task assumptions do not prove retention on finance; periodic MR refitting is not continual learning evidence.

## montero2021: Principles and algorithms for forecasting groups of time series: Locality and globality

Montero-Manso, Pablo and Hyndman, Rob J. (2021), International Journal of Forecasting. DOI `10.1016/j.ijforecast.2021.03.004`. [Primary locator](https://arxiv.org/abs/2008.00444v3). **Access/status:** Published; v3 abstract/metadata.

Grouped time series; local/global representation and complexity comparison. Detailed benchmark splits not read; financial costs not applicable.

**Relationship:** Motivates pooling controls without a universal finite-sample dominance claim.

## hamilton1994: Autoregressive conditional heteroskedasticity and changes in regime

Hamilton, James D. and Susmel, Raul (1994), Journal of Econometrics. DOI `10.1016/0304-4076(94)90067-1`. [Primary locator](https://www.sciencedirect.com/science/article/pii/0304407694900671). **Access/status:** Published; indexed primary abstract.

US weekly returns; Markov switching ARCH, Gaussian/Student innovations and multiple regimes. Exact split/costs not read.

**Relationship:** Latent financial regimes precede neural gates; MR does not estimate this Markov model.

## corsi2009: A Simple Approximate Long-Memory Model of Realized Volatility

Corsi, Fulvio (2009), Journal of Financial Econometrics. DOI `10.1093/jjfinec/nbp001`. [Primary locator](https://statmath.wu.ac.at/~hauser/LVs/FinEtricsQF/References/Corsi2009JFinEtrics_LMmodelRealizedVola.pdf). **Access/status:** Published; indexed first-page abstract.

Multi-horizon realized-volatility regression; detailed sample/baseline tables not read in this pass; financial execution not audited.

**Relationship:** Our 1/7/30-day log-variance ridge/smearing model is a declared adaptation, not exact replication.

## patton2011: Volatility forecast comparison using imperfect volatility proxies

Patton, Andrew J. (2011), Journal of Econometrics. DOI `10.1016/j.jeconom.2010.03.034`. [Primary locator](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf). **Access/status:** Published author copy; introduction, section3 assumptions/propositions.

Noisy volatility proxies and loss-ranking robustness under conditional unbiasedness/regularity; QLIKE/MSE examples. Empirical tables not re-audited; no execution controller.

**Relationship:** Our hourly RV is a proxy; do not transfer robustness to the nonlinear risk-target loss.

## bollerslev2018: Risk Everywhere: Modeling and Managing Volatility

Bollerslev, Tim and Hood, Benjamin and Huss, John and Pedersen, Lasse Heje (2018), Review of Financial Studies. DOI `10.1093/rfs/hhy041`. [Primary locator](https://pure.au.dk/ws/files/154593513/Bollerslev_2018_Risk_everywhere_VOR.pdf). **Access/status:** Published VOR; introduction and section5 utility equations11–19, selected methods.

58 instruments across four classes, over20years; HAR/HExp/global models from daily/intraday information. Conditional constant Sharpe and mean-variance utility imply inverse-standard-deviation scaling; cost/speed analysis included. Reports pooling gains. Exact replication not performed.

**Relationship:** Prior art for pooling and economic evaluation; our10% target is fixed, not empirically optimal utility.

## ye2026: Regime-Gated Residual Mixture-of-Experts for Cross-Sectional Volatility Forecasting

Ye, Junyi and Borde, Gargi Vijay (2026), arXiv preprint. [Primary locator](https://arxiv.org/html/2608.12251v1). **Access/status:** Preprint v1, 2026-08-12; sections2–6 and tables3/4.

Five-day annualized volatility; 1027 US/1552 Japanese stocks, 2015–2025. Frozen GELU base, four residual MLPs and soft gate; own/market risk features. HAR/GARCH/ridge/capacity/information-matched MLPs; rolling504-day development plus63-day test;30seeds. Reports gains and weaker hard routing; VaR, not inspected account replay.

**Relationship:** Closest architecture; positive report contrasts with our inconclusive/negative routed increment. Different target/base/market is not originality.

## branco2024: Forecasting realized volatility: Does anything beat linear models?

Branco, Rafael R. and Rubesam, Alexandre and Zevallos, Mauricio (2024), Journal of Empirical Finance. DOI `10.1016/j.jempfin.2024.101524`. [Primary locator](https://doi.org/10.1016/j.jempfin.2024.101524). **Access/status:** Published78:101524; indexed primary abstract/snippets; full access blocked.

Ten global stock indices, Jan2000–Dec2021; daily/weekly/monthly RV, linear/nonlinear and macro/financial/sentiment inputs. Reports no general nonlinear advantage and different statistical/economic rankings. Exact splits, timing policy and costs not verified.

**Relationship:** Strong precedent for negative comparisons; do not invent method details from abstract.

## wade2026: Do Better Volatility Forecasts Lead to Better Portfolios? Evidence from Graph Neural Networks

Wade, Rylan (2026), arXiv preprint. [Primary locator](https://arxiv.org/html/2605.19278v2). **Access/status:** Preprint v2, 2026-05-20; sections2–5.3, abstract and section map.

465 current S&P survivors; weekly annualized volatility; 2015–2022 train,2023validation,2024–2025test. HAR/LSTM/GraphSAGE and macro features; four portfolio rules, weekly10bp turnover costs. Accuracy/ranking/Sharpe winners differ. Detailed section5.4 tables not independently replicated.

**Relationship:** Direct precedent for our question; narrow to frozen risk forecasts and perpetual accounting.

## kim2026: Perpetual futures as predictors of Bitcoin volatility

Kim, Da-Hea (2026), Journal of Empirical Finance. DOI `10.1016/j.jempfin.2026.101779`. [Primary locator](https://doi.org/10.1016/j.jempfin.2026.101779). **Access/status:** Published89:101779; primary indexed abstract and author publication list; full access blocked.

Spot Bitcoin daily/weekly/monthly volatility; HAR with perpetual funding/volatility inputs. Reports funding information. Exact sample, feature clocks, comparison grid and costs not verified.

**Relationship:** Supports FI motivation, not a native-perpetual replication; FI not started.

## event2026: Stock return forecasting and portfolio construction using an event-conditional mixture-of-experts framework

Bielskis, Aivaras and Belovas, Igoris (2026), Electronic Research Archive. DOI `10.3934/era.2026392`. [Primary locator](https://www.aimspress.com/article/doi/10.3934/era.2026392). **Access/status:** Publisher research article, published2026-11-09,34(12):9317–9351; abstract/references.

Return forecasting; FOMC/CPI/NFP information; LSTM/GRU/Transformer gate and regime blending; linear/HAR/GARCH controls and long-only cost-bearing portfolio. Exact sample/splits/cost magnitude not verified.

**Relationship:** MoE plus portfolio outcomes already studied. Publisher page had no identified correction/retraction notice; this is not exhaustive clearance. No decisive reliance on positive result.

## liu2026: Regime-Routed Residual Mixture of Experts for Multimodal Bitcoin Realized Volatility Forecasting

Liu, Bingran (2026), SSRN preprint. [Primary locator](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7439317). **Access/status:** SSRN7439317, posted2026-09-09; primary indexed abstract; direct page403.

24h Bitcoin RV; shared base/residual experts and lagged-logvol GMM gate with technical/onchain/graph/sentiment inputs. Full samples, splits, baseline estimates and costs not verified.

**Relationship:** Recent search discovery: even crypto residual-MoE is prior art. Abstract permits no stronger methods assertion.

## yatawara2026: Good portfolios from bad forecasts: The anatomy of LLM volatility estimates

Yatawara, Anjana (2026), Finance Research Letters. DOI `10.1016/j.frl.2026.110572`. [Primary locator](https://www.yatawara.com/research.html). **Access/status:** Published109:110572 per author record; indexed publisher abstract/excerpts.

LLM volatility estimates and portfolio construction; discusses scaling/covariance geometry and costs. Exact samples/training/splits and numerical effects not independently verified.

**Relationship:** Additional recent forecast-to-portfolio precedent; no LLM benchmark added.

## ackerer2026: Perpetual Futures Pricing

Ackerer, Damien and Hugonnier, Julien and Jermann, Urban (2026), Mathematical Finance. DOI `10.1111/mafi.70018`. [Primary locator](https://www.nber.org/papers/w32936). **Access/status:** Published36(3):481–499; NBERw32936 abstract/published-version record.

Linear/inverse/quanto perpetual pricing and funding anchoring; no-arbitrage theory. No empirical forecast train/test or portfolio-cost benchmark relevant here.

**Relationship:** Contract mechanics are distinct from alpha and realized funding settlement.

## boyd2017: Multi-Period Trading via Convex Optimization

Boyd, Stephen and Busseti, Enzo and Diamond, Steven and Kahn, Ronald and Koh, Kwangmoo and Nystrup, Peter and Speth, Jan (2017), Foundations and Trends in Optimization. [Primary locator](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html). **Access/status:** Published3(1):1–76; author abstract, PDF section4.1/equation4.5.

Risk/return/cost constrained single/multiperiod trading; forecast horizons and transaction/holding costs. Selected formulation read, not all experiments or data splits.

**Relationship:** Our repeated scalar/XP rule is not MPC or a solved multistep optimal-control problem.

## nystrup2019: Multi-Period Portfolio Selection with Drawdown Control

Nystrup, Peter and Boyd, Stephen and Lindstrom, Erik and Madsen, Henrik (2019), Annals of Operations Research. DOI `10.1007/s10479-018-2947-3`. [Primary locator](https://web.stanford.edu/~boyd/papers/pdf/multiperiod_portfolio_drawdown.pdf). **Access/status:** Published282:245–271; sections2.2–2.3/formulation.

HMM forecasts, receding horizon, drawdown-sensitive risk aversion, transaction/holding costs. Multi-decade experiment described; exact split/results not re-audited.

**Relationship:** Genuine MPC prior art; not implemented or validated by our risk-scale derivation.

## moreira2017: Volatility-Managed Portfolios

Moreira, Alan and Muir, Tyler (2017), Journal of Finance. DOI `10.1111/jofi.12513`. [Primary locator](https://www.nber.org/papers/w22208). **Access/status:** Published72(4):1611–1644; NBER abstract and author data description.

Factor returns scaled by inverse variance. Detailed historical split/cost tables not read; reported risk-adjusted gains are in a different setting.

**Relationship:** Inverse variance differs from our inverse standard deviation; no transfer of alpha.

## harvey2018: The Impact of Volatility Targeting

Harvey, Campbell R. and Hoyle, Edward and Korgaonkar, Russell and Rattray, Sandy and Sargaison, Matthew and Van Hemert, Otto (2018), Journal of Portfolio Management. DOI `10.3905/jpm.2018.45.1.014`. [Primary locator](https://scholars.duke.edu/publication/1370354). **Access/status:** Published45(1):14–33; institutional metadata/author first-page extract.

Volatility targeting across asset classes; tail/risk effects. Exact samples/comparators/costs not audited in this pass.

**Relationship:** Avoid universal Sharpe/utility claims; report exposure and costs.

## elmachtoub2022: Smart Predict, then Optimize

Elmachtoub, Adam N. and Grigas, Paul (2022), Management Science. DOI `10.1287/mnsc.2020.3922`. [Primary locator](https://arxiv.org/abs/1710.08005v5). **Access/status:** Published68(1):9–26; v5 abstract,2020-11-19.

Predicted linear costs passed to optimization, SPO/SPO+ decision-induced training loss. Detailed empirical splits not read; financial cost controller not our setting.

**Relationship:** Our models are QLIKE-trained and decision-evaluated, not SPO-trained; no imported consistency theorem.

## politis1992: A Circular Block-Resampling Procedure for Stationary Data

Politis, Dimitris N. and Romano, Joseph P. (1992), Exploring the Limits of Bootstrap. [Primary locator](https://mathweb.ucsd.edu/~politis/DPpublication.html). **Access/status:** Published Wiley chapter263–270; author bibliography metadata only.

Dependent-data circular block resampling. Full chapter assumptions/proofs not read; our exact calendar algorithm inspected in code. No financial costs.

**Relationship:** Bootstrap procedure attribution, not a claim of finite-sample coverage under nonstationarity.

## bailey2017: The Probability of Backtest Overfitting

Bailey, David H. and Borwein, Jonathan M. and Lopez de Prado, Marcos and Zhu, Qiji Jim (2017), Journal of Computational Finance. DOI `10.21314/jcf.2016.322`. [Primary locator](https://escholarship.org/uc/item/4w1110bb). **Access/status:** Published20(4); author repository abstract/conclusion from working version.

Selection bias/CSCV in strategy evaluation; exact experiments not re-audited, no PC implementation of PBO.

**Relationship:** Date bootstrap does not undo prior model/sample inspection; label all PC evidence exploratory.

## Related personal-project identities

Learning Allocation public snapshot `c030fd1febe69e87e31d3a85cf92a84981189884` verified through GitHub metadata; [source](https://github.com/HowardLiYH/learning-allocation/tree/c030fd1febe69e87e31d3a85cf92a84981189884). Separate modular-learning research, not an implemented PopAgent allocator. InformationEfficientControl snapshot `f17a77525e29bbbedcf344148b7587d70af9b70b` exists but the repository is private. Record identity for owner review only; no private experimental findings, files or weights are published or used as finance evidence. The interview connection is the owner-authorized high-level separation of prediction and decisions.
