"""drop vocabulary entries the checker never needs: trim.py src out keep_first_N"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json,sys,os,torch,glob
from transformers import AutoModelForSequenceClassification as M,AutoTokenizer
from tokenizers import Tokenizer
src,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);os.makedirs(out,exist_ok=True)
t=json.load(open(src+"/tokenizer.json"));V=t["model"]["vocab"];assert t["model"]["type"]=="Unigram"
tok=Tokenizer.from_file(src+"/tokenizer.json");used=set()
import dataset as ds
rows=ds.build(seed=1)  # words seen in training text only, never the exams
for a,b,*_ in rows:used.update(tok.encode(a).ids);used.update(tok.encode(b).ids)
lat=lambda s:all(ord(c)<0x250 or c=="▁" or 0x2010<=ord(c)<=0x20AC for c in s)
sp={x["id"] for x in t["added_tokens"]}
keep=[i for i,(w,_) in enumerate(V) if i in sp or i in used or (lat(w) and (i<N or len(w.strip("▁"))<=1))]
new={o:n for n,o in enumerate(keep)};t["model"]["vocab"]=[V[i] for i in keep];t["model"]["unk_id"]=new[t["model"]["unk_id"]]
extra=[x for x in t["added_tokens"] if x["id"]>=len(V)];rowsid=list(keep)
for x in t["added_tokens"]:
    if x["id"] in new:x["id"]=new[x["id"]]
    else:rowsid.append(x["id"]);x["id"]=len(rowsid)-1
def fix(o):
    if isinstance(o,dict):
        if "ids" in o and "tokens" in o:o["ids"]=[{**new,**{r:i for i,r in enumerate(rowsid)}}[i] for i in o["ids"]]
        for v in o.values():fix(v)
    elif isinstance(o,list):
        for v in o:fix(v)
fix(t["post_processor"]);json.dump(t,open(out+"/tokenizer.json","w"),ensure_ascii=False,separators=(",",":"))
m=M.from_pretrained(src);e=m.get_input_embeddings();w=e.weight.data[torch.tensor(rowsid)];ne=torch.nn.Embedding(len(rowsid),w.shape[1],padding_idx=rowsid.index(0));ne.weight.data=w;m.set_input_embeddings(ne);m.config.vocab_size=len(rowsid);m.save_pretrained(out);print("kept",len(rowsid),"of",e.weight.shape[0])
