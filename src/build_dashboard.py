"""Build the self-contained interactive English HTML dashboard.
Aggregated data is embedded as JSON, so dashboard/index.html works offline."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    df = pd.read_csv(ROOT / "data/raw/surgeries.csv")
    P = ROOT / "data/processed"
    dept_month = df.groupby(["department", "year_month"], as_index=False).agg(
        scheduled=("case_id", "count"),
        completed=("status", lambda s: (s == "Completed").sum()),
        cancelled=("status", lambda s: (s == "Cancelled").sum()),
        revenue=("revenue_usd", "sum"), profit=("profit_usd", "sum"))
    comp = df[df.status == "Completed"]
    extra = comp.groupby(["department", "year_month"], as_index=False).agg(
        delay=("start_delay_min", "mean"), complication=("complication", "mean"),
        los=("length_of_stay_days", "mean"))
    dept_month = dept_month.merge(extra, on=["department", "year_month"], how="left").round(2)
    reasons = pd.read_csv(P / "cancellation_reasons.csv")
    dept_reasons = (df[df.status == "Cancelled"]
                    .groupby(["department", "cancellation_reason"], as_index=False)
                    .agg(cases=("case_id", "count")))
    surgeons = pd.read_csv(P / "staff_surgeons.csv")[
        ["surgeon", "department", "scheduled", "completed", "cancelled",
         "cancellation_rate", "avg_start_delay_min", "duration_ratio",
         "complication_rate", "avg_length_of_stay_days", "readmission_rate"]].round(4)
    dept = pd.read_csv(P / "department_summary.csv")[
        ["department", "scheduled", "completed", "cancelled", "cancellation_rate",
         "avg_start_delay_min", "complication_rate", "avg_length_of_stay_days",
         "readmission_rate"]].round(4)
    data = {"deptMonth": dept_month.to_dict("records"),
            "reasons": reasons.to_dict("records"),
            "deptReasons": dept_reasons.to_dict("records"),
            "surgeons": surgeons.to_dict("records"),
            "departments": dept.to_dict("records")}
    html = TEMPLATE.replace("__DATA__", json.dumps(data))
    out = ROOT / "dashboard/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html)
    print("Wrote", out, f"({out.stat().st_size/1024:.0f} KB)")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hospital Operations Analytics — 2025</title>
<style>
:root{--navy:#14406B;--teal:#1B998B;--amber:#F2A541;--red:#D64545;--bg:#F4F7FA;--card:#fff;--ink:#1A2A3A;--muted:#5B6B7B}
*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,system-ui,Arial,sans-serif;background:var(--bg);color:var(--ink)}
header{background:linear-gradient(120deg,var(--navy),#1D5C8A);color:#fff;padding:28px 32px}
header h1{margin:0 0 6px;font-size:28px}header p{margin:0;opacity:.88}
.badge{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.4);
 padding:3px 10px;border-radius:999px;font-size:12.5px;margin-top:10px}
main{max-width:1240px;margin:0 auto;padding:22px}
.filters{display:flex;gap:14px;flex-wrap:wrap;background:var(--card);border-radius:14px;
 padding:16px 18px;box-shadow:0 2px 10px rgba(20,64,107,.08);margin-bottom:18px}
.filters label{font-size:13px;color:var(--muted);display:flex;flex-direction:column;gap:5px}
select{padding:8px 10px;border:1px solid #C9D5E0;border-radius:8px;font-size:14px;background:#fff}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin-bottom:18px}
.kpi{background:var(--card);border-radius:14px;padding:16px;box-shadow:0 2px 10px rgba(20,64,107,.08)}
.kpi .v{font-size:27px;font-weight:700;color:var(--navy)}.kpi .l{color:var(--muted);font-size:13px;margin-top:3px}
.kpi.red .v{color:var(--red)}.kpi.teal .v{color:var(--teal)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border-radius:14px;padding:18px;box-shadow:0 2px 10px rgba(20,64,107,.08);margin-bottom:18px}
.card h2{margin:0 0 14px;font-size:17px;color:var(--navy)}
.bar-row{display:grid;grid-template-columns:190px 1fr 86px;gap:10px;align-items:center;margin:7px 0;font-size:13px}
.bar-track{background:#E7EEF4;border-radius:6px;height:16px;overflow:hidden;display:flex}
.bar-fill{height:100%}.num{text-align:right;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:7px 8px;border-bottom:1px solid #E7EEF4;text-align:right}
th:first-child,td:first-child{text-align:left}th{color:var(--navy)}
.legend{font-size:12.5px;color:var(--muted);margin-top:8px}
.dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin:0 4px 0 12px}
footer{color:var(--muted);font-size:12.5px;text-align:center;padding:8px 20px 30px}
</style></head><body>
<header><h1>Hospital Operations Analytics</h1>
<p>Completed vs cancelled surgeries, cancellation drivers and staff performance — full year 2025</p>
<span class="badge">Synthetic data — fictional hospital, for portfolio analysis. Author: Mahmoud</span></header>
<main>
<div class="filters">
<label>Department<select id="fDept"><option value="">All departments</option></select></label>
<label>Month<select id="fMonth"><option value="">All months (2025)</option></select></label>
<label>Status focus<select id="fStatus"><option value="">Completed + Cancelled</option>
<option value="Completed">Completed only</option><option value="Cancelled">Cancelled only</option></select></label>
</div>
<div class="kpis" id="kpis"></div>
<div class="card"><h2>Monthly completed vs cancelled</h2><div id="monthly"></div>
<div class="legend"><span class="dot" style="background:var(--teal)"></span>Completed
<span class="dot" style="background:var(--red)"></span>Cancelled</div></div>
<div class="grid">
<div class="card"><h2>Cancellation rate by department</h2><div id="deptBars"></div></div>
<div class="card"><h2>Top cancellation reasons</h2><div id="reasonBars"></div></div>
</div>
<div class="card"><h2>Department performance</h2><div style="overflow-x:auto"><table id="deptTable"></table></div></div>
<div class="card"><h2>Surgeon performance (full year)</h2>
<p class="legend">Case-mix differs by department, urgency and patient risk — compare within department and with clinical context, not as a league table.</p>
<div style="overflow-x:auto"><table id="surgeonTable"></table></div></div>
</main>
<footer>Synthetic dataset generated with Python (seed 7). No real patients, staff or hospital results.</footer>
<script>
const DATA=__DATA__;
const $=id=>document.getElementById(id);
const fmt=n=>Math.round(n).toLocaleString('en-US');
const pct=(a,b)=>b?(100*a/b).toFixed(1)+'%':'—';
[...new Set(DATA.deptMonth.map(r=>r.department))].sort().forEach(d=>{
  const o=document.createElement('option');o.value=o.textContent=d;$('fDept').appendChild(o);});
[...new Set(DATA.deptMonth.map(r=>r.year_month))].sort().forEach(m=>{
  const o=document.createElement('option');o.value=o.textContent=m;$('fMonth').appendChild(o);});
function bars(el,rows,max,colorFn){
  el.innerHTML=rows.map(r=>`<div class="bar-row"><div>${r.label}</div>
   <div class="bar-track">${r.parts.map(p=>`<div class="bar-fill" style="width:${100*p.v/max}%;background:${p.c}"></div>`).join('')}</div>
   <div class="num">${r.value}</div></div>`).join('');}
function render(){
  const dept=$('fDept').value, month=$('fMonth').value, status=$('fStatus').value;
  const rows=DATA.deptMonth.filter(r=>(!dept||r.department===dept)&&(!month||r.year_month===month));
  const S=k=>rows.reduce((a,r)=>a+(r[k]||0),0);
  const sched=S('scheduled'),comp=S('completed'),canc=S('cancelled');
  const wavg=k=>{const t=rows.reduce((a,r)=>a+(r[k]||0)*r.completed,0);return comp?t/comp:0;};
  const focus=status==='Completed'?comp:status==='Cancelled'?canc:sched;
  const kpis=[
    [fmt(focus),status?status+' surgeries':'Scheduled surgeries',''],
    [fmt(comp)+' ('+pct(comp,sched)+')','Completed','teal'],
    [fmt(canc)+' ('+pct(canc,sched)+')','Cancelled','red'],
    [pct(canc,sched),'Cancellation rate','red'],
    [wavg('delay').toFixed(1)+' min','Avg start delay',''],
    [(100*wavg('complication')).toFixed(1)+'%','Complication rate',''],
    [wavg('los').toFixed(2)+' days','Avg length of stay',''],
    ['$'+(S('profit')/1e6).toFixed(1)+'m','Profit (USD)','teal']];
  $('kpis').innerHTML=kpis.map(k=>`<div class="kpi ${k[2]}"><div class="v">${k[0]}</div><div class="l">${k[1]}</div></div>`).join('');
  const months=[...new Set(rows.map(r=>r.year_month))].sort();
  const mRows=months.map(m=>{const r=rows.filter(x=>x.year_month===m);
    const c=r.reduce((a,x)=>a+x.completed,0),x=r.reduce((a,y)=>a+y.cancelled,0);
    return{label:m,total:c+x,parts:[{v:c,c:'var(--teal)'},{v:x,c:'var(--red)'}],
           value:fmt(c+x)+' · '+pct(x,c+x)};});
  bars($('monthly'),mRows,Math.max(...mRows.map(r=>r.total),1));
  const depts=DATA.departments.filter(d=>!dept||d.department===dept)
    .sort((a,b)=>b.cancellation_rate-a.cancellation_rate);
  bars($('deptBars'),depts.map(d=>({label:d.department,
    parts:[{v:d.cancellation_rate*100,c:'var(--navy)'}],
    value:(100*d.cancellation_rate).toFixed(1)+'%'})),16);
  let reasons;
  if(dept){const m={};DATA.deptReasons.filter(r=>r.department===dept)
      .forEach(r=>m[r.cancellation_reason]=(m[r.cancellation_reason]||0)+r.cases);
    reasons=Object.entries(m).map(([k,v])=>({label:k,cases:v})).sort((a,b)=>b.cases-a.cases).slice(0,8);}
  else reasons=DATA.reasons.slice(0,8).map(r=>({label:r.cancellation_reason,cases:r.cancelled_cases}));
  bars($('reasonBars'),reasons.map(r=>({label:r.label,parts:[{v:r.cases,c:'var(--amber)'}],
    value:fmt(r.cases)})),Math.max(...reasons.map(r=>r.cases),1));
  $('deptTable').innerHTML='<tr><th>Department</th><th>Scheduled</th><th>Completed</th><th>Cancelled</th>'+
   '<th>Cancel rate</th><th>Avg delay</th><th>Complications</th><th>Avg LOS</th><th>Readmission</th></tr>'+
   depts.map(d=>`<tr><td>${d.department}</td><td>${fmt(d.scheduled)}</td><td>${fmt(d.completed)}</td>
    <td>${fmt(d.cancelled)}</td><td>${(100*d.cancellation_rate).toFixed(1)}%</td>
    <td>${d.avg_start_delay_min.toFixed(1)} min</td><td>${(100*d.complication_rate).toFixed(1)}%</td>
    <td>${d.avg_length_of_stay_days.toFixed(2)} d</td><td>${(100*d.readmission_rate).toFixed(1)}%</td></tr>`).join('');
  const surg=DATA.surgeons.filter(s=>!dept||s.department===dept)
    .sort((a,b)=>b.scheduled-a.scheduled);
  $('surgeonTable').innerHTML='<tr><th>Surgeon</th><th>Department</th><th>Scheduled</th><th>Completed</th>'+
   '<th>Cancel rate</th><th>Avg delay</th><th>Duration vs plan</th><th>Complications</th><th>Avg LOS</th><th>Readmission</th></tr>'+
   surg.map(s=>`<tr><td>${s.surgeon}</td><td>${s.department}</td><td>${fmt(s.scheduled)}</td>
    <td>${fmt(s.completed)}</td><td>${(100*s.cancellation_rate).toFixed(1)}%</td>
    <td>${s.avg_start_delay_min.toFixed(1)} min</td><td>${s.duration_ratio.toFixed(2)}×</td>
    <td>${(100*s.complication_rate).toFixed(1)}%</td><td>${s.avg_length_of_stay_days.toFixed(2)} d</td>
    <td>${(100*s.readmission_rate).toFixed(1)}%</td></tr>`).join('');
}
['fDept','fMonth','fStatus'].forEach(id=>$(id).addEventListener('change',render));
render();
</script></body></html>
"""

if __name__ == "__main__":
    main()
