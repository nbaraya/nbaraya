#!/bin/bash
# run_all.sh python pop.npz outdir     (single core; about 100 CPU-minutes)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; cd "$(dirname "$0")"; S=20261228
#            generator n    R    M  RM   B   RB
run(){ [ -f "$3/$4_$5.npz" ] || $1 simulate.py $2 $3 $4 $5 $6 $7 $8 $9 ${10} $S; }
for n in 1000 500 5000; do run $1 $2 $3 saturated $n 1000 10 1000 100 1000; done
run $1 $2 $3 cart 1000 2500 10 2500 100 1000
run $1 $2 $3 logit 1000 1000 10 1000 100 1000
run $1 $2 $3 chowliu 1000 1000 10 1000 100 1000
for g in cart logit chowliu; do for n in 500 5000; do run $1 $2 $3 $g $n 1000 10 1000 0 0; done; done
run $1 $2 $3 arf 500 1000 0 0 0 0
run $1 $2 $3 arf 5000 1000 0 0 0 0
run $1 $2 $3 arf 1000 1000 10 200 50 100
[ -f "$3/numeric_1000.npz" ] || $1 numeric_sensitivity.py $2 $3 1000 1000 $S
echo ALLDONE
