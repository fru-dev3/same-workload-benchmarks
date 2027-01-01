"""Build charts/race.html: an animated replay of the measured runs, for filming.

Each lane fills at the speed the engine really ran (median cold time from
results/scorecard.csv), scaled so the slowest finisher takes about 12 seconds
on screen. A memory meter fills toward the machine's RAM. An engine that hit
the memory wall stops where it stopped and turns red.

Open in a browser:
  race.html?size=3y            names shown
  race.html?size=3y&names=0    lanes called Tool A, B, C (for the hook, winner hidden)
  press R to replay
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
LABEL = {"duckdb": "DuckDB", "polars": "Polars", "pandas": "Pandas"}
SIZE_WORDS = {"1m": "1 month", "3m": "3 months", "6m": "6 months", "1y": "1 year", "3y": "3 years"}
COLOR = {"duckdb": "#E8B10C", "polars": "#2F6FDE", "pandas": "#7B3FA0"}


def main(results, out):
    sc = pd.read_csv(results / "scorecard.csv")
    bp = json.loads((results / "breaking_point.json").read_text())
    ram = bp.get("machine", {}).get("ram_gb", 8)
    data = {}
    for size, g in sc.groupby("size"):
        lanes = []
        for e in ["duckdb", "polars", "pandas"]:
            r = g[g.engine == e]
            if r.empty:
                continue
            r = r.iloc[0]
            stop = next((s for s in bp["stops"] if s["engine"] == e and s["size"] == size), None)
            if r.get("status") == "finished":
                lanes.append({"engine": e, "name": LABEL[e], "color": COLOR[e], "seconds": float(r.cold_total_s_median),
                              "peak_gb": float(r.peak_mem_gb), "dnf": False})
            elif stop:
                lanes.append({"engine": e, "name": LABEL[e], "color": COLOR[e], "seconds": float(stop["wall_seconds"]),
                              "peak_gb": float(stop["peak_footprint_gb"]), "dnf": True,
                              "why": "OUT OF MEMORY" if "memory" in stop["reason"] else "DID NOT FINISH"})
            else:
                earlier = next((s for s in bp["stops"] if s["engine"] == e), None)
                where = SIZE_WORDS.get(earlier["size"], earlier["size"]) if earlier else "a smaller size"
                lanes.append({"engine": e, "name": LABEL[e], "color": COLOR[e], "seconds": 0, "peak_gb": 0,
                              "dnf": True, "skip": True, "why": f"OUT OF MEMORY AT {where.upper()}",
                              "note": f"stopped at {where}"})
        data[size] = lanes
    labels = {"1m": "1 month, 3.5M trips", "3m": "3 months", "6m": "6 months", "1y": "1 year, 48.7M trips",
              "3y": "3 years, 128M trips"}
    html = TEMPLATE.replace("__DATA__", json.dumps(data)).replace("__LABELS__", json.dumps(labels)).replace("__RAM__", str(ram))
    out.parent.mkdir(exist_ok=True)
    out.write_text(html)
    print("wrote", out)


TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><title>Taxi race</title>
<style>
 body{margin:0;background:#0f1115;color:#f2f2f2;font-family:-apple-system,Helvetica,Arial,sans-serif}
 .wrap{width:min(1600px,92vw);margin:50px auto}
 h1{font-size:44px;margin:0 0 6px} h2{font-size:26px;font-weight:400;color:#aab;margin:0 0 40px}
 .lane{display:grid;grid-template-columns:220px 1fr 330px;align-items:center;gap:24px;margin:34px 0}
 .name{font-size:34px;font-weight:700}
 .track{height:56px;background:#1d212a;border-radius:10px;overflow:hidden;position:relative}
 .bar{height:100%;width:0;border-radius:10px}
 .flag{position:absolute;right:14px;top:12px;font-size:26px;font-weight:800;color:#fff;opacity:0}
 .meta{font-size:26px;font-variant-numeric:tabular-nums}
 .mem{height:12px;background:#1d212a;border-radius:6px;margin-top:8px;position:relative}
 .memfill{height:100%;width:0;border-radius:6px;background:#8a93a6}
 .ramline{position:absolute;right:0;top:-6px;bottom:-6px;width:3px;background:#C0392B}
 .dnf .bar{background:#C0392B!important} .dnf .track{outline:2px solid #C0392B} .dnf .flag{opacity:1}
 .clock{font-size:30px;color:#aab;margin-top:30px;font-variant-numeric:tabular-nums}
 .note{font-size:18px;color:#778;margin-top:40px}
</style></head><body><div class="wrap">
<h1>Same 5 questions. Same laptop. Who finishes?</h1>
<h2 id="sub"></h2>
<div id="lanes"></div>
<div class="clock" id="clock"></div>
<div class="note">Replay of measured runs: median of 5 cold runs, MacBook Pro 13-inch 2018, 8 GB RAM. Speed scaled to fit the screen. Memory bar ends at __RAM__ GB.</div>
</div>
<script>
const DATA=__DATA__, LABELS=__LABELS__, RAM=__RAM__;
const q=new URLSearchParams(location.search);
const size=q.get('size')||'3y', names=q.get('names')!=='0';
const lanes=DATA[size]||[];
document.getElementById('sub').textContent='NYC yellow taxi trips, '+(LABELS[size]||size);
const order=['A','B','C'];
const box=document.getElementById('lanes');
lanes.forEach((l,i)=>{
  const d=document.createElement('div');d.className='lane';d.id='lane'+i;
  d.innerHTML='<div class="name" style="color:'+(names?l.color:'#ddd')+'">'+(names?l.name:'Tool '+order[i])+'</div>'+
   '<div><div class="track"><div class="bar" style="background:'+(names?l.color:'#9aa3b5')+'"></div><div class="flag">'+(l.why||'')+'</div></div>'+
   '<div class="mem"><div class="memfill"></div><div class="ramline"></div></div></div>'+
   '<div class="meta"><span class="t">0.0 s</span> &nbsp; <span class="m">0.0 GB</span></div>';
  box.appendChild(d);
});
const slow=Math.max(...lanes.map(l=>l.seconds),1), SCREEN=12000;
let t0=null;
function frame(ts){
  if(t0===null)t0=ts;
  const el=ts-t0, real=el/SCREEN*slow; let done=true;
  lanes.forEach((l,i)=>{
    const d=document.getElementById('lane'+i);
    if(l.skip){d.classList.add('dnf');d.querySelector('.t').textContent=l.note;d.querySelector('.m').textContent='';return;}
    const f=Math.min(real/Math.max(l.seconds,1e-9),1);
    const end=f>=1;
    if(!end)done=false;
    const w=l.dnf?f*Math.min(0.92,l.seconds/slow):f;
    d.querySelector('.bar').style.width=(l.dnf?w*100:f*100)+'%';
    d.querySelector('.memfill').style.width=Math.min(f*l.peak_gb/RAM,1)*100+'%';
    d.querySelector('.t').textContent=(f*l.seconds).toFixed(1)+' s';
    d.querySelector('.m').textContent=(f*l.peak_gb).toFixed(2)+' GB';
    if(end&&l.dnf)d.classList.add('dnf');
  });
  document.getElementById('clock').textContent='elapsed (real time): '+Math.min(real,slow).toFixed(1)+' s';
  if(!done)requestAnimationFrame(frame);
}
function start(){t0=null;lanes.forEach((l,i)=>{if(!l.skip)document.getElementById('lane'+i).classList.remove('dnf')});requestAnimationFrame(frame);}
document.addEventListener('keydown',e=>{if(e.key==='r'||e.key==='R')start();});
setTimeout(start,800);
</script></body></html>
"""

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--out", default=str(HERE / "charts" / "race.html"))
    a = ap.parse_args()
    main(Path(a.results), Path(a.out))
