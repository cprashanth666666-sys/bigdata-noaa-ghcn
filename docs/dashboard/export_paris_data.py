import json, statistics as stt
from paris_sql import sql
S="workspace.default"; ST="('17','18','19','27','31')"
_,py=sql(f"select crop, year, counties, counties_paid, payout_usd, premium_usd, shortfall_usd, loss_ratio from {S}.portfolio_year order by crop, year")
_,cty=sql(f"""select g.county_fips, c.county_name, c.state_alpha, c.latitude, c.longitude, g.years_total, g.years_covered_30km, g.nearest_usable_km_median,
 p.crop, p.index_name, p.pay_freq, p.n_years, p.payout_freq, p.premium_rate, p.premium_per_acre_usd, p.sum_insured_latest, p.shortfall_share_paid,
 e.n_loss, e.n_trig, e.hit, e.miss, e.false_alarm
 from {S}.county_coverage_gaps g join {S}.us_counties c on c.county_fips=g.county_fips
 left join {S}.premium_county p on p.county_fips=g.county_fips
 left join {S}.trigger_eval_county e on e.county_fips=p.county_fips and e.crop=p.crop and e.index_name=p.index_name and e.pay_freq=p.pay_freq
 where g.state_fips in {ST}""")
_,ser=sql(f"""select y.county_fips, y.crop, y.year, y.yield_value, y.trend_yield, y.is_loss, t.trig
 from {S}.county_yield_trend y join {S}.premium_county p on p.county_fips=y.county_fips and p.crop=y.crop
 left join {S}.trigger_county_year t on t.county_fips=y.county_fips and t.crop=y.crop and t.year=y.year and t.index_name=p.index_name and t.pay_freq=p.pay_freq
 order by y.county_fips, y.crop, y.year""")
f=lambda v:None if v is None else float(v)
# --- build compact structures
port={}
for c,y,n,np,pay,prem,sf,lr in py: port.setdefault(c,[]).append([int(y),int(n),int(np),f(pay),f(prem),f(sf),f(lr)])
counties={}
for r in cty:
    fips,name,st,lat,lon,yt,yc,km=r[:8]
    d=counties.setdefault(fips,{"n":name.replace(" County",""),"s":st,"lat":round(f(lat),3),"lon":round(f(lon),3),"yt":int(yt),"yc":int(yc),"km":None if km is None else round(f(km),1),"c":{}})
    if r[8]:
        crop,idx,pf,ny,pfq,pr,ppa,si,ssp,nl,nt,h,m,fa=r[8:]
        d["c"]["corn" if crop=="corn" else "soy"]={"i":idx,"pf":f(pf),"ny":int(ny),"pfq":f(pfq),"pr":f(pr),"ppa":f(ppa),"si":f(si),"ssp":f(ssp),"nl":int(nl or 0),"nt":int(nt or 0),"h":int(h or 0),"m":int(m or 0),"fa":int(fa or 0)}
for fips,crop,yr,yv,tr,il,tg in ser:
    k="corn" if crop=="corn" else "soy"
    cc=counties.get(fips,{}).get("c",{}).get(k)
    if cc is None: continue
    cc.setdefault("y",[]).append([int(yr),round(f(yv),1),round(f(tr),1),1 if il=="true" else 0,None if tg is None else (1 if tg=="true" else 0)])
# --- validation against published figures
chk=[]
def ok(name,got,want,tol=0.006): chk.append((name,got,want,abs(got-want)<=tol*max(1,abs(want))))
corn=port["corn"]; soy=port["soybeans"] if "soybeans" in port else port.get("soy")
top=max(corn,key=lambda r:r[3]); ok("corn worst year payout 2012",top[3],29779.01); chk.append(("corn worst year",top[0],2012,top[0]==2012))
ok("corn 2012 payout / 2012 premium (worst-year loss ratio)",top[3]/top[4],2.70,0.01)
ok("corn 2012 payout / average annual premium",top[3]/stt.mean(r[4] for r in corn),2.92,0.01)
lr=(sum(r[3] for r in corn+soy))/(sum(r[4] for r in corn+soy)); ok("long-run loss ratio both crops",lr,0.785,0.01)
pc=[d["c"]["corn"]["ppa"] for d in counties.values() if "corn" in d["c"]]; ps=[d["c"]["soy"]["ppa"] for d in counties.values() if "soy" in d["c"]]
ok("corn counties priced",len(pc),230,0); ok("soy counties priced",len(ps),226,0)
ok("median corn premium/acre",stt.median(pc),62.04,0.001); ok("median soy premium/acre",stt.median(ps),48.95,0.001)
ia=[d["c"]["corn"] for d in counties.values() if d["s"]=="IA" and "corn" in d["c"]]
ok("Iowa corn hits",sum(x["h"] for x in ia),99,0); ok("Iowa corn misses",sum(x["m"] for x in ia),46,0)
ok("counties scored",len(counties),470,0)
ok("never a station within 30 km",sum(1 for d in counties.values() if d["yc"]==0),87,0)
ok("covered in under half the years",sum(1 for d in counties.values() if d["yc"]<d["yt"]/2),155,0)
ok("median nearest usable km",stt.median([d["km"] for d in counties.values() if d["km"] is not None]),7.37,0.01)
for name,got,want,p in chk: print(("PASS" if p else "FAIL"),name,"got",round(got,4) if isinstance(got,float) else got,"want",want)
_,rows=sql(f"select state_fips, crop, index_name, pay_freq, counties, n_years, n_loss, n_trig, hit, miss, false_alarm from {S}.best_trigger_region")
stab={"17":"IL","18":"IN","19":"IA","27":"MN","31":"NE"}
btr={f'{stab[r[0]]}_{"corn" if r[1]=="corn" else "soy"}':{"i":r[2],"pf":float(r[3]),"cn":int(r[4]),"ny":int(r[5]),"nl":int(r[6]),"nt":int(r[7]),"h":int(r[8]),"m":int(r[9]),"fa":int(r[10])} for r in rows}
for k,v in btr.items():  # county sums must reproduce the state totals
    s_,c_=k.split("_"); cs=[x["c"][c_] for x in counties.values() if x["s"]==s_ and c_ in x["c"]]
    print(("PASS" if (sum(x["h"] for x in cs),sum(x["m"] for x in cs),sum(x["fa"] for x in cs))==(v["h"],v["m"],v["fa"]) else "FAIL"),"state totals",k)
_,ps=sql(f"select crop, avg_annual_premium_usd, expected_annual_payout_usd, worst_payout_usd, worst_loss_ratio, worst_to_expected from {S}.portfolio_summary")
summ={("corn" if r[0]=="corn" else "soy"):[float(x) for x in r[1:]] for r in ps}
# Usage: set DATABRICKS_PROFILE if your CLI login is not the DEFAULT profile, run this file, then paste
# paris_data.json into the <script id="pdata"> block of insights_dashboard.html.
out={"btr":btr,"sum":summ,"meta":{"queried":"2026-12-02","warehouse":"d8487cbf315446a4","tables":["portfolio_year","premium_county","trigger_eval_county","trigger_county_year","county_yield_trend","county_coverage_gaps","us_counties"]},"port":port,"cty":counties}
s=json.dumps(out,separators=(",",":")); open("paris_data.json","w").write(s); print("bytes",len(s),"crops in port",list(port))
