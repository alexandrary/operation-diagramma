"""Versioned diagnostic simulator for OPERATION DIAGRAMMA.
This is a hypothetical Polis-like scenario, not an ancient rules reconstruction.
All parameters below are experimental conveniences unless separately sourced.
"""
import csv, json, random, statistics
from pathlib import Path
N=8
CENTER={27,28,35,36}
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
SEEDS=range(1,501)
MODES=('adjacent','rook')
TURN_CAP=3000

def step(i,dr,dc):
 r,c=divmod(i,N);r+=dr;c+=dc
 return r*N+c if 0<=r<N and 0<=c<N else None

def legal(board,player,mode):
 moves=[]
 for i,p in enumerate(board):
  if p!=player:continue
  for dr,dc in DIRECTIONS:
   j=step(i,dr,dc)
   while j is not None and board[j]==0:
    moves.append((i,j))
    if mode=='adjacent':break
    j=step(j,dr,dc)
 return moves

def move(board,player,i,j):
 board[i]=0;board[j]=player;captured=[]
 for dr,dc in DIRECTIONS:
  a=step(j,dr,dc);b=None if a is None else step(a,dr,dc)
  if a is not None and b is not None and board[a]==-player and board[b]==player:captured.append(a)
 for a in captured:board[a]=0
 return len(captured)

def initial(seed):
 rng=random.Random(seed);board=[0]*64
 # Scenario assumption: a tied opening die is rerolled; the higher roll chooses first.
 while True:
  a,b=rng.randint(1,6),rng.randint(1,6)
  if a!=b:break
 first=1 if a>b else -1
 spots=[i for i in range(64) if i not in CENTER];rng.shuffle(spots)
 for k,i in enumerate(spots):board[i]=first if k%2==0 else -first
 return board,first

def play(seed,mode,cap=TURN_CAP):
 board,player=initial(seed);first=player;rng=random.Random(seed+100000)
 captures={1:0,-1:0};turns=0;reason='turn_cap'
 while turns<cap:
  if board.count(player)==0:reason='no_pieces';break
  moves=legal(board,player,mode)
  if not moves:reason='no_legal_move';break
  i,j=rng.choice(moves);captures[player]+=move(board,player,i,j);turns+=1
  assert board.count(1)==30-captures[-1] and board.count(-1)==30-captures[1]
  if board.count(-player)==0:reason='no_pieces';break
  player=-player
 white,black=board.count(1),board.count(-1)
 # No adjudicated historical winner: record terminal state and optional elimination-only outcome separately.
 candidate='white' if black==0 and white>0 else 'black' if white==0 and black>0 else 'draw' if white==black==0 else 'undetermined'
 return {'model_version':'DIAGRAMMA-v2','seed':seed,'mode':mode,'first_player':'white' if first==1 else 'black','movement_turns':turns,'white_captures':captures[1],'black_captures':captures[-1],'white_remaining':white,'black_remaining':black,'end_reason':reason,'censored':reason=='turn_cap','candidate_winner_if_elimination_rule':candidate}

def check_invariants():
 b=[0]*64;b[9]=1;b[11]=-1;b[12]=1
 assert (9,10) in legal(b,1,'adjacent') and (9,13) not in legal(b,1,'rook')
 assert move(b,1,9,10)==1 and b[11]==0
 b=[0]*64;b[8]=1;b[10]=-1;assert (8,11) not in legal(b,1,'rook')
 for seed in range(10):
  b,p=initial(seed);assert b.count(1)==b.count(-1)==30 and all(b[i]==0 for i in CENTER)
 assert play(1,'adjacent')==play(1,'adjacent')

if __name__=='__main__':
 check_invariants();here=Path(__file__).parent
 rows=[play(seed,mode) for seed in SEEDS for mode in MODES]
 with (here/'simulation_v2_500x2.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 summary={}
 for mode in MODES:
  data=[r for r in rows if r['mode']==mode]
  summary[mode]={'n':len(data),'terminal_reasons':{k:sum(r['end_reason']==k for r in data) for k in ('no_pieces','no_legal_move','turn_cap')},'censored_n':sum(r['censored'] for r in data),'turns_median':statistics.median(r['movement_turns'] for r in data),'captures_mean_total':round(statistics.mean(r['white_captures']+r['black_captures'] for r in data),3),'first_player_counts':{k:sum(r['first_player']==k for r in data) for k in ('white','black')}}
 (here/'simulation_v2_500x2_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(summary,ensure_ascii=False,indent=2))
