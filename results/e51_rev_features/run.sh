# R1-A (revision, reviewer-requested, post hoc). Run from the project root.
cd "$(dirname "$0")/../.."; source .venv_py314/bin/activate
export NPROC=8 SCH=RANDSEQ,ORIG,M:ORIG,COSTKEY,COSTMIX,ANTIKEY,ANTIMIX DETS=A,B,D,S PAY=0.01,0.02 OUT=results/e51_rev_features
for s in 0 1 2 3 4; do [ -f $OUT/e24_seed$s.json ] && grep -q "^DONE" $OUT/seed$s.log || python code/exp24.py $s > $OUT/seed$s.log 2>&1; done; echo done > $OUT/done.txt
