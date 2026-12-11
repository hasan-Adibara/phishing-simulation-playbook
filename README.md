# Phishing simulation: calibrate the human sensor, do not rig the instrument

A phishing simulation is a measurement instrument: it can be calibrated or it can be rigged. Run badly, simulations teach staff to distrust the security team and produce numbers that flatter nobody; run well, they produce trend lines that justify budgets and expose where human-layer risk concentrates. My thesis after running quarterly campaigns across thousands of staff at a mobile operator: the simulation's real product is not the click rate -- it is the report rate and time-to-report trend, because those measure whether the organization is building a working detection layer made of people. Every mechanic below exists because I watched its absence corrupt a program.

## The three failures that corrupt every number

The most common failure is measuring the gateway instead of the people. The team builds a good lure, the gateway catches it before a human sees it, and the campaign reports a heroic zero percent click rate. Every number in that campaign is fiction. Before each campaign I agree pass-through rules with the email security team for the sending infrastructure, while keeping a small unannounced stream that deliberately tests the gateway too -- the two measurements answer different questions and must never be blended. A zero percent click rate is worth nothing when the gateway ate the lure -- and worse than nothing.

The second failure is the landing page that actually captures credentials: if even one real password lands in your simulation database, you hold credentials to a production system. My landing pages never accept real input -- they render a plausible login form, record interaction events without content, then serve the training interstitial.

## Never harvesting

```
# landing page handler skeleton: record behavior, never content
app.post("/login", (req, res) => {
  logEvent({
    campaign: req.query.c,
    user: req.query.u,                 // per-recipient tracking id only
    enteredInput: Object.keys(req.body).length > 0,
    submitted: req.body.submit !== undefined,
    // req.body.password is NEVER read, logged, or persisted
  });
  res.redirect("/training?c=" + req.query.c);
});
```

## Time series only

The third failure is the one-shot interpretation: a six percent click rate in isolation means nothing -- the same department at six percent after trending down from twenty-two over four quarters is a success story; a finance team at six percent while wire-fraud attempts against them rise is a live problem. Simulations only mean something as a time series.

## The noise floor, computed: when is a difference real

The discipline most programs skip is sampling arithmetic, and it changes which conclusions are honest. Click-rate differences between departments get interpreted as culture, but small populations produce noisy rates: with 200 recipients and a true 8 percent click rate, the standard error is sqrt(0.08 x 0.92 / 200), about 1.9 percentage points -- so one department at 8 percent and its neighbor at 11 percent differ by less than two standard errors, which is noise you would be slandering a team with. Four hundred recipients per cell brings the standard error to roughly 1.4 points, and paired comparison inside one department over quarters is far more sensitive than cross-department snapshots. Time-to-report needs the same honesty: a median of forty minutes from a handful of reports has a confidence interval wider than the number itself, and I have watched programs celebrate a median that was three data points. My rules from the arithmetic: never compare departments below about 300 recipients per cell; treat quarter-over-quarter movement inside a department as the primary signal; publish the denominator next to every percentage; and when a department's click rate moves by less than its own standard error, say "no measurable change." The gateway interaction adds a multiplier: if pass-through rates vary by theme, each theme has its own effective denominator, and blending them is how a 2 percent delivery difference masquerades as a 5 point culture shift.

## Lure design held constant over time

The lure must match the organization's real communication patterns: staff click what their workflow contains. I derive lure themes from the OSINT phase -- suppliers, internal tool names, ongoing projects -- and vary difficulty deliberately. An easy lure (a generic password-expiry notice) measures the baseline population; a hard lure (an internal-tool notification referencing a real project) measures the trained population; the gap between them is the training program's true effect. Interaction depth distinguishes behaviors remediation treats differently -- opened, clicked, entered input, submitted -- where a click with no input is an awareness gap and input attempt is a process gap. Calibration is the discipline under all of it: the lure portfolio must stay constant enough to trend and current enough to stay credible. I reuse the same core templates across quarters with topical variation, because changing the instrument every campaign destroys the trend line that is the program's whole point. A fall in click rate often means employees learned to recognize your specific template, not phishing in general -- which is why I keep at least one never-reused template class in reserve, so the trained-vs-template-recognition confound stays measurable.

## The sensor pipeline: a mental model with three clocks

The frame that organizes the whole program for me is **the three clocks**: every simulated attack starts three timers simultaneously, and a program that only reports one clock is measuring one-third of its sensor network. The first clock is **delivery latency** -- sent to inbox, dominated by gateway verdicts; it measures infrastructure, not people, and its variance contaminates every other number. The second clock is **detection latency** -- inbox to report click; the clock real attackers live against, because their window of usefulness is exactly this duration. The third clock is **response latency** -- report to SOC disposition; a report answered in two minutes calibrates the reporter, while one answered next Tuesday teaches the reporter that reporting is paperwork into a void. The clocks interact in ways raw click metrics never show: a workforce with five-minute detection latency but a two-day response latency is a sensor network wired to nothing, and reporting decays once staff figure that out -- I have watched report rates fall after an unacknowledged weekend. The model also prices improvement correctly: cutting detection latency from hours to minutes beats shaving a point off the click rate: a lure reported before the credential page loads has lost the attacker the campaign regardless of who clicked. When I hand a board a simulation report, it is three trend lines, one per clock: "we click less" is a story about training; "we detect in five minutes and respond in ten" is a story about a defense that works.

## Metrics that survive executive scrutiny

I report a fixed metric set per department and quarter, segmented because aggregates hide the concentration an attacker selects for:

| Metric | Definition | What it actually measures | Clock | Gaming pressure |
|---|---|---|---|---|
| Delivered rate | inbox deliveries / sent, per theme | whether human judgment was exercised at all | delivery | low |
| Click rate | unique clicks / delivered | baseline susceptibility | -- | high (gateway filtering inflates it) |
| Input rate | keystroke interaction / delivered | process-gap depth | -- | low |
| Report rate | report-button clicks / delivered | the human detection layer's coverage | detection | medium (visibility of button) |
| Median time-to-report | delivery-to-report latency | sensor latency, the number attackers live against | detection | low |
| Disposition latency | report-to-verdict time | whether the loop closes at all | response | low |

The report rate is the metric I care about most, because reporting is the behavior that actually defends the organization. A workforce that clicks but reports within minutes is more defensible than one that never clicks and never reports, since real attackers do not stop at the first failure. Every reported simulation email is a low-cost rehearsal of the reporting path. The delivery layer is part of the measurement, not plumbing: a lure that fails SPF/DKIM is not delivered, and a program that does not know its delivery rate per theme cannot distinguish "staff are trained" from "the gateway ate the evidence." Delivery by theme goes next to click rate in every report, because the ratio between them is the only honest statement of where the human layer actually stands.

## Sender infrastructure and the credibility of the display name

A campaign lives or dies at the headers. Staff read senders the way they read faces: display name first, domain second, everything else never. I run simulations from infrastructure that matches the theme -- an internal-tool notification from a lookalike domain, a supplier lure from a domain matching the real supplier's naming pattern -- with authentication configured correctly for the simulation domains so the measured variable is human judgment. The DMARC interaction with the client's real domain is a hard rule: simulations never spoof it, because that trains staff that the real domain's mail is sometimes fake -- the single most corrosive lesson a program can teach. For the same reason I keep simulation domains clearly separable in the report so that blue-team triage can distinguish campaigns from real incidents instantly:

```
; header triage anchor: every simulation carries a campaign marker
X-Phish-Sim: campaign=2026Q4-fin; id=7f3a
; ...and the simulation domain is registered in the SOC runbook, so
; an analyst matching X-Mailer + domain resolves "sim vs real" in seconds
```

The delivery layer is measurement plumbing and detection plumbing at once. A SOC that can distinguish simulations in seconds stops wasting investigations, and a workforce that learns the SOC triages fairly keeps reporting.

## The cost accounting: what a campaign spends and where it is loudest

A simulation program's costs are paid in two currencies, and the accounting keeps both honest. The operator's spend: sending domains with clean SPF/DKIM history warmed over weeks (a burned domain takes about that long to recover), plausible landing-page hosting, and the design hours keeping themes synchronized with the organization's real communications. The client's spend is the one programs forget to bill for: every campaign generates SOC triage load (reports must be dispositioned as simulated in minutes, or the response clock poisons the program), help desk load from worried staff, and for the unannounced gateway-testing stream -- genuine incident-process wear. The loudest step in the whole exercise is the first click: the moment a user hits the lure domain, DNS lookups and TLS handshakes from corporate egress hit infrastructure whose reputation you care about, and a carelessly hosted page can end up on a blocklist that outlives the campaign. The quietest step is the report click, which is worth engineering to stay quiet -- the report path should look identical to the real one the SOC depends on. And the pass-through negotiation with the email team is the single most valuable hour in the program: one misconfigured transport rule can silently filter a theme, and an undetected delivery failure invalidates a quarter of trend data.

## Where the program fails, and the recovery that keeps the data

Program failures have signatures, and the recovery decides whether you lose a campaign or a year of trend. **Delivery rate drops by half between quarters.** Wrong recovery: celebrate the improved click rate on the survivors. Right recovery: freeze interpretation, diff the sending infrastructure and gateway verdicts against last quarter, and if the pass-through rules changed, re-baseline -- the trend line carries a footnote from here on; a hidden instrument change is worse than a visible one. **A real password lands in the harvest store despite the no-content design.** You notice when an interaction log shows a submit from a page variant that predates the hardening. Wrong recovery: quietly delete the row. Right recovery: treat it as an incident -- purge under the handling agreement, notify the contact, rotate what the log exposed, audit every other landing page before the next send. **Report rate plummets after a quarter of flat results.** Wrong recovery: more training. Right recovery: interview the reporting path -- the button broke, the SOC queue stopped acknowledging, or a manager made an example of someone; all three are program failures in a metrics costume. **Leadership demands department rankings.** Wrong recovery: publish them and watch departments warn each other about lures. Right recovery: publish each department against its own history and keep the cross-department comparison in the drawer, where it cannot train your workforce to hide. Every failure here presents as a flattering number; distrust good news before bad.

## Where the simulation meets the SOC

The program's long-term effect depends on what happens after the click: immediate, non-punitive micro-training at the moment of interaction -- a short interstitial, not a lecture -- plus acknowledgment of good catches builds the loop that makes reporting habitual. I do not name clickers, I do not feed shaming leaderboards, and I push back on clients who want results tied to performance reviews, because a punishment-linked simulation trains staff to hide clicks, which corrupts every metric the program depends on. Punitive programs get discovered by employees, and then you are measuring your workforce's ability to hide from you. A program that staff help improve by forwarding near-misses -- "this looked like the simulation but I don't think it is" -- is worth more than any individual campaign's numbers, because that behavior is exactly what a real campaign needs in order to fail.

The detection side deserves its own design, because a simulation campaign generates telemetry indistinguishable from an attack unless you planned it that way. What I instrument: the report-button pipeline feeds the SOC queue as a distinct event class with the campaign identifier attached; gateway verdicts per theme are logged so the pass-through stream is auditable; landing-page interaction events land in the same analytics store as the metrics; and the SOC runbook maps simulation domains and header markers to the campaign calendar. The most valuable campaign finding I have delivered was not a click rate -- it was that the report button routed to a mailbox nobody monitored for three days a week. Time-to-report was infinite on weekends, and no click metric would ever have surfaced that, because no one had ever measured the reporting path as infrastructure. Simulate the path, not just the lure.

A phishing simulation is not a test of your employees, it is a calibration of your human sensor network -- and a sensor network you punish stops reporting, which means you have built a metric that measures silence.

## The dialectic: the strongest anti-phishing defense is authentication plus culture -- and the attacker's answer is infrastructure, not lures

DMARC at p=reject kills the cheap spoof, which pushes every real adversary into lookalike infrastructure: registered domains, rented mailboxes, display-name games. That is genuinely harder to defend, because the signal moved from the envelope (where machines verify) to the recipient's judgment (where humans err). The defense splits: domain-monitoring catches the lookalike registration days before the send, and the trained report-reflex catches the message the watch missed. The simulation program exists to build that reflex, which produces its own dialectic: can you train pattern recognition on synthetic attacks whose lures are held constant by policy? If the training lures are recognizable as training lures, the reflex learned is "report this program's lures," not "report phishing." The way out is heterogeneity inside the reporting window, plus feeding real SOC-confirmed phish back into the lure corpus. The uncomfortable question the program must answer annually: would a spear-phish written from the employee directory beat our own click rate? If nobody knows, the metrics are measuring compliance, not resilience.

## End-to-end trace: one lure from send to disposition

Follow one message with every clock visible. (1) T-minus-days -- the lookalike domain is registered (real attack) or watch-listed (drill); the domain-watch rule arms. (2) Send -- the message enters at 09:52 Tuesday, inside the deliberate noise window, so its numbers never stand alone. (3) T-plus-seconds -- the mailbox filters make their verdicts; some users never see it, and the denominator updates. (4) T-plus-minutes -- first opens land; the click clock starts only for clients that loaded the tracking pixel. (5) T-plus-90-minutes -- the median reporter acts; every earlier report is a win for the reflex. (6) T-plus-hours -- SOC dispositions each report: true positive, drill artifact, or unrelated phish; dispositions feed the next campaign's design. (7) T-plus-weeks -- cohort numbers are computed with the noise floor attached; the trend line, not the point value, goes in the executive brief. The trace's lesson: the report timestamp matters more than the click timestamp.

## Actor tiers on the same weakness

A commodity phisher sprays credential pages from burned domains at thousands of recipients; the gateway catches most, and the ones who click are the tail -- opsec cost near zero, detection someone else's commodity. A targeted operator registers one lookalike, warms it for weeks, sends twelve messages to named people with real thread context, and never triggers volume analytics; their clock is their weakness, which is why domain registration watch beats inbox telemetry against them. A funded intrusion set skips email as the entry entirely where supply-chain or exposed-edge access is cheaper, and the awareness program's numbers are not about them -- fine, as long as leadership is not told the program defends against that tier.

## Detection artifact: lookalike domain registration watch

```text
# detection_rule: lookalike domain registration watch
# intent: see attacker infrastructure at registration time, not send time
DATA:     daily new-registration feeds (RDAP/CT logs) for TLDs of interest
MATCH:    edit-distance <= 2 against owned brand + FQBN variants
          homoglyph normalization before comparison
          owned-mark keywords (product names, exec surnames) as secondary set
ENRICH:   registered-but-no-MX = parked, low urgency
          MX on a freemail provider = pre-send warming, medium
          SPF configured + login page TLS cert issued = payload stage, high
ALERT:    high -> immediate; medium -> daily digest; low -> weekly list
ACTION:   takedown request or registrar abuse report per legal playbook
TUNE:     track misses from SOC-reported real phish back into the match set
```

The rule's value is days-of-warning, reported next to the simulation metrics every quarter.

## What I would hunt next

Two threads worth pulling. First: the report-reflex latency distribution per cohort -- not the rate, the tail; a cohort whose slowest decile reports in days is where targeted attacks live, and cohort-level tail training would target spending better than click-rate league tables do. Neither requires new tooling; both require treating the program's data as a longitudinal study rather than a quarterly slide.

## Proof of concept

v5-poc/phishing-simulation-playbook-poc.py computes the decision metrics a drill should report: per-cohort click and report rates, the report-reflex latency distribution, and instrument checks that flag rigged templates. The latency core:

```python
for e in events:
    if e["reported"] == "1" and e["sent_ts"] and e["report_ts"]:
        delta = parse_ts(e["report_ts"]) - parse_ts(e["sent_ts"])
        lat.append(delta.total_seconds())
if lat:
    tail = sum(1 for x in lat if x > 3600)
    print("[latency] report p50=%ds p90=%ds tail=%d reports > 1h" % (
        statistics.median(lat), sorted(lat)[int(0.9 * (len(lat) - 1))], tail))
```

Expected output: `[cohort]` lines with click/report percentages, a `[latency]` line whose tail counts reports over an hour, `[rig   ]` lines naming template tells, and a `[summary]` with the rig count.

## The lab

v5-lab/phishing-simulation-playbook-lab.yml runs the analyzer over an eight-row fixture event log (two cohorts, one tell-bearing template). One command; no mail leaves the machine.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
