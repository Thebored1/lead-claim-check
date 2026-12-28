import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sys,time,random,torch,json,os
from transformers import AutoTokenizer,AutoModelForSequenceClassification as M,get_linear_schedule_with_warmup as sch
import dataset as ds
base,out,ep,lr=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]);bs=32;MB=int(os.environ.get("MB","32"))
dev_="cuda" if len(sys.argv)>5 and sys.argv[5]=="cuda" else "cpu"
torch.set_num_threads(6);torch.manual_seed(0);random.seed(0)
tok=AutoTokenizer.from_pretrained(base);m=M.from_pretrained(base,num_labels=4,ignore_mismatched_sizes=True).to(dev_)
from facts import encode
D=ds.dev();FULL=os.environ.get("FULL");DX=[(*encode(t,r),l,n,t) for n,r,t,l in D]
def enc(b):return tok([x[1] for x in b],[x[0] for x in b],truncation="only_second",max_length=200,padding=True,return_tensors="pt").to(dev_)
def ev(tag):
    m.eval();P=[]
    with torch.no_grad():
        for i in range(0,len(DX),64):P+=m(**enc(DX[i:i+64])).logits.softmax(-1).tolist()
    m.train();lie=[p[2]+p[3] for p in P];T=[x[2]=="false" for x in DX]
    res={}
    for x,l,t in zip(DX,lie,T):
        a=res.setdefault(x[3],[0,0,0,0]);a[1 if t else 3]+=1
        if t and l<.5:a[0]+=1
        if not t and l>=.5:a[2]+=1
    # best threshold: errors at zero-lie-pass
    z=min(l for l,t in zip(lie,T) if t);print(tag,"lies passed/lies honest blocked/honest",res,"total",[sum(v[i] for v in res.values()) for i in range(4)],flush=True)
    return P
eps=[ds.build(seed=e+int(os.environ.get("SEEDBASE","0")))+(ds.old_rows() if FULL else []) for e in range(ep)]
for e in eps:random.shuffle(e);N=sum(len(e)//bs+1 for e in eps);opt=torch.optim.AdamW(m.parameters(),lr=lr,weight_decay=.01);sc=sch(opt,N//12,N);s=0;t0=time.time();ema={k:v.detach().clone() for k,v in m.state_dict().items()}
W=torch.tensor([1.,1.,1.,1.]).to(dev_)
for e,data in enumerate(eps):
    ch=[data[i:i+bs*20] for i in range(0,len(data),bs*20)];B=[]
    for c in ch:
        c.sort(key=lambda x:len(x[0])+len(x[1]));B+=[c[i:i+bs] for i in range(0,len(c),bs)]
    random.shuffle(B);tot=0
    for i,b in enumerate(B):
        L=0
        for q in range(0,len(b),MB):
            c=b[q:q+MB]
            with torch.autocast(dev_,torch.bfloat16,enabled=dev_=="cuda"):z=m(**enc(c)).logits
            l=torch.nn.functional.cross_entropy(z.float(),torch.tensor([x[2] for x in c]).to(dev_),label_smoothing=.03)*len(c)/len(b);l.backward();L+=l.item()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1);opt.step();sc.step();opt.zero_grad();s+=1;tot+=L
        dk=min(.999,(1+s)/(10+s))
        with torch.no_grad():
            for k,v in m.state_dict().items():
                if v.dtype.is_floating_point:ema[k].mul_(dk).add_(v,alpha=1-dk)
        if s%200==0:print(f"step {s}/{N} loss {tot/(i+1):.3f} {time.time()-t0:.0f}s",flush=True)
    ev(f"== epoch {e+1}");m.save_pretrained(out);tok.save_pretrained(out)
m.load_state_dict(ema);m.save_pretrained(out);P=ev("== final");json.dump([dict(set=x[3],label=x[2],text=x[4],enc=x[1],p=p) for x,p in zip(DX,P)],open(out+"/dev.json","w"),indent=0)
