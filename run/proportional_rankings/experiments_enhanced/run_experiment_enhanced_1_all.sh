source venv/bin/activate 2>/dev/null || source .venv/bin/activate 2>/dev/null || true

PYTHON_CMD="python3.11"
if ! command -v python3.11 &> /dev/null; then
    PYTHON_CMD="python3"
fi

nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_2_geometric > output.proportional_rankings.experiment_1_datasets_2_2_geometric_2.log 2>&1 &
nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_5_4_geometric > output.proportional_rankings.experiment_1_datasets_2_5_4_geometric_2.log 2>&1 &
nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_10_geometric > output.proportional_rankings.experiment_1_datasets_2_10_geometric_2.log 2>&1 &
nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_av > output.proportional_rankings.experiment_1_datasets_2_av_2.log 2>&1 &
#nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_bestof > output.proportional_rankings.experiment_1_datasets_2_bestof_2.log 2>&1 &
#nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_greedycc > output.proportional_rankings.experiment_1_datasets_2_greedycc_2.log 2>&1 &
#nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_phragmen > output.proportional_rankings.experiment_1_datasets_2_phragmen_2.log 2>&1 &
#nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_revseqpav > output.proportional_rankings.experiment_1_datasets_2_revseqpav_2.log 2>&1 &
#nohup nice -n 0 $PYTHON_CMD -m papers.proportional_rankings.experiments_enhanced.experiment_1_datasets_2_seqpav > output.proportional_rankings.experiment_1_datasets_2_seqpav_2.log 2>&1 &

deactivate 2>/dev/null || true