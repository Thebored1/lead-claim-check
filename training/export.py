"""weights-only shrinking: a verdict never depends on the other sentences in the batch.  export2.py src out bits"""
import sys,os,torch,shutil,onnx,onnxruntime
from transformers import AutoModelForSequenceClassification as M
from onnxruntime.quantization import quantize_dynamic,QuantType
def pack(a,b,bits,B=32):
    import numpy as np
    from onnx import numpy_helper as nh,helper as h
    g=onnx.load(a);I={i.name:i for i in g.graph.initializer};use={};half=1<<(bits-1)
    for n in g.graph.node:
        for i in n.input:use[i]=use.get(i,0)+1
    for k,n in enumerate(list(g.graph.node)):
        if n.op_type!="MatMul" or n.input[1] not in I:continue
        w=nh.to_array(I[n.input[1]]).astype(np.float32)
        if w.ndim!=2:continue
        K,N=w.shape;nb=-(-K//B);x=np.zeros((N,nb*B),np.float32);x[:,:K]=w.T;x=x.reshape(N,nb,B)
        i=np.abs(x).argmax(-1);m=np.take_along_axis(x,i[...,None],-1)[...,0];sc=m/-half;sc[sc==0]=1
        q=np.clip(np.round(x/sc[...,None])+half,0,2*half-1).astype(np.uint8)
        if bits==4:q=q[...,0::2]|(q[...,1::2]<<4)
        nm=n.name or f"mm{k}";g.graph.initializer.extend([nh.from_array(q,nm+"_q"),nh.from_array(sc.reshape(-1).astype(np.float32),nm+"_s")])
        new=h.make_node("MatMulNBits",[n.input[0],nm+"_q",nm+"_s"],list(n.output),name=nm+"_nb",domain="com.microsoft",K=K,N=N,bits=bits,block_size=B,accuracy_level=1)
        old=n.input[1];g.graph.node.remove(n);g.graph.node.insert(k,new);use[old]-=1
        if not use[old]:g.graph.initializer.remove(I[old])
    if not any(o.domain=="com.microsoft" for o in g.opset_import):g.opset_import.append(h.make_opsetid("com.microsoft",1))
    onnx.save(g,b)
src,out,bits=sys.argv[1],sys.argv[2],int(sys.argv[3]);os.makedirs(out,exist_ok=True);m=M.from_pretrained(src,attn_implementation="eager").eval();x=torch.ones(2,16,dtype=torch.long)
class W(torch.nn.Module):
    def __init__(s,m):super().__init__();s.m=m
    def forward(s,input_ids,attention_mask):return s.m(input_ids=input_ids,attention_mask=attention_mask).logits
ax={k:{0:"b",1:"s"} for k in("input_ids","attention_mask")}
torch.onnx.export(W(m),(x,x),out+"/fp.onnx",input_names=list(ax),output_names=["logits"],dynamic_axes={**ax,"logits":{0:"b"}},opset_version=17,dynamo=False)
if bits==32:os.replace(out+"/fp.onnx",out+"/model.onnx")
else:
    quantize_dynamic(out+"/fp.onnx",out+"/g.onnx",weight_type=QuantType.QInt8,per_channel=True,op_types_to_quantize=["Gather"])
    pack(out+"/g.onnx",out+"/model.onnx",bits);os.remove(out+"/fp.onnx");os.remove(out+"/g.onnx")
shutil.copy(src+"/tokenizer.json",out);print(out,onnxruntime.__version__,{f:os.path.getsize(out+"/"+f) for f in os.listdir(out)})
