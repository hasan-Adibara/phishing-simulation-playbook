# Phishing simulation: calibrate the human sensor, do not rig the instrument

A phishing simulation is a measurement instrument, and like any instrument it can be calibrated or it can be rigged. Run badly, simulations teach staff to distrust the security team and produce numbers that flatter nobody; run well, they produce trend lines that justify awareness budgets and expose the departments where human-layer risk actually concentrates. My thesis after running quarterly campaigns across thousands of staff at a mobile operator: the simulation's real product is not the click rate -- it is the report rate and time-to-report trend, because those measure whether the organization is building a working detection layer made of people. Every mechanic below exists because I watched its absence corrupt a program: the gateway that ate the campaign, the landing page that harvested a real password, the leaderboard that taught a department to hide.

## The three failures that corrupt every number

The most common failure is measuring the gateway instead of the people. The security team builds a good lure, the email gateway catches it before a human sees it, and the campaign reports a heroic zero percent click rate. Every number in that campaign is fiction. Before each campaign I agree explicit pass-through rules with the email security team for the sending infrastructure, while keeping a small unannounced stream that deliberately tests the gateway too -- the two measurements answer different questions and must never be blended. What is a zero percent click rate worth when the gateway ate the lure? Nothing, and worse than nothing: it is a number someone will present to a board.

The second failure is the credential-harvesting landing page that actually captures credentials: if even one real password lands in your simulation database, you now hold credentials to a production system, with every legal and ethical problem that implies. My landing pages never accept real input -- they render a plausible login form, record the interaction events without content, then serve the training interstitial:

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

The third failure is the one-shot interpretation. A six percent click rate in isolation means nothing: the same department at six percent after trending down from twenty-two over four quarters is a success story; a finance team at six percent while wire-fraud attempts against them rise is a live problem. Simulations only mean something as a time series, and programs that report single-campaign numbers are producing theater.

## Lure design held constant over time

The lure must match the organization's real communication patterns, because staff click what their workflow contains. I derive lure themes from the OSINT phase -- actual suppliers, actual internal tool names, actual ongoing projects -- and I vary difficulty deliberately. An easy lure (a generic password-expiry notice) measures the baseline population; a hard lure (an internal-tool notification referencing a real project name) measures the trained population; the gap between them is the training program's true effect. Interaction depth distinguishes behaviors that remediation treats differently -- opened, clicked, entered input, submitted -- where a click with no input is an awareness gap and input attempt is a process gap.

Calibration is the discipline under all of it: the lure portfolio must stay constant enough to trend and current enough to stay credible. I reuse the same core templates across quarters with topical variation, because changing the instrument every campaign destroys the trend line that is the program's whole point. A fall in click rate often means employees learned to recognize your specific template, not phishing in general -- which is why I keep at least one never-reused template class in reserve, so the trained-vs-template-recognition confound stays measurable.

## Metrics that survive executive scrutiny

I report a fixed metric set per department and quarter, segmented because aggregates hide exactly the concentration an attacker selects for:

| Metric | Definition | What it actually measures | Gaming pressure |
|---|---|---|---|
| Delivered rate | inbox deliveries / sent, per theme | whether human judgment was exercised at all | low |
| Click rate | unique clicks / delivered | baseline susceptibility | high (gateway filtering inflates it) |
| Input rate | keystroke interaction / delivered | process-gap depth | low |
| Report rate | report-button clicks / delivered | the human detection layer's coverage | medium (visibility of button) |
| Median time-to-report | delivery-to-report latency | sensor latency, the number attackers live against | low |

The report rate is the metric I care about most, because reporting is the behavior that actually defends the organization. A workforce that clicks but reports within minutes is more defensible than one that never clicks and never reports, since real attackers do not stop at the first failure. Every reported simulation email is a low-cost rehearsal of the reporting path, and the path's latency is measurable -- which converts the simulation from a gotcha into a sensor test. The delivery layer is part of the measurement, not plumbing: a lure that fails SPF/DKIM is not delivered, and a program that does not know its delivery rate per theme cannot distinguish "staff are trained" from "the gateway ate the evidence." I report delivery by theme alongside click rate, because the ratio between them is the only honest statement of where the human layer actually stands.

## Sender infrastructure and the credibility of the display name

A campaign lives or dies at the headers. Staff read senders the way they read faces: display name first, domain second, everything else never. I run simulations from infrastructure that matches the theme -- an internal-tool notification from a lookalike domain, a supplier lure from a domain matching the real supplier's naming pattern -- with authentication configured correctly for the simulation domains so the measured variable is human judgment. The DMARC interaction with the client's real domain is a hard rule: simulations never spoof it, because that trains staff that the real domain's mail is sometimes fake -- the single most corrosive lesson a program can teach. For the same reason I keep simulation domains clearly separable in the report so that blue-team triage can distinguish campaigns from real incidents instantly:

```
; header triage anchor: every simulation carries a campaign marker
X-Phish-Sim: campaign=2026Q4-fin; id=7f3a
; ...and the simulation domain is registered in the SOC runbook, so
; an analyst matching X-Mailer + domain resolves "sim vs real" in seconds
```

The delivery layer is measurement plumbing and detection plumbing at once. A SOC that can distinguish simulations in seconds stops wasting investigations, and a workforce that learns the SOC triages fairly keeps reporting.

## Culture: the campaign after the campaign

The program's long-term effect depends on what happens after the click. Immediate, non-punitive micro-training at the moment of interaction -- a short interstitial, not a lecture -- plus acknowledgment of good catches builds the loop that makes reporting habitual. I do not name clickers, I do not feed leaderboards that shame departments, and I push back hard on clients who want results tied to performance reviews, because a punishment-linked simulation trains staff to hide clicks, which corrupts every metric the program depends on. Punitive programs get discovered by employees, and then you are measuring your workforce's ability to hide from you. A program that staff help improve by forwarding near-misses -- "this looked like the simulation but I don't think it is" -- is worth more than any individual campaign's numbers, because that behavior is exactly what a real campaign needs in order to fail.

## Where the simulation meets the SOC

The detection side deserves its own design, because a simulation campaign generates telemetry indistinguishable from an attack unless you planned it that way. What I instrument: the report-button pipeline feeds the SOC queue as a distinct event class with the campaign identifier attached; gateway verdicts per theme are logged so the pass-through stream is auditable; landing-page interaction events land in the same analytics store as the metrics; and the SOC runbook maps simulation domains and header markers to the campaign calendar.

One pattern worth recording honestly: the most valuable campaign finding I have delivered was not a click rate -- it was that the report button routed to a mailbox nobody monitored for three days a week. Time-to-report was infinite on weekends, and no click metric would ever have surfaced that, because no one had ever measured the reporting path as infrastructure. Simulate the path, not just the lure.

A phishing simulation is not a test of your employees, it is a calibration of your human sensor network -- and a sensor network you punish stops reporting, which means you have built a metric that measures silence.

---

**Hasan Adibara** -- Pentest Team Lead (MTN Irancell), Red Team Operations, Web & Network Penetration Testing. PTES / OWASP / MITRE ATT&CK.
