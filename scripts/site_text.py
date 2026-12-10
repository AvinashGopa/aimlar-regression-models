"""CSS and the static sections of the home page."""

CSS = r'''
figure.ga{margin:18px 0;border:1px solid var(--line);border-radius:10px;padding:10px;background:#fff}figure.ga img{width:100%;display:block;border-radius:6px}
figure.ga figcaption{font-size:13.5px;color:var(--grey);margin-top:6px}.ga-grid{display:grid;grid-template-columns:1fr;gap:6px}
:root{--deep:#173F35;--deep2:#1F5546;--green:#2E7D32;--earth:#7A4A2A;--sky:#2479B5;--gold:#D9A520;--gold2:#F2CF63;
--red:#B3412E;--cream:#F8F6EE;--grey:#5E6B66;--line:#E0DCCB;--code:#FAF9F4;--ink:#1D2A25;--side:285px;--rblue:#276DC3;--pyblue:#3776AB;--pyyel:#FFD43B}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:60px}
body{margin:0;font:16px/1.65 "Segoe UI",system-ui,-apple-system,Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:#fff}
a{color:var(--sky)}code,pre{font-family:"JetBrains Mono","SF Mono",Menlo,Consolas,monospace}
p code,li code,td code{background:var(--cream);padding:.05em .35em;border-radius:3px;font-size:.88em}
nav#side{position:fixed;inset:0 auto 0 0;width:var(--side);background:var(--deep);color:#dce8e3;overflow-y:auto;padding:14px 0 30px;font-size:13.2px;z-index:6}
nav#side .brand{display:flex;gap:10px;align-items:center;padding:0 16px 14px;border-bottom:1px solid #2c6455;margin-bottom:8px}
nav#side .brand img{width:44px;border-radius:6px}
nav#side .brand b{color:#fff;font-size:14.5px;line-height:1.25}nav#side .brand span{color:var(--gold2);font-size:12px;font-weight:600}
nav#side a{display:block;color:#dce8e3;text-decoration:none;padding:3px 14px 3px 26px;border-left:3px solid transparent;line-height:1.4}
nav#side a:hover{color:#fff;background:#225447}
nav#side a.nbh{padding:7px 14px 7px 16px;color:#fff;margin-top:3px}nav#side a.nbh b{color:var(--gold2)}
nav#side a.nbh.active{background:#225447;border-left-color:var(--gold)}
nav#side a.sub.active{color:#fff;border-left-color:var(--gold);background:#1d4a3e}
nav#side a.sub.l1{font-weight:700;color:#fff;margin-top:4px}
main{margin-left:var(--side)}.wrap{max-width:1100px;margin:0 auto;padding:0 38px 40px}
header.hero{background:radial-gradient(circle at 85% 0%,#2c6e5a 0,transparent 55%),linear-gradient(125deg,var(--deep) 0%,var(--deep2) 65%,#2a6b56 100%);color:#fff;padding:30px 0 30px;border-bottom:6px solid var(--gold)}
header.hero .wrap{padding-bottom:0}
header.hero h1{font-size:36px;line-height:1.15;margin:.2em 0 .35em;letter-spacing:-.01em}
header.hero.small h1{font-size:27px;margin:.15em 0 .3em}
header.hero p{color:#e2ece8;max-width:880px;margin:.45em 0}header.hero p.prog{font-size:13.5px;color:#c4d8d0}
.kicker{color:var(--gold2);font-weight:700;letter-spacing:.07em;font-size:12.5px;text-transform:uppercase}
.tagpill{display:inline-block;background:var(--gold);color:#1d1a0c;font-size:15px;padding:2px 10px;border-radius:20px;vertical-align:middle;margin-right:6px}
.hero-top{display:flex;gap:22px;align-items:center}
.logos{display:flex;gap:14px;align-items:center;margin-bottom:12px}
.logos img{background:#fff;border-radius:10px;padding:4px;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.logos.lg img{height:96px}.logos.lg img.round{border-radius:50%}
.logos.md{flex-direction:column;gap:8px;margin:0}.logos.md img{height:58px}.logos.md img.round{border-radius:50%}
.logos.sm img{height:46px;box-shadow:none;border:1px solid var(--line)}.logos.sm img.round{border-radius:50%}
.people{display:flex;gap:34px;flex-wrap:wrap;margin:14px 0 6px}
.person{font-size:18px;font-weight:700;color:#fff}.person small{display:block;color:#F1DE9A;font-size:13.5px;font-weight:400}
.cta{margin:16px 0 0;display:flex;gap:10px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:6px;border:0;cursor:pointer;font:600 14px/1 inherit;font-family:inherit;padding:10px 15px;border-radius:6px;text-decoration:none;background:var(--gold);color:#1b1b0f}
.btn:hover{filter:brightness(1.06)}.btn.ghost{background:#fff;color:var(--deep);border:1px solid var(--deep)}
header .btn.ghost{background:transparent;color:#fff;border-color:#c4d8d0}
.btn.colab{background:#F9AB00;color:#222}.btn.colab.r{background:#E8F0FB;color:var(--rblue);border:1px solid var(--rblue)}
.btn.colab img{width:18px;height:18px}
.glance{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:26px 0 6px}
.stat-tile{background:var(--cream);border-radius:9px;padding:12px 16px;border-top:4px solid var(--gold)}
.stat-tile .num{font-size:24px;font-weight:800;color:var(--deep)}.stat-tile .lbl{font-size:13.5px;color:var(--grey);line-height:1.35}
#eng-bar{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.97);border-bottom:1px solid var(--line);padding:7px 38px;display:flex;gap:18px;align-items:center;flex-wrap:wrap;font-size:13.5px;box-shadow:0 2px 6px rgba(0,0,0,.04)}
.lang-switch{display:inline-flex;border:1px solid var(--deep);border-radius:6px;overflow:hidden}
.lang-switch button{border:0;background:#fff;color:var(--deep);font:700 13px inherit;font-family:inherit;padding:6px 13px;cursor:pointer}
.lang-switch button+button{border-left:1px solid var(--deep)}.lang-switch button.on{background:var(--deep);color:#fff}
.eng{display:inline-flex;gap:6px;align-items:center}.eng b{color:var(--deep)}.eng.r b{color:var(--rblue)}.eng.py b{color:var(--pyblue)}
.eng-status{display:inline-block;font-size:12.5px;padding:3px 8px;border-radius:4px;background:#eee;color:#444;max-width:260px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.eng-status.busy{background:#FFF4CC}.eng-status.ok{background:#E3F1E7;color:#1B4D2E}.eng-status.err{background:#F8E1DC;color:#8a2b1c}
button.mini{border:1px solid #cfc8ad;background:#fff;border-radius:4px;font:12px inherit;font-family:inherit;padding:3px 8px;cursor:pointer}
.part-intro{background:var(--cream);border-radius:9px;padding:6px 20px;margin:22px 0 12px;border-left:5px solid var(--gold)}
.nb-actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0 14px}.grow{flex:1}
h2{color:var(--deep);font-size:23px;margin:1.9em 0 .55em;padding-top:8px;border-top:1px solid var(--line)}
h2.big{font-size:30px;border-top:4px solid var(--deep);padding-top:14px;margin-top:2.4em}
h3{color:var(--earth);font-size:19px;margin:1.5em 0 .45em}h4{color:var(--deep);margin:1.2em 0 .3em}
table{border-collapse:collapse;font-size:14.5px;margin:10px 0}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
thead th{background:var(--cream);color:var(--deep);border-bottom:2px solid var(--deep)}
table.wide{width:100%}
.table-wrap{overflow-x:auto;margin:6px 0}
.table-wrap table{font-size:12.5px;font-family:"SF Mono",Menlo,Consolas,monospace}
.table-wrap td,.table-wrap th{text-align:right;white-space:nowrap;padding:3px 9px}
.box{border-radius:8px;padding:10px 16px 12px;margin:14px 0;border-left:5px solid;font-size:15.2px}
.box p:first-child{margin-top:.2em}.box p:last-child,.box ul:last-child,.box ol:last-child,.box table:last-child{margin-bottom:.2em}
.box-title{font-weight:800;font-size:12px;letter-spacing:.07em;text-transform:uppercase;margin-bottom:4px}
.box table{background:#fff;font-size:14px}
.box.interp{background:#F1F7F2;border-color:var(--green)}.box.interp .box-title{color:var(--green)}
.box.interp .box-title:before{content:"📖 "}
.box.concept{background:#EEF5FB;border-color:var(--sky)}.box.concept .box-title{color:var(--sky)}.box.concept .box-title:before{content:"🧠 "}
.box.warn{background:#FBEFEC;border-color:var(--red)}.box.warn .box-title{color:var(--red)}.box.warn .box-title:before{content:"⚠️ "}
.box.teach{background:#F2F0F9;border-color:#5C4E9A}.box.teach .box-title{color:#5C4E9A}.box.teach .box-title:before{content:"🎓 "}
.box.teach.how .box-title:before{content:"🖱️ "}
.box.decision{background:#FFF8E5;border-color:var(--gold)}.box.decision .box-title{color:#8a6a08}.box.decision .box-title:before{content:"🧭 "}
.box.score{background:linear-gradient(180deg,#FFFBEF,#FFF6DB);border:2px solid var(--gold);border-left:8px solid var(--gold);box-shadow:0 3px 10px rgba(217,165,32,.18)}
.box.score .box-title{color:#7a5b00;font-size:13px}.box.score .box-title:before{content:"✅ "}
.box.score table{width:100%}
span.ok{color:#1E8E3E;font-weight:800}span.bad{color:var(--red);font-weight:800}span.amber{color:#C77700;font-weight:800}
/* code pairs */
.pair{margin:14px 0 18px}
.tabs{display:flex;gap:4px;align-items:flex-end;margin-bottom:-1px}
.tabs .tab{border:1px solid var(--line);border-bottom:0;background:#F2F0E6;color:var(--grey);border-radius:7px 7px 0 0;padding:5px 14px;font:700 12.5px inherit;font-family:inherit;cursor:pointer}
.tabs .step{margin-left:auto;font-size:11.5px;color:#a29d88;text-transform:uppercase;letter-spacing:.06em}
.pair[data-tab="r"] .tab.r{background:var(--rblue);color:#fff;border-color:var(--rblue)}
.pair[data-tab="py"] .tab.py{background:var(--pyblue);color:var(--pyyel);border-color:var(--pyblue)}
.pair[data-tab="r"] .cell[data-lang="py"],.pair[data-tab="py"] .cell[data-lang="r"]{display:none}
.pair[data-tab=""] .tabs{display:none}.pair[data-tab=""] .cell{margin:8px 0}
.cell{border:1px solid var(--line);border-radius:0 8px 8px 8px;overflow:hidden;background:var(--code)}
.cell[data-lang="r"]{border-top:3px solid var(--rblue)}.cell[data-lang="py"]{border-top:3px solid var(--pyblue)}
.cell.running{box-shadow:0 0 0 2px var(--gold)}.cell.has-error{box-shadow:0 0 0 2px var(--red)}
.cell-bar{display:flex;gap:6px;align-items:center;background:#EFEDE3;padding:4px 8px;border-bottom:1px solid var(--line)}
.lang-badge{font:800 11px inherit;font-family:inherit;padding:2px 7px;border-radius:3px;color:#fff}.lang-badge.r{background:var(--rblue)}.lang-badge.py{background:var(--pyblue);color:var(--pyyel)}
.cell-bar button{border:1px solid #cfc8ad;background:#fff;border-radius:4px;font-size:12.5px;cursor:pointer;padding:3px 9px;font-family:inherit}
.cell-bar button.run{background:var(--green);color:#fff;border-color:var(--green);font-weight:700}
.cell-bar button.run:disabled{opacity:.6}.cell-no{color:var(--grey);font:12px Menlo,monospace}
.cell textarea.src{width:100%;min-height:80px;border:0;padding:10px;font:13px/1.5 Menlo,monospace;background:var(--code)}
.CodeMirror{height:auto;font:13px/1.55 "JetBrains Mono","SF Mono",Menlo,Consolas,monospace;background:var(--code);padding:4px 2px}
.output{background:#fff;border-top:1px dashed var(--line);padding:6px 12px 8px}
.out-label{font-size:11px;color:var(--grey);text-transform:uppercase;letter-spacing:.05em}.out-label.live{color:var(--green);font-weight:700}
pre.out-text{margin:4px 0;font-size:12.6px;white-space:pre-wrap;overflow-x:auto;line-height:1.45}
pre.out-text.error{color:#8a2b1c;background:#FBEFEC;padding:6px 8px;border-radius:4px}
pre.out-text.warn{color:#7a6a20;font-size:11.5px}pre.out-text.muted{color:#999}
figure{margin:6px 0;text-align:center}figure img{max-width:100%;height:auto}
.pager{display:flex;gap:10px;margin:40px 0 10px}
/* home */
.part{margin-top:44px}
.part-head{display:flex;align-items:baseline;gap:14px;border-bottom:3px solid var(--deep);padding-bottom:8px;margin-bottom:12px;flex-wrap:wrap}
.part-head .tag{background:var(--deep);color:#fff;font-weight:700;font-size:12px;letter-spacing:.06em;padding:3px 9px;border-radius:3px;text-transform:uppercase}
.part-head h1{margin:0;font-size:28px;color:var(--deep)}
.pgrid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.pcard{border:1px solid var(--line);border-radius:10px;padding:14px 18px;border-top:5px solid var(--deep);background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.04);font-size:14.5px}
.pcard .ptag{display:inline-block;background:var(--gold);color:#222;font-weight:800;font-size:12px;padding:1px 9px;border-radius:12px}
.pcard h3{margin:.35em 0 .2em;font-size:19px}.pcard h3 a{color:var(--deep);text-decoration:none}
.pbtns{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.pbtns .btn{padding:7px 11px;font-size:13px}
.flow{display:flex;gap:0;flex-wrap:wrap;align-items:stretch;margin:12px 0}
.flow div{flex:1;min-width:140px;background:var(--cream);padding:10px 12px;border-radius:8px;margin:4px;position:relative;font-size:14px}
.flow div b{display:block;color:var(--deep)}
footer{background:var(--cream);border-top:4px solid var(--gold);margin-top:40px;padding:18px 0 8px;font-size:14px;color:var(--grey)}
footer .logos{margin-bottom:6px}footer p.small{font-size:12.5px}
footer p.madeby{display:flex;align-items:center;gap:12px;margin-top:10px;padding-top:10px;border-top:1px solid #e3dcc6}
footer p.madeby img{height:46px;width:auto;display:block}
.hero-credit{display:flex;align-items:center;gap:12px;margin:12px 0 4px;font-size:13.5px;line-height:1.35;color:#E8EFEC}
.hero-credit img{height:52px;width:auto}
.story-widget{border:1.5px solid var(--deep);border-radius:8px;background:#fff;padding:14px 16px;margin:14px 0 18px}
.story-widget .sw-head{font-weight:700;color:var(--deep);margin-bottom:8px}
.story-widget .sw-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:15px}
.story-widget input[type=range]{width:min(420px,70%);accent-color:var(--deep)}
.story-widget svg{width:100%;height:auto;display:block;margin-top:6px;touch-action:none;user-select:none}
.story-widget .sw-read,.story-widget .sw-eq{font-size:15px;line-height:1.5;margin-top:6px}
.story-widget .sw-eq{min-height:3em}
.story-widget .sw-controls{display:flex;flex-wrap:wrap;gap:10px 22px;align-items:center;font-size:14px;margin-bottom:6px}
.story-widget .sw-grp{display:inline-flex;gap:6px;align-items:center}
.story-widget button{font:inherit;font-size:13.5px;padding:5px 10px;border:1px solid #9AA5A0;background:#fff;border-radius:5px;cursor:pointer}
.story-widget button.on{background:var(--deep);color:#fff;border-color:var(--deep)}
.story-widget .sw-tag{font-size:13px;color:#7A5E0A;background:#FBF4DF;padding:1px 6px;border-radius:4px}
.story-widget .sw-small{font-size:13px;color:var(--grey)}
.story-widget .sw-note{font-size:13px;color:var(--grey);margin-top:4px}
.story-widget .sw-pt{cursor:grab}
@media (max-width:900px){nav#side{display:none}main{margin-left:0}.wrap{padding:0 16px 30px}#eng-bar{padding:6px 12px}.pgrid,.glance{grid-template-columns:1fr}.hero-top{flex-direction:column;align-items:flex-start}.logos.md{flex-direction:row}header.hero h1{font-size:27px}}
'''

HOME_SECTIONS = '''
<section class="part" id="flow"><div class="part-head"><span class="tag">Workflow</span><h1>How a regression analysis runs</h1></div>
<div class="flow">
<div><b>1 · Explore</b>scatter plots, correlations, normality of the variables (Part 0)</div>
<div><b>2 · Specify</b>choose Y, the X's and the functional form; choose the model by the scale of Y (Part D)</div>
<div><b>3 · Estimate</b>OLS: b = (X′X)⁻¹X′y (Parts A–B)</div>
<div><b>4 · Diagnose</b>test all ten assumptions with residuals (Parts A–C)</div>
<div><b>5 · Remedy</b>robust SE, WLS, transformations, dropping redundant X's, GLS (Part C)</div>
<div><b>6 · Interpret &amp; predict</b>coefficients, intervals, forecasts with validation (Parts A–B)</div>
</div></section>

<section class="part" id="assumptions"><div class="part-head"><span class="tag">Reference card</span><h1>The ten OLS assumptions: test, symptom, remedy</h1></div>
<table class="wide"><thead><tr><th>#</th><th>Assumption</th><th>How to test (R · Python)</th><th>If violated</th><th>Remedy</th><th>Where</th></tr></thead><tbody>
<tr><td>1</td><td>Linear in parameters</td><td>residual-vs-fitted plot, RESET: <code>resettest()</code> · <code>linear_reset()</code></td><td>biased fit, patterned residuals</td><td>transform X or Y, add X², functional forms</td><td>A, B</td></tr>
<tr><td>2</td><td>X independent of the error</td><td>study design (cannot be tested with OLS residuals)</td><td>biased, inconsistent b</td><td>instrumental variables, better design</td><td>A</td></tr>
<tr><td>3</td><td>Zero mean of the error</td><td><code>mean(resid)</code></td><td>absorbed by the intercept</td><td>keep an intercept</td><td>A</td></tr>
<tr><td>4</td><td>Homoscedasticity</td><td>e² plot, Park, Glejser, Spearman, Goldfeld–Quandt, Breusch–Pagan(-Godfrey), White</td><td>inefficient b, wrong SEs</td><td>White robust SEs, WLS, log transform, FGLS</td><td>A, B, C</td></tr>
<tr><td>5</td><td>No autocorrelation</td><td>time / lag plots, ACF, runs, Durbin–Watson, Breusch–Godfrey, Ljung–Box</td><td>understated SEs, too-good R² and t</td><td>Newey–West SEs, Cochrane–Orcutt, first differences, respecify</td><td>A, B, C</td></tr>
<tr><td>6</td><td>n &gt; number of parameters</td><td>count the residual df</td><td>no estimate / no inference</td><td>more data, fewer X's</td><td>A, B</td></tr>
<tr><td>7</td><td>Variation in X, no extreme outliers</td><td>Var(X), leverage, Cook's D, Bonferroni outlier test</td><td>a few points drive the fit</td><td>check the data, robust/quantile regression</td><td>A, B</td></tr>
<tr><td>8</td><td>No perfect multicollinearity</td><td>correlations, VIF/tolerance, condition index, Klein's rule</td><td>large variances, wrong signs</td><td>drop/combine X's, prior restrictions, more data, ridge</td><td>B, C</td></tr>
<tr><td>9</td><td>Correct specification</td><td>RESET, theory, compare functional forms</td><td>omitted-variable bias</td><td>add variables, change the form</td><td>A, B, C</td></tr>
<tr><td>10</td><td>Normality of the error</td><td>Q–Q plot, Shapiro–Wilk, KS/Lilliefors, Anderson–Darling, Jarque–Bera, Pearson χ²</td><td>t and F only approximate (small n)</td><td>transform Y, larger n, bootstrap</td><td>0, A, B</td></tr>
</tbody></table>
<p class="small">H₀ of every diagnostic test = "the assumption holds". <b>p &gt; 0.05 → do not reject</b> (the assumption is compatible with the data); <b>p ≤ 0.05 → reject</b> (evidence of a problem).</p></section>

<section class="part" id="types"><div class="part-head"><span class="tag">Map</span><h1>Types of regression: chosen by the scale of Y</h1></div>
<table class="wide"><thead><tr><th>Y is…</th><th>Model</th><th>R</th><th>Python</th><th>Part</th></tr></thead><tbody>
<tr><td rowspan="5">interval / ratio</td><td>01 Simple linear</td><td><code>lm(y ~ x)</code></td><td><code>smf.ols("y ~ x")</code></td><td>A</td></tr>
<tr><td>02 Multiple linear</td><td><code>lm(y ~ x2 + x3)</code></td><td><code>smf.ols("y ~ x2 + x3")</code></td><td>B</td></tr>
<tr><td>03 Standardised</td><td><code>lm(scale(y) ~ scale(x2) + …)</code></td><td>z-score, then <code>ols</code></td><td>B</td></tr>
<tr><td>04 Quantile</td><td><code>quantreg::rq(y ~ x, tau)</code></td><td><code>smf.quantreg().fit(q)</code></td><td>D</td></tr>
<tr><td>05 Dummy variable</td><td><code>lm(y ~ D * x)</code></td><td><code>smf.ols("y ~ D * x")</code></td><td>B</td></tr>
<tr><td>censored</td><td>06 Tobit</td><td><code>AER::tobit(y ~ x, left = 0)</code></td><td>ML (<code>GenericLikelihoodModel</code>)</td><td>D</td></tr>
<tr><td rowspan="3">nominal</td><td>07 Binary logit</td><td><code>glm(family = binomial("logit"))</code></td><td><code>smf.logit</code></td><td>D, E</td></tr>
<tr><td>08 Binary probit</td><td><code>glm(family = binomial("probit"))</code></td><td><code>smf.probit</code></td><td>D, E</td></tr>
<tr><td>09 Multinomial logit</td><td><code>nnet::multinom</code></td><td><code>sm.MNLogit</code></td><td>D</td></tr>
<tr><td>ordinal</td><td>10 Ordinal logistic</td><td><code>MASS::polr</code></td><td><code>OrderedModel</code></td><td>D</td></tr>
<tr><td>units × time</td><td>11 Panel data</td><td><code>plm(model = "within" / "random")</code></td><td>LSDV + GLS by hand</td><td>D</td></tr>
</tbody></table></section>
'''

REFERENCES = '''
<section class="part" id="refs"><div class="part-head"><span class="tag">Read more</span><h1>References</h1></div>
<ul>
<li>Gujarati, D. N. &amp; Porter, D. C. (2009). <i>Basic Econometrics</i>, 5th ed. McGraw-Hill. Ch. 2–8 (two-variable and multiple regression), Ch. 6 (functional forms, standardised variables), Ch. 9 (dummy variables), Ch. 10–12 (multicollinearity, heteroscedasticity, autocorrelation), Ch. 15 (logit, probit, Tobit), Ch. 16 (panel data).</li>
<li>Koutsoyiannis, A. (1977). <i>Theory of Econometrics</i>, 2nd ed. Macmillan.</li>
<li>Wooldridge, J. M. <i>Introductory Econometrics: A Modern Approach</i>. Cengage. Ch. 7 (dummy variables), Ch. 17 (limited dependent variables).</li>
<li>Agresti, A. <i>Categorical Data Analysis</i> and <i>Analysis of Ordinal Categorical Data</i>. Wiley.</li>
<li>Long, J. S. (1997). <i>Regression Models for Categorical and Limited Dependent Variables</i>. Sage.</li>
<li>Hosmer, D. W., Lemeshow, S. &amp; Sturdivant, R. X. (2013). <i>Applied Logistic Regression</i>, 3rd ed. Wiley (Hosmer–Lemeshow test, influence diagnostics, model building).</li>
<li>Galton, F. (1886). Regression towards mediocrity in hereditary stature. <i>Journal of the Anthropological Institute of Great Britain and Ireland</i> 15: 246–263 (family heights, Prologue; data via the R package HistData, Friendly).</li>
<li>Bliss, C. I. (1935). The calculation of the dosage-mortality curve. <i>Annals of Applied Biology</i> 22: 134–167 (beetle bioassay data, Part E).</li>
<li>Finney, D. J. (1971). <i>Probit Analysis</i>, 3rd ed. Cambridge University Press (LD50 and fiducial limits).</li>
<li>Cinar, I. &amp; Koklu, M. (2019). Classification of rice varieties using artificial intelligence methods. <i>International Journal of Intelligent Systems and Applications in Engineering</i> 7(3): 188–194, doi:10.18201/ijisae.2019355381 (rice data, Part E; UCI Machine Learning Repository, CC BY 4.0).</li>
<li>Box, G. E. P. &amp; Tidwell, P. W. (1962). Transformation of the independent variables. <i>Technometrics</i> 4: 531–550.</li>
<li>Koenker, R. (2005). <i>Quantile Regression</i>. Cambridge University Press.</li>
<li>Belsley, D. A., Kuh, E. &amp; Welsch, R. E. (1980). <i>Regression Diagnostics</i>. Wiley (condition index).</li>
<li>Software. R: <code>lmtest</code>, <code>car</code>, <code>sandwich</code>, <code>nortest</code>, <code>tseries</code>, <code>moments</code>, <code>AER</code>, <code>MASS</code>, <code>nnet</code>, <code>plm</code>, <code>quantreg</code>. Python: <code>statsmodels</code>, <code>scipy</code>, <code>pandas</code>, <code>matplotlib</code>. In-browser engines: webR (R) and Pyodide (Python).</li>
</ul></section>
'''
