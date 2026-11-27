Shared specification (both passes implement it independently; no shared code).
Counties: 15. D = Dem ACTIVE registered / all ACTIVE registered x100 (SOS State Voter Registration report, G.E. row).
S = Dem candidate votes / total ballots cast x100. G = S - D.
Line per race: G = m(D/100) + b. Governor: Arizona locked share-form 2026 constants m=24.2672, b=14.4575.
Other races: own OLS fit across 15 counties (unweighted), constants rounded to 4 decimals.
Removal pts = max(0, residual + b) = max(0, G - m*D/100). Removal votes = removal/100 x ballots, rounded half up.
Transfer (primary): D - removal, R + removal, race total unchanged. Remove-only: D - removal, total - removal.
Corporation Commission (vote for 2): each Democrat measured separately; Pratte paired with Thompson, Hill with Heap (ballot rank order).
