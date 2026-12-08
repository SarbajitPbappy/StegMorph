# R1-B (revision, reviewer-requested, post hoc): SRNet-style equal-exposure control. Run from the project root.
cd "$(dirname "$0")/../.."; source .venv_py314/bin/activate
export NPROC=6
for s in 0 1 2; do [ -f results/e52_srnet_equal/srnet_RANDSEQ_s${s}_cont.json ] || python code/exp52_srnet_equal.py $s >> results/e52_srnet_equal/run.out 2>&1; done; echo done > results/e52_srnet_equal/done.txt
