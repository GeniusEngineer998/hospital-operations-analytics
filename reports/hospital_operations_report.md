# Hospital Operations Analytics — Detailed Report (2025)

**Author:** Mahmoud

> **Synthetic data notice:** This report analyses a fictional hospital using
> realistic synthetic data generated with Python (fixed seed 7). Staff names,
> patients and results are invented for portfolio purposes and do not describe
> any real hospital, clinician or patient.

## Executive summary

In 2025 the hospital scheduled **18,280 surgeries**, completed
**16,371 (89.6%)** and cancelled **1,909 (10.4%)**.
Cancellations are concentrated in elective work (14.1%
of elective cases), on Mondays (13.8%), and in the
winter months (worst month: 2025-11 at
13.4%; best: 2025-05 at
7.9%). The single largest cancellation reason is
**patient illness / infection** (495 cases,
25.9% of all cancellations), followed by bed
availability and emergency cases taking priority. 37.4% of cancellations
happen on the day of surgery or in the operating room, which is where the
operational and financial waste is greatest: cancelled cases still consumed
**$1,084,865** in preparation costs, and the revenue at risk is roughly
**$18.0m** at average completed-case revenue (an upper-bound
estimate, since many cancelled patients are rescheduled).

Quality indicators for completed cases: complication rate
3.9%, average length of stay
3.14 days, 30-day readmission
3.3%, and average start delay
14.7 minutes. Operating rooms ran at about
84% average utilization of a 12-hour operating day.

## Data and methods

- **Dataset:** 18,280 surgery-level records for 1 Jan – 31 Dec 2025 across
  8 departments, 10 operating rooms, 32 surgeons, 14 anesthesiologists and
  10 nursing teams. Fields include urgency, ASA score, complexity, patient age
  band and gender, planned vs actual duration, start delay, cancellation reason
  and timing, complications, length of stay, 30-day readmission, revenue and cost.
- **Generation:** Python + NumPy with route-like department parameters,
  seasonality (winter illness and bed pressure, summer elective peak), weekday
  effects (Monday backlog, quiet weekends), urgency mix and staff-level
  variation. See `docs/methodology.md`.
- **Analysis:** Pandas aggregations mirrored in SQL (`sql/queries.sql` against
  `hospital.db`), an Excel workbook with live formulas, an interactive HTML
  dashboard and a Power BI star-schema package. Headline numbers are identical
  across all outputs because they derive from the same dataset.
- **Definitions:** cancellation rate = cancelled / scheduled. OR utilization =
  (actual duration + 30-minute turnover) / (operating days x 12 hours).
  Duration ratio = average actual / average planned duration for completed cases.

## Completed vs cancelled surgeries

![Monthly completed vs cancelled](figures/01_monthly_completed_cancelled.png)

Elective surgery drives the cancellation problem: 1,696 of
1,909 cancellations (88.8%) were elective cases,
cancelled at 14.1%, versus
5.0% for urgent and
1.0% for emergency
cases. This is expected — emergencies are protected and displace elective lists —
but it means elective patients bear almost all of the disruption and waiting-list
harm. Volume peaks in July while cancellation risk peaks in November-February,
so winter capacity planning matters more than summer volume planning.

![Cancellation by weekday](figures/07_cancellation_by_weekday.png)

Monday is the worst weekday (13.8% cancelled, average
start delay 17.3 minutes): weekend emergency admissions
compete for beds and theatre time with the Monday elective list. Protecting
Monday elective capacity, or deliberately scheduling fewer high-risk elective
cases on Mondays, is a low-cost improvement.

## Cancellation reasons and timing

![Cancellation reasons](figures/03_cancellation_reasons.png)

| Reason | Cancelled cases | Share | Sunk cost |
|---|---|---|---|
| Patient illness / infection | 495 | 25.9% | $283,590 |
| No ICU or ward bed available | 334 | 17.5% | $195,579 |
| Emergency case took priority | 217 | 11.4% | $123,644 |
| Patient not fasting / pre-op instructions | 183 | 9.6% | $104,340 |
| Patient declined / no-show | 158 | 8.3% | $85,363 |
| Surgeon unavailable | 140 | 7.3% | $78,317 |
| Administrative / scheduling error | 117 | 6.1% | $65,755 |
| Anesthesiologist unavailable | 116 | 6.1% | $66,563 |
| Equipment issue | 86 | 4.5% | $46,199 |
| Blood products unavailable | 63 | 3.3% | $35,515 |

Three reason groups dominate. **Patient-related** reasons (illness/infection,
fasting/pre-op instructions, declined/no-show) account for about half of
cancellations and are partly preventable with pre-assessment screening 7-14 days
before surgery, reminder calls/messages and clear fasting instructions.
**Capacity** reasons (no ICU/ward bed, emergency priority, blood products) are
about a third and point to bed management and protected elective capacity.
**Staff/equipment/admin** reasons are the remainder and are the most directly
manageable through rostering discipline and list validation.

![Cancellation timing](figures/04_cancellation_timing.png)

37.4% of cancellations occur on the day of surgery or after the patient
reaches the operating room. Late cancellations waste theatre slots that cannot
be backfilled, waste preparation cost, and are the worst experience for patients
who have fasted and travelled. Moving detection earlier — pre-assessment,
48-hour confirmation calls, bed forecasting — converts same-day cancellations
into reschedulable slots.

## Department performance

![Cancellation by department](figures/02_cancellation_by_department.png)

| Department | Scheduled | Completed | Cancelled | Cancel rate | Avg delay (min) | Complications | Avg LOS (days) | Readmission | Revenue | Profit |
|---|---|---|---|---|---|---|---|---|---|---|
| Ophthalmology | 2009 | 1723 | 286 | 14.2% | 13.5 | 1.6% | 0.76 | 3.4% | $7.8m | $1.7m |
| Urology | 2055 | 1813 | 242 | 11.8% | 16.3 | 3.3% | 3.40 | 3.3% | $16.5m | $3.9m |
| General Surgery | 3578 | 3178 | 400 | 11.2% | 16.4 | 5.6% | 2.88 | 3.4% | $19.4m | $4.0m |
| ENT Surgery | 1803 | 1604 | 199 | 11.0% | 15.2 | 1.9% | 1.37 | 2.7% | $7.6m | $1.6m |
| Gynecology | 2570 | 2325 | 245 | 9.5% | 18.7 | 3.1% | 3.16 | 3.9% | $14.9m | $3.2m |
| Orthopedic Surgery | 3489 | 3168 | 321 | 9.2% | 7.2 | 3.3% | 3.35 | 3.5% | $37.9m | $9.6m |
| Cardiac Surgery | 1443 | 1329 | 114 | 7.9% | 15.6 | 8.4% | 6.34 | 3.4% | $30.8m | $8.3m |
| Neurosurgery | 1333 | 1231 | 102 | 7.6% | 19.4 | 5.0% | 5.06 | 2.3% | $19.4m | $4.9m |

**Ophthalmology** has the highest cancellation rate
(14.2%): short, high-volume elective procedures are
the easiest to cancel and the most exposed to patient-related reasons, so list
overbooking and standby patients would help here. **Neurosurgery**
(7.6%) and Cardiac Surgery cancel least, consistent
with urgent case-mix and protected capacity. Complication and length-of-stay
differences mainly reflect case complexity (Cardiac Surgery and Neurosurgery
highest), not department quality in isolation. Gynecology and Neurosurgery show
the longest average start delays, suggesting list-start discipline and
anesthetic/turnover bottlenecks worth a focused review.

## Staff performance — full year

> **Case-mix caveat:** staff work in different departments with different
> urgency, ASA and complexity mixes. Cancellation, complication and readmission
> rates must be interpreted within department and alongside case-mix; these
> tables are for operational review and support, not unfair league-table ranking.

### Surgeons (32)

![Surgeon cancellation rate](figures/05_surgeon_cancellation_rate.png)

Highest volume: Dr. Layla Haddad (General Surgery) with
914 scheduled cases. Lowest cancellation rate:
Dr. Tarek Habib (Cardiac Surgery,
5.6%); highest:
Dr. Dalia Saber (Ophthalmology,
18.9%). Duration ratios above 1.05x indicate
lists that systematically overrun their planned time and should be re-planned
with realistic durations rather than blamed on the surgeon.

| Surgeon | Department | Scheduled | Completed | Cancelled | Cancellation Rate | Avg Start Delay Min | Duration Ratio | Complication Rate | Avg Length Of Stay Days | Readmission Rate |
|---|---|---|---|---|---|---|---|---|---|---|
| Dr. Layla Haddad | General Surgery | 914 | 812 | 102 | 11.2% | 16.4 | 0.93x | 7.5% | 3.01 | 3.9% |
| Dr. Sara Mansour | Orthopedic Surgery | 914 | 859 | 55 | 6.0% | 9.9 | 0.97x | 4.8% | 3.41 | 3.7% |
| Dr. Youssef Khalil | Orthopedic Surgery | 902 | 803 | 99 | 11.0% | 4.0 | 0.99x | 2.6% | 3.36 | 3.0% |
| Dr. Nour Farouk | General Surgery | 902 | 793 | 109 | 12.1% | 16.2 | 0.92x | 5.8% | 2.74 | 3.3% |
| Dr. Omar Aziz | General Surgery | 882 | 792 | 90 | 10.2% | 18.1 | 0.94x | 5.6% | 2.94 | 3.3% |
| Dr. Adam Nasser | General Surgery | 880 | 781 | 99 | 11.2% | 14.9 | 1.04x | 3.3% | 2.84 | 2.9% |
| Dr. Bilal Saleh | Orthopedic Surgery | 845 | 770 | 75 | 8.9% | 6.4 | 0.95x | 2.5% | 3.29 | 2.6% |
| Dr. Mona Rizk | Orthopedic Surgery | 828 | 736 | 92 | 11.1% | 8.6 | 1.01x | 3.3% | 3.35 | 4.9% |
| Dr. Maha Selim | Gynecology | 655 | 587 | 68 | 10.4% | 15.9 | 0.95x | 3.7% | 3.13 | 3.9% |
| Dr. Sherif Rashad | Gynecology | 647 | 582 | 65 | 10.1% | 21.3 | 0.99x | 3.1% | 3.18 | 3.6% |
| Dr. Nadia Tawfik | Gynecology | 638 | 583 | 55 | 8.6% | 18.5 | 0.93x | 2.1% | 3.14 | 3.6% |
| Dr. Hossam Gaber | Gynecology | 630 | 573 | 57 | 9.0% | 19.3 | 0.97x | 3.5% | 3.19 | 4.5% |
| Dr. Dalia Saber | Ophthalmology | 525 | 426 | 99 | 18.9% | 19.0 | 0.92x | 2.1% | 0.80 | 4.0% |
| Dr. Adel Fouad | Urology | 519 | 457 | 62 | 11.9% | 17.2 | 0.97x | 3.7% | 3.39 | 3.3% |
| Dr. Wael Zaki | Urology | 518 | 442 | 76 | 14.7% | 16.2 | 1.07x | 2.0% | 3.53 | 3.6% |
| Dr. Salma Lotfy | Urology | 517 | 462 | 55 | 10.6% | 15.8 | 1.10x | 5.2% | 3.37 | 3.5% |
| Dr. Ahmed Ghanem | Ophthalmology | 509 | 432 | 77 | 15.1% | 15.6 | 0.95x | 1.2% | 0.75 | 3.7% |
| Dr. Iman Helmy | Urology | 501 | 452 | 49 | 9.8% | 16.0 | 0.90x | 2.0% | 3.31 | 2.7% |
| Dr. Mostafa Bakr | Ophthalmology | 489 | 431 | 58 | 11.9% | 14.1 | 0.98x | 0.5% | 0.73 | 2.6% |
| Dr. Lina Rady | Ophthalmology | 486 | 434 | 52 | 10.7% | 5.5 | 1.05x | 2.5% | 0.78 | 3.5% |
| Dr. Khaled Ezzat | ENT Surgery | 471 | 427 | 44 | 9.3% | 17.5 | 0.95x | 1.9% | 1.32 | 2.6% |
| Dr. Heba Wahba | ENT Surgery | 456 | 409 | 47 | 10.3% | 17.6 | 0.92x | 2.9% | 1.38 | 2.7% |
| Dr. Rania Nassar | ENT Surgery | 444 | 386 | 58 | 13.1% | 17.9 | 0.97x | 1.8% | 1.35 | 2.6% |
| Dr. Amr Shoukry | ENT Surgery | 432 | 382 | 50 | 11.6% | 7.5 | 1.02x | 1.0% | 1.42 | 3.1% |
| Dr. Samir Naguib | Cardiac Surgery | 393 | 357 | 36 | 9.2% | 9.8 | 0.99x | 7.3% | 6.41 | 3.9% |
| Dr. Tarek Habib | Cardiac Surgery | 375 | 354 | 21 | 5.6% | 21.3 | 0.93x | 7.1% | 6.15 | 3.7% |
| Dr. Hana Sabbagh | Cardiac Surgery | 351 | 330 | 21 | 6.0% | 13.1 | 1.07x | 9.1% | 6.55 | 3.3% |
| Dr. Fady Hanna | Neurosurgery | 345 | 315 | 30 | 8.7% | 24.4 | 1.06x | 4.4% | 5.10 | 1.6% |
| Dr. Aya Barakat | Neurosurgery | 339 | 313 | 26 | 7.7% | 15.6 | 1.05x | 5.8% | 4.89 | 3.2% |
| Dr. Rana Soliman | Neurosurgery | 336 | 309 | 27 | 8.0% | 15.9 | 0.96x | 5.5% | 4.96 | 2.6% |
| Dr. Dina Fahmy | Cardiac Surgery | 324 | 288 | 36 | 11.1% | 18.5 | 0.87x | 10.4% | 6.23 | 2.4% |
| Dr. Rami Osman | Neurosurgery | 313 | 294 | 19 | 6.1% | 21.9 | 1.18x | 4.1% | 5.31 | 1.7% |

### Anesthesiologists (14)

| Anesthesiologist | Scheduled | Completed | Cancelled | Cancellation Rate | Avg Start Delay Min | Duration Ratio | Complication Rate | Avg Length Of Stay Days | Readmission Rate |
|---|---|---|---|---|---|---|---|---|---|
| Dr. Mona Barakat | 1377 | 1219 | 158 | 11.5% | 8.8 | 0.99x | 5.1% | 3.28 | 3.1% |
| Dr. Rania Fahmy | 1345 | 1212 | 133 | 9.9% | 15.6 | 0.99x | 4.0% | 3.23 | 3.7% |
| Dr. Heba Habib | 1335 | 1188 | 147 | 11.0% | 14.8 | 0.99x | 3.4% | 3.10 | 3.8% |
| Dr. Dina Selim | 1327 | 1196 | 131 | 9.9% | 14.9 | 0.98x | 3.8% | 3.11 | 3.8% |
| Dr. Nour Rizk | 1322 | 1195 | 127 | 9.6% | 19.1 | 0.99x | 2.6% | 3.00 | 3.8% |
| Dr. Aya Zaki | 1319 | 1190 | 129 | 9.8% | 11.3 | 0.99x | 4.3% | 3.17 | 2.4% |
| Dr. Maha Rady | 1311 | 1170 | 141 | 10.8% | 9.7 | 0.98x | 4.3% | 3.04 | 3.5% |
| Dr. Salma Mansour | 1311 | 1156 | 155 | 11.8% | 16.2 | 0.98x | 4.3% | 3.15 | 3.7% |
| Dr. Iman Aziz | 1294 | 1149 | 145 | 11.2% | 14.6 | 0.98x | 4.0% | 3.08 | 4.0% |
| Dr. Sara Naguib | 1287 | 1168 | 119 | 9.2% | 19.7 | 0.98x | 3.7% | 3.24 | 3.4% |
| Dr. Hana Gaber | 1285 | 1145 | 140 | 10.9% | 20.8 | 0.98x | 3.6% | 3.19 | 3.4% |
| Dr. Nadia Bakr | 1282 | 1158 | 124 | 9.7% | 12.0 | 0.99x | 4.1% | 3.17 | 3.0% |
| Dr. Dalia Hanna | 1270 | 1132 | 138 | 10.9% | 14.8 | 0.99x | 3.5% | 3.08 | 2.0% |
| Dr. Rana Wahba | 1215 | 1093 | 122 | 10.0% | 13.5 | 0.99x | 4.2% | 3.15 | 2.8% |

Anesthesiologist-level differences in start delay are operationally useful:
persistent high delay usually reflects pre-op assessment flow, parallel
induction availability or list allocation rather than individual performance,
and should trigger process review first.

### Nursing teams (10)

| Nursing Team | Scheduled | Completed | Cancelled | Cancellation Rate | Avg Start Delay Min | Duration Ratio | Complication Rate | Avg Length Of Stay Days | Readmission Rate |
|---|---|---|---|---|---|---|---|---|---|
| Nursing Team H | 1881 | 1706 | 175 | 9.3% | 12.8 | 0.99x | 5.8% | 3.23 | 3.6% |
| Nursing Team G | 1873 | 1685 | 188 | 10.0% | 16.3 | 0.98x | 4.3% | 3.05 | 3.1% |
| Nursing Team C | 1871 | 1670 | 201 | 10.7% | 12.1 | 0.98x | 4.3% | 3.20 | 3.4% |
| Nursing Team B | 1869 | 1638 | 231 | 12.4% | 23.1 | 0.99x | 3.0% | 3.16 | 3.6% |
| Nursing Team J | 1836 | 1649 | 187 | 10.2% | 11.8 | 0.99x | 2.9% | 3.12 | 3.6% |
| Nursing Team A | 1798 | 1610 | 188 | 10.5% | 10.6 | 0.99x | 3.6% | 3.15 | 3.4% |
| Nursing Team I | 1792 | 1586 | 206 | 11.5% | 14.1 | 0.99x | 4.2% | 3.13 | 3.2% |
| Nursing Team E | 1791 | 1606 | 185 | 10.3% | 15.5 | 0.99x | 3.1% | 3.16 | 2.7% |
| Nursing Team D | 1789 | 1598 | 191 | 10.7% | 21.7 | 0.99x | 3.4% | 3.06 | 3.2% |
| Nursing Team F | 1780 | 1623 | 157 | 8.8% | 9.2 | 0.99x | 4.6% | 3.17 | 3.5% |

Nursing teams rotate across departments in this dataset, so their case-mix is
more comparable than surgeons'. Delay and complication variation between teams
is a signal to examine turnover practice, staffing ratios and equipment
preparation checklists.

## Operating-room utilization

![OR utilization](figures/06_or_utilization.png)

Average utilization is 84% of a 12-hour day, ranging from
80% (OR-02) to 89%
(OR-07). High average utilization with a 10.4% cancellation
rate is the classic sign of an over-committed elective schedule: theatres look
busy, but patients are cancelled late. A small amount of protected slack for
emergencies typically reduces cancellations more than it reduces throughput.

## Quality and safety indicators

Completed-case complication rate is 3.9% overall and
rises with urgency (elective
2.8%, urgent
4.7%, emergency
7.7%) and ASA score, as
expected clinically. Average length of stay is 3.14
days and 30-day readmission is 3.3%; both are
materially higher after a complication, which is where quality improvement has
the largest bed-day payoff. These indicators should be risk-adjusted before any
external comparison.

## Financial impact

Completed surgery generated $154.4m revenue and
$37.1m profit after all costs including cancellation
preparation costs. Cancelled cases consumed $1,084,865 of sunk preparation
cost. Reducing the cancellation rate by 2 percentage points (about
365 cases) would recover roughly
$3.4m in revenue at average case value,
before rescheduling effects — the business case for pre-assessment and bed
management investment.

## Recommendations (prioritized)

1. **Pre-assessment and confirmation (highest impact):** nurse-led screening
   7-14 days before elective surgery, 48-hour confirmation, explicit fasting
   instructions; target patient-related cancellations and same-day detection.
2. **Protect elective capacity:** ring-fence beds/theatre sessions for elective
   lists, especially Monday and winter; forecast ICU/ward beds 72 hours ahead.
3. **Monday list redesign:** fewer high-risk elective cases on Mondays, earlier
   list validation, standby/backfill patient pool for short-notice slots.
4. **Department focus:** Ophthalmology and ENT list management (overbooking
   with standby patients); Gynecology/Neurosurgery start-delay review.
5. **Realistic scheduling:** re-plan procedures/surgeons with duration ratio
   persistently above 1.05x; publish planned-vs-actual feedback monthly.
6. **Rostering reliability:** surgeon/anesthesiologist unavailability and admin
   errors together cause about one in seven cancellations; tighten leave
   cover and list validation 7 days ahead.
7. **Monitor with this dashboard:** weekly cancellation rate by department,
   reason and timing; review staff metrics quarterly with case-mix context.

## Limitations

Synthetic data with plausible patterns, not measured hospital performance.
No waiting-list, referral, staffing-cost, theatre-session or patient-reported
data. Financial figures are simplified (no payer mix or fixed-cost allocation).
Staff comparisons are unadjusted for case-mix. The forecast-free design is
deliberate: this project explains one year of operations and where to intervene.
