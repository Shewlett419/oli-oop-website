#!/usr/bin/env python3
"""Builds evidence/index.html from evidence/benchmarks.json. Edit the JSON, then run: python3 tools/build_evidence.py"""
import json, re, html, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
d = json.loads((R/'evidence/benchmarks.json').read_text(encoding='utf-8'))
home = (R/'index.html').read_text(encoding='utf-8')
e = html.escape
css = re.search(r'<style>(.*?)</style>', home, re.S)[1]
icon = re.search(r'<link rel="icon"[^>]*>', home)[0]
logo = re.search(r'<a class="brand".*?(<svg.*?</svg>)', home, re.S)[1]
src = {s['id']: (i, s) for i, s in enumerate(d['sources'], 1)}
def ref(ids): return ' '.join(f'<a class="ref" href="#src-{i}" aria-label="Source {src[i][0]}">[{src[i][0]}]</a>' for i in ids)
def rows(group):
    return ''.join(f'<tr><th scope="row">{e(b["measure"])}</th><td><strong>{e(b["display"])}</strong><br><small>Published {e(b["published"])}</small></td><td>{e(b["population"])}</td><td>{e(b["caution"])} {ref(b["sources"])}</td></tr>' for b in d['benchmarks'] if b['group'] == group)
def table(group, cap): return f'<div class="tw" tabindex="0" role="region" aria-label="{e(cap)}"><table><caption>{e(cap)}</caption><thead><tr><th scope="col">Measure</th><th scope="col">Published result</th><th scope="col">Who was studied</th><th scope="col">Read with care</th></tr></thead><tbody>{rows(group)}</tbody></table></div>'
def cards(side): return ''.join(f'<article class="card"><h3>{e(p["title"])}</h3><p>{e(p["text"])} {ref(p["sources"])}</p></article>' for p in d['positions'] if p['side'] == side)
def cite(i, s):
    t = e(s['citation'])
    return f'<li id="src-{i}">{t}' + (f' <a href="{e(s["url"])}">{e(s.get("doi") or "View source")}</a>' if s.get('url') else '') + '</li>'
rules = ''.join(f'<li><strong>{e(r["name"])}</strong><p>{e(r["text"])}</p></li>' for r in d['comparison_rules'])
case = ''.join(f'<article class="card"><h3>{e(c["title"])}</h3><p><strong>{e(c["compare"])}</strong> {ref(c["sources"])}</p><p style="margin-top:10px">{e(c["gap"])}</p><p style="margin-top:10px">{e(c["use"])}</p></article>' for c in d['use_case'])
cycle = ''.join(f'<li><strong>{i}. {e(c["name"])}</strong><p>{e(c["text"])}</p></li>' for i, c in enumerate(d['learning_cycle'], 1))
f2 = lambda x: f'{x:.2f}'.lstrip('0')
pp, rs = d['projections']['precision_by_people'], d['projections']['reliability_by_sessions']
prec = ''.join(f'<tr><th scope="row">{x["n"]:,} people</th><td>{f2(x["low"])} to {f2(x["high"])}</td></tr>' for x in pp['ranges_95'])
rel = ''.join(f'<tr><th scope="row">{x["sessions"]} session{"s" if x["sessions"] > 1 else ""}</th><td>{f2(x["value"])}</td></tr>' for x in rs['values'])
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evidence base | OLI-OOP</title><meta name="description" content="Published statistics on the Stanford-Binet and Wechsler tests, what critics and supporters say, and how OLI-OOP plans to compare its own findings.">
{icon}
<link rel="manifest" href="../manifest.webmanifest">
<meta name="theme-color" content="#FFF8E9">
<link rel="apple-touch-icon" href="../icons/info-180.png">
<style>{css}
.tw{{overflow-x:auto;margin:0 0 34px}}table{{border-collapse:collapse;width:100%;min-width:680px;background:#fffdf4;font-size:15.5px}}caption{{text-align:left;font:700 23px/1.2 Georgia,serif;padding:0 0 12px}}th,td{{text-align:left;vertical-align:top;padding:12px 14px;border:1px solid var(--line)}}thead th{{background:var(--green);color:var(--ivory)}}tbody th{{width:22%}}td:nth-child(2){{width:22%}}.caseg{{gap:18px;color:var(--green)}}.caseg .card h3{{color:var(--green)}}.caseg .card p{{color:var(--ink)}}table.sm{{min-width:0;margin-bottom:12px}}.dark .roadmap li::before{{background:var(--green)}}.ref{{font-size:13px;white-space:nowrap}}.refs li{{margin-bottom:10px;font-size:15.5px}}.stack{{display:grid;gap:18px}}
</style></head><body><a class="skip" href="#main">Skip to content</a>
<header><div class="in"><a class="brand" href="../" aria-label="OLI-OOP home">{logo}<span><b>OLI-OOP</b><small>Outlier Leverage Index</small></span></a><nav aria-label="Main navigation"><a href="../">Home</a><a href="#tests">The tests</a><a href="#case">The case</a><a href="#debate">The debate</a><a href="#compare">Comparison plan</a><a href="#learning">Learning system</a><a href="#readiness">Research roadmap</a><a href="#sources">Sources</a></nav></div></header>
<main id="main"><section class="dark"><div class="in"><span class="eyebrow">Evidence base</span><h1 style="font-size:clamp(36px,5.6vw,60px)">What the published research says about IQ testing</h1><p>The Stanford-Binet and Wechsler scales are well studied, useful and imperfect. This page collects published results so that any future OLI-OOP finding can be read against them.</p><div class="status">NO OLI-OOP PARTICIPANT RESULTS EXIST YET</div></div></section>
<section id="tests"><div class="in">{table("tests","How the two test families are built")}{table("agreement","When the same people take both")}{table("time","Age, time and schooling")}{table("groups","Who gets noticed")}{table("outcomes","What scores predict")}<p>These are summary figures from published papers and publisher pages. Test questions, norm tables and individual records belong to their publishers and are not reproduced here.</p></div></section>
<section class="dark" id="case"><div class="in"><span class="eyebrow">The case for this research</span><h2>What the comparison points to.</h2><p>Set side by side, the published figures show four gaps worth studying. They support asking the question. They do not show that OLI-OOP is the answer, which only a completed study can test.</p><div class="grid caseg">{case}</div></div></section>
<section class="sand" id="debate"><div class="in"><span class="eyebrow">The debate</span><h2>Researchers disagree, and both sides matter.</h2><div class="two"><div><h3>Reasons for caution</h3><div class="stack">{cards("caution")}</div></div><div><h3>Reasons the tests endure</h3><div class="stack">{cards("support")}</div></div></div></div></section>
<section id="compare"><div class="in two"><div><span class="eyebrow">Comparison plan</span><h2>How OLI-OOP would be compared over time.</h2><p>This is a plan. The comparison has not started, because there are no participants and no ethics approval yet.</p><p>The benchmarks are also published as a <a href="benchmarks.json">data file</a> so the research software can use the same figures shown here.</p></div><ol class="roadmap">{rules}</ol></div></section>
<section class="dark" id="learning"><div class="in two"><div><span class="eyebrow">Learning system</span><h2>Designed to learn, one reviewed version at a time.</h2><p>The evidence and the methods are meant to improve every year. This is the design. The research side starts only after approval.</p></div><ol class="roadmap">{cycle}</ol></div></section>
<section id="value"><div class="in"><span class="eyebrow">Value over time</span><h2>Why more people and more years matter.</h2><p>These are worked examples of statistical precision. They are not forecasts or OLI-OOP results.</p><div class="two"><div><table class="sm"><caption>More people narrow the uncertainty</caption><thead><tr><th scope="col">Sample</th><th scope="col">95% range</th></tr></thead><tbody>{prec}</tbody></table><p>Assumes an observed correlation of {f2(pp["assumed_correlation"])} with another measure.</p></div><div><table class="sm"><caption>Repeat sessions steady the measure</caption><thead><tr><th scope="col">Sessions</th><th scope="col">Reliability</th></tr></thead><tbody>{rel}</tbody></table><p>Assumes {f2(rs["assumed_single_session"])} for one session, comparable sessions and no real change in the person. OLI-OOP’s actual reliability is unknown.</p></div></div><p><strong>More data can also show that an idea is wrong.</strong> That finding would be reported too.</p></div></section>
<section id="readiness" aria-labelledby="readiness-title">
  <div class="in">
    <span class="eyebrow">Research and engineering roadmap</span>
    <h2 id="readiness-title">Learning responsibly. Scaling carefully.</h2>
    <p>OLI-OOP is developing a reviewed evidence library and a research platform designed for repeated, documented observations. All current software exercises use fictional data. The following are development objectives, not evidence of clinical validity, actual service capacity or participant enrollment.</p>
    <div class="three">
      <article class="card">
        <h3>Evidence with accountability</h3>
        <p>New research is proposed with its original citation, population, test edition, method and limitations. An independent person reviews each proposed update. Every released version is retained so earlier findings remain reproducible.</p>
      </article>
      <article class="card">
        <h3>Research comparisons</h3>
        <p>Published benchmarks provide context, not an OLI-OOP score. Comparisons require an independently reviewed protocol, consenting adults who take both measures, and a preregistered analysis. No result is converted to an IQ estimate.</p>
      </article>
      <article class="card">
        <h3>Designed for continuity</h3>
        <p>Planned safeguards include saving responses securely on the device before sending, duplicate-safe retries, resuming after interrupted connections and a waiting room for unusually busy periods. These features require testing before use with any participant.</p>
      </article>
    </div>
    <div class="notice">
      <h3>Capacity engineering goals</h3>
      <p>A future synthetic load exercise will model 20,000 simultaneous sessions, up to 120,000 answer saves, with a peak target of 365 saves per second and a proposed engineering headroom test at 730 per second. These are test objectives, not demonstrated live capacity. No research participants or real recordings will be used in this test.</p>
    </div>
    <p><strong>Current status:</strong> The public evidence library is available. The learning engine is a private prototype and has not been integrated into participant-facing software. OLI-OOP has no validated participant results and is not available for educational placement, employment screening, diagnosis or other individual decisions.</p>
  </div>
</section>
<section class="sand" id="sources"><div class="in"><h2>Sources</h2><p>Last reviewed {e(d["last_reviewed_display"])}. This is a selected set, not a systematic review. Corrections are welcome at <a href="mailto:stevenhewlett@oli-oop.com">stevenhewlett@oli-oop.com</a>.</p><ol class="refs">{"".join(cite(s["id"], s) for s in d["sources"])}</ol><p>Test names are trademarks of their owners. OLI-OOP is not affiliated with or endorsed by any test publisher or author listed.</p></div></section></main>
<footer class="footer"><div class="in"><p>OLI-OOP · Steven Hewlett Jr. Holdings, LLC · Informational research prototype</p><p><a href="../#company">Company overview</a> · <a href="../#privacy">Privacy</a> · <a href="../#contact">Contact</a></p></div></footer></body></html>
'''
(R/'evidence/index.html').write_text(page, encoding='utf-8')
