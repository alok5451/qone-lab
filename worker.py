import json,os,subprocess,datetime,urllib.request
RPC="https://rpc.hyperliquid.xyz/evm"
VAULT="0xd18209B34631F6197C6401a35cEcC4a7e8D082eC"
WALL="0xC27fe54639F6868e91b36339088b8Cca8c750Aa1"
TOK="0x4F9E014f620D83b08342C8BDFf3043fb2220b727"
Q=12289; N=512
def cast(*a):
    return subprocess.run(["cast",*a],capture_output=True,text=True).stdout.strip()
def zeta():
    for a in range(2,Q):
        if pow(a,(Q-1)//2,Q)!=1 and pow(a,(Q-1)//3,Q)!=1: return pow(a,12,Q)
Z=zeta(); ZI=pow(Z,-1,Q); ODD=[pow(Z,2*k+1,Q) for k in range(N)]
def inverse(v):
    ni=pow(N,-1,Q); o=[]
    for j in range(N):
        acc=0
        for k in range(N):
            acc=(acc+v[k]*pow(pow(ZI,2*k+1,Q),j,Q))%Q
        o.append(acc*ni%Q)
    return o
t=datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
out={"ts":t}
try:
    raw=cast("call",VAULT,"falconPubKey(address)(bytes)",WALL,"--rpc-url",RPC)
    b=bytes.fromhex(raw.replace("0x","").strip())
    w=[int.from_bytes(b[64+32*i:96+32*i],"big") for i in range(32)]
    hat=[(x>>(16*l))&0xffff for x in w for l in range(16)]
    assert all(x<Q for x in hat)
    mag=sorted(min(x,Q-x) for x in hat)
    out.update({"pubkey":b.hex(),"h":inverse(hat),"median":mag[N//2],
      "below100":sum(1 for m in mag if m<100),"weak20":mag[:20],
      "nonce":int(cast("call",VAULT,"nonce(address)(uint256)",WALL,"--rpc-url",RPC)),
      "vaultBal":int(cast("call",VAULT,"tokenBalance(address,address)(uint256)",TOK,WALL,"--rpc-url",RPC))})
except Exception as e:
    out["error"]=str(e)
os.makedirs("results",exist_ok=True)
open("results/%s.json"%t,"w").write(json.dumps(out,indent=1))
open("results/latest.txt","w").write("results/%s.json"%t)
subprocess.run(["git","add","-A"],check=True)
subprocess.run(["git","commit","-qm",t],check=True)
subprocess.run(["git","push","-q"],check=True)
