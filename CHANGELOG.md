# Changelog

## [0.36.1](https://github.com/Sumit1993/rig/compare/rig-v0.36.0...rig-v0.36.1) (2026-12-31)


### Bug Fixes

* stop the backlog skill pointing agents at decision files ([50925cb](https://github.com/Sumit1993/rig/commit/50925cbf227ef4c5b58f17a33c0fd39652f79ea3))
* stop the backlog skill pointing agents at decision files ([7f70bf7](https://github.com/Sumit1993/rig/commit/7f70bf7f0581d38524c725739acff9c3b25d58e0))

## [0.36.0](https://github.com/Sumit1993/rig/compare/rig-v0.35.2...rig-v0.36.0) (2026-12-31)


### Features

* add nine independent tstack delivery and review skills ([87cae99](https://github.com/Sumit1993/rig/commit/87cae99eb35157939bff7fccbb2a1b3faecf9201))
* adopt nine independent skills from Theo’s tstack ([6423649](https://github.com/Sumit1993/rig/commit/6423649c0dc20a18825477c1685ffdc40628de97))
* make Backlog.md on demand and remove Rig hooks and global roles ([8f1e05c](https://github.com/Sumit1993/rig/commit/8f1e05c343b153d8815842d574853cc1d3ba74a6))
* replace automatic board injection with an on-demand Backlog.md skill ([566f21d](https://github.com/Sumit1993/rig/commit/566f21d424bb365648996c15eadfd82697b4f466))


### Bug Fixes

* request Prismalens reviews only when automatic review misses or hits quota ([fd56adc](https://github.com/Sumit1993/rig/commit/fd56adca710c790f543a0b5cf1da1ac1d9bd58c8))


### Code Refactoring

* drop ready-limit and retire Rig's hook infrastructure ([8db35ec](https://github.com/Sumit1993/rig/commit/8db35ecd23065afb0282149f5a25c42aba4154db))
* replace Rig’s review queue with a GitHub-based fallback ([7b85f41](https://github.com/Sumit1993/rig/commit/7b85f41fb07629ed71829971bed50e416cc0eefc))
* replace the review queue with a stateless GitHub fallback ([97604ed](https://github.com/Sumit1993/rig/commit/97604edecb6650090c1ec2cb7920c91ad7afc9f6))
* restore Theo's pinned skill text and command metadata with narrow exceptions ([d47d96a](https://github.com/Sumit1993/rig/commit/d47d96aaafc92c5715773c898c9c2f4ea5634cdf))
* retire global role instructions, coordinator skills and drift reporting ([683ab01](https://github.com/Sumit1993/rig/commit/683ab010762f59393a895e7ae11b2114cbc6c676))

## [0.35.2](https://github.com/Sumit1993/rig/compare/rig-v0.35.1...rig-v0.35.2) (2026-12-31)


### Bug Fixes

* **rig:** honor review skips regardless of churn and retire the test line cap ([3082f1b](https://github.com/Sumit1993/rig/commit/3082f1b444fa5fa6eff1cf1eeecfffed53cbb8fd))


### Code Refactoring

* **hooks:** remove stash and review thread restrictions ([665e49a](https://github.com/Sumit1993/rig/commit/665e49a0fb5928fcc6dfbc054bda61d51636a4d8))
* **rig:** keep two roles and remove mandatory workflow instructions ([24470da](https://github.com/Sumit1993/rig/commit/24470da4975ec8e65a2d1c30cdb0352e6a5573c9))
* **rig:** keep two roles and remove workflow and size gates ([114d67f](https://github.com/Sumit1993/rig/commit/114d67f9b2635625341710d6b7a83906aca950a0))

## [0.35.1](https://github.com/Sumit1993/rig/compare/rig-v0.35.0...rig-v0.35.1) (2026-12-30)


### Bug Fixes

* avoid a redundant draft run when a batch can open ready ([5196bff](https://github.com/Sumit1993/rig/commit/5196bff19197dca74dde501193e743c504a7a296))
* batch related changes and surface unfinished assignments ([8ad2a29](https://github.com/Sumit1993/rig/commit/8ad2a291cd1a12279b39a35d573c1450c35ab6c2))
* group related commits before starting CI and review ([e1ac188](https://github.com/Sumit1993/rig/commit/e1ac1884a082eb7d0c9c70697288a9e9de7a63a5))
* keep approved work moving independently of draft and review capacity ([557fdd1](https://github.com/Sumit1993/rig/commit/557fdd1aa648c687ba968e37ccd79f2031ce1264))
* shorten Rig instructions and keep procedures with their owners ([d77ff1e](https://github.com/Sumit1993/rig/commit/d77ff1eb5f268df87b773478e52981bcbcfa2e87))
* shorten Rig instructions and keep procedures with their owners ([68974b7](https://github.com/Sumit1993/rig/commit/68974b72575acce0033264c17de695dd5c628a4e))
* surface unfinished assignments and retain ownership through delivery ([92259a5](https://github.com/Sumit1993/rig/commit/92259a5636ca6ddff34c3e30409d2eb92d026957))

## [0.35.0](https://github.com/Sumit1993/rig/compare/rig-v0.34.2...rig-v0.35.0) (2026-12-29)


### Features

* **dotfiles:** expand home-design with five planning guides and a residential review ([#288](https://github.com/Sumit1993/rig/issues/288)) ([66f8fcb](https://github.com/Sumit1993/rig/commit/66f8fcb063254ec8548ccd4b5e8d122a72e329e1))


### Bug Fixes

* reopen unresolved choices in native input after clarification ([f353093](https://github.com/Sumit1993/rig/commit/f353093118097b7d107f8faef9eb82acb57fc7b3))
* test consequential assumptions and judge approved migrations at integration ([#289](https://github.com/Sumit1993/rig/issues/289)) ([6df6743](https://github.com/Sumit1993/rig/commit/6df674395ac4aad436c4ee58d050f6dc4d71cf5c))

## [0.34.2](https://github.com/Sumit1993/rig/compare/rig-v0.34.1...rig-v0.34.2) (2026-12-29)


### Bug Fixes

* keep delivery with its owner and stop retrying refused reviews ([2aee1fa](https://github.com/Sumit1993/rig/commit/2aee1fa7cf98ef83612c11c360711a32b1033e72))
* stop filtering lane messages and requiring model justifications or local transcripts ([b86de7a](https://github.com/Sumit1993/rig/commit/b86de7aa40dbfd6e93c669691a007b697170ca8d))

## [0.34.1](https://github.com/Sumit1993/rig/compare/rig-v0.34.0...rig-v0.34.1) (2026-12-29)


### Bug Fixes

* let one lane own delivery and delegate work on its card ([fbc8950](https://github.com/Sumit1993/rig/commit/fbc8950061690123186629764d64b0ca1c4d78a1))
* let one lane own delivery and delegate work on its card ([aaf2b78](https://github.com/Sumit1993/rig/commit/aaf2b78f700afea0113e5bac7aad671f020d6cb5))
* **merge-line:** order a PR too large to diff by its whole file list ([6b0204c](https://github.com/Sumit1993/rig/commit/6b0204c476e4cf052824ca0481d7bc84ad7b5924))
* **merge-line:** order migrations by pinned trees, not the PR diff ([09fd238](https://github.com/Sumit1993/rig/commit/09fd2384a0d8966961549b038f01c97cb1fa1973))
* **merge-line:** reject malformed tree containers before checking order ([e2a7557](https://github.com/Sumit1993/rig/commit/e2a7557342860dbf651777f7980d573f337d01d9))
* **merge-line:** verify migration order from pinned Git trees on large PRs ([faa0803](https://github.com/Sumit1993/rig/commit/faa08033b35f05e9482880e8b72caa877136b3a7))
* skip CodeRabbit requests and review holds for Rig itself ([2dc3a07](https://github.com/Sumit1993/rig/commit/2dc3a07ae40cd087c35741eb8a36ff087a5c36a8))


### Documentation

* make delegation selective and anticipate unattended blockers ([53fd4b1](https://github.com/Sumit1993/rig/commit/53fd4b168fbdd0259608c00e98a3b51712110a8c))

## [0.34.0](https://github.com/Sumit1993/rig/compare/rig-v0.33.1...rig-v0.34.0) (2026-12-28)


### Features

* report delivery evidence and dependency gaps without changing the board ([4696db0](https://github.com/Sumit1993/rig/commit/4696db0c9cd6c8b81a782c5e43dfd0a8853e6dab))


### Bug Fixes

* route coordination and research by task and scope PR watches ([17f7165](https://github.com/Sumit1993/rig/commit/17f7165e9ba80fcbedf9b84234da16b4433f53c2))
* route work by task, scope PR watches and report delivery gaps ([78af7eb](https://github.com/Sumit1993/rig/commit/78af7eb47d367dfd4415f167bee46058b1648f44))

## [0.33.1](https://github.com/Sumit1993/rig/compare/rig-v0.33.0...rig-v0.33.1) (2026-12-28)


### Bug Fixes

* keep design ownership and preview features in the running app ([7807db1](https://github.com/Sumit1993/rig/commit/7807db1dfdd1c950bbe9ab9234f2ffae36d37be6))
* keep operator questions in the owning lane and trim repeated instructions ([d519218](https://github.com/Sumit1993/rig/commit/d519218b2f299fe07e400d6a35f6377e86344827))
* keep operator questions in the owning lane and trim repeated instructions ([46e64f8](https://github.com/Sumit1993/rig/commit/46e64f88f8154ba25457fced32ea620a8a2bd553))


### Documentation

* restore explicit disagreement with the operator when evidence warrants it ([65db874](https://github.com/Sumit1993/rig/commit/65db874d5c62f6bb5a7be60bfd130bf7b46cf535))


### Miscellaneous Chores

* halve shared and role instructions while retaining workflow decisions ([2dc6250](https://github.com/Sumit1993/rig/commit/2dc6250b7521de79d6c96dd2c7b5376dfe87cf02))
* recommend Gemini Helium for low-stakes work ([00b991a](https://github.com/Sumit1993/rig/commit/00b991a9f37cca1f2b295822c5258bb9e1fa9c78))
* remove the T3 overlay and its installer references ([6e5eda4](https://github.com/Sumit1993/rig/commit/6e5eda46703d9577b4596bb385cb9eb393d377e0))
* remove thread settlement instructions from the organizer ([5e28b8e](https://github.com/Sumit1993/rig/commit/5e28b8eeae3628d71387cd5a3ae24591674404d7))
* trim duplicate host, lane and review instructions ([3609a2c](https://github.com/Sumit1993/rig/commit/3609a2c172628cc4b32362393b1f119f6dbbbddd))
* trim redundant Rig instructions across hosts and roles ([ad92728](https://github.com/Sumit1993/rig/commit/ad927288d1260bbd3d4843e234c6049a285c9118))

## [0.33.0](https://github.com/Sumit1993/rig/compare/rig-v0.32.0...rig-v0.33.0) (2026-12-28)


### Features

* a card brings its parents' rulings, and its own again once they change ([2742df0](https://github.com/Sumit1993/rig/commit/2742df0c9448514df36d9bc75c6466eec87b6087))
* a feature step counts when its work was done, not when its file exists ([beb3544](https://github.com/Sumit1993/rig/commit/beb35448e10577616299ae1814327047c6530620))
* a launch, a ping and a handoff are checked before they go, and the role skills are a quarter shorter ([599bfdb](https://github.com/Sumit1993/rig/commit/599bfdb9d12e1c43bd8a9f6900dc1d7875dac55f))
* a message that names a card brings the card into the session ([adbe39d](https://github.com/Sumit1993/rig/commit/adbe39d64bf32a2e6a1011e73e5af72b3da5b7a4))
* a named card arrives as a short assignment, and later only what changed ([dc84f32](https://github.com/Sumit1993/rig/commit/dc84f32a73ea5ea438afda5de624860b80fd0ebf))
* merge-line.py load names a Done card whose pull request is still open ([9661e77](https://github.com/Sumit1993/rig/commit/9661e7753a4c5061dc0fc016f9c082b900c15a24))
* route work from the board and check launches and PR handoffs ([cd9b60a](https://github.com/Sumit1993/rig/commit/cd9b60aca4495911c119bb5491e0538343379a3c))
* the board is the only plan, and every lane starts from its card ([0894baa](https://github.com/Sumit1993/rig/commit/0894baa15e78be506ae5d50d45654fd5550b601d))


### Bug Fixes

* a later assignment owns the thread, an unreadable card is said, and a promoted one comes whole ([919b78a](https://github.com/Sumit1993/rig/commit/919b78ac5eef59438d816c7a761c2f6d67a41a2a))
* five ways past the board, model and handoff checks, and two in how they read sessions ([c89306a](https://github.com/Sumit1993/rig/commit/c89306a5bb9eaeea7dff63b7ca5952bd8f64c598))


### Tests

* every earlier merge line test is back, and the handoff tests have their own module ([8950314](https://github.com/Sumit1993/rig/commit/89503146085b233a221b88b7619f1a72a25bfa35))
* one merge line module again, with shared fixtures and tables, at the 600-line cap ([68e2290](https://github.com/Sumit1993/rig/commit/68e22906740f61719fb25346f421aacd8e09b1de))

## [0.32.0](https://github.com/Sumit1993/rig/compare/rig-v0.31.1...rig-v0.32.0) (2026-12-26)


### Features

* rules load by role, and the organizer organizes ([340a931](https://github.com/Sumit1993/rig/commit/340a93165c81c58cad6fc82703a45270d554f3ad))
* rules load by role, the model follows a level, and drift is counted ([64004c7](https://github.com/Sumit1993/rig/commit/64004c7160cd004218fa99a361a8d29354396715))
* the organizer organizes, and lanes show the operator their own work ([1a28cab](https://github.com/Sumit1993/rig/commit/1a28cab092b0350efa75d5bbb054d1c9c259502d))

## [0.31.1](https://github.com/Sumit1993/rig/compare/rig-v0.31.0...rig-v0.31.1) (2026-12-26)


### Documentation

* clearing a pull request is not a second code review ([5858363](https://github.com/Sumit1993/rig/commit/58583632e0d758158b2f6602bf9409ee89b39f28))
* the watcher lands a pull request, and the organizer only brings decisions ([1e10d9d](https://github.com/Sumit1993/rig/commit/1e10d9dd49045521bdc8f3ef7e2d4b2ffcd12bea))
* the watcher lands a pull request; the organizer only brings decisions ([21dbba9](https://github.com/Sumit1993/rig/commit/21dbba9d61dedc4584e218037eef04c8146f76b4))

## [0.31.0](https://github.com/Sumit1993/rig/compare/rig-v0.30.0...rig-v0.31.0) (2026-12-26)


### Features

* one skill takes a feature or UI change from the ask to real use ([#269](https://github.com/Sumit1993/rig/issues/269)) ([bd04bd2](https://github.com/Sumit1993/rig/commit/bd04bd276cbd5772a483ae94df81200f064fdb96))

## [0.30.0](https://github.com/Sumit1993/rig/compare/rig-v0.29.0...rig-v0.30.0) (2026-12-26)


### Features

* a way to design a screen before it is built ([#268](https://github.com/Sumit1993/rig/issues/268)) ([35d82dc](https://github.com/Sumit1993/rig/commit/35d82dcd23f4df9da3830bee52248e67c6ca44a3))


### Bug Fixes

* a cancelled run no longer holds a pull request whose newer run passed ([dbfc551](https://github.com/Sumit1993/rig/commit/dbfc55177f1bade55d6c5c609ac258053cc9ee24))
* the merge line reads less and asks again when GitHub stalls ([740f67f](https://github.com/Sumit1993/rig/commit/740f67f62250d59723006c5ecae1dfd3b1d00c71))
* the merge line reads less and asks again when GitHub stalls ([5367c02](https://github.com/Sumit1993/rig/commit/5367c025833bcaee9ce5b99e8ce4660c8d4f6b14))

## [0.29.0](https://github.com/Sumit1993/rig/compare/rig-v0.28.0...rig-v0.29.0) (2026-12-24)


### Features

* limit only building work out of draft, and keep rig's tests few ([ab21d73](https://github.com/Sumit1993/rig/commit/ab21d73de959f3a5393c8b2aa69a994e600d8928))
* limit only building work out of draft, so a fix never waits ([5a33dac](https://github.com/Sumit1993/rig/commit/5a33dacde2dfa37a6a80ccc3345ea4cea52265bd))


### Tests

* cut rig's tests to what guards against lost work and wrong merges ([d557333](https://github.com/Sumit1993/rig/commit/d5573335b169156772fac3ba947ba9c38bc56726))

## [0.28.0](https://github.com/Sumit1993/rig/compare/rig-v0.27.0...rig-v0.28.0) (2026-12-24)


### Features

* four role skills, a load command, one frontend skill ([c7086af](https://github.com/Sumit1993/rig/commit/c7086af6df0fb50f3eff1ec4ea9054886e212c4b))
* four roles, many lanes, one merge line ([bc8a497](https://github.com/Sumit1993/rig/commit/bc8a4976ebd8e46441cf4633fec7b82231dd8b87))
* many lanes, one merge line ([208254b](https://github.com/Sumit1993/rig/commit/208254b25e9731ba001da61c5d9972fb7f59c61a))
* **merge-line:** hold a late migration and a large PR marked no-review ([b843c05](https://github.com/Sumit1993/rig/commit/b843c054a85428251510789e18d1fc168a4880b9))
* one board instead of plan files, and cards that move with their pull requests ([7c7cbcf](https://github.com/Sumit1993/rig/commit/7c7cbcfd86b3947e45a6ad960b262953610a7b1b))
* the operator decides, agents judge plans and screens, CodeRabbit reviews code ([ad65d0d](https://github.com/Sumit1993/rig/commit/ad65d0d0f1e815ec27f7ac16a754a477c994e5c4))


### Bug Fixes

* close the gaps a review of the roles found, and test load and the group move ([fc4dc74](https://github.com/Sumit1993/rig/commit/fc4dc74966877d61243b55d96215481b944be426))
* **install:** --check asks Codex which hooks it runs ([09a8e99](https://github.com/Sumit1993/rig/commit/09a8e996e605185d83a7661a2836681a832b3ded))
* **organizer:** a new ask goes to the end of its stage ([7015a27](https://github.com/Sumit1993/rig/commit/7015a273bbdbd3b0b0c9ff7c2ca725914d153f36))


### Documentation

* split packed rule paragraphs into bullets ([8e7404e](https://github.com/Sumit1993/rig/commit/8e7404eae190edca4c263bf347853307ae366246))


### Code Refactoring

* cut rules nobody used or that said it twice ([73b68c6](https://github.com/Sumit1993/rig/commit/73b68c69ef680195ff51a4772d7e32b01a548d14))

## [0.27.0](https://github.com/Sumit1993/rig/compare/rig-v0.26.0...rig-v0.27.0) (2026-12-22)


### Features

* **dotfiles:** group pinned external skills behind one home-design entry ([57c232f](https://github.com/Sumit1993/rig/commit/57c232f2826f3a37ecc11f0104c0c7f20bc74bf8))
* **dotfiles:** group pinned external skills behind one home-design entry ([f1fbea9](https://github.com/Sumit1993/rig/commit/f1fbea98cabb151914e8a7c4b27cdf314e5c18a5))
* **dotfiles:** group pinned external skills behind one home-design entry ([#252](https://github.com/Sumit1993/rig/issues/252)) ([57c232f](https://github.com/Sumit1993/rig/commit/57c232f2826f3a37ecc11f0104c0c7f20bc74bf8))
* move rig seats to Opus 5.6 and Sonnet 5.6 ([b90a7e4](https://github.com/Sumit1993/rig/commit/b90a7e4e672e959f21ae65826575c280a0c3cf1d))
* move rig seats to Opus 5.6 and Sonnet 5.6 ([99ad9bd](https://github.com/Sumit1993/rig/commit/99ad9bd795d9435a91ea0369cc760a17dedd89a8))
* **work:** UI checks an agent runs on the built screen ([446e0a4](https://github.com/Sumit1993/rig/commit/446e0a479952cfb8efc7420ee9a8419506c5765d))
* **work:** UI checks an agent runs on the built screen ([551a479](https://github.com/Sumit1993/rig/commit/551a479e9e02dd0961e44596bfbcdd51cd9815b9))


### Bug Fixes

* **babysit-pr:** a rebase or retarget onto the base needs no new review ([1835942](https://github.com/Sumit1993/rig/commit/18359427a83a3b93e8f8b14943a04b1eda37458b))
* **babysit-pr:** a rebase or retarget onto the base needs no new review ([0fab191](https://github.com/Sumit1993/rig/commit/0fab1914b207ae8af6856e08d0cc0a425bbd1559))
* **babysit-pr:** the thread that owns a PR watches it, not the organizer ([05686ac](https://github.com/Sumit1993/rig/commit/05686acabecc87a24a05c3cbc244579d26527894))
* **dotfiles:** preserve displaced skills and verify grouped support files ([916972b](https://github.com/Sumit1993/rig/commit/916972b554e68b58965abffa7f0be52ebeae75ce))
* **stance:** drop 'state its effect plainly' from the product stance ([#250](https://github.com/Sumit1993/rig/issues/250)) ([a07d801](https://github.com/Sumit1993/rig/commit/a07d8017b46336ba815e28dc04b0a9d1545e102a))

## [0.26.0](https://github.com/Sumit1993/rig/compare/rig-v0.25.1...rig-v0.26.0) (2026-12-10)


### Features

* **work:** route the frontend gate by what a change touches, add slip-proofing, stop CI as the loop ([5e8a7fd](https://github.com/Sumit1993/rig/commit/5e8a7fda7014117c9e885ca9769d6278649e8406))
* **work:** route the frontend gate by what a change touches, add slip-proofing, stop CI as the loop ([0d6ea29](https://github.com/Sumit1993/rig/commit/0d6ea291fb8dd483e7df6095d82fb3c1474a2ebb))


### Bug Fixes

* answer the final Sol round on the frontend gate and the hook shims ([2386604](https://github.com/Sumit1993/rig/commit/2386604e4cba83c8b238e54bbef381051369d453))
* **hooks:** the hook suites' private PATH holds exec shims, not copied binaries ([1e82455](https://github.com/Sumit1993/rig/commit/1e82455561ac84b2930c985bd37cacc54e16392c))
* **work:** §4 is a pointer only; a completed gate entry shows the skill's finished output; red rounds count gating jobs when none are required ([c2eb0fd](https://github.com/Sumit1993/rig/commit/c2eb0fda9e6d106ec565ba5a0cada4acd677c98d))
* **work:** answer the adversary on the frontend gate; hook suites survive native-only symlinks ([a628002](https://github.com/Sumit1993/rig/commit/a628002471e705f2c5ab78225a1e41b4dc1af86b))

## [0.25.1](https://github.com/Sumit1993/rig/compare/rig-v0.25.0...rig-v0.25.1) (2026-12-08)


### Documentation

* **work:** no quarantine, ever ([2f8af5d](https://github.com/Sumit1993/rig/commit/2f8af5d647942ddeaef3f363c63cf600933aff10))
* **work:** no quarantine, ever ([a4cfa9a](https://github.com/Sumit1993/rig/commit/a4cfa9a9ffea140aad396d1ddb6c375ec969bc31))

## [0.25.0](https://github.com/Sumit1993/rig/compare/rig-v0.24.0...rig-v0.25.0) (2026-12-08)


### Features

* **work:** move the run's generic rules into rig, add the work skill and the local CI distro script ([#244](https://github.com/Sumit1993/rig/issues/244)) ([9217216](https://github.com/Sumit1993/rig/commit/9217216465aa77bb5c55f63818a80d04797d3106))

## [0.24.0](https://github.com/Sumit1993/rig/compare/rig-v0.23.2...rig-v0.24.0) (2026-12-02)


### Features

* **install:** rig installs every external skill, pinned, with a skill guard ([#238](https://github.com/Sumit1993/rig/issues/238)) ([63d9011](https://github.com/Sumit1993/rig/commit/63d9011620643fe2992f1563e19487c52335dd7b))


### Documentation

* product stance and the pending [#228](https://github.com/Sumit1993/rig/issues/228) operator rules ([#236](https://github.com/Sumit1993/rig/issues/236)) ([e8eab18](https://github.com/Sumit1993/rig/commit/e8eab186b28c365351c1325e5175027a894644a9))

## [0.23.2](https://github.com/Sumit1993/rig/compare/rig-v0.23.1...rig-v0.23.2) (2026-12-01)


### Bug Fixes

* **install:** a target with no overlay gets the core alone ([#233](https://github.com/Sumit1993/rig/issues/233)) ([f5af14b](https://github.com/Sumit1993/rig/commit/f5af14b7fa00e67eb137aab2e68e16fa199d08b9))


### Tests

* **build-lib:** doctrine for a target with no overlay ([#235](https://github.com/Sumit1993/rig/issues/235)) ([ab620fa](https://github.com/Sumit1993/rig/commit/ab620fa0ccfc34588561f1f43ced3b23d17f943e))

## [0.23.1](https://github.com/Sumit1993/rig/compare/rig-v0.23.0...rig-v0.23.1) (2026-12-01)


### Bug Fixes

* **coderabbit-routine:** commits a base merge brings in never read as new work ([#231](https://github.com/Sumit1993/rig/issues/231)) ([2531acf](https://github.com/Sumit1993/rig/commit/2531acf991f0de21fd55b6e82908d513b73dd04b)), closes [#228](https://github.com/Sumit1993/rig/issues/228)
* **coderabbit-routine:** skip re-review of fix-only commits at any severity ([#229](https://github.com/Sumit1993/rig/issues/229)) ([942a221](https://github.com/Sumit1993/rig/commit/942a2218e87c5019801c2e5952f3ec112fcd2bf9))

## [0.23.0](https://github.com/Sumit1993/rig/compare/rig-v0.22.0...rig-v0.23.0) (2026-11-24)


### Features

* PR watcher and idle compaction on T3; CodeRabbit routine summons drafts last and rechecks the head; rig-skill ([001ca50](https://github.com/Sumit1993/rig/commit/001ca50447affeb0913e6e70cedcc41d2f056cb5))


### Bug Fixes

* **coderabbit-routine:** act.py finds the digest under Git Bash's /tmp on Windows ([da13e9f](https://github.com/Sumit1993/rig/commit/da13e9fe43d59706b5c1b5d25a7344d854a2d8b1))
* count CodeRabbit's file limit after path_filters; watcher wakes on a merge conflict; rig-skill on claude-windows ([b5cf302](https://github.com/Sumit1993/rig/commit/b5cf3022c4b654a025ce32c7a3971f37d7766f82))


### Documentation

* **babysit-pr:** merge without a CodeRabbit re-review when the new commits are trivial or fix Minor findings ([da1b77a](https://github.com/Sumit1993/rig/commit/da1b77ab7c869be289d5f9141e96a6226afcf86e))
* free worktree paths; T3 PR watcher and idle compaction; CodeRabbit covers drafts; rig-skill ([a55da09](https://github.com/Sumit1993/rig/commit/a55da0910dc88d62cb8fa8b6edb592c302104d02))
* **overlays:** worktree paths are the harness's or host's choice, not .claude/worktrees ([0181e2d](https://github.com/Sumit1993/rig/commit/0181e2d650dd6b374dc807d0e0f1e0dc8deba7ff))
* **t3:** drop the spawn and seats lines; T3 Code's prompt and AGENTS.md carry them ([6429c16](https://github.com/Sumit1993/rig/commit/6429c1618d7fe2aa66c292039d6cf2c73e6b9ac9))
* **t3:** follow up with a warm subagent by message, not a new delegate_task ([c6ab91b](https://github.com/Sumit1993/rig/commit/c6ab91b23618bbcf9509417400192f7b4d9f8108))

## [0.22.0](https://github.com/Sumit1993/rig/compare/rig-v0.21.0...rig-v0.22.0) (2026-11-20)


### ⚠ BREAKING CHANGES

* **rig:** installs need the marketplace re-added as Sumit1993/rig and rig@rig enabled in place of rig@agent-rig.
* **rig:** the kit: skill prefix is now rig:, and kit@claude-kit is now rig@agent-rig.

### Features

* **coderabbit-routine:** every run posts its summary to Slack, not only failures ([585b399](https://github.com/Sumit1993/rig/commit/585b399d281c1696e5c01dbd3bdf8b070c510532))
* **coderabbit-routine:** every run posts its summary to Slack; one bad PR no longer drops its repo ([463585c](https://github.com/Sumit1993/rig/commit/463585c19a46477d77b081a68e2b2fa941bde58d))
* **coderabbit-routine:** every run posts its summary to Slack; one bad PR no longer drops its repo ([#166](https://github.com/Sumit1993/rig/issues/166)) ([463585c](https://github.com/Sumit1993/rig/commit/463585c19a46477d77b081a68e2b2fa941bde58d))
* **coderabbit-routine:** no 20-minute head-age wait; draft state is the hold ([e9a6424](https://github.com/Sumit1993/rig/commit/e9a642413d917cf5c87f7bba875b915923fedb41))
* **coderabbit-routine:** one bad PR no longer drops its repo; failures alert Slack ([9f8392c](https://github.com/Sumit1993/rig/commit/9f8392c95aae2927b20cbc997d3558299af5a9e9))
* **coderabbit-routine:** Slack summary reads as sections, one PR per line with its title ([258474f](https://github.com/Sumit1993/rig/commit/258474f5b1c6fc319f89b2ac22c1e91be7d44914))
* **coderabbit-routine:** Slack summary reads as sections, one PR per line with its title ([35bf007](https://github.com/Sumit1993/rig/commit/35bf007a25550a4673f1ab0968c599119712a2f3))
* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([1df26ad](https://github.com/Sumit1993/rig/commit/1df26ad9245f9bb7252ad1f7c7c7151e5818d17d))
* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([87fd91e](https://github.com/Sumit1993/rig/commit/87fd91e8de2d0c1f28f63c2619582c2b2df6a4d5))
* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([#182](https://github.com/Sumit1993/rig/issues/182)) ([1df26ad](https://github.com/Sumit1993/rig/commit/1df26ad9245f9bb7252ad1f7c7c7151e5818d17d))
* **codex-desktop:** start Codex desktop threads with no click and queue work to them ([#179](https://github.com/Sumit1993/rig/issues/179)) ([23eb103](https://github.com/Sumit1993/rig/commit/23eb10362b95f5b76488ac0be78d9d14b62d730b))
* **codex-desktop:** threads can ask the dispatching Claude session; rig installs on the Windows side ([#180](https://github.com/Sumit1993/rig/issues/180)) ([8351bff](https://github.com/Sumit1993/rig/commit/8351bffe2da509db69f01866732928a45bb6070c))
* **codex-judge:** Codex usage limits are checked before a judgment and shown at session start ([d30e963](https://github.com/Sumit1993/rig/commit/d30e96380fce3ed4169a8351337a3dd561b750a4))
* **codex:** adversarial judge and Windows desktop handoff ([#175](https://github.com/Sumit1993/rig/issues/175)) ([d0d4218](https://github.com/Sumit1993/rig/commit/d0d4218947bfdafdf786ddfa99445d0bcc51c26f))
* **doctrine:** host overlays; T3 Code's tools move out of skills into host/t3.md ([fda7323](https://github.com/Sumit1993/rig/commit/fda7323abc45b91c36ec7492f9ecc7514f65a568))
* **farm-out:** agy lanes run the agy way and cost no Claude tokens while they work ([#168](https://github.com/Sumit1993/rig/issues/168)) ([9968bd5](https://github.com/Sumit1993/rig/commit/9968bd5f2be5e68023b6b8207794d56949399524))
* **farm-out:** lanes set up, stop and tear down cleanly on agy 1.4 and native Windows ([1ce7fe2](https://github.com/Sumit1993/rig/commit/1ce7fe215949b93766cff3f29cb90efa634c058b))
* full-send, full-stop and council skills; drop the merge and summon gates ([ac1f28d](https://github.com/Sumit1993/rig/commit/ac1f28d82c7d73530cac1fd2b4b8d45efb7a3fe9))
* full-send, full-stop and council skills; drop the merge and summon gates ([7bd640b](https://github.com/Sumit1993/rig/commit/7bd640b85dfd7ae1246eab14d8e261a97df493e3))
* harness-neutral doctrine, OS wake-up in autopilot, review round budget, assayer skill ([5748bcd](https://github.com/Sumit1993/rig/commit/5748bcd6da378e4d1d23985854204a7c07be01fd))
* **hooks:** add safe-stash PreToolUse hook for git stash commands ([f351ec1](https://github.com/Sumit1993/rig/commit/f351ec176ebdc2c7716944742e1d687b29f976f8))
* **hooks:** no-thread-resolve, the session never resolves a reviewer's thread ([f2238a4](https://github.com/Sumit1993/rig/commit/f2238a46422f4835c6a6c88c2ca70020651d89f2))
* **hooks:** safe-stash and no-thread-resolve enforce two doctrine lines ([ffc5e14](https://github.com/Sumit1993/rig/commit/ffc5e14cd5e312da015319e95737fd687900e7e3))
* overnight runs wake from the OS for any harness, and rig says less about harnesses ([bfdaafd](https://github.com/Sumit1993/rig/commit/bfdaafd172246d39606e6a600f691f034fe6bcda))
* prove-it skill and one routing rule for reaching other models ([5e5537d](https://github.com/Sumit1993/rig/commit/5e5537d7f6cf45660d648e14854a40e7d9a6cd46))
* **r2-sync:** back up Codex and Windows-side transcripts; resumed sessions no longer fail the run ([#178](https://github.com/Sumit1993/rig/issues/178)) ([13a271e](https://github.com/Sumit1993/rig/commit/13a271ed1c55a9336eee5372f8cfeafc769433aa))
* **review-lanes:** the routine skips a coderabbit_skip PR, and a bare resolve passes summon-gate ([509ec83](https://github.com/Sumit1993/rig/commit/509ec834463c49f19cacf17763f950087f61a3bd)), closes [#189](https://github.com/Sumit1993/rig/issues/189)
* reviews run async through the hourly queue; review debt first; agy takes side work and the organizer seat goes ([#152](https://github.com/Sumit1993/rig/issues/152)) ([8041a9e](https://github.com/Sumit1993/rig/commit/8041a9e993d53f335e1d00e8ab69d75cafdfeda2))
* **rig:** DuckDB queries replace the miners; agy-quota live; Codex CLI as third harness ([#140](https://github.com/Sumit1993/rig/issues/140)) ([716a010](https://github.com/Sumit1993/rig/commit/716a0101aae51c229bba619e16c0c1ae4955a0e4))
* **rig:** effort per agent, named section citations, and five doctrine gaps from the issue sweep ([#156](https://github.com/Sumit1993/rig/issues/156)) ([1fa8fe1](https://github.com/Sumit1993/rig/commit/1fa8fe10d2e9ffcd79c7db0f725d0cfdd7c1e84c))
* **rig:** load less, say it once: rightsized for Claude 5.5-generation models ([#158](https://github.com/Sumit1993/rig/issues/158)) ([fa08c98](https://github.com/Sumit1993/rig/commit/fa08c98574e42efa3b6f4c5f0de983455a43ccb7))
* **rig:** rename claude-kit to agent-rig and the kit plugin to rig ([#138](https://github.com/Sumit1993/rig/issues/138)) ([cf7aabe](https://github.com/Sumit1993/rig/commit/cf7aabe71ad0e4c17f18d7848476bd578ff1bfa6))
* **rig:** the record split: issues hold decisions, ai-context holds the run; six hooks and record hygiene checks ([#142](https://github.com/Sumit1993/rig/issues/142)) ([6e8c483](https://github.com/Sumit1993/rig/commit/6e8c483b30b775a8c08a06a506795599dcc08a96))
* seats instead of fixed models, and rig installs per harness ([c057429](https://github.com/Sumit1993/rig/commit/c05742946fde9ed84b15ee4dba73e277d42f664e))
* seats instead of fixed models, and rig installs per harness ([e631830](https://github.com/Sumit1993/rig/commit/e6318301f285e5423c81b6b9a61cbbbca18926d0))
* seats instead of fixed models, and rig installs per harness ([#183](https://github.com/Sumit1993/rig/issues/183)) ([c057429](https://github.com/Sumit1993/rig/commit/c05742946fde9ed84b15ee4dba73e277d42f664e))
* skill descriptions say when to load, long skills nest a sub-case in references/ ([9ebf0f9](https://github.com/Sumit1993/rig/commit/9ebf0f95f71c95430f865856dbba2be349f6b60c))
* **skills:** behavior v0.2, check existing coverage first and layer forms ([a2cca21](https://github.com/Sumit1993/rig/commit/a2cca212fc09947190d69b3dbe7f777b64bac758))
* **skills:** behavior, from a wish to a landed, tested behavior ([a1860dd](https://github.com/Sumit1993/rig/commit/a1860ddaff6c33452ab86e1a00039e57f9029fea))
* wake.sh arms an OS wake-up any harness can resume; agy watchdog reaps on native Windows ([02b1cb0](https://github.com/Sumit1993/rig/commit/02b1cb0a4c0aafbeea4fb368797e75657315a310))
* why-first and hill-climb skills; babysit-pr reads CodeRabbit's edited summary and follow-ups ([7489fb2](https://github.com/Sumit1993/rig/commit/7489fb295d26b4ed7953db044ff549dfa2d05af9))
* why-first and hill-climb skills; babysit-pr reads CodeRabbit's edited summary and follow-ups ([e6a7c3e](https://github.com/Sumit1993/rig/commit/e6a7c3e25e84337b7756a4e3886ecee1f6515dcd))


### Bug Fixes

* answer CodeRabbit review on [#213](https://github.com/Sumit1993/rig/issues/213) ([226449d](https://github.com/Sumit1993/rig/commit/226449d8c483c80a92097bafa0edbe8dd845ff67))
* **babysit-pr,adversary:** Sol 6.2 as a full lane, @-reply every CodeRabbit finding, read overflow comments by id ([557a861](https://github.com/Sumit1993/rig/commit/557a861c2b2c67b1235c45c996205480beccd599))
* **babysit-pr:** summon only an unreviewed final head, read the last summon's answer, count files after path_filters ([f0d8468](https://github.com/Sumit1993/rig/commit/f0d84685667d7c3a3570e0fa04541c20a6532dbe))
* **babysit-pr:** thread query with resolution state, chat limit basis, routine-skip coverage ([e9837aa](https://github.com/Sumit1993/rig/commit/e9837aaf145eddcf7d96b407913855f2c529259b))
* **coderabbit-routine:** a closed PR's routine summon still holds the slot ([7b28b4e](https://github.com/Sumit1993/rig/commit/7b28b4e8a66fea3f0fe8c9eb973dc3d5a055acb1))
* **coderabbit-routine:** a malformed PR or digest degrades to an error line; a failed Slack post still prints the summary ([3446a30](https://github.com/Sumit1993/rig/commit/3446a3029b1399d64e1b6bbff4899ec24d8a1065))
* **coderabbit-routine:** a Review finished reply to a summon after head counts as reviewing head ([de2a2e0](https://github.com/Sumit1993/rig/commit/de2a2e0f050dec3b639fbcdeb7c6104ae498e0ca))
* **coderabbit-routine:** a Review finished reply to a summon after head counts as reviewing head ([4b5c6a3](https://github.com/Sumit1993/rig/commit/4b5c6a3a3567b39dfe7b7b4914e440b592ce7e03))
* **coderabbit-routine:** docs-only PRs rank last instead of never, so prismalens.io gets reviewed ([#159](https://github.com/Sumit1993/rig/issues/159)) ([#173](https://github.com/Sumit1993/rig/issues/173)) ([3abcbb0](https://github.com/Sumit1993/rig/commit/3abcbb05f2a6d9aaef8e5288e6697cb8dbbdaadd))
* **coderabbit-routine:** pagination keeps the repos/ path the cloud proxy accepts ([#162](https://github.com/Sumit1993/rig/issues/162)) ([fdfead8](https://github.com/Sumit1993/rig/commit/fdfead81f9e1eddd1c4da1368504b84ea64e7087))
* **coderabbit-routine:** pair each summon with its own invocation reply before counting Review finished on head ([315e351](https://github.com/Sumit1993/rig/commit/315e3516c16180e8f8f3b5a86be426cffc5ea929))
* **coderabbit-routine:** the digest sleeps out a slot that opens within 8 minutes, then reads again ([5fd4369](https://github.com/Sumit1993/rig/commit/5fd4369b21a0b28cb22e76fce2d0dfac508951fe))
* **coderabbit-routine:** the model skips re-reviews of fixes CodeRabbit already confirmed in-thread ([#154](https://github.com/Sumit1993/rig/issues/154)) ([7a14cf4](https://github.com/Sumit1993/rig/commit/7a14cf4441579605ee4ce12a3327c63570d16dea)), closes [#153](https://github.com/Sumit1993/rig/issues/153)
* **coderabbit-routine:** the slot stamp counts from the post, and a run sleeps out a slot that opens within 8 minutes ([20ccbf1](https://github.com/Sumit1993/rig/commit/20ccbf13be840e7da1d3dcdf3e7d2fca7b1c0889))
* **coderabbit-routine:** the slot stamp counts from the post, and a run sleeps out a slot that opens within 8 minutes ([#191](https://github.com/Sumit1993/rig/issues/191)) ([20ccbf1](https://github.com/Sumit1993/rig/commit/20ccbf13be840e7da1d3dcdf3e7d2fca7b1c0889))
* **coderabbit-routine:** the slot stamp counts from the post, and act.py waits out a slot that opens within 5 minutes ([b9b3260](https://github.com/Sumit1993/rig/commit/b9b326060f0b2831d95b9c4cd02be97943aecfd8))
* **farm-out:** agy lanes per item, foreground suites, timeout is not success; merge commits everywhere ([b5f98ef](https://github.com/Sumit1993/rig/commit/b5f98efd660f9c819bbe62d482677a4c2fd6788a))
* **hooks:** ANSI-C decoder keeps the backslash on escapes bash keeps; watchdog grep error is not success; cite agy and release-please claims ([4c8753d](https://github.com/Sumit1993/rig/commit/4c8753d7a3ed778571ef74e979b7f1776da8ec15))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([506fb63](https://github.com/Sumit1993/rig/commit/506fb6305d7d46ebc68555dab05eccde3ab8b8dd))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([795e390](https://github.com/Sumit1993/rig/commit/795e390007928d092c688e7c1730055203e8a69e))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([#190](https://github.com/Sumit1993/rig/issues/190)) ([506fb63](https://github.com/Sumit1993/rig/commit/506fb6305d7d46ebc68555dab05eccde3ab8b8dd))
* **hooks:** gh_scan sees a gh call after do, then, else, elif, ! and a brace ([64f87b1](https://github.com/Sumit1993/rig/commit/64f87b1ab0b737ef50ee236aa10bfe66572411b7))
* **hooks:** merge-gate checks every merge in a command; a brace counts only as a brace group ([47c7549](https://github.com/Sumit1993/rig/commit/47c75499e6285813583575e21b115292fc48f064))
* **hooks:** merge-gate checks every merge, including one after do, then, else, ! or a brace ([9acae6c](https://github.com/Sumit1993/rig/commit/9acae6c26c955c5fc90f5115cdb0e02f40374431))
* **hooks:** merge-gate reads every merge call in one pass and takes each token from its own call ([a4c271c](https://github.com/Sumit1993/rig/commit/a4c271c069d883afcd55ca54cbda26c6a5169e7b))
* **hooks:** merge-gate sees a merge after if, while or until, and blocks when perl is missing ([824a7cc](https://github.com/Sumit1993/rig/commit/824a7cca5b0bedc6eb0107cc5ae05ed3f7faedd6))
* **hooks:** no-thread-resolve and safe-stash fail closed without perl; tests isolate PATH and HOME ([ddc6940](https://github.com/Sumit1993/rig/commit/ddc6940a8f26f376adf50da7a5972436b933718e))
* **hooks:** no-thread-resolve fails closed on any gh api graphql call naming the mutation; skill corrects the Codex apply_patch matcher ([57027cb](https://github.com/Sumit1993/rig/commit/57027cb65df988d49ba7a4790e2638b25bd1f1eb))
* **hooks:** no-thread-resolve reads the gh api graphql call, not prose that names it ([e21e0a3](https://github.com/Sumit1993/rig/commit/e21e0a3ab73fb82e101e36ecc5f52364ab344e80))
* **hooks:** safe-stash catches git -C &lt;path&gt; stash and git -c k=v stash ([4217c21](https://github.com/Sumit1993/rig/commit/4217c21ee0e55cfbc62add4ca8b1a940797a9977))
* **hooks:** safe-stash reads git global options; no-thread-resolve catches heredoc, variable and env-wrapped mutations ([7550ad8](https://github.com/Sumit1993/rig/commit/7550ad83ba5a115bfe4061228173274793b3562e))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([2572c0f](https://github.com/Sumit1993/rig/commit/2572c0f8deb5cbc708b65ca30b366d6e68b31b44))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([f617ff4](https://github.com/Sumit1993/rig/commit/f617ff41c1b0b491e1dfff5b57d82822fe14f833))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([#165](https://github.com/Sumit1993/rig/issues/165)) ([2572c0f](https://github.com/Sumit1993/rig/commit/2572c0f8deb5cbc708b65ca30b366d6e68b31b44))
* **install:** drop a literal \n that broke the settings merge; compass paginates Step 0 ([5676edb](https://github.com/Sumit1993/rig/commit/5676edb5504e4c658e34348cfa297f5c1afb0dc6))
* **install:** drop the status lines and the hooks that read them; install survives a commented settings.json ([26b589c](https://github.com/Sumit1993/rig/commit/26b589c3b3e9143a6f56dd8d273a7ffe8634dc1d))
* **install:** quote agy's statusline script path on Windows ([7ed0e4d](https://github.com/Sumit1993/rig/commit/7ed0e4d6d3bd0b6682f4e250cfa8fe0e444785b6))
* **install:** run agy's statusline through bash on Windows ([2742160](https://github.com/Sumit1993/rig/commit/2742160b15301cc9bdae4ce6c1082c28367a893b))
* **install:** run agy's statusline through bash on Windows ([e5f0545](https://github.com/Sumit1993/rig/commit/e5f05456ef76a831d4c9f1437078812737192114))
* **pr-babysit:** drop the date marker the doc lint rejects ([7f66e6d](https://github.com/Sumit1993/rig/commit/7f66e6d37ddf1685a54db4f4e9b42bb8b221ed37))
* **rig:** hook gates read the posted body; hooks.json keys; review-lane docs from gh-workflows [#173](https://github.com/Sumit1993/rig/issues/173) ([#137](https://github.com/Sumit1993/rig/issues/137)) ([f732ce9](https://github.com/Sumit1993/rig/commit/f732ce909de05180b602b651dde5c456acd95392)), closes [#136](https://github.com/Sumit1993/rig/issues/136)
* **rig:** pause marker survives replies; verdicts are prefixes; fable-planner reads the record first ([#144](https://github.com/Sumit1993/rig/issues/144)) ([fe212da](https://github.com/Sumit1993/rig/commit/fe212da17e94abeab90c87377babf02c58cdfa19))
* **rig:** review debt is per repo, the watchdog signature is written down, no bare stash in a lane, summon gate keys on the handle ([#161](https://github.com/Sumit1993/rig/issues/161)) ([d460e3e](https://github.com/Sumit1993/rig/commit/d460e3e1bcadfbc2773e85235719bf86870db621)), closes [#160](https://github.com/Sumit1993/rig/issues/160)
* **skills:** behavior, a setting that covers part of a behavior still lands ([bf8d051](https://github.com/Sumit1993/rig/commit/bf8d051b6edbb7ef1d3444fbd6e83cfdc338dad5))
* Sol 6.2 as a full lane, host overlays, babysit-pr reads every CodeRabbit comment and @-replies ([9f964d6](https://github.com/Sumit1993/rig/commit/9f964d6336a28f67a5f98c4d7d5d463f962ba8fa))
* **statusline:** the status line no longer blanks on renders whose trace row is unchanged ([#184](https://github.com/Sumit1993/rig/issues/184)) ([6394054](https://github.com/Sumit1993/rig/commit/6394054419340e3f700fdf69de30e5e5ce5237cb))
* **tests:** codex keeps its PreToolUse event map; drop the skill-wording quota case ([a4edbbd](https://github.com/Sumit1993/rig/commit/a4edbbd353458beb8a46159100e6894d319235f0))
* **windows:** adversary and codex-desktop skills run on native Windows ([5ae3b86](https://github.com/Sumit1993/rig/commit/5ae3b861e25daa2c9cfe0f0f9149d83606837fdf))
* **windows:** adversary and codex-desktop skills run on native Windows ([acf04ec](https://github.com/Sumit1993/rig/commit/acf04ec4cb4bbb83f9c86767ee998ad91a808be0))
* **windows:** path checks hold without cygpath, and UNC body files resolve ([752a6e6](https://github.com/Sumit1993/rig/commit/752a6e620c7062b1b9b8697c82a92273d5d11af4))
* **windows:** rig installs and its hooks run on native Windows under Git Bash ([b9d8ed6](https://github.com/Sumit1993/rig/commit/b9d8ed6a881d8586b3f3609eebab19e8fd7e54f2))
* **windows:** rig installs and its hooks run on native Windows under Git Bash ([609e4ac](https://github.com/Sumit1993/rig/commit/609e4ac87f52d01516ee6c31bcf921c0586a80be))


### Documentation

* **agents:** pick the model tier by the task's shape ([17f7736](https://github.com/Sumit1993/rig/commit/17f7736d0a39055914393bf1e1d0f8a8cb520c01))
* **agents:** pick the model tier by the task's shape ([2a05e53](https://github.com/Sumit1993/rig/commit/2a05e53a0a966c79ffe22ed7b3112c9181353c08))
* **claude-review-lane:** admission modes and the two admission labels (gh-workflows[#194](https://github.com/Sumit1993/rig/issues/194)) ([#147](https://github.com/Sumit1993/rig/issues/147)) ([125f64a](https://github.com/Sumit1993/rig/commit/125f64a0b6349baccc68b1cdef41c83d883a3e01))
* **codex-desktop:** the keep-it-in-WSL rule applies to WSL machines only ([23ebd2d](https://github.com/Sumit1993/rig/commit/23ebd2d7f5d722054167b68d4431dac759953395))
* **farm-out:** monitor and text-return lines are for Claude subagents; agy adds worktrees with git; autopilot points at farm-out ([dc5088c](https://github.com/Sumit1993/rig/commit/dc5088ca63cbd7c75b7bf224aeba05e45b3fba46))
* name the new blocking hooks in the gates list; thread resolves go through the UI ([5351210](https://github.com/Sumit1993/rig/commit/5351210a44194efce3c504e5776a54ceb31495b0))
* point at Fable 5.2 and the plugin's wake.sh path ([75d94cf](https://github.com/Sumit1993/rig/commit/75d94cfde988a8b8ad9cd5f57a481cd551671ffc))
* point at Fable 5.2 and the plugin's wake.sh path ([c47dea1](https://github.com/Sumit1993/rig/commit/c47dea13ad7ab8743e01c45dde2a89d93592b55c))
* **pr-babysit:** a classic merge passes the PR title as its subject, so the merge commit is conventional too ([f99d5a7](https://github.com/Sumit1993/rig/commit/f99d5a7885a06bb4937693b5ad4d016692774d29))
* **readme:** behavior skill, safe-stash and no-thread-resolve; list the skill for Claude and Codex ([30b11dd](https://github.com/Sumit1993/rig/commit/30b11dd0fd7dd8d08c5146c98afb51f8d25940f3))
* **review-lanes:** Codex has a lane skill, and the skip label and verified-but-open resolve are written down ([3a3350c](https://github.com/Sumit1993/rig/commit/3a3350c14bf488ffac5b689c7e6aaaee324430a9)), closes [#189](https://github.com/Sumit1993/rig/issues/189)
* **review-lanes:** Codex threads are the operator's to resolve under the merge rule; compass cites claude-review-lane §6 ([42bfb46](https://github.com/Sumit1993/rig/commit/42bfb46c869d87e5f7099cdef5e66255777b976d))
* stacked PRs wait for MERGED; agy lanes run one suite at a time and e2e Verify names every suite ([18a1e6f](https://github.com/Sumit1993/rig/commit/18a1e6f53789829a58cd1dd96ad34f3de6a941ed))
* the adversary breaks proposals of every kind, not just code ([74d04fa](https://github.com/Sumit1993/rig/commit/74d04fae0ad6213ad922606ac992f9a7d7781985))


### Code Refactoring

* drop the behavior skill; safe-stash and no-thread-resolve stand alone ([014c2d5](https://github.com/Sumit1993/rig/commit/014c2d57938aa1ba647d42af1e53c36b3530c7fa))
* **hooks:** keep only the gates that stop real harm ([aff480f](https://github.com/Sumit1993/rig/commit/aff480f603d3d63d9b6bc6af7d6fe228b215232d))
* **install:** drop the leftover-status-line drift checks ([5476f07](https://github.com/Sumit1993/rig/commit/5476f072959f6b21ff2834a7c324f8ba5020a81d))
* less is more — one babysit-pr skill, five gates, no status lines, a clean install ([f071043](https://github.com/Sumit1993/rig/commit/f0710433b7cf186e63645a7973cf23bba67dc50d))
* **review:** one short babysit-pr skill replaces four review skills and the watcher ([f922005](https://github.com/Sumit1993/rig/commit/f9220054f9598d25646cd6ffbf381d202606c2d3))
* **skills:** delete rules that forced ceremony or restated AGENTS.md ([c838a62](https://github.com/Sumit1993/rig/commit/c838a628fe7e8c4423117d9b379f00663ab2966f))
* trim the Sol and CodeRabbit prose to one point per sentence ([ec997b6](https://github.com/Sumit1993/rig/commit/ec997b6e69f03f2cf19878162a37d576536d35bb))


### Tests

* **adversary:** compare cwd paths resolved, so 8.3 short names match ([bfdce08](https://github.com/Sumit1993/rig/commit/bfdce08dd083bb2f4ee214f10aff30decfdf1357))
* **hooks:** merge-gate drops the contrived bypass cases; gh_scan drops unused count mode ([21644ae](https://github.com/Sumit1993/rig/commit/21644ae7eece5e4b7767401df06e509ed83409ac))


### Continuous Integration

* add Dependabot for github-actions, with an auto-merge caller ([#146](https://github.com/Sumit1993/rig/issues/146)) ([67f7ae3](https://github.com/Sumit1993/rig/commit/67f7ae328090d0386b3a50b700a751fc0afd3ec9))
* bump actions/checkout from 4 to 7 ([#148](https://github.com/Sumit1993/rig/issues/148)) ([c21fdf9](https://github.com/Sumit1993/rig/commit/c21fdf9986ba99443657364ce0d60044132d4be0))
* bump actions/setup-python from 6 to 7 ([cec958d](https://github.com/Sumit1993/rig/commit/cec958ded4136d5cd8700841d2a50854a3e1f65d))
* bump actions/setup-python from 6 to 7 ([20d2238](https://github.com/Sumit1993/rig/commit/20d2238bad79aebaf282ea273f067593f7d9c1d6))
* bump actions/setup-python from 6 to 7 ([#176](https://github.com/Sumit1993/rig/issues/176)) ([cec958d](https://github.com/Sumit1993/rig/commit/cec958ded4136d5cd8700841d2a50854a3e1f65d))
* hooks and skill-script tests run on windows-latest; builder test reads agy's new validate output ([903b8a7](https://github.com/Sumit1993/rig/commit/903b8a7b48b749f2812fec702a265ad972fb5e66))


### Miscellaneous Chores

* **agents:** drop the tool names the tool definitions already carry ([0e6fe91](https://github.com/Sumit1993/rig/commit/0e6fe9197ffdfcb84570ec303ecc3e77b3a71af5))
* **coderabbit-routine:** drop a stray test stub committed by mistake ([8524fde](https://github.com/Sumit1993/rig/commit/8524fdefc6eb9a051da701499c2df6c09306ebee))
* **master:** release rig 0.11.0 ([#139](https://github.com/Sumit1993/rig/issues/139)) ([29b4862](https://github.com/Sumit1993/rig/commit/29b486258ff91882970226e04af158c864a7c513))
* **master:** release rig 0.12.0 ([#149](https://github.com/Sumit1993/rig/issues/149)) ([c6cb72a](https://github.com/Sumit1993/rig/commit/c6cb72af2e18dd8d50ef466180813e219c78ade0))
* **master:** release rig 0.13.0 ([#155](https://github.com/Sumit1993/rig/issues/155)) ([f426475](https://github.com/Sumit1993/rig/commit/f426475c245ae24956bc166537f225ba1217a82c))
* **master:** release rig 0.14.0 ([bd7a795](https://github.com/Sumit1993/rig/commit/bd7a795a1ec47d3bc2074e04c860c08cba36691a))
* **master:** release rig 0.14.0 ([872ab0e](https://github.com/Sumit1993/rig/commit/872ab0e879132001547c7dcff7f848b003791287))
* **master:** release rig 0.15.0 ([a40da58](https://github.com/Sumit1993/rig/commit/a40da58b53ff7964640025c87710c8a0b57d3621))
* **master:** release rig 0.15.0 ([ff3d162](https://github.com/Sumit1993/rig/commit/ff3d162b05b950adbf647252d03f512bc8c1c8c0))
* **master:** release rig 0.16.0 ([#181](https://github.com/Sumit1993/rig/issues/181)) ([0c062f0](https://github.com/Sumit1993/rig/commit/0c062f09a7444ea12cc48a8ea6df3bc022acb4e5))
* **master:** release rig 0.17.0 ([b029676](https://github.com/Sumit1993/rig/commit/b029676240f6e3909b746e0b9c173fb86c204b6e))
* **master:** release rig 0.17.0 ([a80acbc](https://github.com/Sumit1993/rig/commit/a80acbce2ca089c43a9bed69006bc5318d215115))
* **master:** release rig 0.17.0 ([#188](https://github.com/Sumit1993/rig/issues/188)) ([b029676](https://github.com/Sumit1993/rig/commit/b029676240f6e3909b746e0b9c173fb86c204b6e))
* **master:** release rig 0.17.1 ([0f27e72](https://github.com/Sumit1993/rig/commit/0f27e72cd3f541dd903daeded46067019825e036))
* **master:** release rig 0.17.1 ([6d604f3](https://github.com/Sumit1993/rig/commit/6d604f375090d2083cc9f43ff82a206b42576d51))
* **master:** release rig 0.17.2 ([591ec72](https://github.com/Sumit1993/rig/commit/591ec7216bf3ca7aad4aea24b52cef845dde074f))
* **master:** release rig 0.17.2 ([3295319](https://github.com/Sumit1993/rig/commit/32953191bb8e90516db14dcddebcd904ca7c3773))
* **master:** release rig 0.18.0 ([2c90a7d](https://github.com/Sumit1993/rig/commit/2c90a7db9a00f25f8e205adacc3bec408979657b))
* **master:** release rig 0.18.0 ([cd295a5](https://github.com/Sumit1993/rig/commit/cd295a5e67cec7237a31e5a0d0fcc9847d8bf960))
* **master:** release rig 0.19.0 ([e010641](https://github.com/Sumit1993/rig/commit/e010641d4037d15d3f21c2b13012bd507a8cb2c9))
* **master:** release rig 0.19.0 ([95ea45b](https://github.com/Sumit1993/rig/commit/95ea45b55c74e0f08e0e491273ba085eeb120e2f))
* **master:** release rig 0.19.1 ([05691c1](https://github.com/Sumit1993/rig/commit/05691c173ae4f46e930eb720965d836405b79d0e))
* **master:** release rig 0.19.1 ([d0b6fd1](https://github.com/Sumit1993/rig/commit/d0b6fd1b6d028d38a506af04715a5f0adabd4087))
* **master:** release rig 0.20.0 ([bcc5242](https://github.com/Sumit1993/rig/commit/bcc5242d5a6ddf71f543bc50dd3b359ee8af8235))
* **master:** release rig 0.20.0 ([4032d9b](https://github.com/Sumit1993/rig/commit/4032d9b6519717bb269c6178b884c2417c2cdbe6))
* **master:** release rig 0.20.0 ([c3a534b](https://github.com/Sumit1993/rig/commit/c3a534b70f937851a37e9d6d9304902b6473afee))
* **master:** release rig 0.21.0 ([a246c8f](https://github.com/Sumit1993/rig/commit/a246c8f1470a166e5068ef43baf65b0361441447))
* **rig:** drop the ai-context write nudge; SendMessage ban covers only agy lanes ([c154d7c](https://github.com/Sumit1993/rig/commit/c154d7c723590ab388c9a218a781977d4a267a18))
* **settings:** allow WebFetch again; drop the context-mode notes ([4d32d31](https://github.com/Sumit1993/rig/commit/4d32d3182299e7e0be80dfd6f34c9b99b8d80778))
* **settings:** drop the dev-server denies; doctrine: files through the harness's file tools ([8c22fce](https://github.com/Sumit1993/rig/commit/8c22fced542959de3e5dd78d5f4fff6bc7527a15))

## [0.21.0](https://github.com/Sumit1993/rig/compare/rig-v0.20.0...rig-v0.21.0) (2026-11-17)


### Features

* full-send, full-stop and council skills; drop the merge and summon gates ([ac1f28d](https://github.com/Sumit1993/rig/commit/ac1f28d82c7d73530cac1fd2b4b8d45efb7a3fe9))
* full-send, full-stop and council skills; drop the merge and summon gates ([7bd640b](https://github.com/Sumit1993/rig/commit/7bd640b85dfd7ae1246eab14d8e261a97df493e3))
* prove-it skill and one routing rule for reaching other models ([5e5537d](https://github.com/Sumit1993/rig/commit/5e5537d7f6cf45660d648e14854a40e7d9a6cd46))


### Documentation

* the adversary breaks proposals of every kind, not just code ([74d04fa](https://github.com/Sumit1993/rig/commit/74d04fae0ad6213ad922606ac992f9a7d7781985))

## [0.20.0](https://github.com/Sumit1993/rig/compare/rig-v0.19.1...rig-v0.20.0) (2026-11-16)


### Features

* why-first and hill-climb skills; babysit-pr reads CodeRabbit's edited summary and follow-ups ([7489fb2](https://github.com/Sumit1993/rig/commit/7489fb295d26b4ed7953db044ff549dfa2d05af9))
* why-first and hill-climb skills; babysit-pr reads CodeRabbit's edited summary and follow-ups ([e6a7c3e](https://github.com/Sumit1993/rig/commit/e6a7c3e25e84337b7756a4e3886ecee1f6515dcd))

## [0.19.1](https://github.com/Sumit1993/rig/compare/rig-v0.19.0...rig-v0.19.1) (2026-11-12)


### Bug Fixes

* answer CodeRabbit review on [#213](https://github.com/Sumit1993/rig/issues/213) ([226449d](https://github.com/Sumit1993/rig/commit/226449d8c483c80a92097bafa0edbe8dd845ff67))
* **babysit-pr:** thread query with resolution state, chat limit basis, routine-skip coverage ([e9837aa](https://github.com/Sumit1993/rig/commit/e9837aaf145eddcf7d96b407913855f2c529259b))
* **install:** drop a literal \n that broke the settings merge; compass paginates Step 0 ([5676edb](https://github.com/Sumit1993/rig/commit/5676edb5504e4c658e34348cfa297f5c1afb0dc6))
* **install:** drop the status lines and the hooks that read them; install survives a commented settings.json ([26b589c](https://github.com/Sumit1993/rig/commit/26b589c3b3e9143a6f56dd8d273a7ffe8634dc1d))
* **tests:** codex keeps its PreToolUse event map; drop the skill-wording quota case ([a4edbbd](https://github.com/Sumit1993/rig/commit/a4edbbd353458beb8a46159100e6894d319235f0))


### Code Refactoring

* **hooks:** keep only the gates that stop real harm ([aff480f](https://github.com/Sumit1993/rig/commit/aff480f603d3d63d9b6bc6af7d6fe228b215232d))
* **install:** drop the leftover-status-line drift checks ([5476f07](https://github.com/Sumit1993/rig/commit/5476f072959f6b21ff2834a7c324f8ba5020a81d))
* less is more — one babysit-pr skill, five gates, no status lines, a clean install ([f071043](https://github.com/Sumit1993/rig/commit/f0710433b7cf186e63645a7973cf23bba67dc50d))
* **review:** one short babysit-pr skill replaces four review skills and the watcher ([f922005](https://github.com/Sumit1993/rig/commit/f9220054f9598d25646cd6ffbf381d202606c2d3))
* **skills:** delete rules that forced ceremony or restated AGENTS.md ([c838a62](https://github.com/Sumit1993/rig/commit/c838a628fe7e8c4423117d9b379f00663ab2966f))

## [0.19.0](https://github.com/Sumit1993/rig/compare/rig-v0.18.0...rig-v0.19.0) (2026-11-01)


### Features

* harness-neutral doctrine, OS wake-up in autopilot, review round budget, assayer skill ([5748bcd](https://github.com/Sumit1993/rig/commit/5748bcd6da378e4d1d23985854204a7c07be01fd))
* overnight runs wake from the OS for any harness, and rig says less about harnesses ([bfdaafd](https://github.com/Sumit1993/rig/commit/bfdaafd172246d39606e6a600f691f034fe6bcda))
* skill descriptions say when to load, long skills nest a sub-case in references/ ([9ebf0f9](https://github.com/Sumit1993/rig/commit/9ebf0f95f71c95430f865856dbba2be349f6b60c))
* wake.sh arms an OS wake-up any harness can resume; agy watchdog reaps on native Windows ([02b1cb0](https://github.com/Sumit1993/rig/commit/02b1cb0a4c0aafbeea4fb368797e75657315a310))

## [0.18.0](https://github.com/Sumit1993/rig/compare/rig-v0.17.2...rig-v0.18.0) (2026-10-27)


### Features

* **farm-out:** lanes set up, stop and tear down cleanly on agy 1.4 and native Windows ([1ce7fe2](https://github.com/Sumit1993/rig/commit/1ce7fe215949b93766cff3f29cb90efa634c058b))
* **hooks:** add safe-stash PreToolUse hook for git stash commands ([f351ec1](https://github.com/Sumit1993/rig/commit/f351ec176ebdc2c7716944742e1d687b29f976f8))
* **hooks:** no-thread-resolve, the session never resolves a reviewer's thread ([f2238a4](https://github.com/Sumit1993/rig/commit/f2238a46422f4835c6a6c88c2ca70020651d89f2))
* **hooks:** safe-stash and no-thread-resolve enforce two doctrine lines ([ffc5e14](https://github.com/Sumit1993/rig/commit/ffc5e14cd5e312da015319e95737fd687900e7e3))
* **review-lanes:** the routine skips a coderabbit_skip PR, and a bare resolve passes summon-gate ([509ec83](https://github.com/Sumit1993/rig/commit/509ec834463c49f19cacf17763f950087f61a3bd)), closes [#189](https://github.com/Sumit1993/rig/issues/189)
* **skills:** behavior v0.2, check existing coverage first and layer forms ([a2cca21](https://github.com/Sumit1993/rig/commit/a2cca212fc09947190d69b3dbe7f777b64bac758))
* **skills:** behavior, from a wish to a landed, tested behavior ([a1860dd](https://github.com/Sumit1993/rig/commit/a1860ddaff6c33452ab86e1a00039e57f9029fea))


### Bug Fixes

* **hooks:** gh_scan sees a gh call after do, then, else, elif, ! and a brace ([64f87b1](https://github.com/Sumit1993/rig/commit/64f87b1ab0b737ef50ee236aa10bfe66572411b7))
* **hooks:** merge-gate checks every merge in a command; a brace counts only as a brace group ([47c7549](https://github.com/Sumit1993/rig/commit/47c75499e6285813583575e21b115292fc48f064))
* **hooks:** merge-gate checks every merge, including one after do, then, else, ! or a brace ([9acae6c](https://github.com/Sumit1993/rig/commit/9acae6c26c955c5fc90f5115cdb0e02f40374431))
* **hooks:** merge-gate reads every merge call in one pass and takes each token from its own call ([a4c271c](https://github.com/Sumit1993/rig/commit/a4c271c069d883afcd55ca54cbda26c6a5169e7b))
* **hooks:** merge-gate sees a merge after if, while or until, and blocks when perl is missing ([824a7cc](https://github.com/Sumit1993/rig/commit/824a7cca5b0bedc6eb0107cc5ae05ed3f7faedd6))
* **hooks:** no-thread-resolve and safe-stash fail closed without perl; tests isolate PATH and HOME ([ddc6940](https://github.com/Sumit1993/rig/commit/ddc6940a8f26f376adf50da7a5972436b933718e))
* **hooks:** no-thread-resolve fails closed on any gh api graphql call naming the mutation; skill corrects the Codex apply_patch matcher ([57027cb](https://github.com/Sumit1993/rig/commit/57027cb65df988d49ba7a4790e2638b25bd1f1eb))
* **hooks:** no-thread-resolve reads the gh api graphql call, not prose that names it ([e21e0a3](https://github.com/Sumit1993/rig/commit/e21e0a3ab73fb82e101e36ecc5f52364ab344e80))
* **hooks:** safe-stash catches git -C &lt;path&gt; stash and git -c k=v stash ([4217c21](https://github.com/Sumit1993/rig/commit/4217c21ee0e55cfbc62add4ca8b1a940797a9977))
* **hooks:** safe-stash reads git global options; no-thread-resolve catches heredoc, variable and env-wrapped mutations ([7550ad8](https://github.com/Sumit1993/rig/commit/7550ad83ba5a115bfe4061228173274793b3562e))
* **install:** quote agy's statusline script path on Windows ([7ed0e4d](https://github.com/Sumit1993/rig/commit/7ed0e4d6d3bd0b6682f4e250cfa8fe0e444785b6))
* **install:** run agy's statusline through bash on Windows ([2742160](https://github.com/Sumit1993/rig/commit/2742160b15301cc9bdae4ce6c1082c28367a893b))
* **install:** run agy's statusline through bash on Windows ([e5f0545](https://github.com/Sumit1993/rig/commit/e5f05456ef76a831d4c9f1437078812737192114))
* **skills:** behavior, a setting that covers part of a behavior still lands ([bf8d051](https://github.com/Sumit1993/rig/commit/bf8d051b6edbb7ef1d3444fbd6e83cfdc338dad5))
* **windows:** adversary and codex-desktop skills run on native Windows ([5ae3b86](https://github.com/Sumit1993/rig/commit/5ae3b861e25daa2c9cfe0f0f9149d83606837fdf))
* **windows:** adversary and codex-desktop skills run on native Windows ([acf04ec](https://github.com/Sumit1993/rig/commit/acf04ec4cb4bbb83f9c86767ee998ad91a808be0))


### Documentation

* **agents:** pick the model tier by the task's shape ([17f7736](https://github.com/Sumit1993/rig/commit/17f7736d0a39055914393bf1e1d0f8a8cb520c01))
* **agents:** pick the model tier by the task's shape ([2a05e53](https://github.com/Sumit1993/rig/commit/2a05e53a0a966c79ffe22ed7b3112c9181353c08))
* **codex-desktop:** the keep-it-in-WSL rule applies to WSL machines only ([23ebd2d](https://github.com/Sumit1993/rig/commit/23ebd2d7f5d722054167b68d4431dac759953395))
* **farm-out:** monitor and text-return lines are for Claude subagents; agy adds worktrees with git; autopilot points at farm-out ([dc5088c](https://github.com/Sumit1993/rig/commit/dc5088ca63cbd7c75b7bf224aeba05e45b3fba46))
* name the new blocking hooks in the gates list; thread resolves go through the UI ([5351210](https://github.com/Sumit1993/rig/commit/5351210a44194efce3c504e5776a54ceb31495b0))
* **readme:** behavior skill, safe-stash and no-thread-resolve; list the skill for Claude and Codex ([30b11dd](https://github.com/Sumit1993/rig/commit/30b11dd0fd7dd8d08c5146c98afb51f8d25940f3))
* **review-lanes:** Codex has a lane skill, and the skip label and verified-but-open resolve are written down ([3a3350c](https://github.com/Sumit1993/rig/commit/3a3350c14bf488ffac5b689c7e6aaaee324430a9)), closes [#189](https://github.com/Sumit1993/rig/issues/189)
* **review-lanes:** Codex threads are the operator's to resolve under the merge rule; compass cites claude-review-lane §6 ([42bfb46](https://github.com/Sumit1993/rig/commit/42bfb46c869d87e5f7099cdef5e66255777b976d))


### Code Refactoring

* drop the behavior skill; safe-stash and no-thread-resolve stand alone ([014c2d5](https://github.com/Sumit1993/rig/commit/014c2d57938aa1ba647d42af1e53c36b3530c7fa))


### Tests

* **adversary:** compare cwd paths resolved, so 8.3 short names match ([bfdce08](https://github.com/Sumit1993/rig/commit/bfdce08dd083bb2f4ee214f10aff30decfdf1357))
* **hooks:** merge-gate drops the contrived bypass cases; gh_scan drops unused count mode ([21644ae](https://github.com/Sumit1993/rig/commit/21644ae7eece5e4b7767401df06e509ed83409ac))


### Continuous Integration

* hooks and skill-script tests run on windows-latest; builder test reads agy's new validate output ([903b8a7](https://github.com/Sumit1993/rig/commit/903b8a7b48b749f2812fec702a265ad972fb5e66))

## [0.17.2](https://github.com/Sumit1993/rig/compare/rig-v0.17.1...rig-v0.17.2) (2026-10-19)


### Bug Fixes

* **coderabbit-routine:** a Review finished reply to a summon after head counts as reviewing head ([de2a2e0](https://github.com/Sumit1993/rig/commit/de2a2e0f050dec3b639fbcdeb7c6104ae498e0ca))
* **coderabbit-routine:** a Review finished reply to a summon after head counts as reviewing head ([4b5c6a3](https://github.com/Sumit1993/rig/commit/4b5c6a3a3567b39dfe7b7b4914e440b592ce7e03))
* **coderabbit-routine:** pair each summon with its own invocation reply before counting Review finished on head ([315e351](https://github.com/Sumit1993/rig/commit/315e3516c16180e8f8f3b5a86be426cffc5ea929))
* **windows:** path checks hold without cygpath, and UNC body files resolve ([752a6e6](https://github.com/Sumit1993/rig/commit/752a6e620c7062b1b9b8697c82a92273d5d11af4))
* **windows:** rig installs and its hooks run on native Windows under Git Bash ([b9d8ed6](https://github.com/Sumit1993/rig/commit/b9d8ed6a881d8586b3f3609eebab19e8fd7e54f2))
* **windows:** rig installs and its hooks run on native Windows under Git Bash ([609e4ac](https://github.com/Sumit1993/rig/commit/609e4ac87f52d01516ee6c31bcf921c0586a80be))

## [0.17.1](https://github.com/Sumit1993/rig/compare/rig-v0.17.0...rig-v0.17.1) (2026-10-11)


### Bug Fixes

* **coderabbit-routine:** the digest sleeps out a slot that opens within 8 minutes, then reads again ([5fd4369](https://github.com/Sumit1993/rig/commit/5fd4369b21a0b28cb22e76fce2d0dfac508951fe))
* **coderabbit-routine:** the slot stamp counts from the post, and a run sleeps out a slot that opens within 8 minutes ([20ccbf1](https://github.com/Sumit1993/rig/commit/20ccbf13be840e7da1d3dcdf3e7d2fca7b1c0889))
* **coderabbit-routine:** the slot stamp counts from the post, and a run sleeps out a slot that opens within 8 minutes ([#191](https://github.com/Sumit1993/rig/issues/191)) ([20ccbf1](https://github.com/Sumit1993/rig/commit/20ccbf13be840e7da1d3dcdf3e7d2fca7b1c0889))
* **coderabbit-routine:** the slot stamp counts from the post, and act.py waits out a slot that opens within 5 minutes ([b9b3260](https://github.com/Sumit1993/rig/commit/b9b326060f0b2831d95b9c4cd02be97943aecfd8))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([506fb63](https://github.com/Sumit1993/rig/commit/506fb6305d7d46ebc68555dab05eccde3ab8b8dd))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([795e390](https://github.com/Sumit1993/rig/commit/795e390007928d092c688e7c1730055203e8a69e))
* **hooks:** every hook carries its script name, and install --check reads the highest plugin version ([#190](https://github.com/Sumit1993/rig/issues/190)) ([506fb63](https://github.com/Sumit1993/rig/commit/506fb6305d7d46ebc68555dab05eccde3ab8b8dd))


### Continuous Integration

* bump actions/setup-python from 6 to 7 ([cec958d](https://github.com/Sumit1993/rig/commit/cec958ded4136d5cd8700841d2a50854a3e1f65d))
* bump actions/setup-python from 6 to 7 ([#176](https://github.com/Sumit1993/rig/issues/176)) ([cec958d](https://github.com/Sumit1993/rig/commit/cec958ded4136d5cd8700841d2a50854a3e1f65d))


### Miscellaneous Chores

* **coderabbit-routine:** drop a stray test stub committed by mistake ([8524fde](https://github.com/Sumit1993/rig/commit/8524fdefc6eb9a051da701499c2df6c09306ebee))

## [0.17.0](https://github.com/Sumit1993/rig/compare/rig-v0.16.0...rig-v0.17.0) (2026-10-11)


### Features

* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([1df26ad](https://github.com/Sumit1993/rig/commit/1df26ad9245f9bb7252ad1f7c7c7151e5818d17d))
* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([87fd91e](https://github.com/Sumit1993/rig/commit/87fd91e8de2d0c1f28f63c2619582c2b2df6a4d5))
* **coderabbit-routine:** the summon marker carries slot_opens_at, and the digest decides the budget slot ([#182](https://github.com/Sumit1993/rig/issues/182)) ([1df26ad](https://github.com/Sumit1993/rig/commit/1df26ad9245f9bb7252ad1f7c7c7151e5818d17d))
* **codex-judge:** Codex usage limits are checked before a judgment and shown at session start ([d30e963](https://github.com/Sumit1993/rig/commit/d30e96380fce3ed4169a8351337a3dd561b750a4))
* seats instead of fixed models, and rig installs per harness ([c057429](https://github.com/Sumit1993/rig/commit/c05742946fde9ed84b15ee4dba73e277d42f664e))
* seats instead of fixed models, and rig installs per harness ([e631830](https://github.com/Sumit1993/rig/commit/e6318301f285e5423c81b6b9a61cbbbca18926d0))
* seats instead of fixed models, and rig installs per harness ([#183](https://github.com/Sumit1993/rig/issues/183)) ([c057429](https://github.com/Sumit1993/rig/commit/c05742946fde9ed84b15ee4dba73e277d42f664e))


### Bug Fixes

* **coderabbit-routine:** a closed PR's routine summon still holds the slot ([7b28b4e](https://github.com/Sumit1993/rig/commit/7b28b4e8a66fea3f0fe8c9eb973dc3d5a055acb1))
* **statusline:** the status line no longer blanks on renders whose trace row is unchanged ([#184](https://github.com/Sumit1993/rig/issues/184)) ([6394054](https://github.com/Sumit1993/rig/commit/6394054419340e3f700fdf69de30e5e5ce5237cb))


### Documentation

* stacked PRs wait for MERGED; agy lanes run one suite at a time and e2e Verify names every suite ([18a1e6f](https://github.com/Sumit1993/rig/commit/18a1e6f53789829a58cd1dd96ad34f3de6a941ed))

## [0.16.0](https://github.com/Sumit1993/rig/compare/rig-v0.15.0...rig-v0.16.0) (2026-10-10)


### Features

* **codex-desktop:** start Codex desktop threads with no click and queue work to them ([#179](https://github.com/Sumit1993/rig/issues/179)) ([23eb103](https://github.com/Sumit1993/rig/commit/23eb10362b95f5b76488ac0be78d9d14b62d730b))
* **codex-desktop:** threads can ask the dispatching Claude session; rig installs on the Windows side ([#180](https://github.com/Sumit1993/rig/issues/180)) ([8351bff](https://github.com/Sumit1993/rig/commit/8351bffe2da509db69f01866732928a45bb6070c))
* **r2-sync:** back up Codex and Windows-side transcripts; resumed sessions no longer fail the run ([#178](https://github.com/Sumit1993/rig/issues/178)) ([13a271e](https://github.com/Sumit1993/rig/commit/13a271ed1c55a9336eee5372f8cfeafc769433aa))

## [0.15.0](https://github.com/Sumit1993/rig/compare/rig-v0.14.0...rig-v0.15.0) (2026-10-08)


### Features

* **coderabbit-routine:** Slack summary reads as sections, one PR per line with its title ([258474f](https://github.com/Sumit1993/rig/commit/258474f5b1c6fc319f89b2ac22c1e91be7d44914))
* **coderabbit-routine:** Slack summary reads as sections, one PR per line with its title ([35bf007](https://github.com/Sumit1993/rig/commit/35bf007a25550a4673f1ab0968c599119712a2f3))
* **codex:** adversarial judge and Windows desktop handoff ([#175](https://github.com/Sumit1993/rig/issues/175)) ([d0d4218](https://github.com/Sumit1993/rig/commit/d0d4218947bfdafdf786ddfa99445d0bcc51c26f))
* **farm-out:** agy lanes run the agy way and cost no Claude tokens while they work ([#168](https://github.com/Sumit1993/rig/issues/168)) ([9968bd5](https://github.com/Sumit1993/rig/commit/9968bd5f2be5e68023b6b8207794d56949399524))


### Bug Fixes

* **coderabbit-routine:** docs-only PRs rank last instead of never, so prismalens.io gets reviewed ([#159](https://github.com/Sumit1993/rig/issues/159)) ([#173](https://github.com/Sumit1993/rig/issues/173)) ([3abcbb0](https://github.com/Sumit1993/rig/commit/3abcbb05f2a6d9aaef8e5288e6697cb8dbbdaadd))

## [0.14.0](https://github.com/Sumit1993/rig/compare/rig-v0.13.0...rig-v0.14.0) (2026-10-06)


### Features

* **coderabbit-routine:** every run posts its summary to Slack, not only failures ([585b399](https://github.com/Sumit1993/rig/commit/585b399d281c1696e5c01dbd3bdf8b070c510532))
* **coderabbit-routine:** every run posts its summary to Slack; one bad PR no longer drops its repo ([463585c](https://github.com/Sumit1993/rig/commit/463585c19a46477d77b081a68e2b2fa941bde58d))
* **coderabbit-routine:** every run posts its summary to Slack; one bad PR no longer drops its repo ([#166](https://github.com/Sumit1993/rig/issues/166)) ([463585c](https://github.com/Sumit1993/rig/commit/463585c19a46477d77b081a68e2b2fa941bde58d))
* **coderabbit-routine:** no 20-minute head-age wait; draft state is the hold ([e9a6424](https://github.com/Sumit1993/rig/commit/e9a642413d917cf5c87f7bba875b915923fedb41))
* **coderabbit-routine:** one bad PR no longer drops its repo; failures alert Slack ([9f8392c](https://github.com/Sumit1993/rig/commit/9f8392c95aae2927b20cbc997d3558299af5a9e9))


### Bug Fixes

* **coderabbit-routine:** a malformed PR or digest degrades to an error line; a failed Slack post still prints the summary ([3446a30](https://github.com/Sumit1993/rig/commit/3446a3029b1399d64e1b6bbff4899ec24d8a1065))
* **coderabbit-routine:** pagination keeps the repos/ path the cloud proxy accepts ([#162](https://github.com/Sumit1993/rig/issues/162)) ([fdfead8](https://github.com/Sumit1993/rig/commit/fdfead81f9e1eddd1c4da1368504b84ea64e7087))
* **farm-out:** agy lanes per item, foreground suites, timeout is not success; merge commits everywhere ([b5f98ef](https://github.com/Sumit1993/rig/commit/b5f98efd660f9c819bbe62d482677a4c2fd6788a))
* **hooks:** ANSI-C decoder keeps the backslash on escapes bash keeps; watchdog grep error is not success; cite agy and release-please claims ([4c8753d](https://github.com/Sumit1993/rig/commit/4c8753d7a3ed778571ef74e979b7f1776da8ec15))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([2572c0f](https://github.com/Sumit1993/rig/commit/2572c0f8deb5cbc708b65ca30b366d6e68b31b44))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([f617ff4](https://github.com/Sumit1993/rig/commit/f617ff41c1b0b491e1dfff5b57d82822fe14f833))
* **hooks:** stamp gate reads $'...' bodies; pr-created stops flagging cited titles and stacked PRs ([#165](https://github.com/Sumit1993/rig/issues/165)) ([2572c0f](https://github.com/Sumit1993/rig/commit/2572c0f8deb5cbc708b65ca30b366d6e68b31b44))
* **pr-babysit:** drop the date marker the doc lint rejects ([7f66e6d](https://github.com/Sumit1993/rig/commit/7f66e6d37ddf1685a54db4f4e9b42bb8b221ed37))
* **rig:** review debt is per repo, the watchdog signature is written down, no bare stash in a lane, summon gate keys on the handle ([#161](https://github.com/Sumit1993/rig/issues/161)) ([d460e3e](https://github.com/Sumit1993/rig/commit/d460e3e1bcadfbc2773e85235719bf86870db621)), closes [#160](https://github.com/Sumit1993/rig/issues/160)


### Documentation

* **pr-babysit:** a classic merge passes the PR title as its subject, so the merge commit is conventional too ([f99d5a7](https://github.com/Sumit1993/rig/commit/f99d5a7885a06bb4937693b5ad4d016692774d29))


### Miscellaneous Chores

* **rig:** drop the ai-context write nudge; SendMessage ban covers only agy lanes ([c154d7c](https://github.com/Sumit1993/rig/commit/c154d7c723590ab388c9a218a781977d4a267a18))

## [0.13.0](https://github.com/Sumit1993/rig/compare/rig-v0.12.0...rig-v0.13.0) (2026-09-30)


### Features

* **rig:** effort per agent, named section citations, and five doctrine gaps from the issue sweep ([#156](https://github.com/Sumit1993/rig/issues/156)) ([1fa8fe1](https://github.com/Sumit1993/rig/commit/1fa8fe10d2e9ffcd79c7db0f725d0cfdd7c1e84c))
* **rig:** load less, say it once: rightsized for Claude 5.5-generation models ([#158](https://github.com/Sumit1993/rig/issues/158)) ([fa08c98](https://github.com/Sumit1993/rig/commit/fa08c98574e42efa3b6f4c5f0de983455a43ccb7))


### Bug Fixes

* **coderabbit-routine:** the model skips re-reviews of fixes CodeRabbit already confirmed in-thread ([#154](https://github.com/Sumit1993/rig/issues/154)) ([7a14cf4](https://github.com/Sumit1993/rig/commit/7a14cf4441579605ee4ce12a3327c63570d16dea)), closes [#153](https://github.com/Sumit1993/rig/issues/153)

## [0.12.0](https://github.com/Sumit1993/rig/compare/rig-v0.11.0...rig-v0.12.0) (2026-09-25)


### Features

* reviews run async through the hourly queue; review debt first; agy takes side work and the organizer seat goes ([#152](https://github.com/Sumit1993/rig/issues/152)) ([8041a9e](https://github.com/Sumit1993/rig/commit/8041a9e993d53f335e1d00e8ab69d75cafdfeda2))


### Continuous Integration

* bump actions/checkout from 4 to 7 ([#148](https://github.com/Sumit1993/rig/issues/148)) ([c21fdf9](https://github.com/Sumit1993/rig/commit/c21fdf9986ba99443657364ce0d60044132d4be0))

## [0.11.0](https://github.com/Sumit1993/rig/compare/rig-v0.10.0...rig-v0.11.0) (2026-09-24)


### ⚠ BREAKING CHANGES

* **rig:** installs need the marketplace re-added as Sumit1993/rig and rig@rig enabled in place of rig@agent-rig.
* **rig:** the kit: skill prefix is now rig:, and kit@claude-kit is now rig@agent-rig.

### Features

* **rig:** DuckDB queries replace the miners; agy-quota live; Codex CLI as third harness ([#140](https://github.com/Sumit1993/rig/issues/140)) ([716a010](https://github.com/Sumit1993/rig/commit/716a0101aae51c229bba619e16c0c1ae4955a0e4))
* **rig:** rename claude-kit to agent-rig and the kit plugin to rig ([#138](https://github.com/Sumit1993/rig/issues/138)) ([cf7aabe](https://github.com/Sumit1993/rig/commit/cf7aabe71ad0e4c17f18d7848476bd578ff1bfa6))
* **rig:** the record split: issues hold decisions, ai-context holds the run; six hooks and record hygiene checks ([#142](https://github.com/Sumit1993/rig/issues/142)) ([6e8c483](https://github.com/Sumit1993/rig/commit/6e8c483b30b775a8c08a06a506795599dcc08a96))


### Bug Fixes

* **rig:** hook gates read the posted body; hooks.json keys; review-lane docs from gh-workflows [#173](https://github.com/Sumit1993/rig/issues/173) ([#137](https://github.com/Sumit1993/rig/issues/137)) ([f732ce9](https://github.com/Sumit1993/rig/commit/f732ce909de05180b602b651dde5c456acd95392)), closes [#136](https://github.com/Sumit1993/rig/issues/136)
* **rig:** pause marker survives replies; verdicts are prefixes; fable-planner reads the record first ([#144](https://github.com/Sumit1993/rig/issues/144)) ([fe212da](https://github.com/Sumit1993/rig/commit/fe212da17e94abeab90c87377babf02c58cdfa19))


### Documentation

* **claude-review-lane:** admission modes and the two admission labels (gh-workflows[#194](https://github.com/Sumit1993/rig/issues/194)) ([#147](https://github.com/Sumit1993/rig/issues/147)) ([125f64a](https://github.com/Sumit1993/rig/commit/125f64a0b6349baccc68b1cdef41c83d883a3e01))


### Continuous Integration

* add Dependabot for github-actions, with an auto-merge caller ([#146](https://github.com/Sumit1993/rig/issues/146)) ([67f7ae3](https://github.com/Sumit1993/rig/commit/67f7ae328090d0386b3a50b700a751fc0afd3ec9))

## [0.10.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.9.0...kit-v0.10.0) (2026-09-13)


### Features

* **kit:** [#128](https://github.com/Sumit1993/claude-kit/issues/128) adopt Claude Code internals: /autofix-pr first, limit log, resume cost line ([#129](https://github.com/Sumit1993/claude-kit/issues/129)) ([35bbc7e](https://github.com/Sumit1993/claude-kit/commit/35bbc7ee035676785591e46736967a863e7b576a))
* **kit:** triage skill, six skill renames, and the rest of the [#123](https://github.com/Sumit1993/claude-kit/issues/123) rulings ([#132](https://github.com/Sumit1993/claude-kit/issues/132)) ([f1367c1](https://github.com/Sumit1993/claude-kit/commit/f1367c1fee75935e2e69976f7816772dee5b209a))

## [0.9.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.8.0...kit-v0.9.0) (2026-09-10)


### Features

* **direction:** the skill reads GitHub itself, the script is gone ([#100](https://github.com/Sumit1993/claude-kit/issues/100)) ([#122](https://github.com/Sumit1993/claude-kit/issues/122)) ([3f28806](https://github.com/Sumit1993/claude-kit/commit/3f28806b23b0e2ee6de562c159e840caed2b28d7))
* **kit:** [#123](https://github.com/Sumit1993/claude-kit/issues/123) climb: scratch-path gate, stall refusal, two nudges, length caps, doctrine ([#123](https://github.com/Sumit1993/claude-kit/issues/123)) ([#127](https://github.com/Sumit1993/claude-kit/issues/127)) ([556471c](https://github.com/Sumit1993/claude-kit/commit/556471cbe82a099d88c660c2796aa4db0bf6fd5d))
* **statusline:** 5h and 7d account percent from stdin, traced to metrics/usage.jsonl ([#124](https://github.com/Sumit1993/claude-kit/issues/124)) ([#126](https://github.com/Sumit1993/claude-kit/issues/126)) ([d0cc721](https://github.com/Sumit1993/claude-kit/commit/d0cc7217816c953d3f0f4fd813704926e5bf80b2))


### Bug Fixes

* **agy-delegate:** a quota wall stops agy, not the task, and the spec comes from the planner ([#118](https://github.com/Sumit1993/claude-kit/issues/118)) ([0ded1a1](https://github.com/Sumit1993/claude-kit/commit/0ded1a1432eabb2daafcc2e479e15860b91b93a1))
* **claude-review-lane:** delete a false cancellation diagnostic, and write down the round-scheduling model ([#111](https://github.com/Sumit1993/claude-kit/issues/111)) ([d7aff96](https://github.com/Sumit1993/claude-kit/commit/d7aff96288b0bb1eddf5d33377a68824d4eb42ef))
* **claude-review-lane:** six missing verdicts, the new draft contract, and pause grammar ([#113](https://github.com/Sumit1993/claude-kit/issues/113)) ([16262e2](https://github.com/Sumit1993/claude-kit/commit/16262e2add792b833c110ef8c490da80c4d7fea5))
* **coderabbit-lane:** the star count does not decide whether auto_review fires ([#114](https://github.com/Sumit1993/claude-kit/issues/114)) ([d9e96f3](https://github.com/Sumit1993/claude-kit/commit/d9e96f3592fc00ab46bffe54baabd87a22448312))
* **sync-raw-to-r2:** skip live transcripts and keep going past a failing source ([#124](https://github.com/Sumit1993/claude-kit/issues/124)) ([#125](https://github.com/Sumit1993/claude-kit/issues/125)) ([33b0fbe](https://github.com/Sumit1993/claude-kit/commit/33b0fbe83db435761a57b6651ca1247356e98dee))

## [0.8.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.7.0...kit-v0.8.0) (2026-09-06)


### Features

* **direction:** one command for where the estate stands and what is next ([#104](https://github.com/Sumit1993/claude-kit/issues/104)) ([f750924](https://github.com/Sumit1993/claude-kit/commit/f750924ba53f6be072bec32c383b3f69c7a7e4fa))
* **scripts:** sync raw run records to R2, query them with DuckDB ([#93](https://github.com/Sumit1993/claude-kit/issues/93)) ([a69ed18](https://github.com/Sumit1993/claude-kit/commit/a69ed18eb097a433ae9fc865467e7d44cb2d4a0c))


### Bug Fixes

* **pr-watch:** classify on CodeRabbit's verdict line, not its boilerplate footer ([#102](https://github.com/Sumit1993/claude-kit/issues/102)) ([1177c24](https://github.com/Sumit1993/claude-kit/commit/1177c244c80b8c17a6131ea17f0922bb1f194ba1)), closes [#101](https://github.com/Sumit1993/claude-kit/issues/101)


### Documentation

* **AGENTS:** Gemini 3.8 Flash Intel 7 to 8 in the model table ([#98](https://github.com/Sumit1993/claude-kit/issues/98)) ([e2ce29b](https://github.com/Sumit1993/claude-kit/commit/e2ce29bd373aaef544d5a16c9e9760edf70cbdd9)), closes [#62](https://github.com/Sumit1993/claude-kit/issues/62)
* **AGENTS:** state what the organizer seat may do, and cap its reports ([#103](https://github.com/Sumit1993/claude-kit/issues/103)) ([49769a7](https://github.com/Sumit1993/claude-kit/commit/49769a7f4ae0067c2cb9208875fba3154722fd11)), closes [#94](https://github.com/Sumit1993/claude-kit/issues/94) [#95](https://github.com/Sumit1993/claude-kit/issues/95) [#97](https://github.com/Sumit1993/claude-kit/issues/97)
* list the direction skill, and remove the root AGENTS.md that was ruled against ([#106](https://github.com/Sumit1993/claude-kit/issues/106)) ([e6bae6d](https://github.com/Sumit1993/claude-kit/commit/e6bae6d3338fc832e7a3f49d848d300320f57989))

## [0.7.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.6.0...kit-v0.7.0) (2026-09-06)


### Features

* **agy-delegate:** record model and launch metadata in sidecar ([#65](https://github.com/Sumit1993/claude-kit/issues/65)) ([ece63dc](https://github.com/Sumit1993/claude-kit/commit/ece63dc3ee5b9b04cd33a273495d56e6395cb981))
* **scripts:** add check.sh wrapper and rehome audit scripts ([#68](https://github.com/Sumit1993/claude-kit/issues/68)) ([0cce229](https://github.com/Sumit1993/claude-kit/commit/0cce22925abc73612d5bd88414dc1111b74a4ff4))


### Bug Fixes

* **coderabbit-lane:** match doctrine to the Free plan we are actually on ([#76](https://github.com/Sumit1993/claude-kit/issues/76)) ([94655ba](https://github.com/Sumit1993/claude-kit/commit/94655ba88419c9f10ce9b6996e4fac3835d8f7b4)), closes [#73](https://github.com/Sumit1993/claude-kit/issues/73)
* **hooks:** allow quoted heredoc prose in no-broad-agy-kill ([#69](https://github.com/Sumit1993/claude-kit/issues/69)) ([ca64a69](https://github.com/Sumit1993/claude-kit/commit/ca64a699aca0e2388b176a79c2947f98aa526a44))
* **hooks:** close no-haiku gap and scope rule to deliberate choice ([#85](https://github.com/Sumit1993/claude-kit/issues/85)) ([80531f6](https://github.com/Sumit1993/claude-kit/commit/80531f6ce5e9c9e246942b236eb90cf3730818f6)), closes [#77](https://github.com/Sumit1993/claude-kit/issues/77)
* **kit:** five doctrine-drift defects the consistency audit found ([#64](https://github.com/Sumit1993/claude-kit/issues/64)) ([21e1751](https://github.com/Sumit1993/claude-kit/commit/21e1751b5357b48de8c04cef084712cdb48e52c0))
* **pr-watch:** print delta before absolute in retry and rate-limit events ([#84](https://github.com/Sumit1993/claude-kit/issues/84)) ([4baca94](https://github.com/Sumit1993/claude-kit/commit/4baca9420beef74e945bff2bdc65c3fba69150c2))
* **pr-watch:** settle the ALREADY REVIEWED body before emitting it ([#83](https://github.com/Sumit1993/claude-kit/issues/83)) ([dce40b2](https://github.com/Sumit1993/claude-kit/commit/dce40b2052772ff39f4f1e920e0178742c07f591))


### Documentation

* **unattended-run:** clarify absent operator output and grant todos ([#66](https://github.com/Sumit1993/claude-kit/issues/66)) ([1b72210](https://github.com/Sumit1993/claude-kit/commit/1b722103435dea4e719bb8b169f16ff67b6a38ce))


### Tests

* **hooks:** cover the three entries nobody exercised ([#78](https://github.com/Sumit1993/claude-kit/issues/78)) ([91ffca1](https://github.com/Sumit1993/claude-kit/commit/91ffca1b8dbe750595bd121fdc20021d6458c41d))


### Miscellaneous Chores

* **kit:** Fable 5.1 and Gemini 3.8 Flash are the current models ([#63](https://github.com/Sumit1993/claude-kit/issues/63)) ([1fec128](https://github.com/Sumit1993/claude-kit/commit/1fec128929eb275453bcb5a05e93c647d8536092))

## [0.6.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.5.3...kit-v0.6.0) (2026-09-04)


### Features

* **dotfiles:** deny WebFetch at user scope; context-mode owns fetching ([#59](https://github.com/Sumit1993/claude-kit/issues/59)) ([edc433c](https://github.com/Sumit1993/claude-kit/commit/edc433c5a80d2ac100e6c7745126cdedad612708))


### Documentation

* **AGENTS:** cut to routing and rules, add the issues-are-the-record doctrine ([#38](https://github.com/Sumit1993/claude-kit/issues/38)) ([ce77e27](https://github.com/Sumit1993/claude-kit/commit/ce77e279e0e4b55d6659e54747871b6f5c710e83))
* **agy-delegate:** rules only, stories move to docs/incidents.md ([#39](https://github.com/Sumit1993/claude-kit/issues/39)) ([6e56455](https://github.com/Sumit1993/claude-kit/commit/6e564550ae115c6e5ca9de8bdc079f921983b6fb))
* **anti-stall:** rules only, two stories move to docs/incidents.md ([#40](https://github.com/Sumit1993/claude-kit/issues/40)) ([fec59c7](https://github.com/Sumit1993/claude-kit/commit/fec59c7acb6285b11e301f8aa2b817e949873339))
* **claude-review-lane:** rules only, five stories move to docs/incidents.md ([#42](https://github.com/Sumit1993/claude-kit/issues/42)) ([da3a6f7](https://github.com/Sumit1993/claude-kit/commit/da3a6f7f929b14db7dbf002de82d5fa129727e92))
* **coderabbit-lane:** rules only, six stories move to docs/incidents.md ([#43](https://github.com/Sumit1993/claude-kit/issues/43)) ([4f6f5cd](https://github.com/Sumit1993/claude-kit/commit/4f6f5cdcd3a75782f3143190a8ec175c13c237e8))
* **docs-governance:** tighten prose, keep every rule ([#44](https://github.com/Sumit1993/claude-kit/issues/44)) ([d4b8cec](https://github.com/Sumit1993/claude-kit/commit/d4b8cec41182a3d267a6e598e11c9de825fe64b8))
* **pr-watch:** rules only, three stories move to docs/incidents.md ([#41](https://github.com/Sumit1993/claude-kit/issues/41)) ([aadec1e](https://github.com/Sumit1993/claude-kit/commit/aadec1ef5e62ae0ada78fd8da2e4b5f9d7260360))
* **README:** one line per piece, sections lose their repetition ([#46](https://github.com/Sumit1993/claude-kit/issues/46)) ([5bd0a73](https://github.com/Sumit1993/claude-kit/commit/5bd0a730c1588ddcb54f903aebd0f6e4ce939b52))
* **unattended-run:** rules only, eleven stories move to docs/incidents.md ([#45](https://github.com/Sumit1993/claude-kit/issues/45)) ([5365fe5](https://github.com/Sumit1993/claude-kit/commit/5365fe5e4852e6b97a9654ab7b7b3eebe63a156f))

## [0.5.3](https://github.com/Sumit1993/claude-kit/compare/kit-v0.5.2...kit-v0.5.3) (2026-09-01)


### Bug Fixes

* **claude-review-lane:** a push never verifies, and the verdict has three states ([#34](https://github.com/Sumit1993/claude-kit/issues/34)) ([03a949f](https://github.com/Sumit1993/claude-kit/commit/03a949f089b4fe14deea7475d15cdc7311519bc1))

## [0.5.2](https://github.com/Sumit1993/claude-kit/compare/kit-v0.5.1...kit-v0.5.2) (2026-09-01)


### Bug Fixes

* **coderabbit-lane:** admission is a judgement call, and the counter is per developer ([#32](https://github.com/Sumit1993/claude-kit/issues/32)) ([e056e0e](https://github.com/Sumit1993/claude-kit/commit/e056e0e217fd522a5a3d367a501b1fc2129f9410))

## [0.5.1](https://github.com/Sumit1993/claude-kit/compare/kit-v0.5.0...kit-v0.5.1) (2026-09-01)


### Bug Fixes

* **kit:** misses reported by other sessions ([#28](https://github.com/Sumit1993/claude-kit/issues/28)) ([a7e1f25](https://github.com/Sumit1993/claude-kit/commit/a7e1f25d9dba95f4cf2e4e42fd8d879bbdff069d))

## [0.5.0](https://github.com/Sumit1993/claude-kit/compare/kit-v0.4.0...kit-v0.5.0) (2026-09-01)


### Features

* **dotfiles:** comment-budget rule — constraints inline, stories in docs ([0be4cf4](https://github.com/Sumit1993/claude-kit/commit/0be4cf493a5703d1047d6055cf71b13c75ffc73b))
* **kit:** add the nightly-run skill, drop the fixed lane cap, retrigger agy-delegate on task shape ([#12](https://github.com/Sumit1993/claude-kit/issues/12)) ([6d1d667](https://github.com/Sumit1993/claude-kit/commit/6d1d667a65cdca1d455d079e1cce702525f96169))
* **kit:** add tweet skill — draft session-work tweets for X ([8d4b3c7](https://github.com/Sumit1993/claude-kit/commit/8d4b3c7b5178c1264ed2332886cd0bb2af417e13))
* **kit:** code-over-prompt enforcement layer — registry, gates, pointer routing ([b37398b](https://github.com/Sumit1993/claude-kit/commit/b37398b163fba470c5ee9dcc0333a88a640910b5))
* **kit:** code-over-prompt enforcement layer — registry, gates, pointer routing ([94ac651](https://github.com/Sumit1993/claude-kit/commit/94ac651adadbba6efd415daa0f78d8b61e6f08a6))
* **kit:** docs-governance skill + release gate; consolidate Opus 4.8 to Opus 5 ([0a249d7](https://github.com/Sumit1993/claude-kit/commit/0a249d7e5104b1a9ec3b8fed7fdd96c6dfc3a84d))
* **kit:** publish CLI review evidence when a PR is raised ([#10](https://github.com/Sumit1993/claude-kit/issues/10)) ([cf83e60](https://github.com/Sumit1993/claude-kit/commit/cf83e60be4debf1199ac275a35728e0220d379c1))
* **kit:** queue-era pr-watch — session-scoped watch, claude-lane events, registry lane fields ([b55cf9d](https://github.com/Sumit1993/claude-kit/commit/b55cf9dce73cd49715d941c5202ffce6243a4cf9))
* **kit:** reap watcher processes at session boundaries ([5511dd6](https://github.com/Sumit1993/claude-kit/commit/5511dd632bf06a36255c7d05e87860be7fbf5376))
* **kit:** resolve-verified helper — batch-resolve reviewer-verdicted threads ([#403](https://github.com/Sumit1993/claude-kit/issues/403) design item 3) ([acef1b6](https://github.com/Sumit1993/claude-kit/commit/acef1b6c147d02a55c6c86ffdd2bbb3360453a5d))
* **kit:** tweet skill pulls live voice + dedup context from n8n X Context Provider ([20d64fc](https://github.com/Sumit1993/claude-kit/commit/20d64fcfd7b7362d07ad3e33b88cc95f1978e89b))
* **pr-watch:** detect CodeRabbit auto-pause, do not resume it ([#23](https://github.com/Sumit1993/claude-kit/issues/23)) ([bc452fe](https://github.com/Sumit1993/claude-kit/commit/bc452fe3dcb6d768d13b0346e2d39e208687854d))
* **pr-watch:** probe for CodeRabbit before watching for its reviews ([#1](https://github.com/Sumit1993/claude-kit/issues/1)) ([56b861e](https://github.com/Sumit1993/claude-kit/commit/56b861e8916b71126a590d89f78fe6ea7d5edfbc))
* **scripts:** publish CLI review evidence for the merge gate ([#6](https://github.com/Sumit1993/claude-kit/issues/6)) ([2df4ddb](https://github.com/Sumit1993/claude-kit/commit/2df4ddb302c68d822e2632281af66cd3af13fe25))


### Bug Fixes

* **cr-evidence:** refuse to vouch for a SHA with no completed CLI review ([#8](https://github.com/Sumit1993/claude-kit/issues/8)) ([2ff61b5](https://github.com/Sumit1993/claude-kit/commit/2ff61b59bf3f65933d3331f07070d072e2bee626))
* **install:** jq merge scoping — bind slurped inputs before piping ([01ac767](https://github.com/Sumit1993/claude-kit/commit/01ac76791b0bca2f0f65d20583365e3a1d399484))
* **kit:** CodeRabbit resolution = verified re-review, never blanket resolve for fixed threads ([284c9f0](https://github.com/Sumit1993/claude-kit/commit/284c9f0a7fda12565e595fc8cc81d0fca0301d9d))
* **kit:** repair agy kill/wait mechanics against agy 1.1.22, close pr-watch gaps ([#25](https://github.com/Sumit1993/claude-kit/issues/25)) ([4d2db22](https://github.com/Sumit1993/claude-kit/commit/4d2db221c50843f5233c0b69b4b357889e5ebef7))
* **kit:** repair the rate-limit wait parser, name the 60-minute floor ([#26](https://github.com/Sumit1993/claude-kit/issues/26)) ([86e9240](https://github.com/Sumit1993/claude-kit/commit/86e92402773fd2c2622b25b983de511ee6ad3990))
* **kit:** resolve push target from the command, not session cwd; guard gh api list responses ([#3](https://github.com/Sumit1993/claude-kit/issues/3)) ([048f11e](https://github.com/Sumit1993/claude-kit/commit/048f11e4ace913e9cc53e562600e79e543d143d1))
* **kit:** session-scoped watcher reap, docs-only gate exemption, narrower denies ([845a007](https://github.com/Sumit1993/claude-kit/commit/845a0079829dc9a3a51de8145bff581626803963))
* **pr-watch:** empty-array expansion kept watch/cascade loops alive after all PRs closed ([5a2e707](https://github.com/Sumit1993/claude-kit/commit/5a2e707528b7899260594ce936238ce93b8a8d68))
* **pr-watch:** match the liveness marker by prefix, not the whole string ([bedbc45](https://github.com/Sumit1993/claude-kit/commit/bedbc458ab4d8346c3121450537b4245bcc3a85a))
* **pr-watch:** stop word-splitting CI check names into bogus events ([ab9fcfa](https://github.com/Sumit1993/claude-kit/commit/ab9fcfa0164d206d48a88058580d2a5f5ba6cdab))
* **registry:** correct prismalens code_globs to match .coderabbit.yaml ([#5](https://github.com/Sumit1993/claude-kit/issues/5)) ([13d84f5](https://github.com/Sumit1993/claude-kit/commit/13d84f50365d4970104508c2ecb61d3d841791a4))
* watch-coderabbit reported the inverse of what happened, plus two doctrine corrections ([#24](https://github.com/Sumit1993/claude-kit/issues/24)) ([1dbf7a4](https://github.com/Sumit1993/claude-kit/commit/1dbf7a49aeab9a0f8065589c334df42e07b2fec3))


### Documentation

* **docs-governance:** add the illustration standard ([3db8276](https://github.com/Sumit1993/claude-kit/commit/3db827627de119569123802876eb6488190841bc))
* **docs-governance:** add the illustration standard as governance rule ([1e65398](https://github.com/Sumit1993/claude-kit/commit/1e65398309fd15f5da3b076be34b3a9db4e06ee8))
* document the four review-lane controls from gh-workflows[#7](https://github.com/Sumit1993/claude-kit/issues/7) ([a7adac5](https://github.com/Sumit1993/claude-kit/commit/a7adac57c0542c435d58638fa587a81e7e9f3213))
* **kit:** add the missing cron section to unattended-run, rewrite it plainly ([#22](https://github.com/Sumit1993/claude-kit/issues/22)) ([870b1af](https://github.com/Sumit1993/claude-kit/commit/870b1afaa2e7d140f71cbb301efab2075f2df268))
* **kit:** agy default executor is Gemini 3.7 Flash (released 2026-08-13); 3.6 stays as fallback ([bd791d5](https://github.com/Sumit1993/claude-kit/commit/bd791d595cf95e07e4b33a5f53999c49893c4c94))
* **kit:** correct worktree cleanup rules, pin worktree.baseRef to head ([#19](https://github.com/Sumit1993/claude-kit/issues/19)) ([bf162df](https://github.com/Sumit1993/claude-kit/commit/bf162df33275a6512e172a6db6edf8f4ce86b11c))
* **kit:** name the CodeRabbit label-skip symptom; disambiguate fixer summon vs in-thread replies ([44b1261](https://github.com/Sumit1993/claude-kit/commit/44b126117f44da0520cba9eda18292da072d2f3a))
* **kit:** rename CodeRabbit admission label to coderabbit_review ([0b7b588](https://github.com/Sumit1993/claude-kit/commit/0b7b588b52f70e2d6318678dc54542acfdeb8dd3))
* **kit:** review-process topology — canon serves reusable workflows, copy-sync retired ([e4f554f](https://github.com/Sumit1993/claude-kit/commit/e4f554f3f1fb187fb238a5b7a8610a197a38edb5))
* **kit:** reviewer resolves verified threads, delete local resolver ([#18](https://github.com/Sumit1993/claude-kit/issues/18)) ([927d6eb](https://github.com/Sumit1993/claude-kit/commit/927d6eb8f99fae9bb5d4a728dbcfe541b6a5fcb4))
* **kit:** the review lane's model default and per-run override ([31352a1](https://github.com/Sumit1993/claude-kit/commit/31352a16f6d0041b4d0c1ec6775b733ad11d3edc))
* name the default reviewer, and point worktrees at Claude Code's own ([#15](https://github.com/Sumit1993/claude-kit/issues/15)) ([1b35ccc](https://github.com/Sumit1993/claude-kit/commit/1b35ccc9cca04facab8506108502dd2a1adaebdf))
* PR review & resolution process — living doc for the three-repo review architecture ([e5da39a](https://github.com/Sumit1993/claude-kit/commit/e5da39aa48304335c497fbfc2965a2091a6b10ba))
* sync review-lane docs with today's three merges ([#13](https://github.com/Sumit1993/claude-kit/issues/13)) ([abf96d9](https://github.com/Sumit1993/claude-kit/commit/abf96d95dd06cccc9074c74a0ceda48c4119f33b))


### Code Refactoring

* **kit:** halve CLAUDE.md, split anti-stall into a skill, orchestrator becomes a role ([12bf61a](https://github.com/Sumit1993/claude-kit/commit/12bf61a9c3f1d11caa04c0e145d35cdc42b27323))


### Continuous Integration

* version and release with release-please, add a report-only unslop job ([#29](https://github.com/Sumit1993/claude-kit/issues/29)) ([2aaacd7](https://github.com/Sumit1993/claude-kit/commit/2aaacd7ce22862e1fdcac5a0b83113360316fe72))


### Miscellaneous Chores

* **dotfiles:** CLAUDE.md becomes an import stub over a versioned AGENTS.md ([#9](https://github.com/Sumit1993/claude-kit/issues/9)) ([5741bb0](https://github.com/Sumit1993/claude-kit/commit/5741bb05f1538452404b574c8b4fcb5962d4a365))
* **kit:** narrow the sicko grant, split coderabbit-lane, list tweet ([#17](https://github.com/Sumit1993/claude-kit/issues/17)) ([6a88f43](https://github.com/Sumit1993/claude-kit/commit/6a88f43fd35767b1d098365668254cf313fe07c6))
* **kit:** release 0.4.0, so the install can actually pick up the new hooks ([#27](https://github.com/Sumit1993/claude-kit/issues/27)) ([089911e](https://github.com/Sumit1993/claude-kit/commit/089911e670cc59ceeaa34f0111228333892ca00c))
* **kit:** retire the pre-push CodeRabbit gate ([#11](https://github.com/Sumit1993/claude-kit/issues/11)) ([14ffb31](https://github.com/Sumit1993/claude-kit/commit/14ffb31d362cb667fa9bb99cc6ef7b48ae785eb8))
* **kit:** subscribe to mattpocock/skills as a marketplace instead of file copies ([a0bf290](https://github.com/Sumit1993/claude-kit/commit/a0bf290fa1cee1c9069143c19137f27bfb7155e7))
* vendor four pstack skills, then unslop the repo they document ([#14](https://github.com/Sumit1993/claude-kit/issues/14)) ([9605c1e](https://github.com/Sumit1993/claude-kit/commit/9605c1e59ab8be4252a7b247fbb17efa50234984))
