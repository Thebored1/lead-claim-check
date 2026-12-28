"""student learns from the labels and from bigger teachers' probabilities
usage: distill.py base out epochs lr teacher[,teacher...]   (FULL=1 also trains on the old test sets)"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sys,time,random,torch,json,os
from transformers import AutoTokenizer,AutoModelForSequenceClassification as M,get_linear_schedule_with_warmup as sch
import dataset as ds
from facts import encode
base,out,ep,lr,teach=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),sys.argv[5].split(",");bs=32;D="cuda";ML=200
torch.manual_seed(1);random.seed(1);LAB={"false":2,"true":0,"ok":0,"no_claim":1}
DX=[(*encode(t,r),l,n,t) for n,r,t,l in ds.dev()]
def batch(tok,b):return tok([x[1] for x in b],[x[0] for x in b],truncation="only_second",max_length=ML,padding=True,return_tensors="pt").to(D)
def probs(p,X):
    tok=AutoTokenizer.from_pretrained(p);m=M.from_pretrained(p).to(D).eval();o=sorted(range(len(X)),key=lambda i:len(X[i][0])+len(X[i][1]));R=torch.zeros(len(X),4)
    with torch.no_grad(),torch.autocast(D,torch.bfloat16):
        for i in range(0,len(o),128):R[o[i:i+128]]=(m(**batch(tok,[X[j] for j in o[i:i+128]])).logits.float()/1.5).softmax(-1).cpu()
    del m;torch.cuda.empty_cache();return R
eps=[ds.build(seed=100+e,nsyn=3000,ntrans=3) for e in range(ep)]
if os.environ.get("FULL"):
    for e in eps:e+=ds.old_rows()
allx=[x for e in eps for x in e];uniq={};[uniq.setdefault((x[0],x[1]),len(uniq)) for x in allx];U=[(a,b) for a,b in uniq];print(len(allx),"rows",len(U),"unique",flush=True)
T=sum(probs(t,U) for t in teach)/len(teach);lab={uniq[(x[0],x[1])]:x[2] for x in allx};y=torch.tensor([lab[i] for i in range(len(U))])
lie=T[:,2:].sum(1)>=.5;print("teacher disagrees with label (pass/lie):",((y>=2)!=lie).float().mean().item(),flush=True)
json.dump([dict(text=U[i][1],facts=U[i][0],label=int(y[i]),lie=float(T[i,2:].sum())) for i in range(len(U)) if (y[i]>=2)!=lie[i]],open(out.replace("/","/dis_")+".json","w"),indent=0)
tok=AutoTokenizer.from_pretrained(base);m=M.from_pretrained(base,num_labels=4,ignore_mismatched_sizes=True).to(D)
def ev(tag):
    m.eval();P=[]
    with torch.no_grad():
        for i in range(0,len(DX),64):P+=m(**batch(tok,DX[i:i+64])).logits.softmax(-1).tolist()
    m.train();a=sum(x[2]=="false" and p[2]+p[3]<.5 for x,p in zip(DX,P));b=sum(x[2]!="false" and p[2]+p[3]>=.5 for x,p in zip(DX,P));print(tag,"total",[a,208,b,211],flush=True);return P
N=sum(len(e)//bs+1 for e in eps);opt=torch.optim.AdamW(m.parameters(),lr=lr,weight_decay=.01);sc=sch(opt,N//15,N);s=0;t0=time.time();ema={k:v.detach().clone() for k,v in m.state_dict().items()}
for e,data in enumerate(eps):
    random.shuffle(data);B=[]
    for i in range(0,len(data),bs*20):c=sorted(data[i:i+bs*20],key=lambda x:len(x[0])+len(x[1]));B+=[c[j:j+bs] for j in range(0,len(c),bs)]
    random.shuffle(B)
    for b in B:
        ix=[uniq[(x[0],x[1])] for x in b];q=T[ix].to(D);h=torch.nn.functional.one_hot(torch.tensor([x[2] for x in b]),4).float().to(D);tgt=.5*q+.5*h
        with torch.autocast(D,torch.bfloat16):z=m(**batch(tok,b)).logits
        l=-(tgt*z.float().log_softmax(-1)).sum(-1).mean();l.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1);opt.step();sc.step();opt.zero_grad();s+=1;dk=min(.999,(1+s)/(10+s))
        with torch.no_grad():
            for k,v in m.state_dict().items():
                if v.dtype.is_floating_point:ema[k].mul_(dk).add_(v,alpha=1-dk)
        if s%400==0:print(f"step {s}/{N} loss {l.item():.3f} {time.time()-t0:.0f}s",flush=True)
    ev(f"== epoch {e+1}")
m.load_state_dict(ema);os.makedirs(out,exist_ok=True);m.save_pretrained(out);tok.save_pretrained(out);P=ev("== final");json.dump([dict(set=x[3],label=x[2],text=x[4],enc=x[1],p=p) for x,p in zip(DX,P)],open(out+"/dev.json","w"),indent=0)
