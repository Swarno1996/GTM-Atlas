"""Render an n8n workflow JSON as a readable flow outline. Usage: describe.py file.json [maxparam]"""
import json, sys
def short(t): return t.split(".")[-1]
def desc(p, maxp=160):
    d=json.load(open(p,encoding="utf-8"))
    if isinstance(d,list): d=d[0]
    nodes={n["name"]:n for n in d.get("nodes",[]) if isinstance(n,dict) and "name" in n}
    conn=d.get("connections") or {}
    out=[f"# {d.get('name')}"]
    notes=[n["parameters"].get("content","") for n in nodes.values() if short(n.get("type",""))=="stickyNote"]
    if notes: out.append("NOTES: "+" / ".join(x.replace("\n"," ")[:400] for x in notes)[:1200])
    for name,n in nodes.items():
        t=short(n.get("type",""))
        if t=="stickyNote": continue
        prm=n.get("parameters",{}) or {}
        keys=[]
        for k in ("operation","resource","url","method","rule","jsCode","text","promptType","options","conditions","amount","unit","path","model","modelId","systemMessage","schemaType","jsonSchemaExample","assignments","fieldToSplitOut","batchSize","mode","event","triggerOn"):
            if k in prm:
                v=json.dumps(prm[k],ensure_ascii=False) if not isinstance(prm[k],str) else prm[k]
                keys.append(f"{k}={v[:maxp]}")
        if "options" in prm and isinstance(prm["options"],dict) and "systemMessage" in prm["options"]:
            keys.append("sys="+prm["options"]["systemMessage"][:maxp])
        nxt=[]
        for kind,lst in (conn.get(name) or {}).items():
            for i,b in enumerate(lst or []):
                for c in b or []:
                    nxt.append(f"{c.get('node')}" + (f"[{kind}]" if kind!="main" else (f"[out{i}]" if len(lst)>1 else "")))
        out.append(f"- {name} ({t} v{n.get('typeVersion')}) -> {', '.join(nxt) or '.'}\n    " + " | ".join(keys).replace("\n"," ")[:600])
    return "\n".join(out)
if __name__=="__main__":
    print(desc(sys.argv[1], int(sys.argv[2]) if len(sys.argv)>2 else 160))
