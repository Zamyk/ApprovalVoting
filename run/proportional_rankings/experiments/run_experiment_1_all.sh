source venv/bin/activate 2>/dev/null || source .venv/bin/activate 2>/dev/null || true

PYTHON_CMD="python3.11"
if ! command -v python3.11 &> /dev/null; then
    PYTHON_CMD="python3"
fi

nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_2_geometric > output.proportional_rankings.experiment_1_2_geometric.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_5_4_geometric > output.proportional_rankings.experiment_1_5_4_geometric.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_10_geometric > output.proportional_rankings.experiment_1_10_geometric.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_av > output.proportional_rankings.experiment_1_av.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_bestof > output.proportional_rankings.experiment_1_bestof.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_greedycc > output.proportional_rankings.experiment_1_greedycc.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_phragmen > output.proportional_rankings.experiment_1_phragmen.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_revseqpav > output.proportional_rankings.experiment_1_revseqpav.log 2>&1 &
nohup nice -n 19 $PYTHON_CMD -m papers.proportional_rankings.experiments.experiment_1_seqpav > output.proportional_rankings.experiment_1_seqpav.log 2>&1 &

deactivate 2>/dev/null || true