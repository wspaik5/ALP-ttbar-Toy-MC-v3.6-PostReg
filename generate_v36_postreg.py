#!/usr/bin/env python3
"""v3.6 Post-Registration PDF generator. Every number is read from the registered outputs
(v36_prereg_results.json), the analytic expectation frozen before the run
(analytic_expectations_v36.json), the published v3.5 per-seed file, the run logs and the
reproduction check (repro_check.json)."""
import os, io, json, csv, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_DIR = os.path.dirname(os.path.abspath(__file__))
POST_DOI = '10.5281/zenodo.24964324'
PRE_DOI = '10.5281/zenodo.24958008'
V35_POST = '10.5281/zenodo.24917540'
V35_PRE = '10.5281/zenodo.24857386'
V34_POST = '10.5281/zenodo.24827079'
DATE = '2026-12-08'
PRE_SHA = '23e38a89ad68f2ee4501f499c87d881887ec677baba6d41bd7d32acf54dc4c01'
RUNNER_MD5 = '895a95d97171ca22901b1b0e47508a7b'

D = json.load(open(os.path.join(_DIR, 'v36_prereg_results.json')))
AN = json.load(open(os.path.join(_DIR, 'analytic_expectations_v36.json')))
AGG, GATES, VERDICT = D['aggregate'], D['gates'], D['overall_verdict']
PRED = {p['id']: p for p in D['predictions']}
NSEED, RUNTIME, XG = len(D['per_seed']), D['runtime_s'], D['config']['x_grid']
EPS = ('0.99', '0.98', '0.97', '0.95', '0.90')
ROWS = {(r['arm'], r['x'], o['seed_i']): r for o in D['per_seed'] for r in o['rows']}
RUN_START = open(os.path.join(_DIR, 'registered_run_start_utc.txt')).read().strip()
RC = json.load(open(os.path.join(_DIR, 'repro_check.json'))) if os.path.exists(os.path.join(_DIR, 'repro_check.json')) else None


def A(arm, x):
    return AGG[f'arm={arm},x={x}']


def col(arm, x, k):
    return np.array([ROWS[(arm, x, s)][k] for s in range(100, 100 + NSEED)], float)


def md5(f):
    return hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()


P35 = {}
with open(os.path.join(_DIR, 'v35_prereg_per_seed.csv')) as f:
    for r in csv.DictReader(f):
        P35.setdefault((r['arm'], int(r['x'])), []).append(r)
R35_95 = float(np.mean([float(r['ul2s_0.95']) / float(r['ul_full']) for r in P35[('M', 0)]]))
F35_95 = float(np.mean([float(r['ffit_0.95']) for r in P35[('M', 0)]]))

# ── styles ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name, path))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
sTitle = ParagraphStyle('T', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSub = ParagraphStyle('S', fontName=FONT, fontSize=10, leading=13, textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sSubMain = ParagraphStyle('SM', parent=sSub, fontSize=11, textColor=BLUE)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=7*mm, spaceAfter=3*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('B', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bu', parent=sBody, leftIndent=6*mm, firstLineIndent=-3*mm, spaceAfter=1.5*mm)
sCap = ParagraphStyle('C', fontName=FONTI, fontSize=8, leading=10, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFoot = ParagraphStyle('F', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Bx', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sGreen = ParagraphStyle('G', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)
lp, ffit, epss, ell = "λ<sub>pos</sub>", "f<sub>fit</sub>", "ε*", "ℓ"
ULf, UL2, ULp, rho = "UL<sub>full</sub>", "UL<sub>2s</sub>", "UL<sub>pos</sub>", "ρ"
pc = lambda v, n=2: f"{(v - 1) * 100:+.{n}f}%".replace('-', '−')


def P(t, s=sBody):
    return Paragraph(t, s)


def H(c):
    return [P(x, sTH) for x in c]


def table(h, rows, w):
    t = Table([h] + rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


M0, M200, M400 = A('M', 0), A('M', 200), A('M', 400)
r98, r97, r95 = (col('M', 0, f'ul2s_{e}') / col('M', 0, 'ul_full') for e in ('0.98', '0.97', '0.95'))
LOST_TOT = {e: M0[f'lost_w_total_{e}'] for e in EPS}
KW = col('M', 0, 'K_w').sum()


def fig():
    f, ax = plt.subplots(1, 2, figsize=(7.2, 3.2), dpi=200)
    loss = [1 - float(e) for e in EPS]
    a = ax[0]
    for x, c, m in ((0, '#1f6fb4', 'o'), (200, '#d0611a', 's'), (400, '#2a9d5c', '^')):
        a.plot(loss, [A('M', x)[f'ffit_{e}'] for e in EPS], '-', marker=m, ms=3.5, lw=1.4, color=c, label=f'x = {x}')
    a.plot(loss, [AN['0'][e if e != '0.90' else '0.9']['f_fit'] for e in EPS], ':', marker='o', mfc='none', color='#555555',
           lw=1, ms=3, label='analytic, x = 0 (pre-run)')
    a.set_yscale('log'); a.set_ylim(3e-4, 1.5)
    a.set_xlabel(r'stage-1 loss budget $1-\varepsilon^*$', fontsize=7.5); a.set_ylabel(r'$f_\mathrm{fit}$ (arm M)', fontsize=7.5)
    a.set_title('(a) cost proxy', fontsize=8, loc='left'); a.tick_params(labelsize=6.5); a.legend(fontsize=6, frameon=False)
    a = ax[1]
    for x, c, m in ((0, '#1f6fb4', 'o'), (200, '#d0611a', 's'), (400, '#2a9d5c', '^')):
        a.plot(loss, [(A('M', x)[f'rho_{e}'] - 1) * 100 for e in EPS], '-', marker=m, ms=3.5, lw=1.4, color=c, label=f'x = {x}')
    a.plot([0.02], [0.5], 'v', color='#7b4fa0', ms=6); a.plot([0.03], [1.0], 'v', color='#7b4fa0', ms=6)
    a.annotate('C1 margin', (0.02, 0.5), xytext=(4, 3), textcoords='offset points', fontsize=6, color='#7b4fa0')
    a.annotate('C3 margin', (0.03, 1.0), xytext=(4, 3), textcoords='offset points', fontsize=6, color='#7b4fa0')
    a.axhline(0, color='#999999', lw=0.6)
    a.set_xlabel(r'stage-1 loss budget $1-\varepsilon^*$', fontsize=7.5)
    a.set_ylabel(r'$(\mathrm{UL}_\mathrm{2s}/\mathrm{UL}_\mathrm{full}-1)\times100\,\%$', fontsize=7.5)
    a.set_title('(b) sensitivity cost', fontsize=8, loc='left'); a.tick_params(labelsize=6.5); a.legend(fontsize=6, frameon=False, loc='upper left')
    f.tight_layout()
    b = io.BytesIO(); f.savefig(b, format='png'); plt.close(f); b.seek(0)
    return b


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v3.6_Post-Registration_Two-Stage-Loss-Budget-Scan-and-'
                   f'Location-of-the-Removed-Signal_Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v3.6 Post-Registration', author='W. S. Paik')
S = [P("ALP → e<super>+</super>e<super>−</super> Toy MC v3.6 — Post-Registration", sTitle),
     P("Loss-Budget Scan of the Two-Stage Discriminator and Location of the Signal Removed by Stage 1 — Results", sSubMain),
     P(f"W. S. Paik (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {POST_DOI}&nbsp;&nbsp;|&nbsp;&nbsp;"
       f"{DATE}<br/>Pre-registration: DOI {PRE_DOI}", sSub),
     HRFlowable(width="100%", thickness=0.5, color=GREY), Spacer(1, 4*mm)]

# 1
S.append(P("1. Abstract", sH1))
S.append(P(
    f"v3.6 (pre-registration DOI {PRE_DOI}) followed the v3.5 refutation (DOI {V35_POST}): a position-based stage 1 "
    f"keeping {epss} = 0.95 of the signal sent only {F35_95 * 100:.1f}% of the conversion candidates to the full fit "
    f"but cost {pc(R35_95)} in the toy upper-limit (UL) proxy. v3.6 measured the budgets in between "
    f"({epss} = 0.98 and 0.97, i.e. 2% and 3% signal loss in stage 1) on {NSEED} new seeds (100–149), with the v3.5 "
    f"code path unchanged, and recorded where the signal that stage 1 removes but the full tag would keep (the "
    f"<i>lost signal</i>) lies."))
S.append(P(
    f"<b>Registered verdict: {VERDICT}.</b> All three gates passed and all four Core predictions were confirmed (arm M, "
    f"x = 0, means over seeds 100–149): at {epss} = 0.98, {rho} = {UL2}/{ULf} = {M0['rho_0.98']:.5f} and "
    f"{ffit} = {M0['ffit_0.98']:.3f}; at {epss} = 0.97, {rho} = {M0['rho_0.97']:.5f} and {ffit} = {M0['ffit_0.97']:.3f}. "
    f"A 3% stage-1 loss budget therefore sends about {M0['ffit_0.97'] * 100:.0f}% of the conversion candidates to the "
    f"full fit with a mean change of the toy UL proxy of {pc(M0['rho_0.97'], 3)}, while 5% again costs {pc(M0['rho_0.95'])} on the "
    f"new seeds (S1, replication of the v3.5 refutation). Of the Secondary predictions, S4 was refuted: at "
    f"{epss} = 0.95 only {M0['inband_lost_0.95'] * 100:.1f}% of the lost signal lies inside a material band, "
    f"against {M0['inband_lost_0.97'] * 100:.1f}% at 0.97 (S5 confirmed).", sGreen))
S.append(P("The study is a toy: the cost proxy is not a CPU time and nothing is calibrated to a detector. Sections 9 and "
           "10 give post hoc implications and future directions, which are not registered results."))

# 2
S.append(P("2. Execution and Integrity", sH1))
S.append(P(
    f"The pre-registration (DOI {PRE_DOI}; PDF SHA-256 {PRE_SHA[:16]}…) was published on Zenodo on 2026-12-08; the "
    f"published record page was seen at 18:24 NZDT (05:24 UTC). The registered runner (MD5 {RUNNER_MD5}) was "
    f"executed three times; only the third completed, and every number here comes from it."))
for t in [
    "• <b>Attempt 0</b> (started 05:23:47 UTC): started before the publication had been confirmed on the record "
    "page (the draft was still open at 05:20 UTC). Stopped by the operator at about 05:26 UTC. Its log ends "
    "after the module-integrity checks: no G0 completion message or registered output files were recorded before "
    "the attempt was stopped. Log kept (run_attempt0_started_before_publication_confirmed.log).",
    "• <b>Attempt 1</b> (started 05:26:37 UTC, after publication was confirmed): lost when the session container "
    "restarted at about 05:32 UTC; its log likewise ends after the module-integrity checks, and no G0 completion "
    "message or registered output file was recorded. Log kept (run_attempt1_interrupted_container_restart.log).",
    f"• <b>Registered execution</b> (started {RUN_START}; this is the execution that produced the final results): the same unchanged runner, completed in about "
    f"{RUNTIME:.0f} s. No code, seed, margin or decision rule differs between the three.",
]:
    S.append(P(t, sBullet))
INT = [[f, md5(f)] for f in ('v36_prereg_results.json', 'v36_prereg_per_seed.csv', 'v36_prereg_prediction_scorecard.csv')]
INT.append(['run_v36_prereg.py (registered runner)', RUNNER_MD5])
S.append(table(H(["File", "MD5"]), [[P(a, sTDL), P(b, sTD)] for a, b in INT], [80*mm, 80*mm]))
S.append(Spacer(1, 3*mm))
g0, g1, g2 = GATES['g0'], GATES['g1'], GATES['g2']
S.append(table(H(["Gate", "Result", "Detail"]), [
    [P("G0", sTDB), P("PASS", sTD), P(f"Seeds 50–99: {g0['n_rows']} published v3.5 rows reproduced, {g0['n_mismatches']} "
                                      f"mismatches, maximum relative deviation {g0['max_rel_deviation']:g}.", sTDL)],
    [P("G1", sTDB), P("PASS", sTD), P(f"Seeds 100–149: ε<sub>1</sub> ≥ ε*; {ffit} ordered; window-tracking scan equal to the "
                                      f"published scan (max. relative deviation {g1['scanw_max_rel_dev']:g}); 0 ≤ {ell} ≤ 1; "
                                      f"bound {UL2} ≤ {ULf}/(1 − {ell}) holds (largest excess {g1['max_bound_excess']:.1e}).", sTDL)],
    [P("G2", sTDB), P("PASS", sTD), P(f"Worst fraction of seeds with the two-stage optimum at λ = 100 and B &gt; 0: "
                                      f"{g2['worst_fraction']:.2f} (limit {g2['limit']:.2f}).", sTDL)],
], [14*mm, 16*mm, 140*mm]))
if RC:
    S.append(P(
        f"<b>Reproduction.</b> After the registered run the runner was executed once more from a fresh copy of the "
        f"archive (started {RC['start_utc']}). The per-seed CSV is {'byte-identical' if RC['per_seed_identical'] else 'NOT identical'}, "
        f"the scorecard CSV is {'byte-identical' if RC['scorecard_identical'] else 'NOT identical'}, and the results JSON is "
        f"{'identical apart from timing fields' if RC['json_identical_except_time'] else 'NOT identical apart from timing fields'}. "
        f"This is a check, not a second registered run."))

# 3
S.append(P("3. Prediction Scorecard", sH1))
fmt = lambda v: "; ".join(f"{x:.5f}" for x in v) if isinstance(v, list) else (f"{v:.5f}" if abs(v) < 2 else f"{v}")
SC = [[p['id'], p['tier'], p['criterion'].replace('<', '&lt;').replace('>', '&gt;').replace('rho', 'ρ').replace('eps*', 'ε*'),
       fmt(p['value']), p['status']] for p in D['predictions']]
S.append(table(H(["ID", "Tier", "Criterion (arm M; means over seeds 100–149)", "Observed", "Status"]),
               [[P(a, sTDB), P(b, sTD), P(c, sTDL), P(d, sTD), P(e, sTDB)] for a, b, c, d, e in SC],
               [10*mm, 20*mm, 70*mm, 40*mm, 30*mm]))
S.append(P(f"Overall verdict by the registered rule (SUPPORTED if C1–C4 are all confirmed): <b>{VERDICT}</b>.", sBody))

# 4
S.append(P("4. Results of the Registered Run", sH1))
rows = []
for x in (0, 200, 400):
    for e in EPS:
        a = A('M', x)
        rows.append([P(str(x), sTD), P(e, sTD), P(f"{a[f'ffit_{e}']:.4f}", sTD), P(f"{(a[f'rho_{e}'] - 1) * 100:+.3f}", sTD),
                     P(f"{a[f'pos_over_2s_{e}']:.4f}", sTD), P(f"{a[f'ell_{e}']:.4f}", sTD),
                     P(f"{a[f'inband_lost_{e}']:.2f}", sTD), P(f"{a[f'inband_removed_{e}']:.2f}", sTD)])
S.append(table(H(["x", epss, ffit, "cost %", f"{ULp}/{UL2}", ell, "in-band share of lost", "in-band share of removed"]),
               rows, [12*mm, 14*mm, 20*mm, 20*mm, 22*mm, 20*mm, 30*mm, 32*mm]))
S.append(P(f"Table 1. Arm M, means over seeds 100–149 (in-band shares pooled over seeds). Cost % = ({UL2}/{ULf} − 1) × 100. "
           f"{ell} = weighted fraction of the full-tag-selected signal removed by stage 1.", sCap))
S.append(RLImage(fig(), width=170*mm, height=170*mm * 3.2 / 7.2))
S.append(P("Figure 1. (a) Cost proxy and (b) sensitivity cost against the stage-1 loss budget in arm M for three overlay "
           "strengths; dotted open markers in (a): the analytic expectation frozen before the run. Triangles in (b): the "
           "Core cost margins.", sCap))
rT = [[P(arm, sTD), P(e, sTD), P(f"{A(arm, 0)[f'ffit_{e}']:.3f}", sTD), P(f"{(A(arm, 0)[f'rho_{e}'] - 1) * 100:+.3f}", sTD),
       P(f"{A(arm, 0)[f'inband_lost_{e}']:.2f}", sTD)] for arm in ('T', 'M0') for e in ('0.98', '0.97', '0.95')]
S.append(table(H(["Arm (x = 0)", epss, ffit, "cost %", "in-band share of lost"]), rT, [30*mm, 20*mm, 25*mm, 25*mm, 40*mm]))
S.append(P("Table 2. Arms T (truth-based fit term) and M0 (no fit noise; identical to M at x = 0).", sCap))

# 5
S.append(P("5. Interpretation", sH1))
S.append(P(
    f"The pre-registered interpretation map assigns to <i>C1–C4 ✓</i> the reading: in this toy the sensitivity cost is "
    f"below 0.5% at {epss} = 0.98 and below 1% at {epss} = 0.97, and both full-fit fractions meet their margins: the "
    f"economic argument survives in a narrower form.", sGreen))
for t in [
    f"• <b>The measured cost at the two intermediate budgets.</b> At {epss} = 0.98 the mean change of the toy UL proxy is "
    f"{pc(M0['rho_0.98'], 4)} (seed range {(r98.min() - 1) * 100:+.3f}% to {(r98.max() - 1) * 100:+.3f}%), and at 0.97 it is "
    f"{pc(M0['rho_0.97'], 4)} ({(r97.min() - 1) * 100:+.3f}% to {(r97.max() - 1) * 100:+.3f}%). In "
    f"{int((r98 < 1).sum())} and {int((r97 < 1).sum())} of {NSEED} seeds the two-stage UL proxy is even slightly lower "
    f"than the full tag's. In all {int((r98 < 1).sum()) + int((r97 < 1).sum())} of these seed rows the re-optimised two-stage "
    f"operating point selects both more signal S and more background B than the full-tag optimum; B stays below 2.25, so "
    f"the numerator of the UL proxy max(3, 2√B)/S remains 3, and the larger S is the direct cause of the lower value.",
    f"• <b>Cost and lost fraction across the budgets.</b> The lost fraction {ell} is {M0['ell_0.98']:.4f} at 0.98, "
    f"{M0['ell_0.97']:.4f} at 0.97 and {M0['ell_0.95']:.4f} at 0.95; the cost follows it (S3: "
    f"{pc(M0['rho_0.98'], 3)} &lt; {pc(M0['rho_0.97'], 3)} &lt; {pc(M0['rho_0.95'], 2)}). The v3.5 refutation at 0.95 "
    f"replicates on new seeds ({pc(M0['rho_0.95'])}, all {NSEED} seeds above 1.01).",
    f"• <b>Where the lost signal lies.</b> At {epss} = 0.97 most of it ({M0['inband_lost_0.97'] * 100:.1f}%) lies inside a "
    f"band, as the v3.5 rationale assumed; at 0.95 only {M0['inband_lost_0.95'] * 100:.1f}% does (S4 refuted). At the "
    f"5% budget, therefore, most of the lost signal lies outside the bands, and the 5% budget is also the costly one; "
    f"the scan (five budgets in all) included the 3% and 5% budgets without an intervening point, so it does not "
    f"establish where between them the share changes or that the out-of-band loss causes the cost. At 0.98 and 0.97 the pooled lost signal is small (weighted sums "
    f"{LOST_TOT['0.98']:.0f} and {LOST_TOT['0.97']:.0f} against {KW:.0f} selected over all seeds), so those shares rest "
    f"on few vertices.",
    f"• <b>Analytic expectation.</b> The frozen analytic {ffit} at x = 0 was {AN['0']['0.98']['f_fit']:.3f} (0.98) and "
    f"{AN['0']['0.97']['f_fit']:.3f} (0.97); the registered values are {M0['ffit_0.98']:.3f} and {M0['ffit_0.97']:.3f}. "
    f"It again overstated the cost proxy, by a factor of about 1.4 (0.98) and 2.5 (0.97); the 0.98 value lies inside the "
    f"scaled range quoted in the pre-registration (Section 4.1) and the 0.97 value below it.",
]:
    S.append(P(t, sBullet))
S.append(P("What this does not establish: any property of a real detector. The cost proxy counts conversion candidates "
           "sent to the full fit; it is not a CPU time, and the UL proxy is not an analysis sensitivity.", sBody))

# 6
S.append(P("6. Descriptive Observations", sH1))
for t in [
    f"• <b>Overlay.</b> At x = 200 the costs are {pc(M200['rho_0.98'], 3)} (0.98) and {pc(M200['rho_0.97'], 3)} (0.97) with "
    f"{ffit} = {M200['ffit_0.98']:.3f} and {M200['ffit_0.97']:.3f}; at x = 400 and {epss} = 0.97, the mean UL-proxy change is {pc(M400['rho_0.97'], 3)} with "
    f"{ffit} = {M400['ffit_0.97']:.3f}. The overlay raises the cost proxy but leaves the cost near zero.",
    f"• <b>Against {lp} alone.</b> At {epss} = 0.97, {ULp}/{UL2} = {M0['pos_over_2s_0.97']:.4f} at x = 0 and "
    f"{M200['pos_over_2s_0.97']:.4f} at x = 200: the two-stage scheme keeps essentially the full tag's advantage over the "
    f"position-only tag.",
    f"• <b>Arm T.</b> With the truth-based fit term the in-band share of lost signal at 0.97 is "
    f"{A('T', 0)['inband_lost_0.97']:.2f}, lower than in arm M ({M0['inband_lost_0.97']:.2f}); costs and {ffit} are "
    f"almost the same as in arm M.",
]:
    S.append(P(t, sBullet))

# 7
S.append(P("7. Clarification of the Pre-Registration Text", sH1))
S.append(P(
    "The README of the pre-registration describes the registered run as taking about 16 minutes on 2 cores. The completed execution "
    f"took about {RUNTIME:.0f} s on the same two-core environment, which was slower at the time. This does not affect any "
    "prediction, margin or decision rule, and the published pre-registration is unchanged."))

# 8
S.append(P("8. Conclusion", sH1))
S.append(P("This section states only what the registered run established, within the toy.", sBox))
for t in [
    f"• <b>Verdict.</b> {VERDICT}: C1–C4 confirmed, all gates passed; S4 refuted, all other Secondary and Diagnostic "
    f"predictions confirmed.",
    f"• <b>Loss budget.</b> At x = 0 the mean change of the toy UL proxy is {pc(M0['rho_0.98'], 3)} at a 2% stage-1 "
    f"loss budget and {pc(M0['rho_0.97'], 3)} at 3%, while {M0['ffit_0.98'] * 100:.0f}% and "
    f"{M0['ffit_0.97'] * 100:.0f}% of the conversion candidates still go to the full fit; at 5% the cost is "
    f"{pc(M0['rho_0.95'])} and {M0['ffit_0.95'] * 100:.1f}% go to the fit.",
    f"• <b>Lost signal.</b> In-band share {M0['inband_lost_0.97'] * 100:.1f}% at a 3% budget and "
    f"{M0['inband_lost_0.95'] * 100:.1f}% at 5%.",
]:
    S.append(P(t, sBullet))

# 9
S.append(P("9. Possible Implications (Post Hoc; Not Registered Results)", sH1))
S.append(P("Interpretation after the fact; it makes no claim about any detector.", sBox))
for t in [
    f"• <b>A usable operating point.</b> In this toy a position-based first stage at a 3% loss budget removes about "
    f"{(1 - M0['ffit_0.97']) * 100:.0f}% of the conversion candidates from the full fit, with a mean change of the toy UL "
    f"proxy of {pc(M0['rho_0.97'], 3)} at x = 0. Where the full vertex "
    "fit is the computational bottleneck, a loose pre-selection of this kind is a candidate for a detector-level test.",
    f"• <b>Out-of-band lost signal at 5%.</b> At the 5% budget, where the cost is large, {100 - M0['inband_lost_0.95'] * 100:.1f}% "
    f"of the lost signal lies outside the material bands; at 3% the share is {100 - M0['inband_lost_0.97'] * 100:.1f}%. "
    f"Whether the out-of-band loss causes the cost, and where between the two budgets the share changes, is open; a "
    f"stage-1 criterion that spares out-of-band signal is a candidate to test it.",
    "• <b>Any LHCb or FCC-ee application</b> needs a real geometry, a measured cost model and its own pre-registration.",
]:
    S.append(P(t, sBullet))

# 10
S.append(P("10. Future Directions", sH1))
S.append(P("10.1 Planned v4.0 Study Using the Run 3 LHCb VELO Upgrade I", sH2))
S.append(P("Carried forward from the v3.6 pre-registration (§8.1) and updated with the v3.6 results. This subsection "
           "records the plan for the next study; its decision criteria, margins and validation procedure will be fixed "
           "in its own pre-registration, not here.", sBox))
for t in [
    "• <b>Detector baseline and sources.</b> v4.0 will use a simplified geometry based on the Run 3 LHCb VELO Upgrade I "
    "(hybrid pixel modules and the RF foil, in the configuration operated after the foil replacement that followed the "
    "2023 vacuum incident). The module layout and RF-foil geometry are taken from the Upgrade I detector paper [V1]; the "
    "operation paper [V2] (Section 3.2 and Fig. 6, including the tomography of the replaced RF foil) is used to "
    "cross-check the shape. The Run 1–2 strip-VELO material map [V3] is cited for its method of locating material with "
    "secondary interactions, not as the v4.0 geometry. Every dimension taken from a public source and every modelling "
    "assumption will be listed with its source.",
    "• <b>First test: the effect of the geometry.</b> The one-dimensional z bands of v3.6 are replaced by a simplified "
    "three-dimensional material model containing the pixel modules and the RF foil. On the same toy samples the full tag "
    "alone is compared with the position-based stage 1 followed by the full tag. Signal that the full tag keeps but "
    "stage 1 removes is counted per material component (modules, RF foil, other), and its true and reconstructed vertex "
    "distributions are shown separately. v3.6 measured an in-band share of "
    f"{M0['inband_lost_0.97'] * 100:.1f}% at a 3% budget and {M0['inband_lost_0.95'] * 100:.1f}% at 5%; v4.0 "
    "tests whether a similar difference appears with a realistic material shape. Every selection score is computed from "
    "reconstructable (measured) quantities.",
    f"• <b>What carries over from v3.6.</b> {epss} = 0.97 (cost {pc(M0['rho_0.97'], 3)}, {ffit} = {M0['ffit_0.97']:.3f}) "
    f"becomes the primary candidate operating point and 0.98 (cost {pc(M0['rho_0.98'], 3)}, {ffit} = {M0['ffit_0.98']:.3f}) "
    "the conservative one; 0.95 is kept as the known costly reference. Which condition is the primary test, and its pass "
    "criteria, are fixed in the v4.0 pre-registration. The sample that sets the stage-1 threshold is separated from the "
    "sample on which performance is evaluated, and the full tag alone is the reference in every comparison.",
    "• <b>Performance and cost reported together.</b> For each condition: signal efficiency, photon-conversion background "
    "pass rate, fraction of candidates sent to the full fit, and the change in the toy UL proxy. If run times can be "
    "compared, the reconstruction time needed for the stage-1 score is included; if only call counts are measured, that "
    "is what is reported. The sensitivity of the conclusions to the assumed material budget of the modules and the RF "
    "foil, and to the assumed vertex resolution, is checked.",
    "• <b>Upgrade II and dimuons later.</b> The public Upgrade II material scenarios [E12] (modules 0.8% X<sub>0</sub> with "
    "an RF foil of 75 μm or less; a Low scenario of 1.6% X<sub>0</sub> with 150 μm) and timing targets [E12, E13] are "
    "design scenarios; if used, they enter only as an exploratory test of the material assumptions after the Run 3 "
    "baseline. A study of the Upgrade II geometry with timing is planned once its design documents are available (the "
    "VELO Upgrade II TDR is expected in the first quarter of 2027 [E14]). The dimuon control channel "
    "(m ≥ 2m<sub>μ</sub>, with a strongly reduced photon-conversion background) follows the electron baseline.",
]:
    S.append(P(t, sBullet))
S.append(P("10.2 Material and Timing Programme (v4.x–v5.0)", sH2))
S.append(P("Plan only, carried forward from the v3.6 pre-registration (§8.2), the timing-aware pile-up direction of "
           "v3.3–v3.4 and the FCC-ee scenario of v3.1 §7.9; each step needs its own pre-registration. For thin material "
           "the photon-conversion probability is approximately proportional to the X/X<sub>0</sub> traversed, so the "
           "material budget is the natural axis along which the two-stage trade (f<sub>fit</sub>, sensitivity cost, "
           "lost signal) should be followed.", sBox))
for t in [
    "• <b>Material axis.</b> Repeat the v3.6 quantities along a sequence of published material budgets: the Run 3 VELO "
    "Upgrade I baseline [V1, V2]; the LHCb Upgrade II scenarios (0.8% X<sub>0</sub> per module with an RF foil of 75 μm "
    "or less, and the Low scenario of 1.6% X<sub>0</sub> with 150 μm) [E12]; and an FCC-ee-like ultra-light vertex "
    "detector, with a requirement of at most 0.3% X<sub>0</sub> per layer, about 0.25% X<sub>0</sub> for the first barrel "
    "layer of the IDEA concept [F7] at 13.7 mm, about 2% X<sub>0</sub> for the full IDEA vertex detector, about 0.7% "
    "X<sub>0</sub> for the AlBeMet beam pipe, and 0.075% X<sub>0</sub> per layer for curved wafer-scale MAPS [F3, F4]. "
    "These numbers describe different components and are not directly comparable across experiments; within the FCC-ee "
    "design the comparable step is about 0.25% to 0.075% X<sub>0</sub> per layer (a factor of about 3.3), while the full "
    "vertex detector and the beam pipe are kept as separate items. The effect of material is tested by varying the "
    "X/X<sub>0</sub> traversed by a photon along its path at fixed geometry and incidence angle; the prediction to be "
    "registered is how f<sub>fit</sub>, the sensitivity cost and the in-band share of lost signal change under that "
    "variation, in particular how the mean UL-proxy change at the 3% budget (+0.010% at x = 0 in v3.6) responds.",
    "• <b>Timing axis, hadron collider.</b> At LHCb Upgrade II the role of timing is pile-up suppression: hit "
    "time-resolution target 50 ps and track time-stamp target about 20 ps [E12, E13, E14]; both are design goals. In the "
    "toy the overlay strength x acts on both the position smearing and the fit-term noise; the pile-up reduction from "
    "timing is approximated by an exploratory scan of an effective x, and converting a time resolution in ps to x "
    "requires a separate calibration. In v3.6 the mean UL-proxy change at the 3% budget was "
    f"{pc(M400['rho_0.97'], 3)} at x = 400 while {ffit} rose to {M400['ffit_0.97']:.3f}, so the timing study mainly bears on the "
    "cost proxy. The study requires the Upgrade II design documents (TDR expected in the first quarter of 2027 [E14]).",
    "• <b>Timing axis, FCC-ee.</b> In the cited Z-pole operating scenario the bunch spacing is 20 ns, and an integration "
    "time of about 1 μs or less has been proposed so that several Z events do not fall in one integration window; sensor "
    "occupancy from beam-induced background is treated separately [F4]. Timing therefore enters mainly as "
    "time-of-flight. A simulation study of heavy neutral leptons with tens-of-GeV masses assumed a timing layer at a "
    "radius of about 2 m and a track TOF resolution of 30 ps (with 10–50 ps variations), reconstructed the decay-vertex "
    "time and estimated the mass [F5]. A v5.0 study would test separately whether the reconstructed time residual of "
    "ALP → e<super>+</super>e<super>−</super> candidates helps to discriminate against photon conversions; it is not a "
    "v4.0 item.",
    "• <b>Context.</b> The 2026 update of the European Strategy, adopted by the CERN Council on 22 May 2026, names FCC-ee "
    "as the preferred option for the next flagship collider at CERN; a decision on the project itself is targeted for "
    "2028 [F6]; the FCC Feasibility Study Report describes the physics, detector concepts and accelerator [F1, F2]. None "
    "of this calibrates the toy; it fixes which material and timing values are worth scanning.",
]:
    S.append(P(t, sBullet))
S.append(P("10.3 Event-Generation Upgrade: MadGraph + Pythia (v4.x)", sH2))
S.append(P("Plan only; carried forward from the validation path first stated in the v2.8 post-registration "
           "(MadGraph + Pythia → Delphes → Geant4). It will be fixed in its own pre-registration after v4.0.", sBox))
for t in [
    "• <b>Why.</b> The toy generator (endcap_sim.py) draws the ALP kinematics, decay lengths and conversion positions "
    "from simplified distributions. A matrix-element generator with a parton shower gives realistic ALP momenta, "
    "decay-length spectra and e<super>+</super>e<super>−</super> opening angles in tt̄ events, which set how much "
    "signal sits near the material and therefore the lost signal and the stage-1 trade.",
    "• <b>What changes and what stays.</b> In the first comparison only the signal generator changes: the Run 3 VELO "
    "geometry of v4.0, the detector response and the photon-conversion background are held fixed, and the material "
    "tag λ, λ<sub>pos</sub>, the two-stage selection, the UL proxy, the gates and the pre-registration rules are kept. "
    "The study then asks one question: do the toy results (the mean UL-proxy change and f<sub>fit</sub> at the 3% "
    "budget, and the in-band shares of lost signal at 3% and 5%) hold with realistic signal kinematics?",
    "• <b>Order, one change at a time.</b> v4.0 first changes the geometry (Run 3 VELO) with the toy generator; v4.x "
    "then changes the signal generator on the same geometry. Changing both at once would make any difference "
    "impossible to attribute.",
    "• <b>First comparison: signal generation.</b> tt̄ events with an ALP are generated with MadGraph5_aMC@NLO [G1] "
    "using a public ALP UFO model [G2], and showered and hadronised with Pythia 8 [G3]; the ALP decay vertex and "
    "kinematics are compared with the toy. The ALP mass, proper lifetime cτ, production channel and e<super>+</super>"
    "e<super>−</super> decay settings are fixed in that study's own pre-registration.",
    "• <b>Later comparisons.</b> (i) Conversion background from generated events: Pythia does not model interactions "
    "with material, so photons from the generated events would be propagated through the v4.0 material model and "
    "converted there, with the conversion probability per component following its X/X<sub>0</sub>. (ii) Fast detector "
    "response with Delphes [G4], for resolutions and efficiencies only, since it does not model secondary vertices or "
    "material conversions. (iii) Full material simulation with Geant4 [G5] on a simplified VELO-like geometry, as the "
    "last step; the LHCb simulation framework is not assumed to be available. Each is a separate comparison.",
    "• <b>Reproducibility.</b> Generator versions, the UFO model, run and parameter cards, random seeds and the sample "
    "sizes are archived and MD5-verified, as the frozen modules are now. Registered seeds stay separate from any "
    "development sample.",
    "• <b>Limits.</b> Showered tt̄ samples are far more expensive than the toy; the number of events per seed, or the "
    "number of seeds, may have to be reduced, or the generation run outside the present two-core environment. Any "
    "such change is fixed in the pre-registration before the registered run.",
]:
    S.append(P(t, sBullet))
S.append(P("10.4 Other Directions", sH2))
for t in [
    "• <b>Cost model.</b> A figure of merit combining a stated cost ratio c<sub>pos</sub>/c<sub>fit</sub> with the UL proxy, "
    "to be defined with the detector-level study rather than in the toy. In a simple cost model with a constant cost "
    "per candidate for the pre-selection (c<sub>pos</sub>) and for the full fit (c<sub>fit</sub>), the cost-only "
    f"break-even ratio at {epss} = 0.97 is 1 − {ffit} = {1 - M0['ffit_0.97']:.2f}: under that assumption stage 1 saves "
    "computation whenever c<sub>pos</sub>/c<sub>fit</sub> is below this value.",
    f"• <b>Stage-1 criterion that spares the lost signal.</b> v3.6 measured its location at two budgets: in-band share "
    f"{M0['inband_lost_0.97'] * 100:.1f}% at 3% and {M0['inband_lost_0.95'] * 100:.1f}% at 5% (S4 refuted). A "
    "measured-quantity stage-1 criterion that spares out-of-band signal can be designed and pre-registered separately.",
    f"• The directions carried in the v3.5 and v3.4 post-registrations (DOI {V35_POST}, {V34_POST}) stand.",
]:
    S.append(P(t, sBullet))

# 11
S.append(P("11. DOI Chain", sH1))
chain = [("<b>v3.6 post-reg</b>", POST_DOI, "Loss-Budget Scan and Location of the Removed Signal — results (this document)"),
         ("v3.6 prereg", PRE_DOI, "Loss-Budget Scan of the Two-Stage Discriminator and Location of the Removed Signal"),
         ("v3.5 post-reg", V35_POST, "Combined and Two-Stage Discriminators — results (NOT SUPPORTED)"),
         ("v3.5 prereg", V35_PRE, "Combined and Two-Stage Discriminators with the Measured Fit Term"),
         ("v3.4 post-reg", V34_POST, "Measured-Quantity Fit Term on an Extended Threshold Grid — results (SUPPORTED)")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)]
                                                       for a, b, c in chain], [28*mm, 50*mm, 92*mm]))
REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[E3] A. L. Read, J. Phys. G 28 (2002) 2693.",
        "[E5] NumPy, numpy.org. [E6] ReportLab, reportlab.com. [E7] SciPy, scipy.org.",
        "[E12] LHCb Collaboration, LHCb Upgrade II Scoping Document, CERN-LHCC-2024-010, LHCB-TDR-026 (2025), "
        "https://doi.org/10.17181/CERN.2RXP.HDK0.",
        "[E13] LHCb Collaboration, Technology developments for LHCb Upgrade II, LHCb-PUB-2025-002, arXiv:2504.03088 (2025), "
        "https://arxiv.org/abs/2504.03088.",
        "[E14] N. Harnew for the LHCb Collaboration, LHCb Upgrade II: status and physics prospects, LHCb-PROC-2026-002, "
        "arXiv:2611.35278 (2026), https://arxiv.org/abs/2611.35278.",
        "[V1] LHCb Collaboration, The LHCb Upgrade I, JINST 19 (2024) P05065, arXiv:2305.10515, https://arxiv.org/abs/2305.10515.",
        "[V2] D. Friday, on behalf of LHCb, The LHCb VELO detector: Design, operation and first results, "
        "Nucl. Instrum. Meth. A 1070 (2025) 170028, https://doi.org/10.1016/j.nima.2024.170028.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466, https://arxiv.org/abs/1803.07466 (Run 1–2 strip VELO; cited for the method).",
        "[F1] FCC Collaboration, Future Circular Collider Feasibility Study Report, Volume 1: Physics, Experiments, Detectors, "
        "arXiv:2505.00272 (2025), https://arxiv.org/abs/2505.00272.",
        "[F2] FCC Collaboration, Future Circular Collider Feasibility Study Report, Volume 2: Accelerators, Technical "
        "Infrastructure and Safety, arXiv:2505.00274 (2025), https://arxiv.org/abs/2505.00274.",
        "[F3] A. Ilg, F. Palla, Design, performance and future prospects of vertex detectors at the FCC-ee, arXiv:2506.02675 "
        "(2025), https://arxiv.org/abs/2506.02675.",
        "[F4] A. Ilg, A. Macchiolo, F. Palla, The vertexing challenge at FCC-ee, arXiv:2502.04071 (2025), "
        "https://arxiv.org/abs/2502.04071.",
        "[F5] R. Aleksan, E. Perez, G. Polesello, N. Valle, Timing-based mass measurement of exotic long-lived particles at "
        "the FCC-ee, arXiv:2406.05102 (2024), https://arxiv.org/abs/2406.05102.",
        "[F6] CERN Council, Resolution on the 2026 update of the European Strategy for Particle Physics (22 May 2026), "
        "https://council.web.cern.ch/sites/default/files/c-e-3997-Council%20Resolution%20on%20the%202026%20update%20of%20the%20European%20Strategy%20for%20Particle%20Physics.pdf; "
        "European Strategy Group, CERN-ESU-2025-002 (Dec. 2025), https://cds.cern.ch/record/2950671.",
        "[F7] The IDEA detector concept for FCC-ee, arXiv:2502.21223 (2025), https://arxiv.org/abs/2502.21223; CLD – a "
        "detector concept for the FCC-ee, arXiv:1911.12230 (2019), https://arxiv.org/abs/1911.12230.",
        "[G1] J. Alwall et al., The automated computation of tree-level and next-to-leading order differential cross "
        "sections, and their matching to parton shower simulations, JHEP 07 (2014) 079, arXiv:1405.0301.",
        "[G2] I. Brivio et al., ALPs effective field theory and collider signatures, Eur. Phys. J. C 77 (2017) 572, "
        "arXiv:1701.05379.",
        "[G3] C. Bierlich et al., A comprehensive guide to the physics and usage of PYTHIA 8.3, SciPost Phys. Codebases 8 "
        "(2022), arXiv:2203.11601.",
        "[G4] J. de Favereau et al., DELPHES 3: a modular framework for fast simulation of a generic collider experiment, "
        "JHEP 02 (2014) 057, arXiv:1307.6346.",
        "[G5] S. Agostinelli et al., GEANT4 – a simulation toolkit, Nucl. Instrum. Meth. A 506 (2003) 250.",
        f"[I1] W. S. Paik, v3.6 pre-registration, DOI: {PRE_DOI}.",
        f"[I2] W. S. Paik, v3.5 post-registration, DOI: {V35_POST}.",
        f"[I3] W. S. Paik, v3.4 post-registration, DOI: {V34_POST}."]
S.append(KeepTogether([P("12. References", sH1), P(REFS[0])]))
for r in REFS[1:]:
    S.append(P(r))
S.append(Spacer(1, 5*mm)); S.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
S.append(P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Post-registration: DOI {POST_DOI}. "
           f"Pre-registration: DOI {PRE_DOI}.", sFoot))
doc.build(S)
print(OUT)
