# Frontier of Quantum Computing, Semiconductors and Next-Generation Computing/Communications (2026–2036)

Status date: December 2026. Tags used throughout: **[A]** = achieved/demonstrated; **[S]** = announced/scheduled by an organisation; **[F]** = forecast by analysts/experts; **[X]** = speculative; **[SLIP]** = documented roadmap slippage. Research note: the session's web-search budget ran out partway through and several fetches were rate-limited, so some sub-topics (satellite direct-to-device, neuromorphic, analog in-memory, DNA storage, superconducting logic, entanglement-distribution records, Chinese QKD) are thin. See the Gaps sections.

---

## 1. Quantum computing roadmaps and status (late 2026). When does verified useful advantage arrive, and when do fault-tolerant logical qubits reach the hundreds to thousands?

### Takeaway
As of December 2026 no one has a fault-tolerant quantum computer. The frontier is tens of logical qubits: Quantinuum Helios has 48 error-corrected logical qubits, QuEra's AIST system about 37, and IBM/ORNL/AMD cite 70 logical qubits but only 438 "hard" operations. These run shallow circuits. Google showed the first *verifiable* advantage on a physics task in October 2025, and IBM declared 2026 "a year of quantum advantage", but no practical-problem advantage was community-confirmed by end-2026. The big vendors converge on **2029** for the first fault-tolerant systems with ~100–200+ logical qubits: IBM Starling, Quantinuum Apollo, Pasqal >200 logical, Microsoft's stated date. Systems with 1,000–2,000+ logical qubits sit in **2033–2035+**: IBM Blue Jay moved to "2035 and beyond", and DARPA QBI's utility-scale test is set for 2033. Several dated milestones have already slipped.

### Cited Findings

**IBM (superconducting, qLDPC codes)**
- [S] June 2025 roadmap: **Starling**, the first large-scale fault-tolerant machine, due **2029** at Poughkeepsie, NY. Target is 100 million gates on 200 logical qubits, which IBM calls "20,000 times more powerful" than current machines. **Blue Jay** follows with 1 billion operations on 2,000 logical qubits. Intermediate steps: **Loon** (2025, tests qLDPC components), **Kookaburra** (2026, first module to store and process encoded information), **Cockatoo** (2027, entangles two Kookaburra modules via "L-couplers"). — [IBM Newsroom, 10 Jun 2025](https://newsroom.ibm.com/2025-06-10-IBM-Sets-the-Course-to-Build-Worlds-First-Large-Scale,-Fault-Tolerant-Quantum-Computer-at-New-IBM-Quantum-Data-Center); [IEEE Spectrum](https://spectrum.ieee.org/ibm-quantum-error-correction-starling)
- [A] QDC 2026 (November 2026): **Nighthawk r2** has 120 programmable qubits and 218 couplers. It runs up to 100,000 samples/s (25× Heron) and gives accurate observable estimates on circuits with >7,500 gates. Clients ran >34 billion circuits on it. IBM also ran a 1,000,000-round repetition-code experiment in a single circuit. — [PostQuantum analysis of QDC 2026](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/); [IBM QDC 2026 blog](https://www.ibm.com/quantum/blog/dev-tools-qdc-2026)
- [S] Updated roadmap (November 2026): **Nighthawk r3** targets 10,000 operations on 520 programmable qubits. In **2027** two Nighthawks are to be joined into a 1,040-qubit system via l-couplers. **Nighthawk r4** in **2028** targets 15,000 operations on 1,040 qubits. — [PostQuantum](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/)
- [SLIP] **Kookaburra**, the 2026 fault-tolerant module, is missing from IBM's QDC post, the Starling report, the 11 November release and the updated roadmap, and IBM has not explained why. The **2028 Starling proof-of-concept with magic-state injection** has also been dropped from the roadmap. **Blue Jay** was in the "2033+" column in April 2025. The development roadmap linked from QDC 2026 now lists *10 billion* operations on 2,000 qubits under **"2035 and beyond."** — [PostQuantum](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/)
- [A] Starling components:
  - An improved qLDPC code needs 5 connections per qubit instead of 6 and gives 20–100× lower logical error rates.
  - Planned junctions per module fall from ~5,000 to ~2,000.
  - Loon's median gate error is ~0.3%, with T1 ≈ 200 µs.
  - The Relay-BP decoder has reached Starling's specified performance, and a 2 nm real-time decoder ASIC is in development.
  - Two connected modules were cooled below 15 mK in August 2026.
  - L-coupler preprint (October 2026): mean state-transfer fidelity was **99.00%** against a 99.9% target, and mean cross-chip CZ fidelity **94.75%**. Starling needs >100 l-couplers per module at 0.1% error.
  - Source: [PostQuantum](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/)
- [A]/[F] Advantage: IBM called 2026 "a year of quantum advantage" on the strength of three July 2026 preprints (UChicago, Qedma, Algorithmiq). In November 2025 IBM had predicted advantage "confirmed by the wider community" by end-2026, and that prediction is **not yet met**. — [PostQuantum](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/). A third-party scorecard found "no community-accepted confirmation" as of 23 October 2026. — [Quantum Investor Notebook scorecard](https://www.quantuminvestornotebook.com/scorecards/ibm). An aggregator tracker of lower reliability reports that one July 2026 IBM advantage claim was reproduced classically. — [ContentLora tracker](https://contentlora.com/events/quantum-computing-tracker)
- [A]/[S] On 5 November 2026, IBM with ORNL and AMD cited **70 logical qubits and 438 "hard" operations**. The US DOE target is **100 logical qubits and 100,000 hard operations by late 2028**, roughly a 230× gap in operations. — [PostQuantum](https://postquantum.com/engineering-news/ibm-quantum-roadmap-kookaburra/)

**Google Quantum AI (superconducting, surface code)**
- [A] **Willow** has 105 qubits: 99.97% single-qubit, 99.88% entangling and 99.5% readout fidelity. Google showed below-threshold error correction on it in 2024. — [Google blog, 22 Oct 2025](https://blog.google/technology/research/quantum-hardware-verifiable-advantage/)
- [A] **Quantum Echoes (OTOC)**, October 2025, published in *Nature*: the "first-ever demonstration of verifiable quantum advantage", 13,000× faster than the best classical approach. It used about one trillion measurements. — [Google blog](https://blog.google/technology/research/quantum-echoes-willow-verifiable-quantum-advantage/); [Network World](https://www.networkworld.com/article/4077876/googles-quantum-chip-achieves-13000x-speed-advantage-over-supercomputers-2.html)
- [S] Google's six-milestone roadmap: M1 beyond-classical (2019, done), M2 QEC prototype (2023, done), M3 **long-lived logical qubit** (in progress). Google says reaching it needs "orders-of-magnitude" gains in performance and scale, with millions of components. — [Google blog](https://blog.google/technology/research/quantum-hardware-verifiable-advantage/)

**Quantinuum (trapped ions, QCCD)**
- [A] **Helios** launched November 2025 with 98 physical qubits. It delivers **48 error-corrected logical qubits**, about a 2:1 encoding, and a reported logical fidelity of **99.9995%**. — [HPCwire, 5 Nov 2025](https://www.hpcwire.com/2025/11/05/quantinuum-introduces-helios-quantum-system-as-roadmap-advances-toward-apollo/); [HPCwire off-the-wire](https://hpcwire.com/off-the-wire/quantinuum-reports-99-9995-logical-fidelity-on-helios-quantum-computer)
- [S] **Sol (2027)**: the first commercial 2D-grid trapped-ion machine, with hundreds of physical qubits and two-qubit error below 2×10⁻⁴. **Apollo (2029)**: universal, fully fault-tolerant, with thousands of physical and hundreds of logical qubits. In October 2026 the CTO said a new Helios QEC result "underpins our roadmap confidence of getting to full fault tolerance by 2029." — [HPCwire, 19 Oct 2026](https://hpcwire.com/2026/10/19/quantinuum-says-helios-results-strengthen-its-path-to-apollo); [Quantinuum blog](https://www.quantinuum.com/blog/quantinuum-overcomes-last-major-hurdle-to-deliver-scalable-universal-fault-tolerant-quantum-computers-by-2029)
- [F]/[SLIP risk] Quantinuum's 2024 press release was titled "...Fully Fault-Tolerant Quantum Computing **by 2030**." — [Quantinuum PR](https://quantinuum.com/press-releases/quantinuum-unveils-accelerated-roadmap-to-achieve-universal-fault-tolerant-quantum-computing-by-2030). A 2024 analysis warned that a Helios→Sol delay could push Apollo to 2030 or later. Earlier projections for Sol were higher (~100 logical qubits at ~10⁻⁵) than the later releases. — [Futurum](https://futurumgroup.com/insights/quantum-in-context-quantinuum-announces-5-year-roadmap-to-apollo/); [Computer Weekly: "Revised roadmap projects quantum advantage by 2029"](https://www.computerweekly.com/news/366611092/Revised-roadmap-projects-quantum-advantage-by-2029)

**Microsoft (topological / Majorana) and the controversy**
- [A, contested] **Majorana 1** (February 2025) met immediate skepticism. Critics said there was no public evidence the topological qubit protocol had been run. Caltech's Jason Alicea said the claim needed verification. Microsoft's 2018 Majorana claim was retracted. — [Fortune, 20 Feb 2025](https://fortune.com/2025/02/20/microsoft-quantum-computing-breakthrough-questioned-by-experts/); [Science News](https://www.sciencenews.org/article/microsoft-topological-quantum-majorana)
- [A] June 2026: Henry Legg (St Andrews) published a peer-reviewed *Nature* "Matters Arising" critique. He argues the **Topological Gap Protocol** data could be explained by non-topological effects such as quantum dots. Microsoft's reply in the same journal maintains its measurements support the claim. — [St Andrews news](https://news.st-andrews.ac.uk/archive/critique-published-by-nature-challenges-microsofts-quantum-computing-claims); [Scientific American](https://www.scientificamerican.com/article/top-quantum-computer-expert-claims-microsofts-topological-qubit-doesnt-hold-up/); [CIO](https://www.cio.com/article/4189626/researchers-cast-new-doubt-on-microsofts-quantum-computing-advance-3.html)
- [S] A successor, **Majorana 2**, reportedly claims a 1,000-fold reliability improvement, and Microsoft now says a scalable quantum computer is expected **by 2029**. — [Computerworld](https://www.computerworld.com/article/4189622/researchers-cast-new-doubt-on-microsofts-quantum-computing-advance-2.html)
- [S] Microsoft is hedging with neutral atoms. **"Magne"**, built with Atom Computing for Denmark's EIFO and the Novo Nordisk Foundation, has **50 logical qubits from ~1,200 physical qubits** and is due to be operational at the **start of 2027**. Its aim is "scientific advantage", not commercial. — [IEEE Spectrum, 23 Dec 2025](https://spectrum.ieee.org/neutral-atom-quantum-computing-2674366302)

**PsiQuantum (photonic, ~1M-qubit "utility-scale" sites)**
- [A] Funding: Series E raised >US$1 billion (September 2025). — [Semafor](https://www.semafor.com/article/09/10/2025/quantum-computing-startup-psiquantum-raises-record-1b). The **Omega** manufacturable photonic chipset was announced February 2025. — [The Quantum Insider](https://thequantuminsider.com/2025/02/26/psiquantum-announces-omega-a-manufacturable-photonic-quantum-computing-chipset/). Chips are made at GlobalFoundries in New York. — [Semafor, 13 Apr 2026](https://www.semafor.com/article/04/13/2026/psiquantum-co-founder-pete-shadbolt-says-us-quantum-opportunity-lies-in-supply-chain)
- [S]/[SLIP] **Brisbane (A$940m)** was targeted to be online by end-2027. — [Inc.](https://www.inc.com/chris-morris/this-company-just-raised-1-billion-to-deliver-a-quantum-computer-by-2027/91242178). The build was reported as running months late, and in May 2026 the site moved from Brisbane Airport to **Moreton Bay**. — [Startup Daily](https://www.startupdaily.net/topic/global-tech/psiquantums-brisbane-build-is-already-running-very-late/). A Test & Validation Lab opened at Griffith University in May 2026. — [HPCwire](https://www.hpcwire.com/off-the-wire/psiquantum-opens-test-validation-lab-at-griffith-university/)
- [S] **Chicago (Illinois Quantum & Microelectronics Park)**: ground was broken in 2025 for a facility designed for ~1 million qubits, with a second computer expected in **2028**. Chicago is described as "racing ahead" of Brisbane. — [InnovationAus](https://www.innovationaus.com/?p=64965); [Evertiq](https://evertiq.com/news/2025-10-01-psiquantum-breaks-ground-on-quantum-computing-project-in-chicago)

**IonQ (trapped ions; acquired Oxford Ionics)**
- [A] IonQ announced a record **99.99% two-qubit gate fidelity** in October 2025, beating Oxford Ionics' 99.97% from 2024. — [HPCwire](https://www.hpcwire.com/off-the-wire/ionq-demonstrates-99-99-two-qubit-gate-fidelity-using-electronic-qubit-control-tech/). IonQ agreed to acquire Oxford Ionics for US$1.075 billion. — [Entrepreneur](https://india.entrepreneur.com/news-and-trends/ionq-to-acquire-oxford-ionics-in-1075-billion-deal-to/492972)
- [S] Roadmap: 256-qubit systems demonstrated in 2026, >10,000 qubits the following year, and by **2030** **2,000,000 physical qubits and 40,000–80,000 logical qubits**. — [IonQ roadmap](https://ionq.com/roadmap); [IonQ blog](https://www.ionq.com/blog/ionqs-accelerated-roadmap-turning-quantum-ambition-into-reality). I found no confirmation that the 256-qubit 2026 system has been demonstrated.

**Neutral atoms (QuEra, Atom Computing, Pasqal)**
- [A] QuEra delivered an error-correction-ready machine to Japan's **AIST**: 260 physical qubits, ~37 logical qubits depending on implementation, with global customer availability planned in 2026. QuEra and Atom Computing expect **100,000 atoms in one vacuum chamber "within the next few years."** IBM's Jerry Chow estimates atom systems run 100–1,000× slower than superconducting ones. — [IEEE Spectrum](https://spectrum.ieee.org/neutral-atom-quantum-computing-2674366302)
- [A]/[S] Pasqal's 2026 SEC filings cite a demonstration of more than 1,000 physical qubits and an initial capability to operate logical-qubit building blocks. They target **>200 logical qubits by 2029**. — [Pasqal F-1, SEC](https://www.sec.gov/Archives/edgar/data/0002119292/000121390026098421/ea0304681-01.htm)

**China**
- [A] **Zuchongzhi 3.0** (USTC, March 2025) has 105 qubits and 182 couplers. Reported figures: T1 72 µs, 1Q fidelity 99.90%, 2Q 99.62%, readout 99.13%. Its random-circuit-sampling claim is that classical replication would take 6.4 billion years. — [Physics World](https://physicsworld.com/a/quantum-computers-extend-lead-over-classical-machines-in-random-circuit-sampling/); [People's Daily](https://en.people.cn/n3/2025/0304/c90000-20283924.html); [SCMP](https://www.scmp.com/news/china/science/article/3291413/chinese-scientists-say-zuchongzhi-30-quantum-computer-powerful-googles-willow)
- [S] Surface-code QEC is planned at distance 7, then 9 and 11. In October 2025 a Zuchongzhi-3.0-series machine (China Telecom Quantum Group / QuantumCTek) was opened for commercial use via the **Tianyan** cloud, which also hosted an 880-qubit cluster as of July 2025. — [People's Daily, Oct 2025](https://en.people.cn/n3/2025/1013/c90000-20375907.html); [The Quantum Insider](https://thequantuminsider.com/?p=2381633)

**DARPA Quantum Benchmarking Initiative (QBI)**
- [S] Goal: determine whether any approach can reach **utility scale, defined as computational value exceeding cost, by 2033**. QBI has evaluated more than 20 companies since its mid-2024 launch. Quandela joined Stage A in May 2026. — [DARPA, 7 Oct 2026](https://www.darpa.mil/news/2026/four-more-teams-enter-quantum-benchmarking-initiative-final-stage)
- [A] Stage B (November 2025) had **11 companies**. — [The Quantum Insider](https://thequantuminsider.com/2025/11/07/darpa-advances-quantum-computing-initiative/). On **7 October 2026** DARPA moved **Atom Computing, Diraq, IBM and IonQ** into **Stage C**, the final stage, where government evaluators check whether systems "can ultimately be constructed as designed." They join **Microsoft and PsiQuantum**, which came in via the US2QC precursor. — [DARPA](https://www.darpa.mil/news/2026/four-more-teams-enter-quantum-benchmarking-initiative-final-stage)
- [A] Still in Stage B and not yet promoted: **Nord Quantique, Photonic Inc., Quantinuum, Quantum Motion, QuEra, Silicon Quantum Computing, Xanadu**. DARPA says more promotions are expected. — [HPCwire, 7 Oct 2026](https://www.hpcwire.com/2026/10/07/atom-computing-diraq-ibm-and-ionq-advance-to-darpa-qbi-stage-c/)

### Inferences
- **First verified useful advantage on a practical problem.** The 2025–26 advantage results are on physics or sampling tasks (Google OTOC) or are contested candidates (IBM's July 2026 preprints). A *community-accepted, practically relevant* advantage, most plausibly in quantum chemistry or materials simulation, is therefore unlikely before **~2027–2029**. Candidate systems are Magne (2027), Quantinuum Sol (2027) and IBM's 1,040-qubit Nighthawk (2027–28). Broad commercial utility is pinned to the 2029 fault-tolerant machines and DARPA's 2033 test. [F]
- **Logical qubits at scale.** ~50–100 logical qubits looks likely around 2027–2028 (Magne 50, Helios 48, IBM/ORNL 70, DOE goal of 100 by 2028). **Hundreds of logical qubits running deep circuits (~10⁸ operations)** is everyone's 2029 target: IBM 200, Quantinuum "hundreds", Pasqal >200. **Thousands of logical qubits running 10⁹–10¹⁰ operations** is a 2033–2035+ frontier: IBM Blue Jay and the DARPA 2033 horizon. IonQ's 40k–80k logical by 2030 is an outlier and should be treated as [X]. [F]
- **Definitions vary.** Headline "logical qubit" counts (Helios 48 at 2:1, AIST 37, IBM 70) use different codes, distances and circuit depths. Only the "hard operations" metric, e.g. 438 vs the DOE target of 100,000, measures progress toward fault tolerance. The real gap is about **2–3 orders of magnitude in fault-tolerant circuit depth**.
- **Slippage pattern.** IBM Kookaburra (2026) has vanished from the roadmap, the 2028 Starling PoC was removed, and Blue Jay moved from 2033+ to 2035+. IBM's "confirmed advantage by end-2026" was not met. PsiQuantum's Brisbane build is late and its site moved. Quantinuum's FT date went 2030 → 2029 (an acceleration). Vendor dates have tended to hold for *chip launches* and slip for *fault-tolerant modules*.
- **Not-yet-achieved "firsts"** with rough years:
  - Long-lived logical qubit, Google M3 (~2026–2028).
  - Logical qubit beating physical qubits for millions of rounds *with universal gates*, and magic-state injection at scale (~2027–2029).
  - First FT machine with 100+ logical qubits (2029 target).
  - First 1M-physical-qubit photonic facility online (Chicago/Brisbane, 2027–2029, at risk of slipping).
  - DARPA verdict on utility scale (2033).
  - 1,000+ logical qubits running 10⁹ operations (≥2033–2035).
- **Consolidated milestone calendar (Section 1):**
  - 2027: Quantinuum Sol, Magne online, IBM 1,040-qubit Nighthawk, PsiQuantum Brisbane (slipping).
  - 2028: Nighthawk r4, DOE 100-logical target, PsiQuantum Chicago.
  - 2029: IBM Starling, Quantinuum Apollo, Pasqal >200 logical, Microsoft "scalable QC".
  - 2030: IonQ 2M physical qubits.
  - 2033: DARPA QBI utility-scale verdict.
  - 2035+: IBM Blue Jay.

### Gaps
- I could not confirm Google's 2026 hardware status: a Willow successor or the M3 long-lived logical qubit. I found no 2026 Google milestone announcement.
- No 2026 Zuchongzhi logical-qubit result was found, and China's next-generation (Zuchongzhi 4.0?) plans are unknown.
- Microsoft's Majorana 2 details (date, qubit count) come from one secondary source. The Scientific American fetch was rate-limited, so the article text could not be checked.
- The IonQ 256-qubit 2026 demo and Atom Computing's own logical-qubit roadmap are unverified.
- I did not retrieve figures from McKinsey's Quantum Technology Monitor 2026 because the search budget was exhausted.
- **Unverified background leads** (from pre-2026 knowledge, not re-sourced in this session; verify before use): Willow's distance-7 logical error suppression factor Λ≈2.14 (*Nature*, 2024/25); Google's later milestones M4 logical gate, M5 100 logical qubits, M6 ~1M physical qubits; Caltech's ~6,100-atom tweezer array (2025); Harvard/QuEra's ~3,000-atom continuously operated array (2025).

---

## 2. "Q-Day": when could a cryptographically relevant quantum computer (CRQC) break RSA-2048, and what are the PQC migration deadlines?

### Takeaway
Resource estimates for breaking RSA-2048 have fallen 10,000-fold in 14 years: ~1 billion physical qubits (2012), 20 million (2019), <1 million (Gidney 2025), and <100,000 with qLDPC codes (Pinnacle, 2026). The largest current machines have ~100s–1,000+ noisy physical qubits, so the remaining gap is ~100–1,000× in qubit count plus sustained low-error operation. Expert surveys put a CRQC at **28–49% likely within 10 years (~2035)** and **51–70% within 15 years**. Regulators have fixed the migration calendar: NIST deprecates RSA/ECC **after 2030** and disallows them **after 2035**. NSA CNSA 2.0 requires exclusive PQC use for signing and networking by **2030**, for web, cloud and OS by **2033**, and for all national security systems by **2035**.

### Cited Findings
- [A] Estimate history, per Google's security blog: ~**1 billion** physical qubits (2012), ~**20 million** (2019, 8 hours), ~**1 million noisy qubits running ~1 week** (Gidney, May 2025), a 20× reduction from better algorithms and error correction. The blog notes devices with relevant error rates have ~100–1,000 qubits. — [Google Security Blog, 23 May 2025](https://blog.google/security/tracking-cost-of-quantum-factori/); [arXiv:2505.15917](https://arxiv.org/abs/2505.15917)
- [A] Gidney's detailed numbers are ~**897,864 physical qubits** and ~5 days of runtime, rounded to "<1M qubits, <1 week". — [alphaXiv summary](https://alphaxiv.org/overview/2505.15917v1); [Computer Weekly](https://www.computerweekly.com/news/366625113/Noisy-quantum-hardware-could-crack-RSA-2048-in-seven-days)
- [A] **Pinnacle Architecture** (Iceberg Quantum: Webster et al., arXiv:2602.11457, 12 Feb 2026, revised 5 May 2026) claims RSA-2048 can be factored with **<100,000 physical qubits** using quantum LDPC codes. It assumes a physical error rate of 10⁻³, a 1 µs code cycle and a 10 µs reaction time. It is not peer-reviewed. — [arXiv:2602.11457](https://arxiv.org/abs/2602.11457)
- [A] A March 2026 neutral-atom proposal (Cain et al.) suggests cryptographically relevant Shor computations with **as few as ~10,000 reconfigurable atoms**, at much longer runtimes. This comes from one secondary report. — [PostQuantum](https://postquantum.com/quantum-research/pinnacle-architecture-break-rsa-2048-critical/)
- [F] **Global Risk Institute "Quantum Threat Timeline Report 2025"**, by Mosca and Piani of evolutionQ, published 9 March 2026, surveyed **26 experts**. It puts a CRQC at **28–49% within 10 years ("quite possible")** and **51–70% within 15 years ("likely")**, and says the timeline "has accelerated from previous reports". — [GRI](https://globalriskinstitute.org/publication/quantum-threat-timeline-report-2025b/). Mosca is quoted at ~33% before 2035, assuming no sudden breakthrough. — [TelecomTV](https://www.telecomtv.com/content/security/could-q-day-be-an-existential-threat-to-digital-economies-52754/). A majority of experts said covert efforts could shift the timeline by ≥2 years. — [PostQuantum](https://postquantum.com/security-pqc/quantum-threat-timeline-report-2025/)
- [S] **NIST IR 8547 (final)** was published 27 October 2026, replacing the November 2024 draft. It **deprecates all quantum-vulnerable public-key algorithms after 2030 and disallows them after 2035**. The draft had let RSA-3072, P-256, P-384 and Ed25519 run to 2035; the final version deprecates RSA and ECC **at all approved key sizes after 2030**. AES remains approved. These details come from secondary sources and should be verified on NIST CSRC. — [PostQuantum](https://postquantum.com/security-pqc/nist-ir-8547-final/); [Encryption Consulting](https://www.encryptionconsulting.com/nist-ir-8547-final-pqc-transition/)
- [S] US federal mandates (secondary source): under **EO 14412 / OMB M-26-15**, high-value assets and high-impact systems need **PQ key establishment by 31 December 2030** and **PQ signatures by 31 December 2031**. — [Encryption Consulting](https://www.encryptionconsulting.com/nist-ir-8547-final-pqc-transition/)
- [S] **NSA CNSA 2.0** deadlines:
  - Software and firmware signing: support/prefer by 2025, **exclusive by 2030**.
  - Web browsers, servers and cloud: support/prefer by 2025, **exclusive by 2033**.
  - Traditional networking equipment (VPNs, routers): support/prefer by 2026, **exclusive by 2030**.
  - Operating systems: support/prefer by 2027, **exclusive by 2033**.
  - All national security systems **quantum-resistant by 2035** (NSM-10).
  - New NSS acquisitions must be CNSA 2.0-compliant by default from **1 January 2027**.
  - Source: [Entrust](https://www.entrust.com/resources/learn/what-is-cnsa-2-0); [PostQuantum](https://postquantum.com/quantum-policy/nsa-cnsa-2-0-pqc/)
  - Sources conflict on full-enforcement dates (e.g. 31 December 2031). — [FBK PQC timeline](https://aleph.fbk.eu/pqc-kb/timeline/nist/); [Encryption Consulting](https://www.encryptionconsulting.com/education-center/what-is-cnsa-2-0/)
- [A] Google has moved Chrome and its internal traffic to ML-KEM and added PQC signatures to Cloud KMS (preview). It explicitly endorses NIST's 2030/2035 timeline. — [Google Security Blog](https://blog.google/security/tracking-cost-of-quantum-factori/)

### Inferences
- **Q-Day window.** The estimates require ~10⁵–10⁶ physical qubits at ~10⁻³ error with µs-scale cycles and days to a week of sustained fault-tolerant operation. Roadmapped machines of that scale (IBM Starling's ~10⁸-operation class in 2029; IonQ's 2M physical qubits in 2030 [X]; PsiQuantum's ~1M-qubit sites in 2027–29) suggest an **earliest plausible CRQC around 2030–2033 under aggressive assumptions**. The expert median falls in **~2035–2040**, consistent with GRI's 28–49% by ~2035. [F]
- **Why migration dates sit where they do.** The NIST/NSA 2030 and 2035 deadlines sit inside the GRI probability window, and "harvest-now-decrypt-later" means data with long secrecy lifetimes is already exposed. That is why regulators tightened IR 8547 between draft and final.
- **Trend.** Each new estimate (2019→2025→2026) cut requirements by roughly 10×. Further algorithmic or code improvements (qLDPC, magic-state "cultivation") could pull Q-Day earlier than hardware roadmaps alone imply. [F]

### Gaps
- I could not verify the NIST IR 8547 final text or EO 14412 / OMB M-26-15 directly; the dates are from secondary sources.
- The NIST FIPS 203/204/205 (August 2024), HQC selection (2025) and FN-DSA/FIPS 206 status were not re-sourced this session.
- I lack EU (Coordinated Implementation Roadmap, 2030 for high-risk systems), UK NCSC (2028/2031/2035) and Korean PQC migration deadlines. They were not searched because the budget was exhausted.
- The newer Gidney magic-state "growing" preprint is referenced but its date and figures are unconfirmed.

---

## 3. Semiconductor roadmap (TSMC, Intel, Samsung, imec, high-NA EUV, backside power, CFET, HBM), and which physical limits remain unbroken

### Takeaway
Leading-edge logic is in the 2 nm GAA era: TSMC N2 has been in volume since 2025, Intel 18A has shipped in Panther Lake since January 2026, and Samsung SF2/SF2P is in production. Every next step has slipped by about a year:
- TSMC A16 (first backside-power node): 2026 → **2027**.
- Intel 14A: 2027 → risk production **2028**, HVM **2029**.
- Samsung SF1.4: 2027 → **2029**.

**A14-class nodes arrive around 2028–2029**. imec's 2026 roadmap has **contacted gate pitch stopping at 42 nm from A10 (~2030)**, **CFET at A7 (~2033)**, A5 in 2035–36 and **A3 (0.3 nm-class) around 2038**. 2D-material channels come only in the 2040s, possibly needing Hyper-NA EUV. Density now comes from cell-height cuts, backside power and 3D stacking rather than shrinking transistors. HBM4E arrives around 2027 and HBM5 around 2028–2029, with Korea's SK hynix and Samsung leading.

### Cited Findings

**TSMC**
- [A] N2 has been in volume production since 2025. [S] N2U, the final 2 nm refinement, is due in 2028. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/tsmc-unveils-process-technology-roadmap-through-2029-a12-a13-n2u-announced-a16-slips-to-2027)
- [SLIP] **A16**, which is N2P plus "Super Power Rail" backside power for HPC/AI, was billed as production-ready in 2026. TSMC now expects volume production in **2027**, depending on customers. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/tsmc-unveils-process-technology-roadmap-through-2029-a12-a13-n2u-announced-a16-slips-to-2027); [TrendForce](https://www.trendforce.com/news/?p=67301). Most chipmakers are expected to skip A16 and move from N2 straight to A14. — [TweakTown](https://www.tweaktown.com/news/114983/tsmcs-roadmap-shows-most-chipmakers-moving-from-2nm-straight-to-a14-skipping-a16/index.html)
- [S] **A14 (1.4 nm-class)** is due in **2028**: second-generation GAA, up to 15% more speed or 30% less power than N2, and *no* backside power in the first version. **A14 with Super Power Rail** follows in **2029**, along with **A13 and A12** (A12 being the second-generation backside-power node). — [Tom's Hardware, A14](https://www.tomshardware.com/tech-industry/tsmc-unveils-1-4nm-technology-2nd-gen-gaa-transistors-full-node-advantages-coming-in-2028); [Tom's Hardware, roadmap to 2029](https://www.tomshardware.com/tech-industry/semiconductors/tsmc-unveils-process-technology-roadmap-through-2029-a12-a13-n2u-announced-a16-slips-to-2027)

**Intel**
- [A] **Panther Lake** (Core Ultra Series 3, CES January 2026) is the first consumer chip on **18A**, which combines RibbonFET GAA with PowerVia backside power. **Clearwater Forest** (3 March 2026) is the first 18A server CPU. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/intel-chip-roadmap-2026-2028)
- [A, single source] ASML reported on 15 July 2026 that Intel had entered high-volume manufacturing on select 18A layers using **High-NA EUV (EXE)**, at yields matching 0.33 NA. — [Futurum](https://futurumgroup.com/insights/will-intel-foundrys-high-na-euv-lead-compound-into-a-14a-advantage/)
- [SLIP] **14A**, the first node built around High-NA and more expensive than 18A, was expected production-ready in 2027. Lip-Bu Tan now guides **risk production in 2028 and HVM in 2029**. The node is at PDK 0.5, and customers will commit at PDK 0.9. — [TrendForce, Jan 2026](https://www.trendforce.com/news/2026/01/13/news-intel-reportedly-reaffirms-14a-commitment-as-lip-bu-tan-hints-at-possible-customer-interest/); [TechPowerUp](https://www.techpowerup.com/349245/); [Notebookcheck](https://www.notebookcheck.net/Intel-14A-node-confirmed-more-expensive-than-18A-due-to-High-NA-EUV.1110696.0.html)
- [A] No major named external 14A customer has signed. Intel's capex plans did not fund 14A capacity dedicated to third parties. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/intel-is-going-big-time-into-14a-says-ceo-lip-bu-tan-serve-the-customer-well-remark-hints-at-external-client). Tesla is reportedly working with Intel 14A through a "Terafab" venture. — [Korea Herald](https://www.koreaherald.com/article/10727433)

**Samsung Foundry (Korea)**
- [SLIP] **SF1.4 (1.4 nm) moved from 2027 to 2029**. Samsung is focusing on SF2 variants (SF2P, SF2X, SF2A, SF2Z). High-NA EUV is to enable 1 nm-class and smaller nodes **in 2030 and beyond**. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/samsung-foundry-updates-process-roadmap-to-move-1-4nm-node-to-2029-high-na-euv-will-enable-1nm-class-and-smaller-nodes-in-2030-and-beyond)
- [A]/[S] SF2P enters production in 2026, and the Exynos 2600 is on 2 nm. Yield is the main constraint; estimates of 20–30% are older press figures, not Samsung disclosures. **Taylor, Texas** full-scale production slipped to **early 2027**. Tesla's AI5/AI6 are on Samsung 2 nm GAA from 2027, with the AI6 deal reported at **US$16.5 billion** and AI6 reportedly slipping about six months. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/samsungs-fab-roadmap-examined); [TrendForce, 3 Mar 2026](https://www.trendforce.com/news/2026/03/03/news-delay-at-samsungs-taylor-reportedly-slips-mass-production-to-2027-raising-concerns-for-tesla/)

**imec roadmap (2026 edition, ITF World / VLSI 2026)**

| Node | Year | Architecture | CPP / cell height / tracks |
|---|---|---|---|
| N2 | now | nanosheet | ~48 nm / ~132 nm / 6T |
| A14 | 2028 | nanosheet; High-NA EUV inserted here | 45 / 115 / 5.5T |
| A10 | ~2030–31 | nanosheet (viable through A10) | **42** / 98 / 5.5T |
| A7 | ~2033 | **CFET**; backside power treated as mandatory | 42 / ~80 / 4.5T |
| A5 | 2035–36 | CFET | 42 / ~64 / 4T |
| A3 | ~2038 | sequential then bonded CFET; may need **Hyper-NA EUV** | 39 / 50 / 3T |

— [Tom's Hardware, 29 Jun 2026](https://www.tomshardware.com/tech-industry/semiconductors/imecs-2026-roadmap-details-0-3nm-nodes-by-2038-cfet-transistors-become-viable-at-0-7nm-company-redefines-moores-law-as-cell-sizes-gain-importance-for-density); [TrendForce, 9 Jul 2026](https://www.trendforce.com/news/2026/07/09/news-imec-roadmap-extends-to-a3-by-2038-chip-density-gains-shift-beyond-traditional-transistor-scaling/)
- [F] imec's earlier roadmap: A7 ~2034, A5 ~2036, A3 ~2040, the first **2D-FET (2D-material channel)** use at **A2 (0.2 nm-class) around 2043**, and sub-0.2 nm around 2046. — [Wccftech](https://wccftech.com/sub-1nm-process-node-technology-wont-arrive-till-2034-logic-roadmap-2dfets-sub-0-2nm-2046/); [Tom's Hardware, earlier imec roadmap to 2036](https://www.tomshardware.com/news/imecs-sub-1nm-process-node-and-transistor-roadmap-until-2036-from-nanometers-to-the-angstrom-era)
- [F] Physical limits named by imec:
  - CPP stops scaling at A10 around 2030, which the article reads as "nearly an admission that classical transistor scaling is running out of steam".
  - Nanosheets face growing scaling challenges by A7.
  - Rising **thermal power density and hotspots** make cooling and power delivery a constraint.
  - Density gains must come from vertical integration and shorter cells.
  - Source: [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/imecs-2026-roadmap-details-0-3nm-nodes-by-2038-cfet-transistors-become-viable-at-0-7nm-company-redefines-moores-law-as-cell-sizes-gain-importance-for-density)

**HBM (Korea-dominated)**
- [S] **SK hynix** (SK AI Summit, November 2025): HBM4 16-Hi and HBM4E 8/12/16-Hi plus custom HBM4E in **2026–2028**. **HBM5/HBM5E** and custom HBM5, plus GDDR7-Next, DDR6 and 400+-layer 4D NAND, in **2029–2031**. — [TrendForce, 4 Nov 2025](https://www.trendforce.com/news/2025/11/04/news-sk-hynix-unveils-2029-2031-roadmap-featuring-hbm5-gddr7-next-and-400-layer-nand/); [Wccftech](https://wccftech.com/sk-hynixs-roadmap-hbm5-hbm5e-gddr7-next-ddr6-400-layer-4d-nand-2029-2031)
- [S] **Samsung** (SEMICON Taiwan, September 2026): **HBM5** targets **2× the performance of HBM4E** and +20% performance per watt. It uses an in-house **2 nm base die** and 12/16/**20**-layer stacks, with mass production around **2028**. A further "zHBM" concept claims up to 8×. — [TechPowerUp, Sep 2026](https://www.techpowerup.com/352233/samsung-new-memory-roadmap-hbm5-aims-for-2x-performance-zhbm-for-8x) (fetch rate-limited; details from search summary)
- [S] **Micron** is building HBM4E with a TSMC-made base die, due **late 2027** (2027–28 depending on yields) in standard and custom versions. — [Tom's Hardware](https://www.tomshardware.com/micron-hands-tsmc-the-keys-to-hbm4e); [Tom's Hardware HBM roadmaps](https://www.tomshardware.com/tech-industry/semiconductors/hbm-roadmaps-for-micron-samsung-and-sk-hynix-to-hbm4-and-beyond). TrendForce expects HBM4E to be about **40% of HBM demand in 2027**. — [TrendForce](https://www.trendforce.com/news/2025/11/13/news-hbm4e-seen-hitting-40-of-2027-market-samsung-sk-hynix-reportedly-aim-for-1h26-completion/)

### Inferences
- **Calendar of first-ever production steps:**
  - 2027: first TSMC backside-power node (A16) in volume.
  - 2028–29: first High-NA-built leading node (Intel 14A HVM 2029; imec places High-NA insertion at A14) and the 1.4 nm class from all three foundries (TSMC 2028; Samsung and Intel 2029).
  - ~2030–31: 1 nm class (A10).
  - **~2033: first CFET (vertically stacked n/p) in production (A7).**
  - ~2038: 0.3 nm-class A3.
  - 2040s: 2D-material channels.
  - Each of these is [F] and historically slips about a year per node, as the 2026 slips of A16, 14A and SF1.4 show.
- **Unbroken physical limits through 2036:**
  - Gate-pitch scaling ends (42 nm floor around 2030).
  - Silicon channel thickness and electrostatics ultimately require 2D materials, which are not production-ready before the 2040s.
  - Power density and heat removal.
  - Interconnect resistance at tight pitches (implied by the move to backside power).
  - Lithography resolution beyond High-NA (Hyper-NA unproven).
  - The **memory wall**, being addressed by HBM stacking to 16–20 layers and custom logic base dies.
- **Node names have decoupled from physics.** "A3/0.3 nm" has a 39 nm gate pitch, so the "nm" label is purely a marketing scale and progress is now measured by cell height and track count.

### Gaps
- I could not confirm TSMC's stance on High-NA EUV for A14. Trade reports say it is avoiding High-NA, but I did not source this in this session.
- I found no ASML primary source for the Intel High-NA HVM claim.
- I did not retrieve hybrid bonding, 3D-SoIC, glass substrate or co-packaged optics roadmaps from TSMC or Intel, nor imec's A2 date in the 2026 edition (the article text was truncated).
- Unverified background lead: SK hynix reportedly installed the first production High-NA EUV tool (ASML EXE:5200B) for DRAM in Korea in 2025. Not re-sourced.

---

## 4. Alternative computing paradigms (photonic, neuromorphic, analog in-memory, reversible/thermodynamic, DNA storage, superconducting logic): what could be commercially relevant by 2036?

### Takeaway
By late 2026 the only "alternative" technology with real commercial traction is **photonic *interconnect*** (co-packaged optics, e.g. Lightmatter Passage), not photonic *compute*. **Thermodynamic/probabilistic computing** reached first silicon in 2025–2026 (Normal Computing CN101, Extropic X0/Z1) and is at the pilot stage, with product releases slated for 2026 and 2028. Neuromorphic, analog in-memory, DNA storage and superconducting logic could not be re-sourced this session.

### Cited Findings
- [A] **Normal Computing** taped out **CN101**, billed as "the world's first thermodynamic computing chip", a physics-based ASIC aimed at AI training and probabilistic workloads. Its CN-line roadmap includes releases in **2026 and 2028**, and reference systems are available for pilots. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/worlds-first-thermodynamic-computing-chip-reaches-tape-out-normal-computings-physics-based-asic-changes-lanes-to-train-more-ai); [IEEE Spectrum](https://spectrum.ieee.org/thermodynamic-computing-normal-computing). UK ARIA describes developing a world-first thermodynamic computing chip (March 2026). — [ARIA](https://aria.org.uk/insights/developing-a-world-first-thermodynamic-computing-chip). Normal acknowledges its earlier prototype "is not scalable."
- [A] **Extropic**: its X0 chip demonstrated programmable probabilistic circuits but is "too small to be commercially useful". **Z1** has been taped out. In July 2026 Extropic signed a nonbinding **US$75M** letter of intent with the US Department of Commerce (CHIPS R&D Office). Users are mainly researchers. — [Sacra](https://sacra.com/c/extropic/); [Quanta Magazine, 15 Jul 2026](https://quantamagazine.org/thermodynamic-computers-go-with-the-energy-flow-20260715)
- [A] A peer-reviewed thermodynamic AI computing system was published in *Nature Communications* (2025). — [Nature Index](https://www.nature.com/nature-index/article/10.1038/s41467-025-59011-x)
- [S] **Lightmatter** (photonics): the **Passage** silicon-photonic interconnect was ready to ship from 2025. The **L200/L200X co-packaged optical chiplets** offer **32/64 Tb/s** of optical I/O in **2026**. The CEO claims all AI GPUs "over the next few years" will be built on Passage. Its photonic *compute* accelerator, **Envise** (2021), is commercially less visible. — [The Register](https://www.theregister.com/2025/04/01/lightmatter_photonics_passage/); [Contrary Research](https://research.contrary.com/company/lightmatter)

### Inferences
- **Most likely commercially relevant by 2036:**
  1. **Optical I/O and co-packaged optics**, already shipping and likely ubiquitous in AI data centres by around 2030. [F]
  2. **Probabilistic/thermodynamic accelerators** in niche sampling and Bayesian AI workloads, with second-generation products from 2028. [F/X]
- **Least likely to be commercially relevant by 2036:** general-purpose optical computing, reversible logic and DNA as anything beyond archival cold storage. [X] These rankings are my judgement and not sourced statements.
- Every alternative paradigm faces the same bar: beating CMOS GPUs that keep improving through A14, A10 and HBM5. Commercial relevance by 2036 most likely means co-processor or interconnect roles, not CPU/GPU replacement.

### Gaps
- **Not researched (search budget exhausted):** neuromorphic, analog in-memory, DNA storage and superconducting logic. Unverified background leads to check:
  - Neuromorphic: Intel Loihi 2 / Hala Point (1.15 billion neurons, 2024); IBM NorthPole.
  - Analog in-memory compute: IBM, Sagence, EnCharge AI.
  - DNA data storage: Atlas Data Storage spun out of Twist Bioscience in 2025; Catalog; DNA Data Storage Alliance specifications.
  - Superconducting/SFQ digital logic: imec superconducting digital roadmap; Snowcap Compute.
  - Reversible/adiabatic computing: Vaire Computing.
- No market-size or timeline forecasts for these paradigms were collected.

---

## 5. Networks: 6G standardization, satellite direct-to-device, quantum internet / QKD and entanglement distribution

### Takeaway
6G standardisation has a firm calendar:
- **3GPP Release 20** carries 6G studies only (2025–27).
- **Release 21** is the first normative 6G release. Its timeline was approved June 2026, with the work item in March 2027, Stage-3 freeze in December 2028 and ASN.1 freeze in March 2029.
- **ITU IMT-2030** submissions run February 2027 to February 2029.
- **First commercial 6G around 2030.**

Quantum-secure networking is moving slowly in Europe. ESA/EU's **Eagle-1** QKD satellite has slipped from late 2025 / early 2026 to **February 2027**, and EuroQCI's operational activities start "from 2026". Data on satellite direct-to-device and global entanglement-distribution records could not be gathered this session.

### Cited Findings
- [S] **Release 20** is "the deep exploratory phase"; its 6G track is studies only, with normative work in Release 21. — [3GPP](https://www.3gpp.org/news-events/3gpp-news/sa-rel20); [Qualcomm, Rel-20](https://www.qualcomm.com/news/onq/2025/06/3gpp-release-20-completing-5g-advanced-evolution-preparing-for-global-6g-standardization)
- [S] **Release 21** is the first 6G specification release. TSG RAN #112 (Singapore, June 2026) approved the full Rel-21 timeline. The **6G Radio Work Item** is due for approval in **March 2027**. — [Qualcomm, Jun 2026](https://www.qualcomm.com/news/onq/2026/06/6g-standardization-release-21-milestones); [IEEE ComSoc Techblog](https://techblog.comsoc.org/2026/06/16/3gpp-approves-timelines-for-release-21-which-will-specify-6g-ran-and-5g-advanced/)
- [S] Further Rel-21 dates:
  - Stage-2 freeze **June 2028**, with an 80% checkpoint in March 2028.
  - Stage-3 / functional freeze **December 2028**.
  - ASN.1/OpenAPI freeze **March 2029**.
  - ITU-R WP 5D candidate-submission window **February 2027 – February 2029**.
  - Source: [IEEE ComSoc Techblog, Oct 2026](https://techblog.comsoc.org/2026/10/06/itu-r-wp5d-3gpp-work-schedules-for-development-of-imt-2030-terrestrial-radio-interface-rit-srit-recommendations/); [3GPP](https://www.3gpp.org/news-events/3gpp-news/sa-rel20)
- [F] The endorsed 3GPP timeline "enables initial commercial system to be available in the market by **2030**", aligned with ITU. — [Ericsson](https://www.ericsson.com/en/blog/2024/3/6g-standardization-timeline-and-technology-principles)
- [S]/[SLIP] **EuroQCI / Eagle-1**:
  - The EU says EuroQCI operational activities are "planned to start from 2026 onwards", with future space segments funded under **IRIS²**. — [European Commission](https://digital-strategy.ec.europa.eu/en/policies/european-quantum-communication-infrastructure-euroqci)
  - Eagle-1, the first European space-based QKD system built by TESAT/SES with an all-optical C-band design, has had its launch quoted as late 2025 / early 2026 (EC page), 2026 (arXiv 2025) and now **February 2027** (ESA). — [arXiv:2505.20838](https://arxiv.org/pdf/2505.20838); [ESA resilience](https://resilience.esa.int/?p=24469); [ESA](https://www.esa.int/articles/esa-and-european-commission-to-build-quantum-secure-space-communications-network)

### Inferences
- **First-ever networking milestones expected 2026–2036:**
  - 2027: first 6G work item and the first European QKD satellite.
  - 2028–29: frozen 6G specs.
  - ~2029–2030: pre-commercial and then first commercial 6G (Korea, Japan, US and China all aim to be first, though this was not sourced this session).
  - ~2030s: pan-EU QKD backbone under IRIS².
  - Speculative [X]: a multi-node quantum network with quantum repeaters that beats direct-transmission rate–distance limits on metropolitan-to-intercity fibre in the early 2030s, and distributed fault-tolerant quantum computing across sites after 2033.
- **QKD vs PQC.** QKD remains a niche, government-led complement to PQC. The NIST/NSA migration (Section 2) rests on PQC, not QKD.

### Gaps
- **Satellite direct-to-device was not researched** (search budget exhausted). Unverified leads to check: Starlink Direct-to-Cell / T-Mobile T-Satellite commercial launch (2025); AST SpaceMobile BlueBird constellation; 3GPP NTN in Rel-17 to Rel-19; Apple/Globalstar.
- **Entanglement-distribution records were not found.** Unverified leads: Harvard/AWS 35 km Boston fibre entanglement of SiV memories (*Nature*, 2024); QuTech multi-node network; China's Hefei multi-node quantum memory network (2024); China's **Jinan-1 microsatellite real-time QKD** China–South Africa, ~12,900 km (*Nature*, 2025; nature.com fetch blocked); Micius (2016–17).
- China's national QKD backbone length and planned quantum constellation (2027+) were not sourced.
- The ITU IMT-2030 recommendation completion date (~2030) and WRC-27 6G spectrum (7–8 GHz) were not confirmed.

---

## 6. South Korea's role (Samsung, SK hynix, national quantum strategy)

### Takeaway
South Korea is a **dominant memory power** (SK hynix and Samsung lead the HBM4E/HBM5 roadmaps) and a **lagging leading-edge foundry**: Samsung SF1.4 has slipped to 2029, Taylor to 2027, and 2 nm yields are the main constraint. In quantum it is a **self-described laggard** that is more than three years behind leaders, with modest public spending (~600 billion won cumulative) against an ambition to be the **world's #1 quantum-chip manufacturer by 2035**.

### Cited Findings
- [S] On **29 January 2026** Korea announced its first **national quantum cluster master plan** for **2026–2030**, under the 2025 Quantum Technology Industry Act. It covers:
  - up to **5 "K-Quantum Clusters"** (designations in 2026);
  - a nationwide **"Quantum Highway"** linking infrastructure, plus open testbeds and hybrid quantum-HPC;
  - target sectors in semiconductors (quantum sensors for defect detection), bio and mobility (including quantum-cryptographic communication);
  - the goal of becoming the **#1 quantum-chip manufacturing nation by 2035**.
  - Public investment is about **600 billion won (~US$440M)**, against China's 22 trillion won and the US's 5.6 trillion won. Korea is judged **more than 3 years behind** in computing and sensing, with limited corporate participation.
  - Source: [Seoul Economic Daily, 29 Jan 2026](https://en.sedaily.com/news/2026/01/29/korea-to-build-5-quantum-clusters-aims-for-top-quantum-chip)
- [S] A parallel report headline: "World's No. 1 Quantum Chip, 2,000 Companies... Government Unveils First 'National Quantum Roadmap'." Body text could not be fetched (rate-limited). — [Asia Economy, Jan 2026](https://www.asiae.co.kr/en/article/2026012909502210504)
- [S] The 2023 strategy commits **>3 trillion won (~US$2.33B) by 2035**, targeting about **10% of the global quantum market**. — [The Quantum Insider, Jun 2023](https://thequantuminsider.com/2023/06/29/south-korea-to-invest-2-33-billion-in-quantum-by-2035/); [KED Global](https://www.kedglobal.com/newsView/ked202305110016)
- [S] Search summaries also list a target of a **100-qubit error-correcting quantum computer by 2029** and a staged quantum foundry plan: dedicated research quantum fabs by **2027**, public quantum foundry by **2031**, private quantum foundry by **2035**. Attribution is approximate, so verify. — [PostQuantum, South Korea quantum policy](https://postquantum.com/quantum-computing/quantum-south-korea/)
- [A] **Samsung** is developing quantum-computing simulation of photolithography (July 2026). — [Seoul Economic Daily, 2 Jul 2026](https://en.sedaily.com/news/2026/07/02/samsung-bets-on-quantum-computing-to-simulate-chip)
- [S] Semiconductors: SF1.4 moved to 2029 and SF2P is in production in 2026. The Tesla AI5/AI6 deal (US$16.5B) is on Samsung 2 nm from 2027 at Taylor. SK hynix HBM5 is planned for 2029–31 and Samsung HBM5 around 2028. — [Tom's Hardware](https://www.tomshardware.com/tech-industry/samsung-foundry-updates-process-roadmap-to-move-1-4nm-node-to-2029-high-na-euv-will-enable-1nm-class-and-smaller-nodes-in-2030-and-beyond); [Tom's Hardware, fabs](https://www.tomshardware.com/tech-industry/samsungs-fab-roadmap-examined); [TrendForce](https://www.trendforce.com/news/2025/11/04/news-sk-hynix-unveils-2029-2031-roadmap-featuring-hbm5-gddr7-next-and-400-layer-nand/); [TechPowerUp](https://www.techpowerup.com/352233/samsung-new-memory-roadmap-hbm5-aims-for-2x-performance-zhbm-for-8x)

### Inferences
- Korea's most likely 2026–2036 "firsts" are in **memory**: the first 20-high HBM5 stacks, the first HBM with a 2 nm logic base die (Samsung, ~2028) and 400+-layer NAND (SK hynix, 2029–31). In leading-edge logic and quantum computing Korea is a fast follower. [F]
- The goal of being "#1 quantum-chip manufacturer by 2035" looks like a bet that semiconductor fab know-how (cryo-CMOS, silicon spin qubits, foundry services) transfers to quantum hardware. With about US$440M in public funding against China's ~US$16B-equivalent (22 trillion won), the target is ambitious. [X]
- No Korean company appears in DARPA QBI Stages B or C (Section 1), which shows Korea's absence from the top tier of fault-tolerant quantum computing developers.

### Gaps
- Korea's 6G plans (SKT, KT, LG U+, and the government target of a 2028 pre-commercial demo and 2030 commercial service) and its PQC migration timeline (KpqC algorithms, national PQC roadmap to 2035) were not researched because the search budget was exhausted.
- The asiae article (2,000 companies, qubit targets) could not be fetched.
- SK hynix's High-NA EUV DRAM adoption and its HBM4 mass-production status at end-2026 were not confirmed this session.
