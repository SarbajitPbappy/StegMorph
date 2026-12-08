# R1-E. Run from the project root.
cd "$(dirname "$0")/../.."; source .venv_py314/bin/activate
export NPROC=${NPROC:-3} PAY=0.005 SCH=RANDFG,ORIG,COSTFG DETS=A,D
for D in msdt2 bratst2; do for s in 0 1 2; do DS=$D OUT=results/e55_fg_auc/$D python code/exp24.py $s > results/e55_fg_auc/$D/seed$s.log 2>&1; done; done; echo done > results/e55_fg_auc/done.txt
