"""Glasbox ROI model (ZIM application copilot). All inputs are assumptions from the repo
(cost_estimation/cost_analysis.md, research/use_cases.md) unless marked NEW.

Scope since 03.12.2026: the copilot is first tested in ONE branch (Erfurt, ~10 staff, ~10 ZIM single-project
applications per year). The firm-wide case (120 applications per year) is the rollout decision after the pilot."""
import json

ONE_OFF = 15000 + 3000          # MVP build at a fixed price of 15k (NEW, 04.12.2026; estimate was 24 d x 800) + legal/DPO review (2-4k, midpoint)
HOSTING, SEAT = 100, 40                # n8n hosting (repo upper), LangSmith seat (NEW est.)
FIXED_PILOT = HOSTING + SEAT + 150     # NEW: KB upkeep 2 h/month while only ONE programme (ZIM single project) is covered
FIXED_FULL = HOSTING + SEAT + 600      # cautious variant and rollout: KB upkeep 1 day/month
AI_PER_APP = 100                # conservative upper bound (repo); measured ~ $0.30-1 per run
RATE = 75                       # internal cost EUR/h (repo)
BASE_H = 60                     # hours per ZIM-type application (repo)
VOL_ERFURT = 10 / 12            # NEW: Erfurt branch, 10 ZIM single-project applications per year
VOL_FIRM = 10                   # 120 applications/year firm-wide (repo)
ADOPT_FIRM = 0.7                # 70% of applications use the copilot after rollout (success criterion)
PILOT_MONTHS = 12               # NEW: at <1 application per month the pilot needs a year to see ~10 cases

SCEN = {
    "stress (15% saved)":   0.15 * BASE_H,
    "external anchor (20%)": 0.20 * BASE_H,
    "base (30% saved)":     0.30 * BASE_H,
    "pilot target (5 days saved)": 40.0,
}


def run(hours_saved, vol, fixed, months=72):
    """vol, fixed: functions month -> applications with the copilot / fixed cost. Returns (cumulative net, cumulative cost) per month and the break-even month."""
    cum, rows, be, cost = -ONE_OFF, [], None, ONE_OFF
    for m in range(1, months + 1):
        v = vol(m)
        c = fixed(m) + v * AI_PER_APP
        cum += v * hours_saved * RATE - c
        cost += c
        if be is None and cum >= 0:
            be = m
        rows.append((round(cum), round(cost)))
    return rows, be


def zeile(rows, be):
    return dict(breakeven_month=be, net12=rows[11][0], roi12=round(rows[11][0] / rows[11][1] * 100),
                net36=rows[35][0], roi36=round(rows[35][0] / rows[35][1] * 100))


erfurt = lambda m: VOL_ERFURT                                           # Erfurt only, every application uses the copilot
lean, full = (lambda m: FIXED_PILOT), (lambda m: FIXED_FULL)


def rollout(start):                                                     # pilot in Erfurt, then firm-wide with full upkeep
    return (lambda m: VOL_ERFURT if m < start else VOL_FIRM * ADOPT_FIRM), (lambda m: FIXED_PILOT if m < start else FIXED_FULL)


A, B, C = "A Erfurt only (main case, fixed 290/month)", "B Erfurt only, cautious upkeep (fixed 740/month)", "C Erfurt pilot 12 months, then firm-wide"
out = {A: {}, B: {}, C: {}}
for name, h in SCEN.items():
    out[A][name] = dict(value_per_year=round(10 * h * RATE), net_per_year=round(10 * (h * RATE - AI_PER_APP) - 12 * FIXED_PILOT), **zeile(*run(h, erfurt, lean)))
    out[B][name] = dict(net_per_year=round(10 * (h * RATE - AI_PER_APP) - 12 * FIXED_FULL), **zeile(*run(h, erfurt, full)))
    out[C][name] = zeile(*run(h, *rollout(PILOT_MONTHS + 1)))
out["C base case, rollout one year later (month 25)"] = zeile(*run(18, *rollout(25)))

# What must be true in Erfurt alone?
stunden = lambda fix, monate: round(((ONE_OFF if monate else 0) / (monate / 12 * 10 if monate else 1) + 12 * fix / 10 + AI_PER_APP) / RATE, 1)
out["Erfurt: hours saved per application to cover RUNNING cost"] = dict(fixed_290=stunden(FIXED_PILOT, 0), fixed_740=stunden(FIXED_FULL, 0))
out["Erfurt: hours saved per application to pay back within 36 months"] = dict(fixed_290=stunden(FIXED_PILOT, 36), fixed_740=stunden(FIXED_FULL, 36))
out["Erfurt: applications per year to cover running cost at base case (18 h)"] = round(12 * FIXED_PILOT / (18 * RATE - AI_PER_APP), 1)
out["Erfurt base case with 15 applications per year, net per year"] = round(15 * (18 * RATE - AI_PER_APP) - 12 * FIXED_PILOT)
# Cost of the pilot year = what is at risk if the firm stops after the pilot
out["money spent by the end of the pilot year (one-off + 12 months running + AI)"] = dict(
    fixed_290=ONE_OFF + 12 * FIXED_PILOT + 10 * AI_PER_APP, fixed_740=ONE_OFF + 12 * FIXED_FULL + 10 * AI_PER_APP,
    value_of_hours_base_case=round(10 * 18 * RATE), value_of_hours_pilot_target=round(10 * 40 * RATE))

# ---------------------------------------------------------------------------------------------------------------
# Staged plan (NEW, 03.12.2026): year 1 Erfurt ZIM (one consultant) -> year 2 Erfurt adds LIFE -> year 3 firm-wide.
LIFE_N = 4                      # NEW: LIFE applications per year in Erfurt at the lower price
LIFE_PRICE, LIFE_PRICE_TODAY = 20000, 35000   # NEW: fixed fee with the copilot / today (clients decline at 36-40k, use_cases.md)
LIFE_P, LIFE_FEE, LIFE_GRANT = 0.20, 0.05, 2_000_000   # NEW: success probability, success fee, funding per project
LIFE_H = 250                    # hours per large EU application today (use_cases.md)
LIFE_ONE_OFF = 15000            # NEW (04.12.2026): extension of the app to LIFE at a fixed price
YEAR_H = 1600                   # NEW est.: productive hours of one consultant per year

life = {}
for name, share in (("stress (15% saved)", 0.15), ("external anchor (20%)", 0.20), ("base (30% saved)", 0.30)):
    h = LIFE_H * (1 - share)
    cost = h * RATE + AI_PER_APP
    life[name] = dict(hours=h, internal_cost=round(cost), margin_fixed_fee=round(LIFE_PRICE - cost),
                      expected_success_fee=round(LIFE_P * LIFE_FEE * LIFE_GRANT), expected_margin=round(LIFE_PRICE - cost + LIFE_P * LIFE_FEE * LIFE_GRANT),
                      per_year_fixed_fee_only=round(LIFE_N * (LIFE_PRICE - cost)), per_year_expected=round(LIFE_N * (LIFE_PRICE - cost + LIFE_P * LIFE_FEE * LIFE_GRANT)))
life["without copilot at 20k"] = dict(hours=LIFE_H, margin_fixed_fee=round(LIFE_PRICE - LIFE_H * RATE))
life["probability of no success fee in a year (4 applications)"] = round((1 - LIFE_P) ** LIFE_N, 2)
life["expected revenue per year"] = dict(fixed=LIFE_N * LIFE_PRICE, success=round(LIFE_N * LIFE_P * LIFE_FEE * LIFE_GRANT))
out["LIFE in Erfurt, per application"] = life

# Today Erfurt already sells 2-4 LIFE applications per year at 35k (NEW, firm information 04.12.2026). The LIFE step is
# therefore measured AGAINST TODAY: lower price on all applications, more volume, fewer hours.
LIFE_TODAY = 2                  # NEW (04.12.2026): today 2 per year, with the copilot 4
EXP_FEE = LIFE_P * LIFE_FEE * LIFE_GRANT


def life_jahr(n, preis, stunden):
    """Margin per year: (fixed fees only, expected incl. success fees)."""
    fix = n * (preis - stunden * RATE - (AI_PER_APP if stunden < LIFE_H else 0))
    return fix, fix + n * EXP_FEE


zim_h, life_share = 18, 0.30    # base case
H_NEU = LIFE_H * (1 - life_share)
mit = life_jahr(LIFE_N, LIFE_PRICE, H_NEU)
vergleich = {}
for n0 in (2, 3, 4):
    heute = life_jahr(n0, LIFE_PRICE_TODAY, LIFE_H)
    vergleich[f"today {n0} at 35k"] = dict(today_fixed=round(heute[0]), today_expected=round(heute[1]),
                                           change_fixed=round(mit[0] - heute[0]), change_expected=round(mit[1] - heute[1]))
out["LIFE step vs today (4 at 20k with the copilot, base case)"] = dict(with_copilot_fixed=round(mit[0]), with_copilot_expected=round(mit[1]), **vergleich)
heute = life_jahr(LIFE_TODAY, LIFE_PRICE_TODAY, LIFE_H)
varianten = {}
for name, n, preis in (("4 at 20k", 4, 20000), ("4 at 25k", 4, 25000), ("4 at 35k", 4, 35000), ("6 at 20k", 6, 20000)):
    v = life_jahr(n, preis, H_NEU)
    varianten[name] = dict(change_fixed=round(v[0] - heute[0]), change_expected=round(v[1] - heute[1]), hours=n * H_NEU)
out["LIFE variants vs today (2 at 35k)"] = varianten
out["LIFE extra running cost per year (upkeep 1 day instead of 2 h per month)"] = 12 * (FIXED_FULL - FIXED_PILOT)
out["LIFE extension: first year and following years, change against today"] = {k: dict(first_year_fixed=v["change_fixed"] - LIFE_ONE_OFF - 12 * (FIXED_FULL - FIXED_PILOT), first_year_expected=v["change_expected"] - LIFE_ONE_OFF - 12 * (FIXED_FULL - FIXED_PILOT), later_fixed=v["change_fixed"] - 12 * (FIXED_FULL - FIXED_PILOT), later_expected=v["change_expected"] - 12 * (FIXED_FULL - FIXED_PILOT)) for k, v in varianten.items()}
out["LIFE price at which 4 applications match today's margin (2 at 35k)"] = dict(
    fixed_fees_only=round(heute[0] / LIFE_N + H_NEU * RATE + AI_PER_APP), incl_expected_success_fees=round((heute[1] - LIFE_N * EXP_FEE) / LIFE_N + H_NEU * RATE + AI_PER_APP))

zim_net = 10 * (zim_h * RATE - AI_PER_APP)
y1 = -ONE_OFF + zim_net - 12 * FIXED_PILOT
d_fix, d_exp = mit[0] - heute[0], mit[1] - heute[1]
y2_fix = zim_net + d_fix - 12 * FIXED_FULL - LIFE_ONE_OFF
y2_exp = zim_net + d_exp - 12 * FIXED_FULL - LIFE_ONE_OFF
firm_zim = 12 * VOL_FIRM * ADOPT_FIRM * (zim_h * RATE - AI_PER_APP)
y3_fix, y3_exp = firm_zim + d_fix - 12 * FIXED_FULL, firm_zim + d_exp - 12 * FIXED_FULL
out["staged plan, base case (change against today)"] = dict(
    year1_erfurt_zim=round(y1),
    year2_erfurt_zim_life=dict(fixed_fees_only=round(y2_fix), expected=round(y2_exp)),
    year3_firmwide_zim_plus_erfurt_life=dict(fixed_fees_only=round(y3_fix), expected=round(y3_exp)),
    cumulative=dict(after_year1=round(y1), after_year2_fixed=round(y1 + y2_fix), after_year2_expected=round(y1 + y2_exp),
                    after_year3_fixed=round(y1 + y2_fix + y3_fix), after_year3_expected=round(y1 + y2_exp + y3_exp)))
v6 = life_jahr(6, LIFE_PRICE, H_NEU)
out["staged plan with 6 LIFE applications, cumulative after year 2"] = dict(
    fixed=round(y1 + zim_net + v6[0] - heute[0] - 12 * FIXED_FULL - LIFE_ONE_OFF), expected=round(y1 + zim_net + v6[1] - heute[1] - 12 * FIXED_FULL - LIFE_ONE_OFF))
out["Erfurt consultant hours per year"] = dict(
    today_10_zim_2_life=10 * BASE_H + LIFE_TODAY * LIFE_H, today_if_4_life=10 * BASE_H + 4 * LIFE_H,
    with_copilot_10_zim_4_life=10 * (BASE_H - zim_h) + LIFE_N * H_NEU, with_copilot_10_zim_6_life=10 * (BASE_H - zim_h) + 6 * H_NEU, one_consultant_year=YEAR_H)

# ---------------------------------------------------------------------------------------------------------------
# Freed hours and positions per stage (base case). Saved hours are capacity: they become money only if they are filled
# with billable work or if the cost is removed (fewer colleagues borrowed, a post not refilled).
stufen_h = {"1 Erfurt ZIM": 10 * zim_h,
            "2 Erfurt ZIM + 4 LIFE": 10 * zim_h + LIFE_N * LIFE_H * life_share,
            "3 firm-wide ZIM + Erfurt LIFE": 12 * VOL_FIRM * ADOPT_FIRM * zim_h + LIFE_N * LIFE_H * life_share}
out["freed hours per year (base case)"] = {k: dict(hours=round(h), positions=round(h / YEAR_H, 2), value_if_used=round(h * RATE), value_if_idle=0) for k, h in stufen_h.items()}

print(json.dumps(out, indent=1))
print("one-off", ONE_OFF, "| fixed/month pilot", FIXED_PILOT, "| full", FIXED_FULL)
json.dump(out, open("roi_out.json", "w"), indent=1)
