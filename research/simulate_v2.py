"""Reproducible diagnostic simulation. This is a toy model, not recovered ancient rules.
Run with CODEX_PRIMARY_RUNTIME_PYTHON simulate_v2.py.
Fixed protocol: 500 paired seeds x 2 move-range variants; 8x8 grid, 60 random
counters, sandwich capture, random legal moves, hard cap 3000 movement turns.
"""
import csv, json, statistics, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import experiment as model
model.CAP=3000
N=500
rows=[model.play(seed,mode) for seed in range(1,N+1) for mode in ('adjacent','rook')]
with (HERE/'simulation_500x2_cap3000.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={}
for mode in ('adjacent','rook'):
    data=[r for r in rows if r['mode']==mode]
    summary[mode]={
      'n':len(data),
      'termination':{k:sum(r['end_reason']==k for r in data) for k in ('no_pieces','no_legal_move','turn_cap')},
      'turns_median':statistics.median(r['movement_turns'] for r in data),
      'captures_mean_total':round(statistics.mean(r['white_captures']+r['black_captures'] for r in data),3),
      'pieces_remaining_mean_total':round(statistics.mean(r['white_remaining']+r['black_remaining'] for r in data),3),
      'first_player_counts':{k:sum(r['first_player']==k for r in data) for k in ('white','black')},
    }
(HERE/'simulation_500x2_cap3000_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
