# R1-C (revision, reviewer-requested, post hoc): foreground GA against foreground random key. Run from the project root.
cd "$(dirname "$0")/../.."; source .venv_py314/bin/activate
export NPROC=6 NW=3 ENGINE=np PAY=0.005 SCH=RANDFG,GAFG
for D in msdt2 bratst2; do for s in 0 1 2; do
  DS=$D DETS=A,D OUT=results/e53_gafg/$D python code/exp24.py $s > results/e53_gafg/$D/AD_seed$s.log 2>&1
  DS=$D DETS=F,M OUT=results/e53_gafg/$D python code/exp37_fullsrm.py $s > results/e53_gafg/$D/FM_seed$s.log 2>&1
done; done; echo done > results/e53_gafg/done.txt
