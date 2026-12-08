r"""Apply the R1 revision to the submitted manuscript source. Run from the project root:
    python tools/revise_manuscript.py
Reads  Submission/PLoS One/v2_revision/submitted_source/plos_latex_template.tex
Writes Overleaf/article/plos_latex_template.tex
Every edit must match exactly once. Sentences that depend on revision runs are in tools/revision_results_text.py."""
import re, sys
sys.path.insert(0, "tools")
from revision_results_text import RT
src = "Submission/PLoS One/v2_revision/submitted_source/plos_latex_template.tex"
s = open(src).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:90]); s = s.replace(old, new)
def between(start, end, new):
    """replace from the unique string `start` up to (not including) the unique string `end`"""
    global s
    assert s.count(start) == 1 and s.count(end) == 1, (s.count(start), start[:60], s.count(end), end[:60])
    a, b = s.index(start), s.index(end); assert a < b; s = s[:a] + new + s[b:]

# ------------------------------------------------------------------ abstract
a0 = s.index(r"\section*{Abstract}"); a1 = s.index(r"\section*{Keywords}")
s = s[:a0] + "\\section*{Abstract}\n" + RT["abstract"] + "\n" + s[a1:]

# ------------------------------------------------------------------ introduction
rep("A fair test therefore fixes the operator and the number of modifications, varies only the key, and uses more than one kind of detector.",
    "A test of position therefore has to hold the operator and the number of modifications fixed, vary only the key, and use more than one kind of detector.")
rep(r"We compare it with controls that keep the operator fixed and change only the key.", r"We compare it with random keys on the same embedder and, for the main keys, with controls that also reproduce their numbers of PVD and LSB pairs.")
rep(r"\item \textbf{A fair test.} Every key is compared with a random key that uses the same embedding operator, the same number of changes and the same PVD/LSB mix. Only the key differs.",
    r"\item \textbf{Matched controls where they matter.} The GA, cost-guided and smooth keys are each compared with a control (\textsc{origmix}, \textsc{costmix}, \textsc{antimix}) that uses the same message and embedding function and reproduces the key's numbers of PVD and LSB pairs at random positions. Direct comparisons with the plain random key are comparisons of complete key-selection schemes: they are not matched on the PVD/LSB mix (at 0.01 bpp the random key uses 20.0 PVD and 200 LSB pairs and the GA key 27.0 and 186).")
rep(r"\item \textbf{A negative result for the GA key.} The contrast-maximising GA key was never measurably harder to detect than a random key, at any payload, detector or collection we tried. On IXI T2 no reduction above 0.005 AUC fits the data (0.014 with refitted detectors). The reason is simple: the GA hardly moves the changes toward textured pixels.", RT["intro_ga"])
rep(r"On IXI T2 the gain disappears for maxSRM that knows the selection rule and for a well-trained residual CNN. On the MSD and BraTS collections maxSRM does not remove it. In our training configuration a competent SRNet-style network detects the cost-guided key \emph{better} than the random key, but its protocol differs from that of the residual network (Section~\ref{sec:cnn}).", RT["intro_pos"])
rep("each shown to change a conclusion here, and we supply benchmarks", "most of them shown to change a reading here, and we supply benchmarks")

# ------------------------------------------------------------------ related work
a = s.index(r"\begin{tabular}{>{\rl}p{2.7cm}"); b = s.index(r"\end{tabular}", a)
tab = s[a:b]
tab = tab.replace(r">{\rl}p{2.7cm}>{\rl}p{2.5cm}>{\rl}p{3.5cm}>{\rl}p{3.5cm}>{\rl}p{2.7cm}>{\rl}p{1.2cm}", r">{\rl}p{2.0cm}>{\rl}p{2.2cm}>{\rl}p{3.0cm}>{\rl}p{3.0cm}>{\rl}p{2.5cm}>{\rl}p{1.0cm}>{\rl}p{3.1cm}")
tab = tab.replace(r"Random-key control & Medical \\", r"Random-key control & Medical & Main limitation for this question \\")
lim = {r"\citep{luo2010edge}": "operators and modification rates differ", r"\citep{sabeti2021secure}": "no detector beyond classical attacks", r"\citep{sabeti2024molsbm}": "classical attacks only; fewer modifications", r"\citep{sabeti2026isecure}": "rich models on proposed method only",
       r"\citep{vazquez2022}": "no steganalysis at all", r"\citep{aljughaiman2026}": "CNNs trained on 160 pairs", r"\citep{aljughaiman2026aco}": "random mode judged on PSNR only", r"\citep{alrawashdeh2026texture}": "full model only; one seed", r"\citep{ambika2020ehmb}": "image-quality metrics only",
       r"\citep{ozcan2020svm}": "no optimised key tested", r"\citep{damghani2021}": "JPEG domain; no random-key control", r"\citep{karakis2023misteg}": "detector study; no key selection", r"\textbf{This study}": "research images; limited CNN validation"}
out = []
for line in tab.split("\n"):
    for k, v in lim.items():
        if line.startswith(k + " &"): line = line[:-len(r" \\")] + " & " + v + r" \\"
    out.append(line)
tab = "\n".join(out); assert tab.count(" & ") == 14 * 6, tab.count(" & ")
tab = tab.replace(r"\textbf{This study}", r"\textbf{This study}", 1)
s = s[:a] + "\\resizebox{\\textwidth}{!}{%\n" + tab + "\\end{tabular}}" + s[b + len(r"\end{tabular}"):]
rep("It therefore states, but does not test, the hypothesis examined here.",
    "It therefore states, but does not test, the hypothesis examined here.\n\nHiding data in a medical image raises questions that a steganalysis study does not answer. Four objectives are separate and need separate evidence: detectability (can a detector tell stego from cover), visual imperceptibility (usually summarised by MSE, PSNR or SSIM), anatomical integrity (are boundaries, tissue texture and lesions preserved), and diagnostic reliability (do readers or diagnostic models reach the same conclusions). This study measures the first and reports descriptive values for the second. It does not assess the third or the fourth.")

# ------------------------------------------------------------------ data
rep(r"a CT collection (OrganAMNIST from MedMNIST+, $128\times128$, split by CT scan: 115, 16 and 70 scans)",
    r"a CT collection (OrganAMNIST from MedMNIST+, $128\times128$; the official split of this dataset assigns whole CT scans to partitions, 115, 16 and 70 scans)")
rep("Their background is exactly zero, so they use a foreground-restricted random key", "Their background is empty after skull stripping, so they use a foreground-restricted random key")
rep(r"\caption{Collections and subject-disjoint splits (subjects / slices). $^{a}$OrganAMNIST; the CT counts are scans / slices.",
    r"\caption{Collections and splits (subjects / slices). $^{a}$OrganAMNIST; the CT counts are scans in the official source split / slices sampled here. Scan identifiers are not distributed, so grouping by scan could not be checked or used.")
rep(r"\subsection{StegMorph-style embedder}", r"""\textbf{Preprocessing and eligibility.} IXI T2: every volume in the source, axial slices 40 to 100 in steps of 5, centre $128\times128$ crop, each volume scaled to 8 bits by the 99.5th percentile of its non-zero voxels, split 70/15/15 by subject (seed 2026). IXI T1: 13 axial slices per volume (positions 80 to 200 in steps of 10 along the superior axis), same crop and scaling. OASIS: slices derived from JPEG files, split by subject. CT: 5000, 600 and 1500 images drawn at random (seed 2026) from the official training, validation and test partitions of OrganAMNIST. MSD: the T2 channel of Task01 (skull-stripped, co-registered, resampled to 1 mm by the provider), slices and scaling as for IXI T2, split 70/15/15 by subject. BraTS 2020: T2 channel, cases that duplicate MSD removed, 120 of the remaining patients sampled and split 60/20/20 before slicing, slices 40 to 100 in steps of 5, centre crop without interpolation, scaling from the volume minimum to the 99.5th percentile. Segmentation masks were never read. No slice was excluded for its content beyond these rules. Table~\ref{tab:source} gives properties of the resulting test sets. The collections differ in background, number of grey levels and neighbour-to-neighbour variation, besides anatomy and pathology, so differences in contrast size between collections cannot be attributed to pathology or modality.

\textbf{CT grouping.} The CT scan counts describe the official split of the source dataset \emph{as documented by its authors}; the files carry no scan identifiers. We therefore did not implement or verify scan-level grouping ourselves, we do not know how many scans our sampled images come from, and the bootstrap for CT resamples single images. CT intervals are for that reason too narrow, and no inferential claim of this paper rests on CT.

\begin{table*}[!tb]
\centering\footnotesize\setlength{\tabcolsep}{4pt}
\caption{Image-source properties of the test sets after preprocessing. Foreground: $5\times5$ mean intensity above 10. Neighbour difference: mean absolute difference of horizontally adjacent pixels.}
\label{tab:source}
\input{tables/tab_source.tex}
\end{table*}
\subsection{StegMorph-style embedder}""")
rep("Payloads are stated in raw bits per pixel (bpp) before repetition: 0.01 and 0.02 bpp are 16 and 36 characters; 0.09 bpp is the largest payload the GA key can carry with threefold repetition.",
    "Payloads are stated in raw bits per pixel (bpp) before repetition. A $128\\times128$ slice has 16,384 pixels, so 0.01 bpp is a 16-character message: 128 message bits and 32 framing bits (length field and delimiter), which threefold repetition turns into 480 embedded (channel) bits, or 0.029 channel bits per pixel. At 0.02 bpp the message is 36 characters (288 message bits, 960 channel bits). Table~\\ref{tab:payload} gives this accounting and the realised changes for every benchmark. The largest payload the GA key can carry with threefold repetition is 0.09 bpp.\n\\begin{table*}[!tb]\n\\centering\\footnotesize\\setlength{\\tabcolsep}{4pt}\n\\caption{Payload accounting and realised changes (IXI T2 test set, seed 0). Channel bits are message and framing bits after threefold repetition. The HILL and S-UNIWARD simulators receive the channel-bit count as their payload; they simulate optimal coding and do not embed or recover a message.}\n\\label{tab:payload}\n\\input{tables/tab_payload.tex}\n\\end{table*}")

# ------------------------------------------------------------------ keys and controls
rep(r"To test that the effect is not specific to the PVD/LSB operator,", r"\textsc{origmix}, added at revision, is the analogue of \textsc{costmix} for the GA key: random positions with the numbers of PVD and LSB pairs that \textsc{orig} consumed on the same slice and message. To test that the effect is not specific to the PVD/LSB operator,")
rep(r"A negative value means the scheme is less detectable than the random key. Reference embedders (B1, B2) are HILL and S-UNIWARD minus \textsc{randseq}.",
    r"""A negative value means the scheme is less detectable than the scheme it is compared with. Reference embedders (B1, B2) are HILL and S-UNIWARD minus \textsc{randseq}. We also define $P_1^{m}=\mathrm{AUC}_{\textsc{orig}}-\mathrm{AUC}_{\textsc{origmix}}$ (added at revision, post hoc).

\textbf{Which comparisons are matched.} Matched on message, embedding function and PVD/LSB pair counts: $P_1^{m}$, $Q_2$, $Q_3$ and the smooth key against \textsc{antimix}. A matched control consumes the same pair counts; where the shuffled pair order lets the message end one LSB pair earlier, the counts differ by that one pair. Not matched: $P_1$, $Q_1$, $Q_4$, the dose-response and cost-map keys, the distortion-GA keys, the foreground contrasts and every comparison with a reference embedder. $P_1$ is therefore a comparison of two complete key-selection schemes, not an estimate of the effect of position alone. \textsc{lsbk} and \textsc{lsbm} comparisons hold the number of embedded bits fixed.

\textbf{Foreground pools.} On MSD and BraTS, \textsc{randfg} draws up to $HW/3$ foreground pixels and \textsc{costfg} and \textsc{antifg} take the lowest- and highest-cost third \emph{of the foreground}. The GA key as first run (\textsc{orig}) was not restricted and could use background pixels, so its comparison with \textsc{randfg} was not made under equal constraints. At revision we added \textsc{gafg}, the same contrast GA with every coordinate drawn from the foreground (Table~\ref{tab:pools}).
\begin{table*}[!tb]
\centering\footnotesize
\caption{Pixel pools of the keys. Pool sizes are test-set means for $128\times128$ slices.}
\label{tab:pools}
\input{tables/tab_pools.tex}
\end{table*}""")
rep(r"\caption{Operator-matched control design. The same message and embedding function are used for every key; only the key changes.}",
    r"\caption{Control design. The same message and embedding function are used for every key. Operator-matched controls (\textsc{origmix}, \textsc{costmix}, \textsc{antimix}) also reproduce the pair counts of the key they control; comparisons with the plain random key do not.}")
rep("The payload is the number of bits the hybrid scheme embeds.", "The payload given to the simulators is the number of channel bits the hybrid scheme embeds at the same nominal payload, that is, after framing and threefold repetition (480 bits at 0.01 bpp, 960 at 0.02 bpp; Table~\\ref{tab:payload}). The comparison at equal payload is therefore equal in embedded bits.")
rep("Because they change fewer pixels", "The simulators do not implement a message-coding and recovery pipeline, so their results say nothing about recoverability. Because they change fewer pixels")

# ------------------------------------------------------------------ detectors: SRNet warm start
rep("the cost-guided SRNet-style run starts from the random-key checkpoint of the same stage).",
    "in the cost-guided SRNet-style run every stage starts from the random-key network's best checkpoint of the same stage, so the final cost-guided network is the random-key network of the last stage plus one further stage of up to 120 epochs on cost-guided data). At revision we added an equal-exposure control: the same random-key checkpoint continued through the same last stage on random-key data, with the same learning-rate schedule, epoch cap, patience and checkpoint rule.")
rep("A contrast between two keys counts only if both runs reach", "A contrast between two keys is interpreted only if both runs reach")
rep("and the random-key validation AUC is at least 0.85 in every seed.", "and the random-key validation AUC is at least 0.85 in every seed. This is a pragmatic screening rule against reading under-trained networks; passing it does not show that a detector is optimal.")

# ------------------------------------------------------------------ statistics
between("The primary analysis is descriptive:", r"\section{Experiments and results}", r"""The primary analysis is descriptive: for each contrast we give the seed mean and range of the AUC difference (three seeds; five for detectors A, B, D and S on IXI T2 after the revision) and the 95\% subject-cluster bootstrap interval of each seed (1000 resamples of the test subjects; 500 for the second-round summaries computed from stored scores). Three quantities describe uncertainty, and they answer different questions (Table~\ref{tab:uncertainty}). The subject-cluster bootstrap resamples test subjects and keeps the trained detector fixed. The seed range adds new messages, new keys and a new 80\% draw of the training subjects. The refit-aware bootstrap resamples training and test subjects and refits the detector in every replicate.

For the GA contrast we report the largest reduction in AUC that the lower 95\% bounds do not exclude, taken as the worst lower bound over seeds. This is a summary of the intervals, not a power calculation and not a minimum detectable effect in the power-analysis sense. All intervals are per seed and per contrast. They are not simultaneous, no multiplicity correction is applied, and a statement that every seed's interval excludes zero is descriptive. No equivalence claim is made: a contrast near zero means that no clear difference was measured under the stated conditions, not that two keys are equivalent.

We call a difference practically relevant if its magnitude exceeds 0.02 AUC and the intervals of all seeds exclude zero. The margin was fixed in the claims log before the experiments it governs. It is a convention for this study, chosen to be small against the effects of interest (0.1 to 0.2 AUC) and not smaller than the sampling error of one test set; it is not derived from a clinical or operational requirement, and readers who need a tighter margin can apply it to the reported intervals.

An earlier version of the inference used a Holm step-down correction over 30 primary tests and two one-sided equivalence tests within $\pm0.02$; five of the 30 differences and seven equivalences remained, and with a standard error 1.5 times larger two differences and no equivalence remained, so the equivalence statements rested on the floor and on saturated detectors. We therefore dropped equivalence claims.

\textbf{Confirmatory and later analyses.} Hypotheses and decision rules were written to an append-only claims log before the experiments they cover (Tables~\ref{tab:hypothesis_summary_1}--\ref{tab:hypothesis_summary_3}). The first-round rules are the confirmatory part. The second- and third-round rules were also written before their runs, but after earlier results were known. The foreground checks at $256\times256$, the rule for excluding a failed CNN run and the 0.85 competence threshold were set after results had been seen. Everything added in response to peer review (\textsc{origmix}, seeds 3 and 4, the SRNet-style equal-exposure control, \textsc{gafg}, and the descriptive accounting of payload, image quality and image sources) is post hoc and labelled as such in the log.
\begin{table*}[!tb]
\centering\footnotesize
\caption{Sources of uncertainty. The bound is the largest AUC reduction of the GA key against the random key ($P_1$) that the lower 95\% limits do not exclude, on IXI T2 at 0.01 and 0.02 bpp.}
\label{tab:uncertainty}
\begin{tabular}{@{}p{3.0cm}p{4.2cm}p{2.0cm}p{3.8cm}l@{}}
\toprule
Source & What varies & Detectors & Replicates and seeds & Bound on $P_1$ \\
\midrule
Subject-cluster bootstrap & test subjects; detector fixed & A, D, F & 1000 per seed; A, D: 5 seeds; F: 3 & \rvBoundFixed{} \\
Seed range & messages, keys, 80\% draw of training subjects & A, D & 5 seeds & seed means \rvPADLo{} to \rvPADHi{} \\
Refit-aware bootstrap & training and test subjects; detector refitted & A & 200 per seed, seeds 0--2 & \rvRefitA{} \\
 &  & D & 100 per seed, seeds 0--2 & \rvRefitD{} \\
\bottomrule
\end{tabular}
\end{table*}
""")

# ------------------------------------------------------------------ runtime table in minutes
for old, new in (("Component & Time", "Component & Time (min)"), ("(8 workers) & 30--45 s", "(8 workers) & 0.5--0.8"), ("one payload & 2.5--3.5 min", "one payload & 2.5--3.5"), ("one seed & 27 min", "one seed & 27.0"), ("4186 training pairs & 34--50 min", "4186 training pairs & 34.0--50.0"),
                 ("SRNet-style CNN, 60 epochs & 84 min", "SRNet-style CNN, 60 epochs & 84.0"), ("Yedroudj-Net-style CNN, 60 epochs & 39 min", "Yedroudj-Net-style CNN, 60 epochs & 39.0"), ("one scheme and payload & 1.3--9.8 min", "one scheme and payload & 1.3--9.8"), ("(3 workers) & about 80 min", "(3 workers) & about 80.0")):
    rep(old, new)

# ------------------------------------------------------------------ results: overview and GA
between("Table~\\ref{tab:main} gives the main contrasts for every detector family", r"\begin{table*}[!t]" + "\n\\centering\n\\small\n\\caption{Main contrasts", RT["overview"] + "\n")
rep("The GA key was never measurably more secure than a random key (Fig.~\\ref{fig:heatmap}).", "The GA key was not measurably harder to detect than a random key in any cell we ran (Fig.~\\ref{fig:heatmap}).")
rep(r"it differs in using more PVD pairs (27.0 against 20.0 at 0.01 bpp) and in being slightly more detectable, and in no collection measurably less.", r"it differs in using more PVD pairs (27.0 against 20.0 at 0.01 bpp) and in being slightly more detectable. The comparison $P_1$ therefore mixes position with branch composition, which the next paragraph separates." + "\n\n" + RT["matched"])
rep(r"\caption{AUC differences (seed means) for each contrast and detector, IXI T2, 128$\times$128. Negative values mean harder to detect than the random key.", r"\caption{AUC differences (seed means) for each contrast and detector, IXI T2, 128$\times$128. Negative values mean harder to detect than the random key. The GA contrast shown here is $P_1$, which is not matched on the PVD/LSB mix (Table~\ref{tab:matched} gives the matched comparison).")
rep("The matched control (random positions with the same numbers of PVD and LSB pairs) stayed within $+0.005$ of the random key, so the effect is positional and not a branch-mix effect.", "The matched control (random positions with the same numbers of PVD and LSB pairs) stayed within $+0.005$ of the random key, so the effect is not a branch-mix effect.")

# ------------------------------------------------------------------ maxSRM wording
rep(r"With real maxSRM, given the selection rule (the exact pool of lowest-cost pixels), the gain is gone on IXI T2:", r"With real maxSRM, given the selection rule (the exact pool of lowest-cost pixels), no clear advantage of the cost-guided key remains on IXI T2:")
rep(r"The halving seen with SRM-lite therefore understates the effect of selection-channel knowledge: against a detector that uses the selection rule well, choosing textured pixels from a known pool does not make the stego image harder to detect on this collection.", r"An advantage of up to about 0.03 AUC is still inside the lowest bound, so this is not a demonstration that the effect is exactly zero. It does show that the halving seen with SRM-lite understates what selection-channel knowledge can do against a pool that the detector knows.")

# ------------------------------------------------------------------ CNN paragraph split
rep("The gain that feature detectors see is absent in both seeds, and also", "The gain that feature detectors see is absent in both seeds, and also")
rep("The null depends on the training budget.", "\n\n\\textbf{Training budget.} The null depends on the training budget.")
rep("A Yedroudj-Net-style network (our re-implementation) reached", "\n\n\\textbf{Other architectures.} A Yedroudj-Net-style network (our re-implementation) reached")
rep("Retrained with a payload curriculum it stayed", "Retrained with a payload curriculum it stayed")
rep("The SRNet-style network trained on the random-key set once a fixed recipe", "\n\nThe SRNet-style network trained on the random-key set once a fixed recipe")
rep(r"$^{\ddagger}$Attempt 2, the only valid SRNet-style contrast: payload curriculum with new messages and keys every epoch, the cost-guided run initialised from the random-key checkpoint,", r"$^{\ddagger}$Attempt 2, the only attempt that passed the screening rule: payload curriculum with new messages and keys every epoch, the cost-guided run initialised from the random-key checkpoint at every stage (equal-exposure control in Table~\ref{tab:srnet}),")

# ------------------------------------------------------------------ reference embedders
rep("so this is a comparison of schemes and not of equal change counts.", "so this is a comparison at equal embedded bits (equal payload) and not at equal change counts. At 0.01 bpp HILL carries about 2.1 message bits per changed pixel against 0.56 for the repeated hybrid (Table~\\ref{tab:payload}).")
rep("To compare at equal counts, HILL and S-UNIWARD were run", "To compare at equal change counts, which is not a comparison at equal payload, HILL and S-UNIWARD were run")

# ------------------------------------------------------------------ replication
rep("official scan-level split; random-key AUC 0.993 to 1.000), so the position effect cannot be measured there.", "random-key AUC 0.993 to 1.000), so the position effect cannot be measured there, and these saturated results do not show that position has no effect.")
rep("No scan identifiers exist for CT, so its bootstrap resamples images and its intervals are optimistic.", "No scan identifiers are distributed for CT (Section~\\ref{sec:data}), so its bootstrap resamples images and its intervals are too narrow.")

rep("At 0.01 and 0.02 bpp three of four detectors are saturated on OASIS (JPEG-derived covers) and on CT", "At 0.01 and 0.02 bpp three of four detectors are saturated on OASIS (JPEG-derived covers), as are both detectors run on CT")
# ------------------------------------------------------------------ supporting information
rep(r"\bibliography{plos_bibtex_sample}", "\\section*{Supporting information}\n\\paragraph*{S1 Fig.}\n\\label{S1_Fig}\n\\textbf{Validation AUC during the last training stage of the SRNet-style network.} Original random-key, continued random-key (equal-exposure control) and cost-guided runs, three seeds. The dotted line marks 0.85.\n\n\\bibliography{plos_bibtex_sample}")
# ------------------------------------------------------------------ third round
rep(r"The GA key is more detectable than the foreground random key by \msdPlo{} to \msdPhi{} AUC, so there is no advantage; the pre-registered prediction of a difference within 0.02 failed, in the direction that supports the null.", r"The unrestricted GA key is more detectable than the foreground random key by \msdPlo{} to \msdPhi{} AUC; the pre-registered prediction of a difference within 0.02 failed. That comparison is not made under equal pool constraints, because the GA key can place changes in the empty background, so it is not evidence about the GA objective; the foreground-restricted GA below is.")
rep("The GA key is easier to detect than the foreground random key for every detector, so it gives no advantage here either.", "The unrestricted GA key is easier to detect than the foreground random key for every detector, under unequal pool constraints.")
between(r"\textbf{Networks.} The Yedroudj-style network did not meet", r"\textbf{An independent brain-MRI cohort (BraTS 2020).}", RT["networks"] + "\n")
rep(r"\caption{Foreground-baseline contrasts on MSD and BraTS", r"\caption{Foreground-baseline contrasts on MSD and BraTS (the GA row uses the unrestricted GA key; see Table~\ref{tab:gafg} for the foreground-restricted GA)")
rep(r"\begin{figure*}" + "\n\\centering\n\\includegraphics[width=0.85\\textwidth]{figures/fig_v3_summary.pdf}", r"""\begin{table*}[!tb]
\centering\footnotesize
\caption{Absolute test AUC on the foreground-baseline collections (0.005 bpp, mean of three seeds) with the widest per-seed 95\% subject-cluster bootstrap limits. MSD has 73 test subjects and BraTS \nBratsTestPat{}. The GA key here is unrestricted.}
\label{tab:fgauc}
\input{tables/tab_fgauc.tex}
\end{table*}
\begin{table*}[!tb]
\centering\footnotesize
\caption{Foreground-restricted GA key minus foreground random key (\textsc{gafg} $-$ \textsc{randfg}, 0.005 bpp, seed means, widest per-seed 95\% limits; added at revision, post hoc).}
\label{tab:gafg}
\input{tables/tab_gafg.tex}
\end{table*}
""" + RT["gafg"] + r"""

No competent CNN result is available for MSD or BraTS, and the BraTS test set has \nBratsTestPat{} patients.
\begin{figure*}
\centering
\includegraphics[width=0.85\textwidth]{figures/fig_v3_summary.pdf}""")
rep(r"SRNet-style network on IXI T2 at 0.01 bpp, three seeds, each seed with its 95\% subject-bootstrap interval: the cost-guided key is detected \emph{better} than the random key.", r"SRNet-style network on IXI T2 at 0.01 bpp, three seeds, original protocol (the cost-guided network had one more training stage than the random-key network; see Table~\ref{tab:srnet}), each seed with its 95\% subject-bootstrap interval.")

# ------------------------------------------------------------------ uncertainty section
rep(r"For detector D (seed 0, 60 replicates), $Q_1=-0.201$", r"For detector D (seed 0, first run with 60 replicates), $Q_1=-0.201$")
rep("Refitting therefore does not widen the intervals enough to change a conclusion for either detector.", r"For $Q_1$ refitting does not change any reading. For $P_1$ it widens the range of reductions that cannot be excluded, from \rvBoundFixed{} to \rvRefitD{} AUC (Table~\ref{tab:uncertainty}). The refit-aware bootstrap was not rerun for seeds 3 and 4.")
rep(r"The refit-aware bootstrap for detector D, with three seeds, gives $Q_1$ between \refitQlo{} and \refitQhi{}; the minimum detectable effect is \mdeRefit{} AUC.", r"The refit-aware bootstrap for detector D, with three seeds, gives $Q_1$ between \refitQlo{} and \refitQhi{}; for $P_1$ the largest reduction not excluded is \mdeRefit{} AUC.")
between(r"\textbf{A larger search.} The GA that maximises contrast never helped,", "A GA with a distortion fitness behaves differently when it is given more search.", r"\textbf{A larger search.} For the contrast GA, the largest AUC reduction of $P_1$ that the lower 95\% bounds do not exclude is \rvBoundFixed{} with the detector held fixed (A and D with five seeds, full SRM with three; IXI T2, 0.01 and 0.02 bpp) and \rvRefitD{} with refitted detectors (Table~\ref{tab:uncertainty}). The matched comparison $P_1^{m}$ is less tight (Table~\ref{tab:matched}). ")

# ------------------------------------------------------------------ discussion
rep(r"\textbf{RQ1: the GA key.} A contrast-maximising GA key is not harder to detect than a random key for any detector, payload, collection or modality tested, and against SPAM it is easier to detect.", r"\textbf{RQ1: the GA key.} A contrast-maximising GA key was not measurably harder to detect than a random key for any detector, payload or collection tested, and against SPAM it was easier to detect.")
rep("The data also bound what could have been missed: on IXI T2, for SRM-lite and full SRM, no reduction larger than 0.005 AUC is compatible with the three seeds at 95\\% (0.014 with refitted detectors).", "The intervals also limit what could have been missed: on IXI T2, for SRM-lite and full SRM, reductions larger than \\rvBoundFixed{} AUC lie outside the per-seed 95\\% intervals with the detector fixed, and larger than \\rvRefitD{} with refitting. These are bounds on this comparison, not a proof of equivalence.")
rep(r"It does use more PVD pairs, and is slightly more detectable for that reason (Table~\ref{tab:change}).", RT["rq1_pvd"])
rep("The null therefore applies to the GA designs we tested:", "The negative result therefore applies to the GA designs we tested:")
rep(r"is halved by a reduced selection-channel-aware detector (S) and removed by real maxSRM given the pool ($-0.004$ and $+0.002$),", r"is halved by a reduced selection-channel-aware detector (S) and leaves no clear advantage against real maxSRM given the pool ($-0.004$ and $+0.002$; lowest interval bound $-0.027$),")
between("The CNN null therefore rests on one competent architecture, the residual network;", "The change-reversal analysis (Section~\\ref{sec:mech}) shows why:", RT["rq3_net"] + " ")
rep("The change-reversal analysis (Section~\\ref{sec:mech}) shows why:", "The change-reversal analysis (Section~\\ref{sec:mech}) suggests why:")
rep("and the answer for hand-crafted detectors can be reversed by a better detector.", "and the answer from reduced hand-crafted detectors can change with a stronger one.")
between(r"\textbf{Implications for security practice.}", r"\textbf{Scope of the contribution.}", r"""\textbf{Implications for security practice.} The threat model is the usual one for steganalysis: the detector knows the embedding scheme and the cover source, and is trained on stego and cover images from it, but does not know the message or, except for the key-known check, the key. Under this model we found no measurable security benefit of a contrast-GA key over a random key, so a security claim for such a key needs a detector-based test and not only PSNR or SSIM. A designer who wants lower detectability against feature detectors can choose pixels by a cost map, and should expect the benefit to depend on the detector. An evaluator can use the protocol of Section~\ref{sec:protocol} to check each of these points. These statements concern the 8-bit research images and the detectors evaluated here.

\textbf{What concealment does not provide.} Hiding a record identifier is not confidentiality, authentication or protection of patient information. Confidentiality needs encryption, integrity and authenticity need message authentication or signatures, and neither follows from a low detection rate.

\textbf{Image quality is not clinical integrity.} Both branches of the embedder change only the one or two least significant bits of a pixel, so no pixel moves by more than three grey levels. On the IXI T2 test set the lowest PSNR over four keys and two payloads was \rvPsnrMin{} dB and the lowest SSIM \rvSsimMin{} (Table~\ref{tab:quality}). These numbers describe signal distortion. The source volumes had already been scaled to 8 bits, and we did not test whether segmentation, quantitative measurement, a diagnostic model or a radiologist's reading is unaffected. No claim of clinical safety is made, and embedding in images used for care would need that assessment first.
\begin{table}[!tb]
\centering\footnotesize\setlength{\tabcolsep}{3pt}
\caption{Image quality of stego against cover slices (IXI T2 test set, seed 0).}
\label{tab:quality}
\resizebox{\linewidth}{!}{\input{tables/tab_quality.tex}}
\end{table}

""")
rep("with the modification count and the PVD/LSB mix held fixed, under feature-based,", "with matched controls for the PVD/LSB mix, under feature-based,")

# ------------------------------------------------------------------ protocol
rep("Without the matched control, the cost-guided gain looks like a branch-mix effect.", "Without the matched control, a branch-mix explanation of the cost-guided gain could not be excluded.")
rep("With only SRM-lite features, the key looks highly secure, while real maxSRM removes the gain and a well-trained residual CNN is not fooled.", "With only SRM-lite features the cost-guided key looks much more secure, while against real maxSRM and a well-trained residual CNN no clear advantage remains.")
rep(r"\textbf{Add operator-matched controls:} random positions with the same PVD/LSB (or $\pm1$) counts as the tested key, and a random key restricted to the foreground where the background is empty.", r"\textbf{Add operator-matched controls:} random positions with the same PVD/LSB (or $\pm1$) counts as each tested key, including the optimised one, and, where the background is empty, the same pixel pool for every key compared.")
rep("a network counts only if it is competent (loss plateau, random-key validation AUC of at least 0.85).", "screen networks for competence (for example a loss plateau and a random-key validation AUC of at least 0.85), and give every key the same initialisation and training exposure.")

# ------------------------------------------------------------------ validity matrix + limitations + conclusion
between(r"\section{Limitations}", r"\section*{Data and code availability}", RT["limitations_conclusion"])

# ------------------------------------------------------------------ back matter: availability, ethics move
e0 = s.index(r"\section*{Ethics statement}"); e1 = s.index(r"\section*{Author contributions}")
ethics = s[e0:e1].split("\n", 1)[1].strip(); s = s[:e0] + s[e1:]
rep(r"\subsection{StegMorph-style embedder}", "\\subsection{Ethics statement}\n\\label{sec:ethics}\n" + ethics + "\n\\subsection{StegMorph-style embedder}")
between(r"\section*{Data and code availability}", r"\section*{Author contributions}", r"""\section*{Data and code availability}
All code (embedders, detectors, experiment drivers, split builders, figure, table and macro scripts), subject-split definitions with checksums, random seeds, result files, detection score arrays, the append-only claims log, and the final SRNet-style network checkpoints (the random-key, cost-guided and equal-exposure networks of three seeds) are in the public GitHub repository \url{https://github.com/SarbajitPbappy/StegMorph}, release tag \texttt{plos-r1} (checkpoints are attached to that release). Intermediate-stage checkpoints were not retained; the training scripts regenerate them. The image collections are public, are not redistributed, and are available from the providers: IXI (\url{https://brain-development.org/ixi-dataset/}); OASIS-1 cross-sectional (\url{https://sites.wustl.edu/oasisbrains/home/oasis-1/}); Medical Segmentation Decathlon, Task01 brain tumour (\url{http://medicaldecathlon.com/}); BraTS 2020 training data, Kaggle copy (\url{https://www.kaggle.com/datasets/awsaf49/brats2020-training-data}); and OrganAMNIST in MedMNIST+ (Zenodo, \url{https://zenodo.org/records/10519652}). No new image data were generated.
""")
rep("for drafting and language editing of the manuscript and to assist with writing analysis code.", "for drafting and language editing of the manuscript and of the response to reviewers, and to assist with writing and running analysis code, including the analyses added at revision.")
rep("\\label{tab:payload}\n\\input{tables/tab_payload.tex}", "\\label{tab:payload}\n\\resizebox{\\textwidth}{!}{\\input{tables/tab_payload.tex}}")
rep(r"\begin{tabular}{@{}p{3.0cm}p{4.2cm}p{2.0cm}p{3.8cm}l@{}}", r"\begin{tabular}{@{}p{2.8cm}p{3.8cm}p{1.5cm}p{3.4cm}p{2.6cm}@{}}")
# SRNet: point the main table to the equal-exposure control
rep("CNN$^{b}$: SRNet-style network, cost-guided row only", "CNN$^{b}$: SRNet-style network in the original protocol with unequal training (equal-exposure control in Table~\\ref{tab:srnet}), cost-guided row only")
rep("Intermediate-stage checkpoints were not retained; the training scripts regenerate them.", "Checkpoints of earlier training stages are not part of the release; the training scripts regenerate them.")
open("Overleaf/article/plos_latex_template.tex", "w").write(s)
print("manuscript written")
