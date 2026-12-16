"""Business and model terms shown on the Terminology page. Edit here, then rebuild.
Definitions only, no period figures, so nothing on the page goes stale."""

ASSUMED = "Cutoff assumed for this concept report."

# category, term, stands for, meaning, how calculated, how to read
TERMS = [
    ("Cost & Schedule", "PV", "Planned value", "Budgeted cost of the work scheduled to be done by now.", "Budget for scheduled work", "The plan to compare against."),
    ("Cost & Schedule", "EV", "Earned value", "Budgeted cost of the work actually done.", "Budget for completed work", "What the progress is worth against budget."),
    ("Cost & Schedule", "AC", "Actual cost", "What the completed work really cost.", "Cost incurred", "Compare with earned value."),
    ("Cost & Schedule", "CPI", "Cost performance index", "Cost efficiency of the work done.", "EV / AC", "1.00 is on budget. Below 1.00 is over budget."),
    ("Cost & Schedule", "SPI", "Schedule performance index", "Progress against the schedule.", "EV / PV", "1.00 is on plan. Below 1.00 is behind."),
    ("Cost & Schedule", "BAC", "Budget at completion", "Total cost budget, including approved change orders.", "Original cost budget + approved change order cost", "The budget the job is measured against."),
    ("Cost & Schedule", "TCPI", "To-complete performance index", "Cost efficiency needed on the remaining work to finish on budget.", "(BAC - EV) / (BAC - AC)", "Above 1.00 means the rest must run better than budget."),
    ("Cost & Schedule", "Open job", "", "A job not completed at the end of the selected period. On Hold jobs count as open.", "Status and last progress month", "Risk, TCPI, billing and change order cards use open jobs."),
    ("Cost & Schedule", "At risk", "", "An open job that is well over budget or well behind schedule.", "CPI to date under 0.95 or SPI to date under 0.90", ASSUMED),
    ("Cost & Schedule", "Watch", "", "An open job that is slipping but not yet at risk.", "CPI to date under 0.98 or SPI to date under 0.95", ASSUMED),
    ("Financial", "Contract revenue", "", "Revenue earned as project work is completed. Excludes plant material sales.", "Revenue earned by percent complete", "Activity delivered in the period."),
    ("Financial", "Gross margin", "", "Revenue left after cost, as a share of revenue.", "(Revenue - actual cost) / revenue", "Higher is better."),
    ("Financial", "Forecast margin", "", "Margin expected when the job is complete.", "(Forecast revenue - forecast cost) / forecast revenue", "Compare with the margin at award."),
    ("Financial", "Margin fade", "", "Change in expected margin since the job was won.", "Forecast margin - margin at award, in points", "Negative means expected profit is shrinking."),
    ("Financial", "Backlog", "", "Contracted revenue not yet earned.", "Forecast revenue - revenue to date", "Work still ahead."),
    ("Financial", "Months of backlog", "", "How long the backlog would last at the recent pace.", "Backlog / average monthly revenue, last 12 months", "Low values signal a need for new work."),
    ("Financial", "Under-billed", "", "Work earned but not yet invoiced.", "Revenue to date - billed to date, where positive", "Ties up cash."),
    ("Financial", "CO", "Change order", "A change to a contract's scope or price.", "Counted and valued by status", "Pending means not yet approved."),
    ("Safety", "Recordable", "Recordable incident", "A work injury or illness that must be logged under OSHA-style rules.", "Count of cases", "Lower is better."),
    ("Safety", "TRIR", "Total recordable incident rate", "Recordable cases per 200,000 hours, about 100 full-time workers for a year.", "Recordables x 200,000 / hours", "Lower is better. The 1.50 target is assumed."),
    ("Safety", "DART", "Days away, restricted or transferred", "Rate of cases serious enough to cause time off, restricted duty or a job transfer.", "DART cases x 200,000 / hours", "Lower is better."),
    ("Safety", "LTIR", "Lost time incident rate", "Rate of cases that caused time away from work.", "Lost time cases x 200,000 / hours", "Lower is better."),
    ("Safety", "Near miss", "", "An event that could have caused harm but did not.", "Near misses x 200,000 / hours", "More reports suggest better reporting."),
    ("Safety", "Leading indicators", "", "Reports made before anyone is hurt: near misses and safety observations.", "(Near misses + observations) / recordables", "Higher suggests active prevention."),
    ("Safety", "Rolling 12 months", "", "The latest 12 months taken together.", "Rate over the last 12 months", "Smooths noisy monthly rates."),
    ("Quality", "Test pass rate", "", "Share of material and field tests that passed.", "Tests passed / tests taken", "Higher is better. Targets are assumed."),
    ("Quality", "NCR", "Nonconformance report", "A record of work or material that does not meet the specification.", "Counted as opened, closed and open", "Fewer open reports is better."),
    ("Quality", "Days to close", "", "Time taken to resolve a nonconformance report.", "Average days from opened to closed", "Lower is better."),
    ("Quality", "Rework cost", "", "Cost of correcting nonconforming work.", "Sum of rework cost", "Lower is better."),
    ("Equipment & Materials", "Utilization", "", "How much of the available equipment time was used.", "Operating hours / available hours", "The 62% target is assumed."),
    ("Equipment & Materials", "Downtime", "", "Share of available time equipment was out of service.", "Downtime hours / available hours", "Lower is better."),
    ("Equipment & Materials", "Plan attainment", "", "Plant output against the production plan.", "Tons produced / tons planned", "100% means on plan."),
    ("Equipment & Materials", "Uptime", "", "Share of scheduled time a plant was running.", "Run hours / scheduled hours", "Higher is better."),
    ("Equipment & Materials", "RAP", "Recycled (reclaimed) asphalt pavement", "Old asphalt reused in new asphalt mix.", "RAP tons / asphalt mix tons", "Higher means more recycled content."),
    ("Equipment & Materials", "Reject rate", "", "Share of plant output rejected.", "Rejected tons / tons produced", "Lower is better."),
    ("Workforce", "Headcount", "", "People on timesheets in the latest month of the selection.", "Latest monthly headcount", "Not added across months."),
    ("Workforce", "Overtime share", "", "Portion of hours worked as overtime.", "Overtime hours / labor hours", "High values can add cost and fatigue."),
    ("Workforce", "Burdened labor cost", "", "Labor cost using hourly rates that include benefits and taxes.", "Hours x burdened hourly rate", "Hidden from the Field Operations role."),
    ("Time", "PY", "Prior year", "The same dates one year earlier.", "Dates shifted back one year", "Partial years compare with the same partial year."),
    ("Time", "YoY", "Year over year", "Change against the prior year.", "(Current - PY) / PY", "Positive means growth."),
    ("Time", "YTD", "Year to date", "Total from January through the selected date.", "Running total within the year", "Shows progress through the year."),
    ("Time", "Rolling 3M Avg", "Three-month rolling average", "Average of the latest three months.", "Three months / 3", "Smooths month-to-month swings."),
    ("Model & Security", "Star schema", "", "Fact tables of events and amounts joined to shared dimension tables used for filtering.", "fct_ and dim_ table prefixes", "Keeps filtering simple and predictable."),
    ("Model & Security", "Calculation group", "", "One time calculation applied to many measures.", "Time View and Trend Mode", "Avoids a separate copy of every measure."),
    ("Model & Security", "RLS", "Row-level security", "Limits which rows a user can see.", "Security roles", "For example, one operating company only."),
    ("Model & Security", "OLS", "Object-level security", "Hides tables or columns from a role.", "Security roles", "For example, pay rates."),
]

CATEGORIES = list(dict.fromkeys(t[0] for t in TERMS))
COLUMNS = ["Row Order", "Category", "Category Order", "Term", "Stands For", "Meaning", "How Calculated", "How To Read"]


def rows():
    return [dict(zip(COLUMNS, [i, c, CATEGORIES.index(c) + 1, term, stands, meaning, calc, read]))
            for i, (c, term, stands, meaning, calc, read) in enumerate(TERMS, 1)]
