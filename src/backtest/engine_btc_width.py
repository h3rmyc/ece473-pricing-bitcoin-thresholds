import os,sys,glob,re
CAP=float(os.environ.get('CAP','2000'));W=int(os.environ.get('W','1000'));QQ=float(os.environ.get('QQ','0.1'))
src=open('src/backtest/engine_btc.py').read()
src=src.replace('ud+d>2000','ud+d>CAP').replace('Q=0.1;N=200',f'Q={QQ};N=200').replace('K-1000','K-W').replace('K+1000','K+W').replace('(K-W)','(K-W)')
src=src.replace("lo=K-W,hi=K+W","lo=K-W,hi=K+W")
exec(src)
EX=sorted(glob.glob('data/raw/cb500_0*/*/'))
_dq=dq
def dq(ddir,day,k,capture):
    out=_dq(ddir,day,k,capture)
    if out:return out
    for d in EX:
        out=_dq(d.rstrip('/'),day,k,capture)
        if out:return out
    return []
