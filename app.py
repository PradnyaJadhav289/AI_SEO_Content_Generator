"""
Brickfolio AI SEO Studio - Cards Edition
Single file Flask + Groq + Property Cards + Blog Card
Run: python brickfolio_cards_app.py
"""
import os, json, re, time
from datetime import datetime
from flask import Flask, request, jsonify, Response
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
client = Groq(api_key=GROQ_API_KEY)
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")

@app.route("/favicon.ico")
def favicon():
    return Response(status=204)

SYSTEM_PROMPT = """You are a senior real estate SEO content writer for Brickfolio Pvt Ltd — Pune's #1 zero-brokerage property platform.
Always highlight 0% brokerage USP. Focus on Pune: Hinjewadi, Kharadi, Baner, Wakad, Balewadi, Pimpri-Chinchwad.
CRITICAL: Return ONLY valid parseable JSON. No markdown fences. No preamble. Pure JSON only."""

def build_prompt(content_type, inputs):
    if content_type == "property_card":
        return f"""Generate property listing card content for Brickfolio website.
Project: {inputs.get('project_name','Brickfolio Property')}
Locality: {inputs.get('location','Pune')}
BHK: {inputs.get('property_type','3')} BHK
Price: {inputs.get('price_range','On Request')}
Size: {inputs.get('size_sqft','')} sqft
Builder: {inputs.get('builder','')}
Possession: {inputs.get('possession','')}
Features: {inputs.get('features','')}
Return pure JSON:
{{"project_name":"","locality":"area, Pune","bhk":"2, 3 BHK","size_range":"XXX-XXXX sqft","price":"starting price","possession":"Mon YYYY","builder":"","rera_status":"RERA Registered","badge":"New Launch","short_description":"2 sentence description under 180 chars mentioning 0% brokerage","highlights":["h1","h2","h3","h4"],"alt_text":"SEO image alt tag","seo_score":90}}"""

    elif content_type == "blog_card":
        return f"""Generate blog card content for Brickfolio news section.
Topic: {inputs.get('topic','Real Estate in Pune')}
Category: {inputs.get('category','Market Insights')}
Audience: {inputs.get('audience','Home buyers')}
Author: {inputs.get('author','Brickfolio Research')}
Return pure JSON:
{{"title":"compelling SEO blog title under 70 chars","category":"","excerpt":"2-3 sentence excerpt under 200 chars","author":"","read_time":"5 min read","publish_date":"Mar 2025","slug":"url-slug","focus_keyword":"primary keyword","tags":["t1","t2","t3"],"alt_text":"blog image alt tag","seo_score":91}}"""

    return ""

def extract_json(raw):
    cleaned = re.sub(r"```(?:json)?\s*", "", raw)
    cleaned = re.sub(r"```", "", cleaned).strip()
    try:
        return json.loads(cleaned)
    except:
        pass
    for pat in [r'(\{[\s\S]*\})', r'(\[[\s\S]*\])']:
        m = re.search(pat, cleaned)
        if m:
            try:
                return json.loads(m.group(1))
            except:
                pass
    raise ValueError(f"Could not parse AI JSON. Got: {raw[:300]}")

def generate_content(content_type, inputs):
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY missing. Add to .env — free key: https://console.groq.com")
    prompt = build_prompt(content_type, inputs)
    if not prompt:
        raise ValueError(f"Unknown content_type: {content_type}")
    t0 = time.time()
    resp = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],
        temperature=0.6, max_tokens=4000, top_p=0.9,
    )
    elapsed = round(time.time()-t0, 2)
    parsed = extract_json(resp.choices[0].message.content.strip())
    if isinstance(parsed, dict):
        parsed["_meta"] = {
            "model": GROQ_MODEL,
            "generation_time_s": elapsed,
            "input_tokens": resp.usage.prompt_tokens,
            "output_tokens": resp.usage.completion_tokens,
            "generated_at": datetime.utcnow().isoformat()+"Z"
        }
    return parsed


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Brickfolio AI SEO Studio</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,500;12..96,700;12..96,800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
:root{--brand:#FF7A00;--bdim:rgba(255,122,0,.1);--bglow:rgba(255,122,0,.28);--ink:#0D0C0A;--ink2:#161512;--ink3:#1E1C18;--ink4:#252320;--paper:#F5F2EC;--muted:#7A7570;--bdr:rgba(255,122,0,.15);--ok:#22C55E;--r:12px;--rl:18px}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--ink);color:var(--paper);font-family:'DM Sans',sans-serif;font-weight:300;min-height:100vh;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;background:repeating-linear-gradient(0deg,transparent,transparent 59px,rgba(255,122,0,.025) 60px),repeating-linear-gradient(90deg,transparent,transparent 59px,rgba(255,122,0,.025) 60px);pointer-events:none;z-index:0}
.orb{position:fixed;border-radius:50%;pointer-events:none;z-index:0}
.o1{width:480px;height:480px;top:-140px;right:-90px;background:radial-gradient(circle,rgba(255,122,0,.09) 0%,transparent 70%)}
.o2{width:320px;height:320px;bottom:-70px;left:-70px;background:radial-gradient(circle,rgba(255,122,0,.06) 0%,transparent 70%)}
.z{position:relative;z-index:1}
header{display:flex;align-items:center;justify-content:space-between;padding:14px 32px;border-bottom:1px solid var(--bdr);backdrop-filter:blur(16px);background:rgba(13,12,10,.75);position:sticky;top:0;z-index:50}
.logo{display:flex;align-items:center;gap:11px;text-decoration:none}
.lmark{width:34px;height:34px;border-radius:8px;background:var(--brand);display:flex;align-items:center;justify-content:center;font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:15px;color:#fff;flex-shrink:0}
.lname{font-family:'Bricolage Grotesque',sans-serif;font-weight:700;font-size:16px;color:var(--paper)}
.lname em{color:var(--brand);font-style:normal}
.hbadge{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--brand);background:var(--bdim);border:1px solid var(--bdr);padding:3px 10px;border-radius:20px}
.hlive{display:flex;align-items:center;gap:7px;font-size:11px;color:var(--muted);font-family:monospace}
.ldot{width:7px;height:7px;border-radius:50%;background:var(--ok);box-shadow:0 0 8px var(--ok);animation:blink 2s infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}
.shell{display:grid;grid-template-columns:370px 1fr;min-height:calc(100vh - 62px)}
.lp{border-right:1px solid var(--bdr);padding:22px;overflow-y:auto;background:rgba(255,255,255,.012)}
.sec{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-bottom:13px;display:flex;align-items:center;gap:8px}
.sec::after{content:'';flex:1;height:1px;background:var(--bdr)}
.modes{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-bottom:22px}
.mbtn{background:rgba(255,255,255,.03);border:1px solid var(--bdr);border-radius:10px;padding:10px 8px;cursor:pointer;text-align:center;transition:all .2s;user-select:none}
.mbtn:hover{border-color:var(--brand)}
.mbtn.on{background:var(--bdim);border-color:var(--brand);box-shadow:0 0 14px var(--bglow)}
.mico{font-size:17px;margin-bottom:3px}
.mlbl{font-size:11px;font-weight:500;color:var(--muted);line-height:1.3}
.mbtn.on .mlbl{color:var(--brand)}
.fg{margin-bottom:14px}
label{display:block;font-size:10px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
input,textarea,select{width:100%;background:var(--ink3);border:1px solid var(--bdr);border-radius:8px;padding:9px 12px;color:var(--paper);font-family:'DM Sans',sans-serif;font-size:13px;outline:none;transition:border-color .2s,box-shadow .2s;-webkit-appearance:none}
input::placeholder,textarea::placeholder{color:var(--muted);opacity:.55}
input:focus,textarea:focus,select:focus{border-color:var(--brand);box-shadow:0 0 0 3px var(--bdim)}
select option{background:var(--ink3)}
textarea{resize:vertical;min-height:70px;line-height:1.5}
.fr{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.gbtn{width:100%;margin-top:6px;background:var(--brand);border:none;border-radius:10px;padding:13px;font-family:'Bricolage Grotesque',sans-serif;font-size:14px;font-weight:700;color:#fff;cursor:pointer;transition:all .2s;display:flex;align-items:center;justify-content:center;gap:8px;position:relative;overflow:hidden}
.gbtn::before{content:'';position:absolute;inset:0;background:linear-gradient(135deg,rgba(255,255,255,.15) 0%,transparent 55%);pointer-events:none}
.gbtn:hover{background:#ff8c1a;transform:translateY(-1px);box-shadow:0 10px 26px var(--bglow)}
.gbtn:active{transform:translateY(0)}
.gbtn:disabled{opacity:.55;cursor:not-allowed;transform:none;box-shadow:none}
.sp{width:14px;height:14px;border:2px solid rgba(255,255,255,.3);border-top-color:#fff;border-radius:50%;animation:rot .65s linear infinite;display:none;flex-shrink:0}
@keyframes rot{to{transform:rotate(360deg)}}
.kh{text-align:center;margin-top:7px;font-size:10px;color:var(--muted);opacity:.6;font-family:monospace}
kbd{background:var(--ink4);border:1px solid var(--bdr);border-radius:3px;padding:1px 5px;font-size:9px}
.rp{padding:26px;overflow-y:auto}
.empty{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;min-height:420px}
.ering{width:86px;height:86px;border:1.5px dashed var(--bdr);border-radius:18px;display:flex;align-items:center;justify-content:center;font-size:30px;margin-bottom:18px;animation:lev 3.2s ease-in-out infinite;background:rgba(255,255,255,.02)}
@keyframes lev{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.eh{font-family:'Bricolage Grotesque',sans-serif;font-size:18px;font-weight:700;margin-bottom:5px}
.ep{font-size:12px;color:var(--muted)}
.loading{display:none;flex-direction:column;align-items:center;justify-content:center;min-height:420px;gap:18px}
.wv{display:flex;gap:5px;align-items:flex-end}
.wb{width:5px;border-radius:3px;background:var(--brand);animation:wv 1s ease-in-out infinite}
.wb:nth-child(1){height:13px;animation-delay:0s}.wb:nth-child(2){height:24px;animation-delay:.1s}.wb:nth-child(3){height:17px;animation-delay:.2s}.wb:nth-child(4){height:30px;animation-delay:.3s}.wb:nth-child(5){height:19px;animation-delay:.4s}.wb:nth-child(6){height:26px;animation-delay:.5s}
@keyframes wv{0%,100%{transform:scaleY(.5);opacity:.4}50%{transform:scaleY(1);opacity:1}}
.llbl{font-family:'Bricolage Grotesque',sans-serif;font-size:15px;font-weight:600;color:var(--muted)}
.lsub{font-size:11px;color:var(--muted);opacity:.6;font-family:monospace}
.rh{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px;flex-wrap:wrap;gap:9px}
.rht{font-family:'Bricolage Grotesque',sans-serif;font-size:19px;font-weight:800;letter-spacing:-.02em}
.ract{display:flex;gap:7px}
.abtn{background:var(--ink3);border:1px solid var(--bdr);border-radius:8px;padding:7px 12px;font-size:11px;font-weight:500;font-family:'DM Sans',sans-serif;color:var(--muted);cursor:pointer;transition:all .2s}
.abtn:hover{border-color:var(--brand);color:var(--brand)}
.scw{background:rgba(255,255,255,.03);border:1px solid var(--bdr);border-radius:var(--r);padding:15px 16px;margin-bottom:14px;display:flex;align-items:center;gap:16px}
.srg{position:relative;width:66px;height:66px;flex-shrink:0}
.srg svg{transform:rotate(-90deg)}
.rt{fill:none;stroke:var(--ink4);stroke-width:5}
.rf{fill:none;stroke:var(--brand);stroke-width:5;stroke-linecap:round;transition:stroke-dasharray 1s ease}
.sn{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:'Bricolage Grotesque',sans-serif;font-size:17px;font-weight:800;color:var(--brand)}
.si{flex:1}
.sh{font-family:'Bricolage Grotesque',sans-serif;font-size:14px;font-weight:700;margin-bottom:4px}
.sm{font-size:10px;color:var(--muted);font-family:monospace;margin-bottom:6px}
.sp2{display:flex;gap:5px;flex-wrap:wrap}
.spl{font-size:9px;font-weight:600;background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.25);color:var(--ok);padding:2px 7px;border-radius:7px}
.stm{margin-left:auto;text-align:right;flex-shrink:0}
.stn{font-family:'Bricolage Grotesque',sans-serif;font-size:16px;font-weight:700;color:var(--brand)}
.stl{font-size:9px;color:var(--muted);margin-top:2px;font-family:monospace}
.blocks{display:grid;gap:11px}
.block{background:rgba(255,255,255,.03);border:1px solid var(--bdr);border-radius:var(--r);overflow:hidden;animation:rise .3s ease both}
@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.bt{display:flex;align-items:center;justify-content:space-between;padding:8px 13px;border-bottom:1px solid var(--bdr);background:rgba(255,255,255,.02)}
.bl{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--brand)}
.cb{background:none;border:none;color:var(--muted);cursor:pointer;font-size:11px;padding:2px 6px;border-radius:4px;transition:all .15s;font-family:'DM Sans',sans-serif}
.cb:hover{background:var(--ink4);color:var(--paper)}
.cb.done{color:var(--ok)}
.bb{padding:11px 13px;font-size:13px;line-height:1.6;color:var(--paper)}
.bb.mt{color:var(--muted);font-style:italic}
.cok{font-family:monospace;font-size:10px;color:var(--ok);background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.25);padding:2px 6px;border-radius:5px}
.cwn{font-family:monospace;font-size:10px;color:#f59e0b;background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.25);padding:2px 6px;border-radius:5px}
.kch{display:flex;flex-wrap:wrap;gap:6px}
.kc{background:var(--ink3);border:1px solid var(--bdr);border-radius:6px;padding:3px 9px;font-size:11px;color:var(--muted)}
.kcp{background:var(--bdim);border-color:var(--brand);color:var(--brand);font-weight:600}
.hll{list-style:none}
.hll li{display:flex;align-items:flex-start;gap:6px;font-size:12px;padding:3px 0}
.hll li::before{content:"›";color:var(--brand);font-size:14px;font-weight:700;flex-shrink:0;margin-top:-1px}
.fqi{border-bottom:1px solid var(--bdr);padding:9px 0}
.fqi:last-child{border-bottom:none;padding-bottom:0}
.fqq{font-weight:500;font-size:12px;margin-bottom:4px}
.fqa{font-size:11px;color:var(--muted);line-height:1.5}
.as{border-bottom:1px solid var(--bdr);padding:9px 0}
.as:last-child{border-bottom:none;padding-bottom:0}
.ah2{font-weight:600;font-size:12px;color:var(--brand);margin-bottom:4px}
.ap{font-size:11px;color:var(--muted);line-height:1.55}
.adhl{display:flex;align-items:center;gap:8px;font-size:12px;padding:4px 0;border-bottom:1px dashed var(--bdr)}
.adhl:last-child{border-bottom:none}
.adn{font-family:monospace;font-size:10px;color:var(--muted);width:20px;flex-shrink:0}
.adok{font-family:monospace;font-size:10px;color:var(--ok)}
.adwn{font-family:monospace;font-size:10px;color:#f59e0b}
.ec{background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.3);border-radius:var(--r);padding:13px 15px;color:#fca5a5;font-size:13px;display:flex;align-items:flex-start;gap:8px}
.toast{position:fixed;bottom:22px;right:22px;background:var(--ink3);border:1px solid var(--bdr);border-radius:var(--r);padding:10px 16px;font-size:12px;display:flex;align-items:center;gap:8px;opacity:0;transform:translateY(14px);transition:all .28s;z-index:999;pointer-events:none}
.toast.show{opacity:1;transform:translateY(0)}
.tok{color:var(--ok);font-size:14px}

/* PROPERTY CARD */
.pcards{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:15px;margin-bottom:22px}
.pcard{background:rgba(255,255,255,.04);border:1px solid var(--bdr);border-radius:var(--rl);overflow:hidden;transition:border-color .2s,transform .2s;cursor:pointer;animation:rise .35s ease both}
.pcard:hover{border-color:rgba(255,122,0,.4);transform:translateY(-2px)}
.pimg{width:100%;height:168px;background:var(--ink3);position:relative;display:flex;align-items:center;justify-content:center;overflow:hidden}
.pimg img{width:100%;height:100%;object-fit:cover}
.pph{display:flex;flex-direction:column;align-items:center;gap:6px;opacity:.3}
.pph svg{width:40px;height:40px}
.pph span{font-size:11px;color:var(--muted)}
.ibadges{position:absolute;top:10px;left:10px;display:flex;gap:5px;flex-wrap:wrap}
.bdg{font-size:10px;font-weight:700;letter-spacing:.03em;padding:3px 8px;border-radius:6px}
.brera{background:rgba(34,197,94,.15);color:#4ade80;border:1px solid rgba(34,197,94,.3)}
.bnew{background:rgba(255,122,0,.15);color:#fb923c;border:1px solid rgba(255,122,0,.3)}
.bready{background:rgba(59,130,246,.15);color:#60a5fa;border:1px solid rgba(59,130,246,.3)}
.bbrok{background:var(--brand);color:#fff}
.spill2{position:absolute;top:10px;right:10px;background:rgba(13,12,10,.82);border:1px solid var(--bdr);border-radius:20px;padding:3px 9px;font-size:10px;font-weight:700;color:var(--brand);font-family:monospace}
.pbody{padding:14px}
.pname{font-family:'Bricolage Grotesque',sans-serif;font-size:15px;font-weight:700;margin-bottom:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ploc{font-size:12px;color:var(--muted);display:flex;align-items:center;gap:5px;margin-bottom:9px}
.ldot2{width:6px;height:6px;border-radius:50%;background:var(--brand);flex-shrink:0}
.pdesc{font-size:12px;color:var(--muted);line-height:1.55;margin-bottom:11px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.igrid{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:12px}
.icell{background:var(--ink3);border-radius:8px;padding:7px 9px}
.ival{font-size:13px;font-weight:500;color:var(--paper);margin-bottom:1px}
.ikey{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.phls{margin-bottom:12px}
.phlt{font-size:10px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);margin-bottom:5px}
.phll{display:flex;flex-direction:column;gap:3px}
.phli{display:flex;align-items:flex-start;gap:6px;font-size:11px;color:var(--muted)}
.phli::before{content:"›";color:var(--brand);font-size:13px;font-weight:700;flex-shrink:0;margin-top:-1px}
.pft{display:flex;align-items:center;justify-content:space-between;padding-top:11px;border-top:1px solid var(--bdr)}
.pprice{font-family:'Bricolage Grotesque',sans-serif;font-size:16px;font-weight:800;color:var(--paper)}
.ppsub{font-size:10px;color:var(--brand);margin-top:1px;font-weight:500}
.vbtn{background:var(--brand);border:none;border-radius:8px;padding:8px 15px;font-family:'DM Sans',sans-serif;font-size:12px;font-weight:500;color:#fff;cursor:pointer;transition:all .2s}
.vbtn:hover{background:#ff8c1a}

/* BLOG CARD */
.bcard{background:rgba(255,255,255,.04);border:1px solid var(--bdr);border-radius:var(--rl);overflow:hidden;display:grid;grid-template-columns:210px 1fr;transition:border-color .2s;cursor:pointer;margin-bottom:11px;animation:rise .35s ease both}
.bcard:hover{border-color:rgba(255,122,0,.4)}
.bimg{background:var(--ink3);display:flex;align-items:center;justify-content:center;flex-direction:column;gap:7px;min-height:175px;position:relative;overflow:hidden}
.bimg img{width:100%;height:100%;object-fit:cover;position:absolute;inset:0}
.biph{display:flex;flex-direction:column;align-items:center;gap:5px;opacity:.28}
.biph svg{width:38px;height:38px}
.biph span{font-size:11px;color:var(--muted)}
.bbody{padding:16px 18px;display:flex;flex-direction:column;justify-content:space-between;gap:9px}
.btag{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;padding:3px 9px;border-radius:6px;background:var(--bdim);color:var(--brand);border:1px solid var(--bdr)}
.btitle{font-family:'Bricolage Grotesque',sans-serif;font-size:15px;font-weight:700;line-height:1.35;color:var(--paper)}
.bexcerpt{font-size:12px;color:var(--muted);line-height:1.6;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.bkw{font-size:10px;font-family:monospace;color:var(--muted);opacity:.65;margin-top:4px}
.bmeta{display:flex;align-items:center;justify-content:space-between;padding-top:9px;border-top:1px solid var(--bdr);flex-wrap:wrap;gap:8px}
.bauth{display:flex;align-items:center;gap:8px}
.bav{width:27px;height:27px;border-radius:50%;background:var(--bdim);border:1px solid var(--bdr);display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;color:var(--brand);flex-shrink:0}
.ban{font-size:12px;font-weight:500;color:var(--paper)}
.bam{font-size:10px;color:var(--muted);margin-top:1px}
.rbtn{background:none;border:1px solid var(--bdr);border-radius:7px;padding:6px 13px;font-size:11px;font-weight:500;color:var(--brand);cursor:pointer;font-family:'DM Sans',sans-serif;transition:all .2s;white-space:nowrap}
.rbtn:hover{background:var(--bdim);border-color:var(--brand)}
@media(max-width:820px){
  .shell{grid-template-columns:1fr}
  .lp{border-right:none;border-bottom:1px solid var(--bdr)}
  header{padding:12px 16px}
  .rp{padding:16px}
  .bcard{grid-template-columns:1fr}
  .bimg{min-height:110px}
}
</style>
</head>
<body>
<div class="orb o1"></div><div class="orb o2"></div>
<header class="z">
  <a href="https://www.brickfolio.in" target="_blank" class="logo">
    <div class="lmark">B</div>
    <span class="lname">brick<em>folio</em></span>
  </a>
  <span class="hbadge">AI SEO Studio</span>
  <div class="hlive"><span class="ldot"></span>Groq &middot; llama-3.3-70b</div>
</header>

<div class="shell z">
<aside class="lp">
  <div class="sec">Content type</div>
  <div class="modes" id="modes">
    <div class="mbtn on" data-mode="property_card"><div class="mico">&#127968;</div><div class="mlbl">Property Card</div></div>
    <div class="mbtn" data-mode="blog_card"><div class="mico">&#128240;</div><div class="mlbl">Blog Card</div></div>
  </div>

  <div id="form_property_card" class="fw">
    <div class="sec">Project details</div>
    <div class="fg"><label>Project name *</label><input id="pc_n" type="text" placeholder="e.g. VTP Monarque Phase 1"></div>
    <div class="fr">
      <div class="fg"><label>Locality</label><input id="pc_l" type="text" placeholder="Hinjewadi"></div>
      <div class="fg"><label>BHK</label><select id="pc_b"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></div>
    </div>
    <div class="fr">
      <div class="fg"><label>Price range</label><input id="pc_p" type="text" placeholder="&#8377;94L&#8211;&#8377;2.1Cr"></div>
      <div class="fg"><label>Size (sqft)</label><input id="pc_s" type="text" placeholder="805&#8211;2093"></div>
    </div>
    <div class="fr">
      <div class="fg"><label>Builder</label><input id="pc_bu" type="text" placeholder="VTP Realty"></div>
      <div class="fg"><label>Possession</label><input id="pc_po" type="text" placeholder="Dec 2026"></div>
    </div>
    <div class="fg"><label>Image URL (optional)</label><input id="pc_img" type="text" placeholder="https://example.com/img.jpg"></div>
    <div class="fg"><label>Key features</label><textarea id="pc_f" placeholder="Pool, clubhouse, metro access, RERA registered..."></textarea></div>
  </div>

  <div id="form_blog_card" class="fw" style="display:none">
    <div class="sec">Blog details</div>
    <div class="fg"><label>Topic *</label><input id="bc_t" type="text" placeholder="Top 5 areas to invest in Pune 2025"></div>
    <div class="fr">
      <div class="fg"><label>Category</label><input id="bc_c" type="text" placeholder="Market Insights"></div>
      <div class="fg"><label>Audience</label><select id="bc_a"><option>Home buyers</option><option>Investors</option><option>NRI buyers</option><option>Upgraders</option></select></div>
    </div>
    <div class="fr">
      <div class="fg"><label>Author</label><input id="bc_au" type="text" value="Brickfolio Research"></div>
      <div class="fg"><label>Image URL (optional)</label><input id="bc_img" type="text" placeholder="https://..."></div>
    </div>
  </div>


  <button class="gbtn" id="genBtn" onclick="doGen()">
    <span class="sp" id="sp"></span>
    <span id="bl">&#10022; Generate content</span>
  </button>
  <p class="kh">Press <kbd>Ctrl</kbd>+<kbd>Enter</kbd></p>
</aside>

<section class="rp" id="rp">
  <div class="empty" id="es"><div class="ering">&#10022;</div><div class="eh">Your content appears here</div><p class="ep">Fill the form and click Generate.<br>Groq responds in ~2 seconds.</p></div>
  <div class="loading" id="ls"><div class="wv"><div class="wb"></div><div class="wb"></div><div class="wb"></div><div class="wb"></div><div class="wb"></div><div class="wb"></div></div><div class="llbl">Generating content...</div><div class="lsub">Groq LPU &middot; llama-3.3-70b-versatile</div></div>
  <div id="rw" style="display:none">
    <div class="rh">
      <div class="rht">Generated content</div>
      <div class="ract">
        <button class="abtn" onclick="cpAll()">Copy JSON</button>
        <button class="abtn" onclick="dlJSON()">Download</button>
        <button class="abtn" onclick="reset()">Reset</button>
      </div>
    </div>
    <div id="rb"></div>
  </div>
</section>
</div>
<div class="toast" id="toast"><span class="tok">&#10003;</span><span id="tm">Copied!</span></div>

<script>
var mode='property_card',last=null;
document.querySelectorAll('.mbtn').forEach(function(b){
  b.addEventListener('click',function(){
    document.querySelectorAll('.mbtn').forEach(function(x){x.classList.remove('on')});
    document.querySelectorAll('.fw').forEach(function(x){x.style.display='none'});
    b.classList.add('on'); mode=b.dataset.mode;
    var fw=document.getElementById('form_'+mode);
    if(fw) fw.style.display='block';
  });
});
function g(id){return (document.getElementById(id)||{value:''}).value.trim();}
function inputs(){
  var m={
    property_card:{project_name:g('pc_n'),location:g('pc_l'),property_type:g('pc_b'),price_range:g('pc_p'),size_sqft:g('pc_s'),builder:g('pc_bu'),possession:g('pc_po'),features:g('pc_f'),img_url:g('pc_img')},
    blog_card:{topic:g('bc_t'),category:g('bc_c'),audience:g('bc_a'),author:g('bc_au'),img_url:g('bc_img')}
  };
  return m[mode]||{};
}
async function doGen(){
  var btn=document.getElementById('genBtn'),sp=document.getElementById('sp'),bl=document.getElementById('bl');
  btn.disabled=true; sp.style.display='block'; bl.textContent='Generating...';
  showS('loading');
  try{
    var r=await fetch('/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({content_type:mode,inputs:inputs()})});
    var j=await r.json();
    if(j.success){last=j.data;render(j.data,mode);}
    else err(j.error||'Unknown error');
  }catch(e){err(e.message);}
  finally{btn.disabled=false;sp.style.display='none';bl.textContent='\u2726 Generate content';}
}
function showS(s){
  document.getElementById('es').style.display=s==='empty'?'flex':'none';
  document.getElementById('ls').style.display=s==='loading'?'flex':'none';
  document.getElementById('rw').style.display=s==='results'?'block':'none';
}
function reset(){showS('empty');last=null;}
function nl(s){return (s||'').replace(/\\n/g,'<br>');}
function esc(s){return (s||'').replace(/\\\\/g,'\\\\\\\\').replace(/`/g,'\\\\`').replace(/\\$/g,'\\\\$').replace(/'/g,"\\\\'");}
function cpTxt(btn,txt){navigator.clipboard.writeText(txt);btn.textContent='Done';btn.classList.add('done');setTimeout(function(){btn.textContent='Copy';btn.classList.remove('done');},1500);}
function cpAll(){if(!last)return;navigator.clipboard.writeText(JSON.stringify(last,null,2));toast('Copied all as JSON');}
function dlJSON(){if(!last)return;var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:'application/json'}));a.download='brickfolio-'+mode+'-'+Date.now()+'.json';a.click();toast('Downloading...');}
function toast(msg){var t=document.getElementById('toast');document.getElementById('tm').textContent=msg;t.classList.add('show');setTimeout(function(){t.classList.remove('show');},2500);}
function err(msg){document.getElementById('rb').innerHTML='<div class="ec">&#9888; '+msg+'</div>';showS('results');}

function render(data,m){
  var body=document.getElementById('rb');
  body.innerHTML='';
  var score=data.seo_score||88;
  var C=2*Math.PI*28;
  var f=(score/100)*C;
  var meta=data._meta||{};
  var elapsed=meta.generation_time_s?meta.generation_time_s+'s':'';
  var tokens=meta.output_tokens?meta.output_tokens+' tokens':'';
  var sw=document.createElement('div');
  sw.className='scw';
  sw.innerHTML='<div class="srg"><svg width="66" height="66" viewBox="0 0 66 66"><circle class="rt" cx="33" cy="33" r="28"/><circle class="rf" cx="33" cy="33" r="28" stroke-dasharray="'+f.toFixed(1)+' '+(C-f).toFixed(1)+'"/></svg><div class="sn">'+score+'</div></div><div class="si"><div class="sh">SEO score '+(score>=90?'&#11088;':score>=80?'&#9989;':'&#9888;')+'</div><div class="sm">'+(data.word_count||'')+(data.word_count?' words &middot; ':'')+(data.estimated_read_time||'')+'</div><div class="sp2"><span class="spl">&#10003; Optimised</span><span class="spl">&#10003; Pune focused</span>'+(data.faqs||data.article_sections?'<span class="spl">&#10003; Rich content</span>':'')+'</div></div>'+(elapsed?'<div class="stm"><div class="stn">&#9889; '+elapsed+'</div><div class="stl">Groq LPU'+(tokens?' &middot; '+tokens:'')+'</div></div>':'');
  body.appendChild(sw);

  // PROPERTY CARD
  if(m==='property_card'){
    var imgUrl=(inputs().img_url||'');
    var bcls={['New Launch']:'bnew',['Ready Soon']:'bready',['Under Construction']:'bnew'}[data.badge]||'bnew';
    var hls=(data.highlights||[]).map(function(h){return '<div class="phli">'+h+'</div>';}).join('');
    var pc=document.createElement('div');
    pc.className='pcard';
    pc.innerHTML='<div class="pimg">'+(imgUrl?'<img src="'+imgUrl+'" alt="'+(data.alt_text||data.project_name||'')+'">':'<div class="pph"><svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="4" y="14" width="32" height="22" rx="2"/><path d="M14 36V26h12v10"/><path d="M4 18L20 8l16 10" stroke-linecap="round"/></svg><span>Property image</span></div>')+'<div class="ibadges"><span class="bdg brera">'+(data.rera_status||'RERA')+'</span><span class="bdg '+bcls+'">'+(data.badge||'New')+'</span><span class="bdg bbrok">0% Brokerage</span></div><span class="spill2">SEO '+score+'</span></div><div class="pbody"><div class="pname">'+(data.project_name||'')+'</div><div class="ploc"><span class="ldot2"></span>'+(data.locality||'')+'</div><p class="pdesc">'+(data.short_description||'')+'</p><div class="igrid"><div class="icell"><div class="ival">'+(data.bhk||'')+'</div><div class="ikey">Config</div></div><div class="icell"><div class="ival">'+(data.size_range||'')+'</div><div class="ikey">Sqft</div></div><div class="icell"><div class="ival">'+(data.possession||'')+'</div><div class="ikey">Possession</div></div><div class="icell"><div class="ival">'+(data.builder||'')+'</div><div class="ikey">Builder</div></div></div>'+(hls?'<div class="phls"><div class="phlt">Highlights</div><div class="phll">'+hls+'</div></div>':'')+'<div class="pft"><div><div class="pprice">'+(data.price||'')+'</div><div class="ppsub">0% brokerage via Brickfolio</div></div><button class="vbtn">View details</button></div></div>';
    body.appendChild(pc);
    if(data.alt_text) addBlock(body,'Image alt text',data.alt_text,null,false);
    showS('results'); return;
  }

  // BLOG CARD
  if(m==='blog_card'){
    var imgUrl2=(inputs().img_url||'');
    var init2=((data.author||'BF').split(' ').map(function(w){return w[0];}).join('').slice(0,2)).toUpperCase();
    var tags2=(data.tags||[]).map(function(t){return '<span class="kc">'+t+'</span>';}).join('');
    var bc=document.createElement('div');
    bc.className='bcard';
    bc.innerHTML='<div class="bimg">'+(imgUrl2?'<img src="'+imgUrl2+'" alt="'+(data.alt_text||data.title||'')+'">':'<div class="biph"><svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="4" y="6" width="32" height="28" rx="2"/><path d="M4 14h32"/><path d="M13 20h14M13 25h9" stroke-linecap="round"/></svg><span>Blog image</span></div>')+'</div><div class="bbody"><div><span class="btag">'+(data.category||'')+'</span><div class="btitle">'+(data.title||'')+'</div><p class="bexcerpt">'+(data.excerpt||'')+'</p><div class="bkw">Focus: '+(data.focus_keyword||'')+'</div>'+(tags2?'<div class="kch" style="margin-top:7px">'+tags2+'</div>':'')+'</div><div class="bmeta"><div class="bauth"><div class="bav">'+init2+'</div><div><div class="ban">'+(data.author||'')+'</div><div class="bam">'+(data.read_time||'')+' &middot; '+(data.publish_date||'')+'</div></div></div><button class="rbtn">Read article</button></div></div>';
    body.appendChild(bc);
    if(data.alt_text) addBlock(body,'Image alt text',data.alt_text,null,false);
    if(data.slug)    addBlock(body,'URL slug','/'+data.slug,null,false);
    showS('results'); return;
  }

  // GENERIC BLOCKS
  var bls=[];
  if(data.meta_title)      bls.push({l:'Meta title',c:data.meta_title,lim:60});
  if(data.meta_description)bls.push({l:'Meta description',c:data.meta_description,lim:155,mt:true});
  if(data.h1_heading)      bls.push({l:'H1 heading',c:data.h1_heading});
  if(data.slug_suggestion) bls.push({l:'URL slug',c:'/'+data.slug_suggestion});
  if(data.focus_keyword)   bls.push({l:'Keywords',kw:true,pri:data.focus_keyword,sec:data.secondary_keywords||[]});
  var main2=data.property_description||data.locality_overview;
  if(main2) bls.push({l:'Description',c:main2});
  if(data.article_intro)   bls.push({l:'Article intro',c:data.article_intro});
  if(data.article_sections&&data.article_sections.length) bls.push({l:'Article body',secs:true,ss:data.article_sections});
  if(data.article_conclusion) bls.push({l:'Conclusion + CTA',c:data.article_conclusion});
  if(data.social_share_caption) bls.push({l:'Social caption',c:data.social_share_caption});
  if(data.why_invest)      bls.push({l:'Why invest',c:data.why_invest});
  if(data.connectivity)    bls.push({l:'Connectivity',c:data.connectivity});
  if(data.price_trends)    bls.push({l:'Price trends',c:data.price_trends});
  if(data.key_highlights&&data.key_highlights.length) bls.push({l:'Key highlights',hl:true,items:data.key_highlights});
  if(data.amenities&&data.amenities.length)            bls.push({l:'Amenities',hl:true,items:data.amenities});
  if(data.faqs&&data.faqs.length)                      bls.push({l:'FAQs',faq:true,faqs:data.faqs});
  if(data.tags&&data.tags.length) bls.push({l:'Tags',kw:true,pri:null,sec:data.tags});
  if(Array.isArray(data)) data.forEach(function(pg,i){bls.push({l:'Page '+(i+1)+': '+(pg.page_url||''),bulk:true,pg:pg});});

  bls.forEach(function(bl,i){
    var d=document.createElement('div');
    d.className='block';
    d.style.animationDelay=(i*.04)+'s';
    if(bl.kw){
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span></div><div class="bb"><div class="kch">'+(bl.pri?'<span class="kc kcp">&#11088; '+bl.pri+'</span>':'')+(bl.sec||[]).map(function(k){return '<span class="kc">'+k+'</span>';}).join('')+'</div></div>';
    } else if(bl.hl){
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span></div><div class="bb"><ul class="hll">'+(bl.items||[]).map(function(it){return '<li>'+it+'</li>';}).join('')+'</ul></div>';
    } else if(bl.faq){
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span></div><div class="bb">'+(bl.faqs||[]).map(function(f){return '<div class="fqi"><div class="fqq">Q: '+f.question+'</div><div class="fqa">A: '+f.answer+'</div></div>';}).join('')+'</div>';
    } else if(bl.secs){
      var at=(bl.ss||[]).map(function(s){return s.h2+'\\n\\n'+s.content;}).join('\\n\\n---\\n\\n');
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span><button class="cb" onclick="cpTxt(this,\\`'+esc(at)+'\\`)">Copy all</button></div><div class="bb">'+(bl.ss||[]).map(function(s){return '<div class="as"><div class="ah2">'+s.h2+'</div><div class="ap">'+nl(s.content)+'</div></div>';}).join('')+'</div>';
    } else if(bl.bulk){
      var pg2=bl.pg;
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span></div><div class="bb" style="display:grid;gap:8px"><div><div style="font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:var(--brand);margin-bottom:3px">Meta title</div>'+pg2.meta_title+'</div><div><div style="font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:var(--brand);margin-bottom:3px">Meta description</div><span style="color:var(--muted);font-style:italic">'+pg2.meta_description+'</span></div><div><div style="font-size:10px;text-transform:uppercase;letter-spacing:.07em;color:var(--brand);margin-bottom:3px">Focus keyword</div><span class="kc kcp">'+pg2.focus_keyword+'</span></div></div>';
    } else {
      var len=(bl.c||'').length;
      var cb2=bl.lim?'<span class="'+(len<=bl.lim?'cok':'cwn')+'">'+len+'/'+bl.lim+'</span>':'';
      d.innerHTML='<div class="bt"><span class="bl">'+bl.l+'</span><div style="display:flex;align-items:center;gap:7px">'+cb2+'<button class="cb" onclick="cpTxt(this,\\`'+esc(bl.c||'')+'\\`)">Copy</button></div></div><div class="bb'+(bl.mt?' mt':'')+'">'+nl(bl.c||'')+'</div>';
    }
    body.appendChild(d);
  });

  showS('results');
  document.getElementById('rw').scrollIntoView({behavior:'smooth',block:'start'});
}

function addBlock(body,lbl,content,lim,mt){
  var d=document.createElement('div');
  d.className='block'; d.style.marginTop='11px';
  var len=content.length;
  var cb=lim?'<span class="'+(len<=lim?'cok':'cwn')+'">'+len+'/'+lim+'</span>':'';
  d.innerHTML='<div class="bt"><span class="bl">'+lbl+'</span><div style="display:flex;align-items:center;gap:7px">'+cb+'<button class="cb" onclick="cpTxt(this,\\`'+esc(content)+'\\`)">Copy</button></div></div><div class="bb'+(mt?' mt':'')+'">'+nl(content)+'</div>';
  body.appendChild(d);
}

document.addEventListener('keydown',function(e){if((e.ctrlKey||e.metaKey)&&e.key==='Enter') doGen();});
</script>
</body>
</html>"""

@app.route("/")
def index():
    return HTML_PAGE, 200, {"Content-Type": "text/html; charset=utf-8"}

@app.route("/generate", methods=["POST"])
def generate():
    body = request.get_json(silent=True) or {}
    content_type = body.get("content_type", "property_card")
    inputs = body.get("inputs", {})
    if not isinstance(inputs, dict):
        inputs = {}
    try:
        result = generate_content(content_type, inputs)
        return jsonify({"success": True, "data": result})
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status":"ok","model":GROQ_MODEL,"api_key_set":bool(GROQ_API_KEY)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    if not GROQ_API_KEY:
        print("\n  GROQ_API_KEY not set!")
        print("  Create .env file and add: GROQ_API_KEY=gsk_your_key")
        print("  Free key at: https://console.groq.com\n")
    else:
        print(f"Groq key loaded | Model: {GROQ_MODEL}")
    print(f"Running -> http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)