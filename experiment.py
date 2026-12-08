"""DIAGRAMMA: reproducible computational pilot, not historical evidence.
Python 3, standard library only. Run: python experiment.py
"""
import csv, random, statistics
from pathlib import Path
N=8
CENTER={27,28,35,36}
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
CAP=300
TRIALS=100

def step(i,dr,dc):
    r,c=divmod(i,N); r+=dr; c+=dc
    return r*N+c if 0<=r<N and 0<=c<N else None

def legal(board,player,mode):
    out=[]
    for i,p in enumerate(board):
        if p!=player: continue
        for dr,dc in DIRECTIONS:
            j=step(i,dr,dc)
            while j is not None and board[j]==0:
                out.append((i,j))
                if mode=='adjacent': break
                j=step(j,dr,dc)
    return out

def move(board,player,i,j):
    board[i]=0; board[j]=player; captured=[]
    for dr,dc in DIRECTIONS:
        a=step(j,dr,dc)
        b=None if a is None else step(a,dr,dc)
        if a is not None and b is not None and board[a]==-player and board[b]==player:
            captured.append(a)
    for a in captured: board[a]=0
    return len(captured)

def initial(seed):
    rng=random.Random(seed); board=[0]*64
    # Simulate opposed die rolls; ties rerolled (implementation convention).
    while True:
        a,b=rng.randint(1,6),rng.randint(1,6)
        if a!=b: break
    first=1 if a>b else -1
    spots=[i for i in range(64) if i not in CENTER]; rng.shuffle(spots)
    for k,i in enumerate(spots): board[i]=first if k%2==0 else -first
    return board,first

def play(seed,mode):
    board,player=initial(seed); rng=random.Random(seed+100000); first=player
    captures={1:0,-1:0}; turns=0; reason='turn_cap'
    while turns<CAP:
        if board.count(player)==0: reason='no_pieces'; break
        moves=legal(board,player,mode)
        if not moves: reason='no_legal_move'; break
        i,j=rng.choice(moves)
        captures[player]+=move(board,player,i,j); turns+=1
        assert board.count(1)==30-captures[-1] and board.count(-1)==30-captures[1]
        if board.count(-player)==0: reason='no_pieces'; break
        player=-player
    white,black=board.count(1),board.count(-1)
    winner='unfinished' if reason=='turn_cap' else ('white' if white>black else 'black' if black>white else 'draw')
    return dict(seed=seed,mode=mode,first_player='white' if first==1 else 'black',movement_turns=turns,white_captures=captures[1],black_captures=captures[-1],white_remaining=white,black_remaining=black,end_reason=reason,winner=winner)

def tests():
    b=[0]*64; b[9]=1; b[11]=-1; b[12]=1
    assert (9,10) in legal(b,1,'adjacent') and (9,13) not in legal(b,1,'rook')
    assert move(b,1,9,10)==1 and b[11]==0
    b=[0]*64; b[8]=1; b[10]=-1
    assert (8,9) in legal(b,1,'rook') and (8,11) not in legal(b,1,'rook')
    b=[0]*64; b[9]=1; b[16]=-1; b[18]=-1
    # Moving between enemies does not capture the mover.
    assert move(b,1,9,17)==0 and b[17]==1
    for s in range(10):
        b,p=initial(s); assert b.count(1)==b.count(-1)==30 and all(b[i]==0 for i in CENTER)
    assert play(1,'adjacent')==play(1,'adjacent')

if __name__=='__main__':
    tests(); out=Path(__file__).parent
    rows=[play(seed,mode) for seed in range(1,TRIALS+1) for mode in ('adjacent','rook')]
    with (out/'pilot_results.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for mode in ('adjacent','rook'):
        a=[r for r in rows if r['mode']==mode]; finished=[r for r in a if r['winner']!='unfinished']; print(mode, 'n',len(a),'finished',len(finished),'mean_turns_including_cap',round(statistics.mean(r['movement_turns'] for r in a),2),'mean_captures',round(statistics.mean(r['white_captures']+r['black_captures'] for r in a),2),'ends', {k:sum(r['end_reason']==k for r in a) for k in ('no_pieces','no_legal_move','turn_cap')},'median_finished_turns',statistics.median(r['movement_turns'] for r in finished) if finished else None)
