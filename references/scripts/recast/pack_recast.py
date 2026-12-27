#!/usr/bin/env python3
"""自研换角交接包打包器：切段/关键帧/timeline/哈希/预算账本。仅用 ffmpeg/ffprobe。"""
import argparse, hashlib, json, subprocess, sys, zipfile
from pathlib import Path

def run(cmd): subprocess.run(cmd, check=True, capture_output=True, text=True)
def probe(p):
    out = subprocess.run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)],
                         check=True, capture_output=True, text=True).stdout
    d=json.loads(out); v=next(s for s in d["streams"] if s["codec_type"]=="video")
    return {"duration":float(d["format"]["duration"]),"width":v["width"],"height":v["height"],
            "fps":eval(v.get("avg_frame_rate","0/1")) if "/" in str(v.get("avg_frame_rate")) else 0,
            "has_audio":any(s["codec_type"]=="audio" for s in d["streams"])}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    a=argparse.ArgumentParser(); a.add_argument("source"); a.add_argument("-o","--out",required=True)
    a.add_argument("--segment",type=float,default=6.5); a.add_argument("--retries",type=int,default=2)
    a.add_argument("--cast",default="A=角色A",help="如 A=角色A,B=角色B"); a.add_argument("--zip",action="store_true")
    args=a.parse_args(); src=Path(args.source); out=Path(args.out); (out/"segments").mkdir(parents=True,exist_ok=True)
    (out/"frames").mkdir(exist_ok=True); info=probe(src); dur=info["duration"]
    cast=dict(kv.split("=",1) for kv in args.cast.split(",") if "=" in kv)
    segs=[]; t=0.0; i=1
    while t < dur-0.05:
        length=min(args.segment, dur-t); name=f"S{i:02d}"; seg=out/"segments"/f"{name}.mp4"
        run(["ffmpeg","-y","-v","error","-ss",f"{t:.3f}","-i",str(src),"-t",f"{length:.3f}",
             "-c:v","libx264","-crf","18","-preset","veryfast","-c:a","aac",str(seg)])
        frame=out/"frames"/f"{name}_first.jpg"
        run(["ffmpeg","-y","-v","error","-ss",f"{t:.3f}","-i",str(src),"-frames:v","1","-q:v","2",str(frame)])
        segs.append({"id":name,"start":round(t,3),"end":round(t+length,3),"duration":round(length,3),
                     "file":f"segments/{name}.mp4","first_frame":f"frames/{name}_first.jpg",
                     "sha256":sha(seg),"prompt_file":f"prompts/{name}.md","status":"pending"})
        t+=length; i+=1
    (out/"prompts").mkdir(exist_ok=True)
    for s in segs:
        (out/s["prompt_file"]).write_text(
            f"# {s['id']} {s['start']}s-{s['end']}s\n角色绑定: {cast}\n"
            "只按本段原片动作/机位重演，换为绑定角色；保留原声轨与字幕时机；不改分镜。\n",encoding="utf-8")
    budget={"segments":len(segs),"trial_segment":"S01","max_generations":len(segs)+args.retries,
            "retries_reserved":args.retries,"spent":0,"ledger":[]}
    timeline={"source":src.name,"source_sha256":sha(src),"probe":info,"cast":cast,
              "segments":segs,"budget":budget}
    (out/"timeline.json").write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"budget.json").write_text(json.dumps(budget,ensure_ascii=False,indent=2),encoding="utf-8")
    manifest={str(p.relative_to(out)):sha(p) for p in sorted(out.rglob("*")) if p.is_file()}
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"HANDOFF.md").write_text(
        "# 换角交接说明（自研格式）\n1. 先校验 manifest.json 哈希，不符停工汇报。\n"
        "2. 只先生成 S01 试片，过闸才继续；每段只读 prompts/对应段.md。\n"
        f"3. 预算上限 {budget['max_generations']} 次（含返修 {args.retries}），每次生成记入 budget.json ledger。\n"
        "4. 拦截/额度不足立即停，不偷跑全片。单段坏只返修单段。\n",encoding="utf-8")
    # 重新计算含 HANDOFF 的清单（manifest 自身除外）
    manifest={str(p.relative_to(out)):sha(p) for p in sorted(out.rglob("*")) if p.is_file() and p.name!="manifest.json"}
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    total=sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    result={"ok":True,"duration":dur,"segments":len(segs),"budget":budget["max_generations"],
            "bytes":total,"out":str(out)}
    if args.zip:
        zp=Path(str(out)+".zip")
        with zipfile.ZipFile(zp,"w",zipfile.ZIP_DEFLATED) as z:
            for p in sorted(out.rglob("*")):
                if p.is_file(): z.write(p,p.relative_to(out.parent))
        result["zip"]=str(zp); result["zip_bytes"]=zp.stat().st_size
        result["zip_under_25mb"]=zp.stat().st_size<=25*1024*1024
    print(json.dumps(result,ensure_ascii=False))
if __name__=="__main__": main()
