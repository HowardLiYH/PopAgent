# Long-utility publication review — Stage 20

The exact **119 primary files (212,295,440 bytes)** below contain public historical market observations, fixed source/configuration, numerical forecasts or simulated accounts. No real account or credential was used. The 54 policy exports and two shared event archives were fully decoded and schema-checked; source/summary JSON and every file hash were checked. Credential-pattern scanning is an additional check, not the sole provenance evidence.

[Full audit](../../artifacts/v2/long-utility-audit-001/audit.json) · [file/content receipt](../../artifacts/v2/long-utility-audit-001/publication.json) · [financial report](M7_LONG_UTILITY_REPORT.md)

All 433,512 hourly equities reconcile against a separate signed-cash-flow formula. Monthly returns, duration, CAGR, volatility, Sharpe, exposure and BTC regression were independently recalculated. Equity/amount tolerance is 1e−12 USDT, with 1e−10 tolerance for regression coefficients. Aggregate predictions and learning outcomes are invariant across execution profiles.

The 54 complete local checkpoints (about 728 MB) are excluded from publication. They were each restored exactly during the original run; the public references and manifest retain their complete file and original-state hashes. Public records retain every compact decision/weight, target/rejection, fill, equity observation, optimization diagnostic and mature outcome. Shared events/forecasts are referenced without duplicating full checkpoints.

The standalone equity figure was visually inspected. It includes all nine policies in both periods and both nondegenerate cost profiles; all latency cases remain in the numerical report. Plot regeneration uses Matplotlib 3.10.8 (optional reporting dependency). Numerical acceptance does not depend on the plot.

Uncertainty remains exploratory: seven-day circular blocks approximate within-period dependence; their pointwise intervals do not guarantee validity under arbitrary regime drift or simultaneous coverage. Reused assets/history cannot supply untouched confirmation. Scientific promotion remains false.

| File | Bytes | SHA-256 |
|---|---:|---|
| `2025-base-cash-summary.json` | 1,768 | `220ecef81cfe24d1542b9340e6b4bef357d6286df1202ab0f26e328029b54c7d` |
| `2025-base-cash.json.gz` | 3,338,138 | `62ec458062742a718cc7d44804ffd3137ba8f8eb6416c52c016128699a6798bb` |
| `2025-base-contextual-summary.json` | 2,326 | `6a97a1c9fd88b7d757d870d63521e02580acffa4dfe8b11a2ee99bd2ca77559a` |
| `2025-base-contextual.json.gz` | 4,367,311 | `e23a6b1b8f8a94775dde0222c1c8a65f70096dc6b6fb402632f62a752f173de7` |
| `2025-base-equal-summary.json` | 2,317 | `273405ba14c827a2b8310a42e9b59bd62a8b6a0bb049f67f9de328267615b163` |
| `2025-base-equal.json.gz` | 4,129,550 | `7a4685c199db2610d19fbb7cb1de1088f47ad46433398af7a99c516fc4f520fa` |
| `2025-base-fixed_share-summary.json` | 2,312 | `1be5b6437c68f5b1223a48cce2cf4f174ed0dc67c7f90561f6e8df1b7ea23d8a` |
| `2025-base-fixed_share.json.gz` | 4,408,796 | `a85615ad624c6ce3b6f762497d654ceb4fc6d0ad46c465f8760876509d131009` |
| `2025-base-hierarchical-summary.json` | 2,309 | `1fd26b88037639fdd70246d7fd20cabb637bca5329dfc0b7aa77ab3088cc887a` |
| `2025-base-hierarchical.json.gz` | 4,393,202 | `0ff8eb4c1c55bb47b1dbea6028766ad45bffdb0cdd9cfcb804b6475e5786af9b` |
| `2025-base-momentum-summary.json` | 2,377 | `a84a60dea799f1aaefb67331e1b994c3b846758b01fb02b2cab5992bffa70a2e` |
| `2025-base-momentum.json.gz` | 4,865,606 | `04a30c8eba340f2685aefc9435205f1f7e2124b50dd28d743ddcc24cb5091eaa` |
| `2025-base-passive_long-summary.json` | 2,258 | `02d6ddbb4d03cd8dac7c77b09ea9f635e2fedd3dd7da92f6e224688a47160b39` |
| `2025-base-passive_long.json.gz` | 4,047,520 | `e60690138afd9b4f7b72fa3b1e0b846ded748a9a23116cbfb1041c07ecf96ea5` |
| `2025-base-single_model-summary.json` | 2,417 | `818e6432bc6c46cfeec4790b271a947886ab56c3d689020de3e1a5c6680ee619` |
| `2025-base-single_model.json.gz` | 4,551,703 | `86f44e7b4ba314d070ea69b0a9ccd2b2afcfcfdc2d7fb995818eed68dfe0ab4c` |
| `2025-base-static_risk-summary.json` | 2,355 | `2d445f60efd36daa8de00a6b5aaf141752f6cdbc8e73858d9dd6cb5f334aae28` |
| `2025-base-static_risk.json.gz` | 4,953,508 | `989236a47d04f13c388754f1c2117e4233566d768cb3ba640a5b88f5b3e51490` |
| `2025-events.json.gz` | 3,149,180 | `6fd73444f0c83ffa0e4ec2a69c2bd819ed1fc8ca4fa541d4e46fcbee845fd05b` |
| `2025-high_cost-cash-summary.json` | 1,782 | `4f33b27e6e5e0df103c5f0ce29a061def3421bbd3b0f69554d0ffe50cee27285` |
| `2025-high_cost-cash.json.gz` | 3,338,145 | `a5940008a9aef2c8ce0452bcbd45bf750da43599880dec423734f6ac35efaf51` |
| `2025-high_cost-contextual-summary.json` | 2,344 | `eb9556f4ff569f28313337c9f2468e4b79981628480ba7a5f4c9ea9d7eb907bc` |
| `2025-high_cost-contextual.json.gz` | 4,463,640 | `00527aa11338c78800009254fc3a6d76923aa871d36a1c162aff676d86a03ffe` |
| `2025-high_cost-equal-summary.json` | 2,337 | `49a5789fa69d0bb2a2efbc320a0700d164c1bc8374506a75ae466d1a6375bd0f` |
| `2025-high_cost-equal.json.gz` | 4,213,987 | `9752a0672bec8cb134e5ab94d9ca1b79494724d7dd07df4fc5bfa05a4aad83c3` |
| `2025-high_cost-fixed_share-summary.json` | 2,345 | `39c17298c14c5e6edd9a80260d848617ef3a36e1a6d0004baa00ffda9ec0491c` |
| `2025-high_cost-fixed_share.json.gz` | 4,477,647 | `3dca8f409b0b5126896682bd47df5cd8eed5f7457427a63e92b9f83e3a6def86` |
| `2025-high_cost-hierarchical-summary.json` | 2,328 | `aa95bd15afece13547efbd7dd0ac2fb40fb4669eecfd73e7497a56e49eb48028` |
| `2025-high_cost-hierarchical.json.gz` | 4,503,863 | `bc24da53f68c746e8098504e83116e224fa98f1969437e617e4485767d235f4d` |
| `2025-high_cost-momentum-summary.json` | 2,383 | `088d0a85d0d76a0dc52640fa08cbfad6027b4097a32cc6fa606816e77aef1b9b` |
| `2025-high_cost-momentum.json.gz` | 4,840,443 | `0b1506a84d6e3c3849daaf1e35c98c16da79b1eb4bbd2044e81c4989c7f38626` |
| `2025-high_cost-passive_long-summary.json` | 2,273 | `b95e221090cd60d0a3fe4aee536a6fdfaabf96688d2dff803615dfe36bff6fdf` |
| `2025-high_cost-passive_long.json.gz` | 4,045,537 | `3c56a25c6187f3523254e7c89ff5a6eb44970e32f341718d968aaf2986c64f44` |
| `2025-high_cost-single_model-summary.json` | 2,368 | `7ca26bba83e7116c5f13c23c9e3b514c3da1b2d4701952d408cc79bb388d4c09` |
| `2025-high_cost-single_model.json.gz` | 4,326,688 | `23bed1f5c885d4f670c352a605f04ad2693e09d2e2ca9645ce4ba59b57f9c63b` |
| `2025-high_cost-static_risk-summary.json` | 2,364 | `7f89277f11ffe996dd721ab828dd733ad2ac1c1a4939c294688edd6ba78e6074` |
| `2025-high_cost-static_risk.json.gz` | 4,945,197 | `3106ba52534f5109f21948cac3aff1f944a1e9369b7e91efc86bebb8f1387ab2` |
| `2025-input-manifest.json` | 5,341 | `53429eb3ae1104d77de03522ebb1f3214a6eb236997765051e9de4fc57f37047` |
| `2025-late-cash-summary.json` | 1,777 | `1c23ecbdcd156d371bf61374799d1ea6dcf809da2bdde852ca68e01290ff23c0` |
| `2025-late-cash.json.gz` | 3,338,145 | `c55634daf4e898524b45cf0ea6e76188844ea4ad29320cfbc2d1c2744256b876` |
| `2025-late-contextual-summary.json` | 1,813 | `d8e886da26bd4158949c1cc36a383dc32df7f57c3552770987c6217de421b999` |
| `2025-late-contextual.json.gz` | 3,831,523 | `9cbc9b6d8c1c8a4e0a5b140401c94944ba451ccc04a3a59599ce3a713880f582` |
| `2025-late-equal-summary.json` | 1,808 | `77ecd7ff68c35d03d6ebce06a95bcb68da146867bc324df2ea95e791fd49d4c7` |
| `2025-late-equal.json.gz` | 3,587,145 | `190405c9beec51d2762db2b80cca4968640d62d5721983379176e346f68bd530` |
| `2025-late-fixed_share-summary.json` | 1,814 | `58e3beff3776fe8dd830c977a321a54b8ed34c465e84683a8529bb44662bda70` |
| `2025-late-fixed_share.json.gz` | 3,835,039 | `4f0198eb084e0d5a69bae56a963593efb8aac344b954eadae025595e0406c9e8` |
| `2025-late-hierarchical-summary.json` | 1,815 | `a73f63d077bcc7de95c58d375bfcaf3cd4407634277e6db0fc222d60f717ea39` |
| `2025-late-hierarchical.json.gz` | 3,834,264 | `67164b2ee31c50f79c799afbef993e24192f927425c3b9ab93b6c2f22369b749` |
| `2025-late-momentum-summary.json` | 1,812 | `3fd647b418677d23a4a06fb8a8a56973ad3a1981376d4f19e7fd0581494bc2cb` |
| `2025-late-momentum.json.gz` | 4,059,023 | `c0d671857cea3dca8b8673a050dd31b93066f9e3d3df94ff9fd305fb3f4f5602` |
| `2025-late-passive_long-summary.json` | 1,766 | `497c338f1000dce5cf887955e3a67ab4a8f8871be6df596ab2a411f2d2bf80a4` |
| `2025-late-passive_long.json.gz` | 3,335,117 | `e766ebc5b8173993b15b6c2b52a5c6d9733060bacc5eb1cf40a77f54b7efa88d` |
| `2025-late-single_model-summary.json` | 1,816 | `04a4ebc466e0bb8834ee786c05ff96b52196bb0bf45ac9d7e1e7e87b6e6183f8` |
| `2025-late-single_model.json.gz` | 3,697,956 | `35d88760a80740eedd7fabafb57b47db799e080a4c3934b081d29ab32b7dd27b` |
| `2025-late-static_risk-summary.json` | 1,816 | `cd1f2e907636048761084f27e9259c62d87efc0845c0b43f71f47dd75b9f2201` |
| `2025-late-static_risk.json.gz` | 4,405,932 | `28b70709ce14dbdc2075eab1db2b15aee4c8876a2019a39c6b384e1501788163` |
| `2026_to_oct-base-cash-summary.json` | 1,842 | `f7112b9c3a79b97a5667b115d4f423f302cf627322981deab821293530b17af5` |
| `2026_to_oct-base-cash.json.gz` | 2,780,070 | `584f1e403f21817dc783167ba54c8d30c6a9e45a43ce2e3cce21d560c0f059f6` |
| `2026_to_oct-base-contextual-summary.json` | 2,404 | `90a60c67b2b4b8475e05365c6fbe68efc93e162e842fc9219532775372060057` |
| `2026_to_oct-base-contextual.json.gz` | 3,782,958 | `08685766aae605f0c48488135181374d415c53f1ff1871e233048acd22c0f6de` |
| `2026_to_oct-base-equal-summary.json` | 2,403 | `f2a6c9a84b7d520cfd1e9092a2b3a7ac2d9c42f308552e3d3f72628dced9ad8a` |
| `2026_to_oct-base-equal.json.gz` | 3,581,935 | `cdb796fc0317d16ad6fa4adc7507de0a0c20e5e751fc2561717c91ac54debd40` |
| `2026_to_oct-base-fixed_share-summary.json` | 2,411 | `1d4f1708ab210170e1aaecd477258252634f03302c1645f7bbf225a97a749f7c` |
| `2026_to_oct-base-fixed_share.json.gz` | 3,772,328 | `56c70ae5b61383b9db6f6ff2286e94040422728908d0dc5550d228608d466585` |
| `2026_to_oct-base-hierarchical-summary.json` | 2,409 | `356ccebcd04f6cef7964462dae91d700ffb710990fe91f0baa7aaa812e6fa149` |
| `2026_to_oct-base-hierarchical.json.gz` | 3,772,369 | `03b633fe80ae290fa1f734a0bca1b762bb621139a669faf4a871d98f700660e1` |
| `2026_to_oct-base-momentum-summary.json` | 2,412 | `6990fa638b3cb9bf2ab1f32a643f72af487647a015c08e04a044da8f8cad4cc9` |
| `2026_to_oct-base-momentum.json.gz` | 4,021,132 | `3b2abbba9577974d50d92d7ddca8584d66e08d4b364956589b184246b3289ca2` |
| `2026_to_oct-base-passive_long-summary.json` | 2,314 | `e11cbca07891b43fb959353d8e6bdcb15af90d296db7c5548ebbb0aa8415c2f5` |
| `2026_to_oct-base-passive_long.json.gz` | 3,343,794 | `e84fa5563e0298b103fb9ae09cdb6c7b9d0a80bf6aca8f545a0dbc1152f78b00` |
| `2026_to_oct-base-single_model-summary.json` | 2,411 | `0498aba49809f5cc108f3c3955f9287a5785e71171d735942da64f67773519a8` |
| `2026_to_oct-base-single_model.json.gz` | 3,976,053 | `1db393b74108d505a2cd7d343029339fd26bcd7b4962a39469b4bbd96c5f8077` |
| `2026_to_oct-base-static_risk-summary.json` | 2,397 | `305a44cb8f96ae314d5745f14702ca618661463cbc9b6660a59c18bfb7100efa` |
| `2026_to_oct-base-static_risk.json.gz` | 4,099,918 | `b06d6fd57fd1459e96ed5987f45d3c50068a46a257391b8528be95145d76f8de` |
| `2026_to_oct-events.json.gz` | 2,617,884 | `b1470091c4f416413719db5f68a0291bf59ef9893b422a2b2316e4c801f72e32` |
| `2026_to_oct-high_cost-cash-summary.json` | 1,846 | `21756294e1b687fb8e9b45ce0344eab1b2471ac9e5b9279b346e95d531d1ac55` |
| `2026_to_oct-high_cost-cash.json.gz` | 2,780,074 | `d09116845e8cfa82e799c9f291111fbaadad0df6acfd0d2dd10e3e0674282e6e` |
| `2026_to_oct-high_cost-contextual-summary.json` | 2,393 | `1ed23c699a5c8e924f0706d08cda75fe78e8b87531053aa695c8a381532d36a0` |
| `2026_to_oct-high_cost-contextual.json.gz` | 3,723,166 | `c3a742c35c62371d8a13563af6e981131c662a811fbe202a762d738d5e2a0108` |
| `2026_to_oct-high_cost-equal-summary.json` | 2,389 | `79a989980cbff78de1826fb21f7cbe8b18e9b37d4cb721fdaee0463111464c95` |
| `2026_to_oct-high_cost-equal.json.gz` | 3,475,876 | `0fff3f33677d0a49d55bf59129340c7d4b0bc73d41456adb6eb3fb8c83870ef9` |
| `2026_to_oct-high_cost-fixed_share-summary.json` | 2,377 | `566d6f2ff2d9b8813cc3ee0f7e53a761e66bb2d1175d6a2fe6d49946faad18b6` |
| `2026_to_oct-high_cost-fixed_share.json.gz` | 3,600,087 | `1db0dca3d61e07bd8ec6bdf37bbf97ab449afb9ad5598ec5ca1677099845ed76` |
| `2026_to_oct-high_cost-hierarchical-summary.json` | 2,378 | `e09d6835bdc8b00f0ee4d551a0bcca9fc2c2ff1e83ce64c8d081f35c122a160c` |
| `2026_to_oct-high_cost-hierarchical.json.gz` | 3,619,680 | `a4e8ff2c44917df4154cba1ebb09d24701052b00ff4e19bd679bdadeb2b65f7f` |
| `2026_to_oct-high_cost-momentum-summary.json` | 2,415 | `770cc76067889bcd5fae0794562398dbbfa714332c541778b88f59d9f43e4139` |
| `2026_to_oct-high_cost-momentum.json.gz` | 4,008,309 | `e3e10dfbf3581884a4f7020ccdf7f7167fecada021fdc1fa72af7e3518a93e07` |
| `2026_to_oct-high_cost-passive_long-summary.json` | 2,325 | `c4e1c0ca76683efbd2045d7fb8191bb44cd05dafbafe69f81a1d1387095ca633` |
| `2026_to_oct-high_cost-passive_long.json.gz` | 3,342,455 | `16fd6cc1424b248cad194253b418f1e042fd98075b85a46f3b890808eb4d072f` |
| `2026_to_oct-high_cost-single_model-summary.json` | 2,401 | `61ad085bc5ce4bff5b8b0d22e52355abd95a2303683bcd10f34420f5465b4212` |
| `2026_to_oct-high_cost-single_model.json.gz` | 3,807,714 | `b67fd23d782aa473beb4d81110e0e30fc673ee333e0aa9865e2da7b8596e9ed4` |
| `2026_to_oct-high_cost-static_risk-summary.json` | 2,397 | `135bbc37b22599d58bc855d75df3f73b4aba3e1f04c3e7849aacaf247cc260b2` |
| `2026_to_oct-high_cost-static_risk.json.gz` | 4,096,330 | `2a8c4d41c37db39931121952af572340a11db23d9548030b9d70167e47c5d8a4` |
| `2026_to_oct-input-manifest.json` | 5,341 | `c8c5287f2ed5ba30f9d8a01e824a6921684af3076b59806464fb2fece1fe5baf` |
| `2026_to_oct-late-cash-summary.json` | 1,842 | `c9d1d272c9279eb8ee000b652524008f2297c157d709a8952da8343182159406` |
| `2026_to_oct-late-cash.json.gz` | 2,780,072 | `fb8d25eaddeb3d4da8098714c79a83ed83b5ef9923fb4b05fa0b31204892e149` |
| `2026_to_oct-late-contextual-summary.json` | 1,880 | `7659f917b60b3a6c0b822538752f8c6781072eb25ec90b16052ce0d5e7a1cc14` |
| `2026_to_oct-late-contextual.json.gz` | 3,171,593 | `604971775146a409fdf8eccd5057e045bdc3e35c4effafb7c94244f0e0cdbc04` |
| `2026_to_oct-late-equal-summary.json` | 1,875 | `48ada31dc3196be31256522c5d813945f507e9cb8b9b082d67bd6702d6205491` |
| `2026_to_oct-late-equal.json.gz` | 2,971,046 | `ea7b5edf5f8ac16938436f81be43d57f17a0ac8ebd1771bf162677d9167bcda0` |
| `2026_to_oct-late-fixed_share-summary.json` | 1,881 | `1ea479bec02ad4ad38e5ddc3caf0ebab5ab75fe13c4b90b28c344382a90d03cc` |
| `2026_to_oct-late-fixed_share.json.gz` | 3,177,563 | `2ff5b7b2a830b74ff0bdc046e6dfe5b30a44245efdeca183d2e07c9a25fe48eb` |
| `2026_to_oct-late-hierarchical-summary.json` | 1,882 | `1e91888bbac146d1fc97476ab7aae5302dbf0f52e84374913bea6c531aa97bfe` |
| `2026_to_oct-late-hierarchical.json.gz` | 3,176,246 | `6be6291cd5d1e044f684ed611f88692e293f44a41bcf6a6d7bdc8a3635f401d6` |
| `2026_to_oct-late-momentum-summary.json` | 1,879 | `c2afe4e89e2c2f4b3572ce0d45314bab155d073c8c29fcea23d49f3193e29bcf` |
| `2026_to_oct-late-momentum.json.gz` | 3,327,878 | `8daf61402a1d5f3beb80a73cf69a551e213d6cbb0fb34f581ef77cc14e40f99b` |
| `2026_to_oct-late-passive_long-summary.json` | 1,830 | `06b40c51172c5f8a94a465ec6b076c5617e4568c7988e9da3e7b637d9ee5e2cd` |
| `2026_to_oct-late-passive_long.json.gz` | 2,777,492 | `6e0d0e9a1b30290f92ec22226f7b54dca913915e8bd87ac841c1c7601127369e` |
| `2026_to_oct-late-single_model-summary.json` | 1,883 | `f4b5cd2afbfcaf018e567a391208252bfc7dc6ce8b03ca8f479ffc928d281f0b` |
| `2026_to_oct-late-single_model.json.gz` | 3,125,623 | `77e29bc4770b663e839e14f4181a9bcd3555208ea8ce90913a061b8da1562a1a` |
| `2026_to_oct-late-static_risk-summary.json` | 1,881 | `8bd22326750fa2a6c0b60d90896620f1851a89099a424ccede60f658ea98f46b` |
| `2026_to_oct-late-static_risk.json.gz` | 3,662,352 | `8a571f647fa3a4254c5f2a5c732b344873526527a7574961de8dc191893b5f0c` |
| `comparisons.json` | 46,569 | `724b48353100b51499027f31a197fce15b64087fb2d7288297d287b9c69cc96e` |
| `config.json` | 581 | `ea9579330eb2924ed78eacb141d87fa06fe83d45a13537f739214e6c44675d35` |
| `decision.json` | 182 | `585c7d9b849c4c6b1d3c464b961086bf34160b299baea5d059d14a105d07a6f0` |
| `manifest.json` | 18,774 | `1754d10c53b9270e99942a9495c71b1b0242f2c52b069afad7f068df1a9e8713` |
| `protocol.md` | 7,441 | `1c8e64487c4c0b48e74b52e79fa9b5e1f8cb09f390485dd0f6cc08f03017c813` |
| `source_snapshot.json` | 323,493 | `742a3346ecf274b6aab277850a878d133a64defbd3d6e228060bce57507e9fee` |
| `summary.json` | 115,959 | `b95ae4420716f4684f8dade6d6849ba704715c8dc8d7387c7b227471bc21528f` |
