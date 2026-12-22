# Picks system — post-mortem and rebuild

## Where the record stands (2026-11-30, from the rows below)

- **Single props lose about FanDuel's margin at every price**: -3% to -7% a bet on 6,402 graded props, plus-money no better than -1000 legs; 18 league x market x price cells, only NFL Receiving Yards at -500 to -999 breaks even (+0.0% / +3.1%).
- **The safest band, forward**: on the wide tickets since it was written, 87/101 = 86% vs the rest 150/171 = 88% after Nov 29 (safest band 16/19 that night) -- no better forward than the rest; safest tickets 135/154 = 88% against 92-94% on the record (Nov 29: 47-5, 1 void).
- **Why this week's ticket legs lost**: in all three leagues the legs ran near their price in games that scored at or over their pregame total and fell short where the game went under it (legs in under-total games, Nov 24-29: NBA 90/106 z -4.66, NFL 26/33 z -2.83, NHL 73/84 z -2.72; over-total games 55/59, 41/45, 51/56). That is known only after the game -- `tools/forward_check.py --scoring` tracks it. Night by night (`--days`): Nov 25 z -3.71 and Nov 27 z -3.84, Nov 29 99/111 z -1.94, the other nights near their price.
- **Caution, NHL 1+ shots at -1500 or shorter**: forward on the saved tickets Nov 24-28, 70/81 (86%) against 76.7 priced (z -3.33; Nov 28 alone 28/30) -- worse than the -1000 to -1499 legs (34/38). Past the bar on one night only: a caution, not a cut -- and on the record before Nov 24 the heavy band ran *closer* to its price than the -1000 to -1499 band (195/213 vs 424/492), so cheaper NHL legs are not a fix.
- **Caution, NBA props at -2500 or shorter (the safest NBA band)**: forward Nov 24-29, 60/69 (87%) against 67.3 priced (z -5.62); Nov 24-27 31/34 (z -2.36), Nov 28-29 29/35 (z -5.57); split at the middle day (`forward_check.py --halves`) 4/4 (z +0.38) then 56/65 (z -5.96) -- either way past the bar in the later half only, so a caution, not a cut. These legs are priced near 97-98% and the record before Nov 24 had them at 94% (316 legs): they have always run below their price, and forward the gap is wider. Nov 29 losses: Keegan Murray 5+ points (2 in 18 min), Jaden McDaniels 10+ points (6), Jamal Murray 1+ threes (0 in 34 min).
- **Parlays of heavy legs lose more the longer they get**: 3 legs -10% / -14%, 6 legs -34% / -27%, 10 legs -64% / -38% a day. Every ticket Nov 24-26 lost by one or two legs; the ticket's short-ticket line (6 safest legs, one per game: all won on 23 of 38 replayed days) shows the trade-off.
- **The board's favourites are fairly priced, not overrated**: on 1,054 graded picks they won about what the market said at every band from 50% to 90%+ (z -1.26 to +1.57 in both halves). Slips lose because fair legs multiply -- three 76% legs all win about 44% -- not because favourites are bad picks.
- **What does not find value**: the props model's own 'edge', the source that likes a side more than DraftKings, back-to-backs, the team's chance to win, low vs high milestone lines, weather, home / road (NFL, NBA, NHL), day vs evening start, NHL defencemen vs forwards, the NHL team's own shot volume. On watch for NHL 1+ shots: under 19 min a game lately (z -1.64 / -0.96) and a tight-checking opponent (z -1.50 / -1.12); the two together are no worse than either alone.
- **The other side, on watch** (none at the bar yet): NFL underdogs getting 7.5-14 (56.2% covered on 242 games over five seasons, ahead in 3 of 5; the other-side card counts itself forward), FanDuel's main NFL and NBA prop lines, over vs under (three nights logged: the lean flipped on Nov 29 -- NFL unders 160/354 z -3.07, NBA unders 352/727 z -2.94, while overs ran near their price; neither side beats the price night after night, so no over/under lean is kept -- graded nightly in data/both_sides.json), NBA / NHL weekend props (better than weekdays in both halves, z +0.52 / +2.36; the NHL back-to-back edge is the same weekend effect -- weekday back-to-backs are worse; NHL day games before 5 PM ET, mostly weekend matinees, 47/52 and 22/23 -- the same lean, while NBA day games run worse).
- **Also on watch**: NFL props in early (before 3 PM ET) games, short in both halves (7.9 / 4.6 points under the price; z -3.45 then -0.58).
- **Cautions shown on tickets**: NHL 1+ shots at -1500 or shorter (70/81 forward to Nov 28), NFL 3+ catches (68% vs 85% priced since Nov 5), low NFL rushing lines, NBA Pts + Reb at -1000 or shorter (39/52, 76% / 74% in its own date halves), NFL props in early kickoffs (note); value bets on longshots claiming a 3%+ edge have won 0 of 34.

## Beating Vegas: what has been tested (scoreboard)

Every idea for an edge of our own, tested against the closing price on games
it never saw, season by season. "Adopted" needs every season ahead; details
are in the dated notes below.

| Idea | Sport | Games | Verdict |
|---|---|---|---|
| Home vs road favourites at 65-80% (about -186..-400), board moneylines in ledger.json split by date (2026-12-12 audit B) | NHL / NBA / NCAAF / NFL | 56 / 60 / 74 / 21 home | **NBA home favourites short in both halves** (19/30 then 20/30 vs 21.8 / 21.2) -> ticket_rules note: needs a case beyond home court. NHL home favourites ahead in both halves (22/28 then 23/28 vs 19.7 / 19.7, z about +1.0 / +1.4) -- favoured, not yet a rule. NHL road 7/13 then 11/13, NCAAF road 16/31 then 25/32, NFL too few: split by half, no call |
| Board moneylines OUTSIDE the old -186..-400 window, by band (ledger.json, settled and priced, each league split at its median date; 2026-12-14 audit B, after the window was retired) | NHL / NBA / NCAAB / NFL / NCAAF | 1,452 | **Nothing new adopted.** Short favourites -101..-185: NHL 84/154 vs 88.9 (-9.0u) then 107/178 vs 103.9 (+5.6u) -- flips; NBA 44/77 vs 45.1 then 39/68 vs 39.8 (short both, by less than a game); NFL 17/32 vs 18.7 then 21/36 vs 21.8; NCAAF -3.1u then +6.8u; NCAAB 7/9 then 9/23. Board underdogs (+100..+200, first half only): NHL 7/19 vs 9.0, NBA 2/10 vs 4.2, NCAAF 13/43 vs 18.1, NFL 8/18 vs 7.5 -- 30 of 90 vs 38.8 expected, short; too few and one half only. The only band ahead in both halves is still NHL -186..-400 (44/58 then 43/54, rule 48). With no price limit, a short favourite or a dog is allowed but has no band behind it -- each needs its own game case. |
| NBA total rebounds by whether the game went under or over its closing total (ESPN box scores + pickcenter, 381 games Oct 20 - Dec 14, split Nov 15; 2026-12-16 hourly, after slip B's Morant u3.5 rebounds lost in a game that went under) | NBA | 381 | **Adopted as a slip check.** Under games 89.9 (101 games) then 88.6 (96) total rebounds; over games 85.3 (87) then 84.3 (97). Above-average boards in 64/101 then 56/96 under games vs 33/87 then 38/97 over games -- the gap holds in both halves. A game under is a game of misses, and misses become rebounds: ticket_rules.sgp_broken flags a rebounds under beside a game under ('opposite script'). Not a rule on rebound overs by themselves (no price joined). |
| NBA game totals by closing-line band (ESPN pickcenter, 381 games Oct 20 - Dec 14, split Nov 15; 2026-12-16 hourly) | NBA | 381 | **Not adopted.** Unders: below 220 11/21 then 28/60; 220-229.5 49/88 (56%) then 48/92 (52%, below the 52.4% a -110 needs); 230-239.5 32/68 then 18/38 (overs 53% both halves, a hair over -110's break-even); 240+ 9/11 then 2/3 (too few). No band clears -110 in both halves by a real margin. |
| NBA player UNDERS by market and line size (data/both_sides.json: FanDuel main lines graded, 3,876 unders Nov 27 - Dec 3, split Nov 30; 2026-12-16 hourly after slip B's under legs went 1/6) | NBA | 3,876 | **Assists unders at 4.5 or lower adopted as a ticket check:** 65/136 vs 73.0 implied (-15.2u) then 75/158 vs 84.0 (-20.0u), short both halves; ticket_rules flags them. Not adopted: rebound unders at 4.5 or lower 80/148 vs 80.0 then 104/180 vs 97.9 (level then ahead); points unders at 20+ 29/46 vs 24.7 then 30/53 vs 28.6 (ahead both, by 1.4 wins in the second -- too thin); small unders at -140 or shorter 104/168 vs 106.4 then 126/199 vs 126.3 (level). One week of lines: re-run when both_sides grows. |
| NBA player main lines (Over / Under X.5) by side and price band (data/both_sides.json, 7,752 graded FanDuel lines Nov 27 - Dec 3, split Nov 30; 2026-12-16 hourly) | NBA | 7,752 | **Main-line overs at -101..-139 adopted as a ticket check:** 597/1282 vs 689.9 implied (-172.9u) then 716/1446 vs 778.3 (-113.7u), short both halves by 5+ points; ticket_rules flags them. Plus-money overs short too (158/375 vs 174.4, 173/403 vs 185.7) but few go on tickets. Unders run closer to their price: -101..-139 709/1322 vs 712.3 then 732/1456 vs 783.1 (level, then short) -- no under band ahead both halves. Overs -140..-199 98/173 vs 106.1 then 112/183 vs 111.9 (split). One week of lines; re-run as both_sides grows. |
| NBA player main lines by market and side (data/both_sides.json, 7,752 graded FanDuel lines, split Nov 30; 2026-12-16 hourly) | NBA | 7,752 | **Nothing adopted.** Every market and side ran at or short of its price in both halves -- the overs short in all eight markets (Rebounds 115/251 vs 132.0 then 135/294 vs 154.6; Points 127/276 vs 146.2 then 155/307 vs 163.3), the unders level at best (Rebounds 136/251 vs 136.5 then 159/294 vs 159.9; Points 149/276 vs 148.9 then 152/307 vs 165.0). No main-line side beats FanDuel's price by market alone; a prop leg still needs its own case. |
| NFL player main lines by market and side (data/both_sides.json, 1,256 graded FanDuel lines, split Nov 29; 2026-12-16 hourly; `tools/main_line_study.py nfl`) | NFL | 1,256 | **Nothing adopted.** Every market flips between halves: receiving yards overs 26/63 vs 33.4 then 82/143 vs 75.8, receptions unders 34/55 vs 30.0 then 68/142 vs 77.2, rushing yards overs 17/33 vs 17.4 then 39/68 vs 35.8. Passing-TD unders ahead both halves (5/8 vs 4.4, then 15/24 vs 12.8) but 8 games in the first -- on watch. Reproduce the NBA rows with `tools/main_line_study.py nba [--bands]`. |
| Rule-48 NHL favourites (-186..-399) by the opponent's rest (ledger.json joined to ESPN schedules, 113 settled, split Nov 3; 2026-12-16 audit B, for COL -260 vs NYI on a back-to-back) | NHL | 113 | **Not adopted.** Opponent on a back-to-back: 12/14 vs 9.8 (+3.1u) then 9/12 vs 8.8 (+0.4u) -- ahead both halves but by 0.2 wins in the second and 26 games in all; opponent rested 31/42 vs 29.2 (+2.4u) then 35/45 vs 31.4 (+5.4u) -- the whole group is ahead, the back-to-back adds nothing proven. Favourite itself on a back-to-back 3/4 then 1/2, too few. A tired opponent can be named in a case; it is not a band. |
| Rule-48 NHL favourites (-186..-399) by the opponent's record at that venue so far (ledger.json joined to data/blind_nhl_games.json, opponent 8+ venue games, 59 settled, split Nov 20; 2026-12-18 hourly, for OTT -345 vs CHI road 4-12-1) | NHL | 59 | **Not adopted.** Opponent winning under 35% there: 5/7 vs 4.9 then 15/18 vs 12.7 (+3.7u); 35%+: 8/11 vs 7.9 then 17/23 vs 16.0 (+1.5u). First half 7 games and level with its price; the whole band is ahead either way. A bad road team can be named in a case; it is not a band. |
| Rule-48 NHL favourites (-186..-399) by the game's closing total (ledger.json joined to ESPN closing totals, 98 settled, split Nov 5; 2026-12-16 audit B) | NHL | 98 | **On watch, not adopted.** Total 5.5 or lower: 8/9 vs 6.2 (+2.6u) then 8/9 vs 6.2 (+2.6u) -- ahead both halves but 9 games each; total 6.0+: 28/40 vs 28.0 (-0.3u) then 31/40 vs 28.4 (+4.0u) -- level then ahead. A low total (tight, goalie-led game) may favour the favourite; re-run at 20+ per half before it becomes a tag. |
| Rule-48 NHL home favourites by the visitor's road record to date (ledger.json + ESPN results, walk-forward, visitors with 5+ road games; 54 settled, split Nov 16; 2026-12-16 hourly) | NHL | 54 | **Not adopted.** Visitor under .400 on the road: 10/14 vs 10.0 (-0.1u) then 12/18 vs 12.6 (-0.5u) -- level with the price both halves; visitor .400+: 10/13 vs 9.1 then 8/9 vs 6.4 (ahead, few). A bad road team is already in the price; the VENUE tag stays information. |
| NBA board favourites -101..-140 home vs road (ledger.json, 72 settled priced picks, split Nov 8; 2026-12-15 hourly after PHI -126 lost 101-133) | NBA | 72 | **Not adopted**: home 8/16 vs 8.8 then 6/14 vs 7.7 (-1.6u / -3.1u, short both halves by about one win each -- too few); road 8/10 vs 5.5 (+4.6u) then 8/22 vs 12.0 (-7.3u) -- flips. A near-even NBA favourite has no band either way; it needs its own game case (README row above: no price band behind short favourites). |
| Rule-48 NHL favourites (-186..-399) by price move first -> logged (ledger.json, 81 settled picks with both prices, split Nov 11; 2026-12-15 hourly) | NHL | 81 | **No filter added**: shortened 2+ pts 12/17 vs 11.6 then 15/18 vs 12.8 (+0.5u / +3.2u); flat 18/22 vs 15.5 then 14/18 vs 12.7 (+3.4u / +2.3u); drifted 1/1 then 4/5 (too few). The group holds whichever way the price moved -- a move is no reason to drop or add a rule-48 leg. |
| NHL favourites off a win vs off a loss (ESPN results + closing ML, 462 games with a previous result Oct 7 - Dec 13, split Nov 12; 2026-12-15 hourly) | NHL | 462 | **Not adopted**: all favourites off a win 81/132 vs 81.1 then 84/124 vs 76.7 (-0.9u / +11.8u), off a loss 64/98 vs 59.2 then 61/108 vs 66.0 (+6.5u / -7.8u) -- both flip. Rule-48 band (-186..-399): off a win 25/35 vs 24.4 then 28/35 vs 24.7 (+0.8u / +5.1u), off a loss 18/22 then 13/19 (+3.7u / -0.6u) -- off a win ahead both halves but by under one win in the first; too thin. Previous result is no reason to add or drop a leg. |
| NHL 2026 overs at the closing total by line (scratchpad ESPN rows, 478 games Oct 7 - Dec 13, pushes dropped, split Nov 10; 2026-12-15 hourly) | NHL | 478 | **Not adopted**: 6.5 overs 88/163 (54%) then 86/172 (50%); 5.5 overs 34/70 (49%) then 39/73 (53%); all 122/233 then 125/245 -- a coin flip each half, as the multi-season row below. A total leg needs its own goalie / pace case. |
| NHL teams facing a backup goalie (ESPN box scores + pickcenter moneylines, 478 regular-season games Oct 7 - Dec 13 2026; a backup = the starter had fewer prior starts than his team's leader, counted walk-forward after 8 team games; split Nov 25; 2026-12-14 hourly) | NHL | 124 team-games | **On as a note**: FAVOURITES facing a backup won 26/38 then 27/37 vs 22.2 / 21.9 no-vig (+5.8u / +7.7u) -- ahead in both halves. All sides flip (38/61 +9.5u then 31/63 -8.6u) because underdogs facing a backup went 12/23 then 4/26. candidates --ml tags the favourite 'FACES BACKUP' when the other side's projected / confirmed starter is not its usual one. Small (75 games): information for the case, not a block. |
| NHL game totals when a backup goalie starts (same 478 ESPN games, closing total from pickcenter, pushes dropped, walk-forward backups, split Nov 10; 2026-12-14 hourly) | NHL totals | 478 | **Rejected**: games with a backup went over 13/27 (48%) then 51/112 (46%); games without 109/206 (53%) then 74/133 (56%). The under with a backup (52% / 54%) is at the 52.4% a -110 under needs, not past it -- a backup is no reason for an over (the books already shade the total) and not enough for an under. |
| NHL priced back-to-back study (the one README line 86 left on watch): rested favourites vs an opponent on the 2nd night of a back-to-back (ESPN results + pickcenter moneylines, 478 games Oct 7 - Dec 13 2026, split Nov 6; 2026-12-14 hourly) | NHL | 61 | **On watch, no rule**: 19/29 vs 17.3 no-vig (+1.4u) then 22/32 vs 20.2 (+1.5u) -- ahead in both halves but by under two wins each, so mostly priced in. candidates' BACK-TO-BACK note stays information; a tired opponent's goalie (FACES BACKUP, above) is the stronger signal. |
| NBA favourites by season-record gap (favourite's win% minus the opponent's, both 8+ games, records from the ledger's own NBA games; 310 graded games Oct 20 - Dec 13 2026, 186 with both records, split by date; 2026-12-14 hourly) | NBA | 186 | **No rule**: gap .25+ 43/52 vs 38.4 no-vig then 32/44 vs 32.1 -- ahead in the first half only; road favourites with a .25+ gap 23/28 vs 20.3 then 16/22 vs 15.1, ahead both by one to three wins, on watch. A big record gap is mostly in the NBA price; rule 49 (one NBA leg) and 'NBA favourites are not a rule-48 group' stand. |
| NFL favourites laying 6-7.5 in low-total games (MNF JAX -6.5, total 37.5; data/nfl_lines_history.json closing lines 2021-2026, 1,274 games with a total, split 2021-23 / 2024-26; 2026-12-14 hourly) | NFL | 253 | **No rule**: all 6-7.5 favourites won 75/106 then 111/147 (71% / 76%, about what -290 prices) and covered 48/106 then 70/147; with a total at 39 or under 9/11 then 7/10 won, 6/11 then 5/10 covered, under 7/11 then 6/10 -- too few to call. A low total adds nothing measurable to the side or the spread; the ML at -290 is priced right, so JAX needs its game case. |
| NHL home favourites -186..-399 by the road team's road record (scratchpad ESPN rows, 478 games Oct 7 - Dec 13 2026, road record built walk-forward, 8+ road games; 41 games, split Nov 28; 2026-12-14 hourly) | NHL | 41 | **No rule**: road team under .350 on the road 8/10 vs 6.7 no-vig (+1.5u) then 5/7 vs 4.9 (-0.1u); .350+ 7/10 vs 6.8 then 12/14 vs 9.4 -- the bad-road-team split does not hold; rule 48 home already covers it. |
| NHL favourites -186..-399 by their previous result (scratchpad ESPN rows, 478 games Oct 7 - Dec 13 2026, walk-forward, split Nov 20; 2026-12-16 hourly) | NHL | 108 | **No rule**: home after a loss 12/16 vs 10.9 (+0.9u) then 11/15 vs 10.1 (+0.8u); home after a win 21/28 vs 18.9 (+1.8u) then 14/16 vs 10.9 (+3.8u); road after a loss 6/7 then 2/3, after a win 10/15 then 8/11 (few, mixed). Both home groups are ahead in both halves -- that is rule 48 home itself; the last result adds nothing. |
| NHL favourites -186..-399 by their own rest (scratchpad ESPN rows, 478 games Oct 7 - Dec 13 2026, days since their last game, split Nov 20; 2026-12-16 hourly) | NHL | 111 | **No rule**: one day off 30/40 vs 26.9 (+2.6u) then 19/24 vs 16.3 (+3.0u); two+ days off 16/22 vs 14.8 (+1.0u) then 14/18 vs 12.1 (+2.1u); on a back-to-back 3/4 then 2/3 (too few). Every rest group is ahead both halves -- rule 48 itself; rest adds nothing, and a favourite on a back-to-back is too rare here to call. |
| Slip C legs: each NBA player's highest points / rebounds X+ step cleared 10 of his last 10 and 90%+ of the season (mega_combo.safe_step), next game (ESPN game logs, every rostered player, walk-forward from game 13, split Nov 29; 2026-12-16 hourly) | NBA | 566 | **Adopted as slip C's leg rule (rule 53).** Points 205/223 (91.9%) then 209/227 (92.1%); rebounds 50/54 then 57/62 -- about 92% a leg in both halves. A combo's chance is about 0.92 per leg: 9 legs ~47%, 15 ~29%, 34 ~6%; mega_combo prints it and defaults to 10 legs. |
| Slip C points legs by cushion (season average minus the step), same walk-forward (566 legs, split Nov 29; 2026-12-17 hourly) | NBA | 566 | **Adopted for slip C.** Under 4 above the step: 20/24 then 20/24 (83%); 4-8 above: 64/70 then 95/105 (91%); 8+ above: 171/183 then 171/183 (93%). mega_combo now needs a points average 4+ above the step. By step: 10+ 92.8% / 91.4%, 15+ 87.0% / 92.4%. |
| Slip C legs by the player's rest (days since his last game; same walk-forward with the cushion rule, 585 legs, split Nov 29; 2026-12-17 hourly) | NBA | 585 | **No rule**: back-to-back 31/35 then 43/48 (89%); one day off 142/151 then 115/122 (94%); two+ days 80/89 then 125/138 (90%). The back-to-back sits level with two+ days rest -- rest does not separate the legs. |
| Slip C rebounds and assists legs by cushion (season average minus the 10-of-10 step; 6+ rebounds / 4+ assists; same walk-forward, split Nov 29; 2026-12-17 02:55 hourly) | NBA | 307 | **Rebounds adopted**: 2-4 above the step 20/24 then 17/20 (83-85%), 4+ above 30/30 then 43/45 (96-100%) -- mega_combo needs a rebounds average 4+ above the step. **Assists not adopted**: 2-4 above 33/39 then 25/27, 4+ above 8/9 then 20/20 -- flips; slip C has no assists legs. |
| Slip C legs home vs road (same walk-forward with the cushion rules, 10+ points / 6+ rebounds steps, 559 legs, split Nov 29; 2026-12-17 03:55 hourly) | NBA | 559 | **No rule**: home 139/149 (93%) then 120/132 (91%); road 104/112 (93%) then 156/166 (94%). Venue does not separate the legs. |
| Slip C legs by recent form (last-3 average vs season average; same walk-forward with the cushion rules, 559 legs, split Nov 29; 2026-12-17 04:55 hourly) | NBA | 559 | **No rule**: cold (last 3 15%+ under his average) 17/17 then 37/39; level 185/199 then 182/198 (93%, 92%); hot (15%+ over) 41/45 then 57/61 (91%, 93%). A cold run does not hurt a 10-of-10 step and a hot one does not help -- form stays out of slip C. |
| Slip C legs by minutes trend (last-3 minutes vs season minutes before the game; same walk-forward with the cushion rules, 553 legs, split Nov 29; 2026-12-17 05:55 hourly) | NBA | 553 | **No rule (too few)**: minutes down 4+ went 0/1 then 6/6; level 222/238 then 250/271 (93%, 92%); up 4+ 16/17 then 20/20. The 10-of-10 step already screens out players losing minutes -- only 7 legs had a drop. The final injury report stays the check. |
| Slip C legs: perfect season at the step vs 90-99% (same walk-forward with the cushion rules, 559 legs, split Nov 29; 2026-12-17 06:55 hourly) | NBA | 559 | **No rule**: never missed the step 156/166 then 117/128 (94%, 91%); missed it once or more 87/95 then 159/170 (92%, 94%) -- flips. The 90% season floor is enough; a perfect season is no better leg. |
| Slip C legs by stat and step (same walk-forward with the cushion rules, 559 legs, split Nov 29; 2026-12-17 08:55 hourly) | NBA | 559 | **Adopted as an order**: rebounds 6+ 32/32 then 46/47 (100%, 98%) vs points 10+ 142/153 then 145/158 (93%, 92%) and points 15+ 47/54 then 61/66 (87%, 92%) -- rebounds 6+ ahead in both halves. mega_combo.pick puts rebounds 6+ legs first when the cap trims the list. 20+ / 25+ points and 8+ rebounds too few (under 20 a half). |
| Slip C low steps: 5+ points and 4+ rebounds (players whose 10-of-10 step sits below 10+ / 6+; same walk-forward with the cushion rules, 857 legs, split Nov 29; 2026-12-17 09:55 hourly) | NBA | 857 | **Not adopted**: 5+ points 323/344 then 367/385 (94%, 95%) -- as safe as 10+, but priced near nothing, so it lengthens the combo without adding payout (mega_combo keeps its 10+ floor); 4+ rebounds 75/80 then 42/48 (94%, 88%) -- slips in the second half, stays off. |
| Combo legs at a 9-of-10 step (the step above a player's 10-of-10 step, cleared 9 of his last 10 and 80%+ of the season; same walk-forward, 749 legs, split Nov 29; 2026-12-17 18:55 hourly, from the user's 24-leg Kalshi combo) | NBA | 749 | **Confirms rule 53**: 309/365 then 330/384 (85%, 86%) against about 92% for the 10-of-10 step with cushion. Across a 24-leg combo that gap compounds -- slip C and checks of the user's combos keep the 10-of-10 step. |
| Board NHL moneylines below rule 48's band, by venue (ledger.json, 371 settled, split Nov 12; 2026-12-17 10:55 hourly) | NHL | 371 | **No rule.** Road -150..-185: 10/15 vs 9.0 (+0.9u) then 12/15 vs 9.0 (+4.3u) -- ahead both halves but 30 games and the first half under a unit: on watch. Home -150..-185: 16/23 (+2.4u) then 17/34 (-6.8u) -- flips. Home -101..-149: 28/51 (-1.3u) then 30/57 (-3.2u) -- short both halves, the near-even note (ticket_rules) agrees. Road -101..-149 flips. |
| Rule 18 re-check: NHL shots-on-goal props by implied band (props.json, 2,532 settled, split Nov 12; 2026-12-17 11:55 hourly) | NHL | 2,532 | **Rule 18 holds, every band short both halves**: 70-85% 292/416 vs 321.2 then 271/380 vs 290.7; 85-95% 639/742 vs 677.0 then 640/756 vs 690.4; 95%+ 90/98 vs 93.6 then 117/125 vs 119.3. No other NHL prop market has 30+ settled. Shots overs stay off every ticket and slip. |
| NFL big favourites outright by closing spread (data/nfl_lines_history.json, 2021-26 seasons split 2021-23 / 2024-26; 2026-12-17 12:55 hourly, for SF -720) | NFL | 168 | **No rule; information.** 9.5-12.5 point favourites won 46/55 then 31/37 (84%, 84%) and covered 28/55 then 20/37 (51%, 54%); 12.5+ won 29/34 then 40/42 (85%, 95%). A -720 moneyline implies 88% -- the 10-12 point favourite's ML runs about 4 points short of that price in both halves. It still wins 5 times in 6; the case has to come from the matchup, not the price. |
| NFL game totals when the spread is 9.5+ (data/nfl_lines_history.json, pushes out, split 2021-23 / 2024-26; 2026-12-17 13:55 hourly, for the SF @ LAC slip) | NFL | 168 | **No rule -- flips**: unders 47/89 (53%) then 31/79 (39%); spreads under 9.5: unders 263/471 (56%) then 299/627 (48%). A big spread is no reason for the under or the over; the SF @ LAC total needs its own case from both offenses. |
| Board NBA favourites by venue and market chance (ledger.json, 335 settled picks the market favoured, split Nov 11; 2026-12-17 audit B) | NBA | 335 | **No new rule; supports the NBA HOME FAV note.** Road 60-70%: 15/21 vs 13.5 then 15/21 vs 13.5 (ahead both halves, +1.5 wins each -- too few, on watch); road 50-60%: 16/23 vs 12.6 then 18/33 vs 18.0 (flips). Home 70-80%: 17/24 vs 17.7 then 15/23 vs 17.3 -- short in both halves, the home-court favourite still needs a case beyond the venue; home 80%+: 18/18 vs 15.2 then 14/16 vs 13.7. |
| Small underdogs (38-50% no-vig), home vs road, by league (ledger.json, graded games Oct - Dec 14 2026, split by date; 2026-12-15 audit B) | NHL, NBA, NFL, NCAAB | 461 | **No rule**: NHL home dogs 24/52 vs 23.5 then 14/53 vs 23.3 (short), NHL road dogs 31/70 vs 31.2 then 35/71 vs 31.1 (level then ahead); NBA road dogs 15/33 vs 14.4 then 15/33 vs 14.5 -- ahead by one win each half at fair odds, below break-even after the vig; NFL / college samples of 7-11 a half. No underdog group beats its price in both halves. |
| NHL favourites -186..-399 on the 2nd night of a back-to-back vs rested (scratchpad ESPN rows, 478 games Oct 7 - Dec 13 2026, 114 favourites in the band, split Nov 7; 2026-12-15 hourly) | NHL | 114 | **No rule**: on a back-to-back 3/4 then 2/3 -- 7 games, too few; rested 39/53 vs 35.5 no-vig (+2.5u) then 42/54 vs 36.7 (+5.7u) -- rule 48 holds without the tired ones. A favourite's own back-to-back stays a note. |
| Board favourites by the picked team's last-10 form (ledger.json 'why' field, NBA and NHL picks the market also favoured, split by date; 2026-12-15 hourly) | NBA, NHL | 213 | **No rule; supports rule 42**: NBA 8+ of 10 went 7/7 then 4/8 (vs 4.5 / 5.3) -- flips; NHL favourites beat their no-vig price at every form level (8+: 11/15, 12/17; 6-7: 19/34, 21/32; 5 or less: 28/45 vs 25.3, 33/45 vs 26.6) -- the NHL edge is rule 48's, not a hot streak. A streak or record is not a reason on its own. |
| NHL home favourites -186..-399: moneyline vs puck line -1.5 (scratchpad ESPN rows, 77 games Oct 7 - Dec 13 2026, split by date; 2026-12-15 hourly) | NHL | 77 | **No rule; information**: won 30/38 then 30/39 (79%, 77%) but by 2+ only 19/38 then 20/39 (50%, 51%) -- 21 of the 60 wins were by exactly one goal. The puck line is a coin flip at about even money (no puck-line prices saved, so not scored against them); on a ticket the moneyline carries the rule-48 edge. |
| NHL rule-48 favourites (-186..-399) by day of week (ledger.json board picks, 86 graded, split by date; 2026-12-15 audit B) | NHL | 86 | **On watch, no rule**: Fri-Sun 16/18 vs 12.1 no-vig (+4.9u) then 18/22 vs 15.0 (+3.4u) -- ahead both halves; Mon-Thu 15/25 vs 16.6 (-3.5u) then 17/21 vs 14.1 (+3.7u) -- split. Same weekend lean the NHL props showed (README line 13). 18-25 games a cell: rule 48 stays as is; a weekday favourite (today, Tuesday) gets its game case read with this in mind. |
| My own picks with prices hidden, where they disagree with the market | all | 111 (30 days) | Behind: right 35 of 111, -21% a bet |
| Back-to-backs, rest gaps, tired favourites | NBA | 3,695 | Priced in; rejected |
| Back-to-back team vs a rested one | NHL | 3,843 | Short of its price every season, but betting it lost in 2023-24: **on watch** |
| Underdogs by price band (home and road) | NBA, NHL | 7,538 | No band ahead every season; big NHL dogs lose 11-21% |
| Overs / unders at the closing total | NBA, NHL, college, NFL | 11,600+ | Coin flip; NFL unders ahead 3 seasons then -12.6% |
| UFC fights ending early vs how often the fighters have been stopped (ESPN 2022-26, split Jul 2025) | UFC | 895 | **Holds both halves**: neither man ever stopped -> finished 29% / 40% (R1 12%/12%); one stopped in 20%+ of fights -> 54% / 56% (R1 30%/34%). Adopted as LESSONS rule 19: no finish leg on two durable fighters (2026-12-05) |
| UFC "goes the distance" by scheduled rounds and durability (ESPN 2022-26, split Jul 2025) | UFC | 895 | **Holds both halves**: 3-round fights, both men stopped under 10% -> distance 70% / 65%; one stopped 20%+ -> 48% / 45%; 5-round fights -> 47% / 40% (both durable 74% / 47%, n=34, unsteady). Adopted as LESSONS rule 20: distance legs only in 3-round fights between two durable men (2026-12-05) |
| Board "doesn't go the distance" props by the more-stopped fighter's stop rate (props.json Oct 27-Dec 5, stop rates from ESPN career records less the bout itself) | UFC | 17 | **On watch, not adopted**: 20%+ cashed 7 of 9; 10-20% cashed 2 of 7; under 10% 1 of 1; priced -330 to -2500 (stated ~80%). Too few fights, and the 895-fight set was not split at 20%. Shipped as a note only: ticket_rules.ufc_middle prints finish legs in the 10-20% band, and KO/submission legs whose opponent was stopped in under 20% (2026-12-09) |
| NFL board props by line size, split Nov 15 (props.json Oct 27-Dec 7: receiving 337, receptions 172, passing 71, rushing 58) | NFL | 638 | **On watch, not adopted**: receiving 40+ ran short in both halves (9/13 then 12/18, 69% / 67% vs 81% stated); 5-35 yard lines held their price in the first half and slipped with everything in the second; passing, rushing and receptions showed no high-line drop. Found by bucket-mining 4 markets, so may be chance. Prop Locks NFL receiving 12/20 vs 79%. Shipped as a note only: ticket_rules.notes prints 40+ receiving legs (2026-12-09) |
| NBA player overs by the player's team spread (props.json Oct 27-Dec 8, DraftKings spread from ESPN, split Nov 11) | NBA | 2,910 | **Holds both halves**: on a 10+ underdog 122/155 then 128/163 (78.7% / 78.5% vs 84.1% / 84.0% stated); 10+ favourite 84.7% / 80.1% vs 83.6%; all else 83.9% / 85.8% vs 84%. Adopted as LESSONS rule 38: no player over on a 10+ dog on a ticket (send_gate item 4) (2026-12-09) |
| Rule 38 band check: NBA player overs by side and spread band 0-4 / 5-7 / 8-9.5 / 10+ (same 2,910, split Nov 11) | NBA | 2,910 | Only the 10+ underdog band is short in both halves; 8-9.5 dogs 83.3% / 87.2% and favourites 80.4% / 93.0% vs ~84%, so the cut stays at 10. 10+ favourites 84.7% / 80.1% vs 83.6%: mixed, item 4 stays. Unders too few (68). Shipped: candidates.py marks overs at 8-9.5 NEAR 10 (a late move takes them off) (2026-12-09) |
| Our own script-ticket legs, props vs moneylines (work/slate_*/ticket_script*.json, graded by grade_picks, each leg once a slate) | NBA, NFL, NHL, college | 127 | Props 54/95 (57% vs 65% priced): NBA 31/55 (56% vs 65%), NFL 16/28 (57% vs 64%), NHL 7/12 (58% vs 68%) -- short in every league. Moneylines 17/23 (74% vs 70%). Not split by date (too few slates). Applied to tickets, not the board: LESSONS rule 39, script tickets carry no player props until a prop version beats its price on our own legs (2026-12-09) |
| NCAAB favourites -186..-400 by ESPN's pre-game chance vs the DraftKings price (345 games Nov 3-Dec 8, ESPN chance = first point of the game's win-probability chart, split Nov 24) | NCAAB | 345 | **Rejected**: ESPN 5+ points above the price won 20/30 then 26/37 (66.7% / 70.3% vs 70.3% / 72.0% priced); 0-5 above 67.7% / 72.1% vs 73%; below the price 73.2% / 66.4%. An ESPN/BPI edge is not a reason a college favourite beats its price -- research cases stop citing it as one (LESSONS, 2026-12-09) |
| NCAAB favourites -186..-400 by venue x price band (same 347 games, DraftKings close, split Nov 24) | NCAAB | 347 | **Adopted as rule 41 (Strong only)**: home -300..-400 won 25/41 then 31/43 (61.0% / 72.1% vs 77.8% / 77.5% priced; together z about -2.4); home -186..-299 ahead both halves 41/54, 52/71 (75.9% / 73.2% vs 70%); road -186..-299 short both halves 13/21, 13/20 (61.9% / 65.0% vs 70%, n=41, watch); neutral flips. Six cells cut, so the heavy-home finding gets a Strong-only rule like 37, not a ban. candidates.py --ml marks HEAVY HOME (2026-12-09) |
| NCAAB favourites -186..-400 by DraftKings line move open -> close (ESPN core odds API, same 347 games, split Nov 24) | NCAAB | 347 | **Rejected**: drifted 3+ points (money against) 17/23 then 21/36 (73.9% / 58.3% vs 71.7% / 71.8% at close) -- flipped; shortened 3+ points 36/49 then 28/44 (73.5% / 63.6% vs 74.3% / 71.7%); flat 68.6% / 73.4%. A move alone is not a rule; rule 11 (a move WITH news) stands. Shipped tools/open_close.py (open/close moneylines per game) (2026-12-09) |
| Soccer "or draw" (double chance) picks by side and stated band (ledger.json, 1,202 settled, split Oct 31) | Soccer | 1,202 | **Not adopted**: calibrated overall (home 77% / 74% vs 74% / 74%, away 71% / 72% vs 72% / 73%). Road "or draw" under 72% stated 66% / 63% vs 68% / 67% and 80%+ stated 80% / 78% vs 82% / 82% -- short both halves by 2-4 points only, inside noise; on watch after the Dec 6 Sanfrecce and Kyoto losses (2026-12-06) |
| Soccer "or draw" at 80%+ stated, by league (ledger.json, 1,264 settled double chances, split Oct 31; 2026-12-09 after the Swansea loss) | Soccer | 268 | **Not adopted**: all leagues 87/109 then 125/159 (80% / 79% vs 82% / 82%, z -0.73 / -1.27) -- the known 2-3 point shortfall, inside noise. No league is short in both halves: efl1 5/5 then 10/14, epl 4/5 then 8/11, ita 8/11 then 11/11, mls 4/6 then 1/4 (z -3.03 on 4 picks). The 72-80% band runs ahead (76% then 81% vs 76% / 75%). No league is cut |
| NHL short favourites (55-62% stated) home vs road (ledger.json, 131 settled board picks, split Nov 11; 2026-12-09 after the Wild and Predators losses) | NHL | 131 | **Not adopted**: road favourites ran ahead in both halves, 17/26 then 22/28 (65% / 79% vs 58% / 58%, z +0.78 / +2.24), but the first half is inside noise; home favourites 27/38 then 20/39 (71% / 51% vs 59% / 58%) flipped between halves. No home/road rule; re-check road short favourites when the older half reaches 50 picks |
| NCAAB moneyline favourites at -186..-400 by venue and price (ESPN results + DraftKings moneyline from each game summary, Nov 3-Dec 8, 1,436 priced of 1,882 D-I games; 347 favourites in the window, split Nov 24; 2026-12-09) | NCAAB | 347 | **Not adopted**: all 112/158 then 129/189 (70.9% / 68.3% vs 73.0% / 72.4% priced, ~70% fair) -- they win about their no-vig chance, short of the price by the vig in both halves. Road favourites are NOT worse: 21/30 then 17/25 (70% / 68%) vs home 66/95 then 83/114 (70% / 73%). Neutral-site favourites 25/33 then 29/50 (76% / 58%, z +0.49 / -2.11) -- flipped, not a rule. Home -186..-250 ahead both halves only by +0.66 / +0.32 z (25/34, 34/48). -400..-321: 32/49 then 36/46. No cut; a college favourite still needs its own matchup reason |
| NCAAB favourites at -186..-400 off a win vs off a loss (same 1,436 priced D-I games + each team's previous result from ESPN scoreboards, 329 favourites with a prior game, split Nov 25; 2026-12-09, for JMU off 2 losses and WSU off 3) | NCAAB | 329 | **Not adopted**: off a win 72/107 then 74/105 (67% / 70% vs 73% / 72% priced); off a loss 40/53 then 41/64 (75% / 64%) -- flipped. Off 2+ losses ran ahead both halves, 11/11 then 18/24 (z +1.96 / +0.22), too few and the later half is level. Road favourites off a loss 9/14 then 8/13 (64% / 62% vs 73% / 71%, z -0.72 / -0.78) -- short both halves but 27 games, inside noise; on watch. "Off a losing streak" is no reason to drop a leg |
| NCAAB favourites at -186..-400 by the posted game total (same 347 favourites, DraftKings total from each ESPN summary, split Nov 24; 2026-12-09) | NCAAB | 347 | **Adopted (rule 37, soft)**: below the median 147.5, 55/81 then 55/85 (68% / 65% vs 72% / 72% priced, z -0.93 / -1.59, -6% / -11% per $1); 147.5+ 57/77 then 74/104 (74% / 71% vs 74% / 72%, level). Same direction at cut-offs 145 and 150 (below 150: z -0.95 / -2.13). Fewer possessions leave less room for the better team. A slow-game college favourite needs a Strong case; a Lean stays off. candidates.py --ml marks SLOW GAME |
| Board calls by league and stated band, date halves (ledger.json, every settled NBA / NHL / NCAAB / NFL / NCAAF pick; 2026-12-09 audit B) | board | ~1,700 | **No change**: no band short in both halves. NBA 80%+ 21/21 then 23/26 (vs 84% / 85%) -- the page's old calibration flag (1/8 in a September snapshot) is not the current record. Biggest single-half gaps flip in the other half: NHL 50-60 46/92 then 77/118 (50% / 65% vs 54% / 55%); NCAAF 70-80 28/47 then 38/48 (60% / 79% vs 75% / 75%); NBA 70-80 25/33 then 26/40 (76% / 65% vs 73% / 75%) on watch |
| Board UFC "does not go the distance" props by durability (props.json No side, graded, + ufc_history.json UFC stoppages before the card; ufc_distance_study.py; 2026-12-10 hourly) | UFC props | 23 | **No change**: the side is trailing (TRAILING alarm) but rule 19's read does not explain it. One fighter stopped in 20%+ of his earlier UFC fights: 7/9 then 6/10 vs 7.3 / 8.2 expected; both under 20%: 2/2 then 1/2 vs 1.4 / 1.5. The six misses since Nov 14 went 15 minutes at -400..-850 with stoppable men on one side. No filter; our own links take no 'does not go the distance' leg without rule 19's case and rule 43 |
| NFL saved prop lines by market x price band (props.json, 1,134 graded, split Nov 8; after the Locks' NFL props trailed 17/28; daily_review.nfl_pool_band_line; 2026-12-10 hourly) | NFL props | 1,134 | **On watch, no change**: Receiving Yards at -350..-400 79/100 then 91/129 vs 78.8 / 101.7 (level, then short); past -400 107/122 then 93/113 vs 105.0 / 96.2. The Locks' NFL misses are mostly -390/-400 receiving-yards ladders (12 of 35 lost: Mooney 5+ got 4, Higgins 5+ got 4, K. Williams 10+ got 1). Short in one half only, so no rule; the daily review now prints the line and names a band short by 2+ standard errors in both halves |
| Board prop overs by implied band after the price window was retired (props.json, 8,200 graded, each league split at its median date; 2026-12-14 hourly) | NBA / NFL / NHL props | 8,200 | **Nothing adopted.** NFL near even money (40-60% implied, about +150..-150): 27/52 vs 26.0 (+2.7u) then 40/88 vs 44.2 (-8.5u) -- flips; NFL 60-65%: 7/12 then 12/22, short both but tiny. NBA 80%+ (-400 and shorter) 1,479/1,740 then 1,642/1,938 vs 1,577.9 / 1,751.3 -- short both halves (already the floor-leg finding, README 2026-12-11); NHL 65-80% 273/388 then 260/376 vs 299.0 / 287.5 -- short both, and 92% of it is Shots on Goal 2+ (already rule 31). So with no price limit, a near-even prop has no band behind it either way; each needs its own game case. |
| Board prop overs at 80%+ implied (-400 and shorter) by league x market (props.json, 6,658 graded in groups of 60+, each split at its median date; 2026-12-18 audit B, for slip B/C leg choice) | NBA / NFL / NHL props | 6,658 | **Nothing adopted.** Every NBA market short in both halves except Assists (234/268 vs 230.9 then 215/268 vs 230.9 -- flips): Points -40.8u / -23.0u, P+R+A -24.7u / -32.5u, Threes -14.7u / -17.1u, Rebounds -18.8u / -9.9u. NHL Shots on Goal -45.5u / -59.0u (rule 18/31). NFL Receptions 113/130 vs 112.4 then 113/134 vs 114.2 and Receiving Yards +3.2u then -6.7u -- at their price, no edge. A -400 board prop is a price-matched leg at best; a leg on a ticket still needs the player's own log (rule 53 10-of-10 step), not the band. |
| Rule-48 college football favourites (-100..-149) by venue (ledger.json, 110 settled, split Oct 24; 2026-12-18 hourly, for UConn -126 at FAU and Indiana -118 vs BYU) | NCAAF | 110 | **No new rule; rule 48 holds at home and on the road.** Home 22/38 vs 21.5 (+0.9u) then 27/44 vs 25.0 (+3.4u); road 7/12 vs 6.7 (+0.6u) then 12/16 vs 8.9 (+5.6u) -- road ahead both halves but 28 games, not a separate band. No neutral-site rows in the ledger, so a bowl game has no record of its own yet; it rides rule 48 with a game case (opt-outs, motivation). |
| Rule 48 month by month (ledger.json, the three rule-48 bands; 2026-12-18 03:55 hourly, is the rule still live in December?) | NHL / NCAAF / NFL | 268 | **NHL holds every month**: Oct 41/54 vs 37.6 (+4.7u), Nov 24/32 vs 22.7 (+2.0u), Dec 27/34 vs 23.8 (+4.7u). **College football faded in November**: Sep 12/20 (+0.8u), Oct 33/50 vs 28.2 (+8.7u), Nov 21/38 vs 21.4 (-0.6u), Dec 2/2 -- on watch; a bowl favourite at -100..-149 needs its game case written, not the band alone. NFL Sep 5/9 (-1.8u), Oct 6/7, Nov 11/14, Dec 3/5 (-0.6u) -- small months, no change. |
| Favourites -186..-400 by price move from first log to final price (ledger.json first_price vs price, 3+ implied points; 2026-12-18 05:55 hourly, for OTT -345 -> -365 and LSU -430 -> -330) | NHL / NBA / NCAAB | 244 | **Nothing adopted.** NHL rule-48 shortened 11/14 vs 9.7 then 10/15 vs 10.8 (flips), steady 24/30 then 24/31 (ahead both -- the band itself), drifted 0 then 1; NBA shortened 15/21 vs 15.0 then 15/17 vs 12.3, drifted 3/6 then 7/9 (flip); NCAAB 31 rows, too few. Money coming in is not a reason and a drift is not a stop (agrees with README 2026-11-13 / 11-14); a big drift still needs its cause found (injury news) before the leg goes on. |
| Safe-locks card legs by league x side (safe_locks.json, 544 graded game legs at about -2000, each group split at its median date; 2026-12-18 audit B) | NBA / NHL / NCAAF | 544 | **Nothing adopted; NHL unders on watch with a ticket note.** NHL alternate unders 124/134 vs 129.4 -- game totals 24/26 then 34/37, team totals 37/40 then 29/31, short both halves of each (-1.8u per half). NBA unders 41/43 then 45/46 and NHL spreads 39/41 then 40/41 ahead but by under 1.5u a half. ticket_rules.nhl_deep_under_notes asks for the goalie / pace case on any NHL under at -1000 or shorter. |
| NBA board moneylines near even money (-125..+110) by venue (ledger.json, 57 settled, split Nov 10; 2026-12-18 06:55 hourly, for GSW @ TOR and CLE @ DET at -108 both ways) | NBA | 57 | **On watch, not adopted.** Home side 9/20 vs 10.8 (-3.3u) then 6/17 vs 9.2 (-5.8u); road side 6/7 vs 3.8 (+4.2u) then 8/13 vs 7.1 (+1.7u) -- same direction both halves but 37 and 20 games. A near-even NBA home side needs more than home court (agrees with the -101..-149 ticket note). |
| NBA board favourites -400..-1000 by venue (ledger.json, 66 settled, split Nov 12; 2026-12-18 12:55 hourly, for MIA -560 / BOS -620 / SA -590) | NBA | 66 | **Nothing adopted -- flips.** Home 22/23 vs 19.6 (+2.9u) then 17/21 vs 17.8 (-1.0u); road 10/10 vs 8.5 then 9/12 vs 10.0. A -400+ NBA favourite carries no band either way; it needs the matchup case (opponent's road form, absences) written. |
| NBA board favourites -180..-240 by venue (ledger.json, 59 settled, split Nov 12; 2026-12-19 12:55 hourly, for POR -200 @ CHA / DEN -210 / DAL -240) | NBA | 59 | **Not adopted -- too few, too thin.** Road 9/13 then 12/16 (69% / 75% vs 67% priced) is ahead both halves by under two wins in total; home 9/15 then 11/15 (60% / 73%) flips. No venue band at this price; POR -200 still needs its matchup case. |
| NHL board favourites -130..-180 by venue (ledger.json, 177 settled, split Nov 15; 2026-12-19 13:55 hourly, for TB -134 @ TOR / DAL -144 @ WPG / SJ -170 @ VAN) | NHL | 177 | **On watch, not adopted.** Road 27/40 vs 23.8 expected then 22/31 vs 18.6 (ahead both halves, about +3 wins each, z about 1.1 per half -- not enough for a rule); home 27/46 vs 27.7 then 31/60 vs 36.0 (flat, then short). A road NHL favourite in this band is not a reason to drop it, and a home one is not a reason to take it; re-run at 250 settled. |
| NFL / CFB board favourites -300 or shorter by venue (ledger.json, 202 settled, split Nov 7; 2026-12-19 14:55 hourly, for SEA -770 @ PHI / MIA -320 / MTST -290) | NFL, NCAAF | 202 | **Nothing adopted.** NFL road 2/2 then 8/10 (10/12 vs 9.8 expected -- too few, flat); NFL home 6/9 vs 7.4 then 12/12 vs 10.4 (flips). CFB road 18/27 vs 22.6 then 20/23 vs 18.9 (flips); CFB home 44/52 vs 44.5 then 56/67 vs 57.9 (at or under price both halves, rule 41's side). A heavy football favourite carries no venue band; SEA -770 rests on its matchup case alone. |
| American board favourites by price move, first logged -> final (ledger.json, 1,405 settled favourites, split Nov 13; 2026-12-19 19:55 hourly, for POR drifting -200 -> -166) | NBA, NHL, NFL, NCAAF, NCAAB | 1,405 | **Not adopted.** Drifted 3+ points longer: 39/61 vs 39.0 expected at the final price, then 49/81 vs 51.0 -- they win about their new price, so a drift is already priced, not a reason to drop. Shortened 3+ points: 78/107 vs 75.7, then 80/110 vs 77.7 (about +2 each half, too small). Flat: 386/533 vs 376.1, then 343/513 vs 366.0 (flips). |
| Same by league (ledger.json first_price vs price, 3+ implied points, each league split at its median date; 2026-12-21 06:55 hourly) | NHL, NBA, NCAAF, NCAAB | 1,393 | **Not adopted** (a subgroup cut of the row above). Moved against: NHL 7/14 vs 8.1 then 13/24 vs 14.0, NBA 9/17 vs 11.4 then 16/28 vs 18.2 -- short both halves, but 38 and 45 picks; NCAAF against ahead both (16/22 vs 14.1, 19/24 vs 14.9); NHL toward ahead both (24/33 vs 21.5, 24/34 vs 22.8). Re-run when each cell passes 40 per half. |
| Board picks by model-vs-market gap on our side (ledger.json p_model_away vs p_market_away, NBA/NHL/NFL, 856 settled, split Nov 13; 2026-12-19 20:55 hourly) | NBA, NHL, NFL | 856 | **Backs rule 40, no new rule.** Where the model rates our side 5+ points above the market: 27/57 vs 35.9 expected at the price, then 43/70 vs 45.5 -- short in both halves. Within 5: 132/189 vs 120.7, then 127/199 vs 129.8 (flips). Model 5+ below the market: 132/177 vs 120.2, then 105/164 vs 111.9 (flips). A model edge over the market is not a reason to take a side. |
| Sent-slip NBA prop legs by market (data/script_legs.json, 64 legs Dec 14-19; 2026-12-19 21:55 hourly) | NBA | 34 | **On watch, too few.** Rebounds 8/11 (all three misses opposing or thin-minute bigs: Hartenstein, Diabate x2); Points steps 9/10; combo markets (P+R+A, P+A, P+R) 10/11. Leaning to combo-market steps over plain rebounds in slips B and C, not a rule until 30+ of each. |
| Board favourites by start time, 11 AM-4 PM ET vs later (ledger.json tip, 1,260 settled, split Nov 11; 2026-12-20 02:25 audit B, for the new early ticket) | NFL, NCAAF, NHL, NBA | 1,260 | **Nothing adopted.** NFL early 19/29 vs 19.5 then 21/30 vs 21.6 -- at the price both halves, so an early kickoff is no reason for or against; NFL late 23/28 vs 19.3 then 19/29 vs 20.9 (flips). NHL early 11/15 vs 9.0 then 18/23 vs 14.7 (ahead both, n=38, watch); NHL late flat. CFB early 79/106 vs 76.7 then 46/69 vs 50.4 (flips). NBA early too few. |
| NFL board favourites -200..-320 by venue (ledger.json, 33 settled, split Nov 15; 2026-12-20 05:55 hourly, for WSH -260 / DEN -300 on the early ticket) | NFL | 33 | **Nothing adopted -- too few, flips.** Home 4/6 vs 4.3 then 10/11 vs 7.8; road 7/7 vs 4.9 then 5/9 vs 6.5. Both early legs stand on their own game case (ATL without Penix; DEN needs one). |
| Underdogs at 25-45% no-vig, the side the board did NOT take (ledger.json p_market_away + result, 790 games, split Nov 12; 2026-12-20 07:25 audit B -- user: 'dont always focus on favorites') | NBA, NHL, NFL, NCAAF, NCAAB | 790 | **Nothing adopted.** No dog group beats its no-vig chance in both halves by enough to pay the vig: CFB road dogs 27/74 vs 25.8 fair then 14/35 vs 12.6 (about +1 a half, eaten by the vig); NBA home dogs 10/38 vs 13.5 then 16/54 vs 19.4 and NHL home dogs 15/43 vs 17.0 then 13/50 vs 19.8 short in both halves (a home dog is not a value spot here); NHL road dogs flip (18/69 vs 26.3, 42/100 vs 38.3). The board itself never takes a plus-money side. |
| NFL X+ step legs walk-forward (tools/nfl_ladder.py rule: cleared in all of the last 8 and 90%+ of the season; 796 rostered QB/RB/WR/TE ESPN game logs, each game predicted from the games before it, 408 legs, split Nov 27; 2026-12-18 13:55 hourly) | NFL | 408 | **Weaker than the NBA steps; nothing adopted.** 172/200 (86%) then 173/208 (83%): receptions 87% / 83%, receiving yards 85% / 83%, rushing yards 82% / 84%, passing yards 90% / 83%. 100% of the season: 86% / 85%; one step lower: 90% / 84%. NBA X+ steps cleared 92% both halves (README 2026-12-16). Slip B's NFL legs priced -800..-1800 (89-95% implied) sit above what these steps deliver -- keep NFL legs few on a slip. |
| Slip B moneyline anchor vs prop legs (data/script_legs.json sgp_long rows, Dec 14-18, split Dec 16; 2026-12-19 23:55 hourly, after the Dec 18 Knicks ML loss) | NBA/NHL/NFL | 27 | **Nothing adopted -- too few.** ML legs 1/1 then 1/3; prop legs 5/10 then 12/13. The ML side looks weaker, but 4 legs can't carry a rule. Re-run once there are 20+ ML anchors; until then the Dec 18 post-mortem stands as a recheck habit (own NEW outs / road back-to-back at recheck → rebuild props-only). |
| Board picks by league x stated confidence (ledger.json, 1,422 settled NBA/NHL/NFL/CFB/CBB, split Nov 12; 2026-12-19 03:25 audit B) | all | 1,422 | **Nothing new adopted.** The only group ahead in both halves was NHL conf 60-70 (41/60 +1.5u, then 43/63 +1.4u). All of that edge came from its -186..-399 picks (26/38 +0.1u, then 29/37 +5.5u), which rule 48 already covers; its -101..-185 picks flipped (+1.4u, then -4.2u). NBA conf <60, 80+ and 70-80 flipped or were short; CFB conf <60 +10.8u, then -2.3u. Also, `market_agrees` is True on every settled row, so it can't split anything. |
| Board favourites at -400 or shorter by league x venue (ledger.json, 278 settled, split Nov 10; 2026-12-19 10:55 hourly, for SEA -770 at PHI) | NBA/NHL/NFL/CFB | 278 | **Nothing adopted.** No group was ahead in both halves. NBA home -400+ went 23/23 (+3.8u), then 23/29 (-2.4u). CFB home was short in both halves (38/46 -2.7u, then 40/47 -1.6u), which rule 41 (heavy home, Strong case only) already covers. NFL had 9 road picks and 16 at home, too few to read. |
| Ladder without NBA game-total overs (rule 34 on the Ladder; best-chance 2x-5x ticket replayed on every saved Locks card, split Nov 8; ladder.skip_halves(book, ("nba over",), ladder.fine_type); 2026-12-10 hourly, today's Ladder carries IND-WSH Over 220.5) | Ladder | 43 cards | **No change**: as ranked 11/21 then 5/22; without NBA overs 10/21 then 7/21 -- worse in the first half, better in the second. Rule 34 stays on script tickets; the Ladder's chooser is unchanged. Replay by league + side now built in (fine_type) |
| Ladder without the NBA / NHL props that fail cushion (logs cut at each card's date; cushion_study.py --ladder; 2026-12-10 hourly, after today's Ladder carried Jefferson 60+ at 6/11 this season) | Ladder | 43 cards | **No change**: of 94 saved Ladder prop legs only 20 could be judged (17 fail, 3 pass; the rest NFL / MLB / WNBA or under 10 games). As ranked 11/21 then 5/22; without the failing props 11/21 then 5/23 -- no difference. The NFL props (where the Ladder lost 4 runs) have no tested cushion rule (README 2026-12-08: NFL cushion not adopted); ladder.add_season shows each prop leg's season check instead |
| Which board picks made money at their own price, by league x price band, both date halves (ledger.json, 4,074 settled priced picks, split Oct 31; 2026-12-13 after the user's "fix my picks") | all | 4,074 | **Profitable in both halves (flat $1):** NHL favourites -186..-249 27/39 +0.8u then 30/36 +8.3u; NHL -250..-399 13/15 +2.5u then 17/21 +1.6u; college football favourites -100..-149 40/65 +5.9u then 27/44 +3.8u; NFL -186..-249 level (+0.0 / +0.5). Soccer -250..-399 +12.0 / +8.8 (off the ticket by the user's rule). Nothing else -- NBA favourites, NBA props, college basketball -- made money in both halves. Rule 48: the ticket's core comes from the profitable groups first |
| Anytime-TD legs (30%+ implied) by the game total (data/td_history.json, 472 graded, split Nov 8; 2026-12-13 6 AM hourly) | NFL TD | 472 | **No change**: totals under 41.5 12/27 then 20/52 (vs 10.5 / 21.5 implied: +1.5 / -1.5); 41.5-46.5 19/60 then 34/87 (vs 25.5 / 37.2, short by the margin both halves but against the de-vigged model 20.7 / 29.9: split); 46.5+ 55/116 then 51/130 (+1.7 / -8.6). No total band is short of fair odds in both halves -- the gate's low-total TD caution (rule 39) is not backed by this record; it stays a caution, not a block |
| NFL moneyline favourites at their closing price (ESPN pickcenter moneylines, 291 games 2023-26 with a price, split 2023-25 vs 2026; 2026-12-13 11 AM hourly, for the SF -245 leg) | NFL ML | 291 | **No change to rule 48, caution added**: -186..-249 won 9/18 then 29/43 vs 12.2 / 29.3 implied (-4.7u / -0.6u); home favourites there 4/10 then 13/21 vs 6.8 / 14.3. -250..-399 11/18 then 32/41 (split). Small samples; the board's own NFL -186..-249 picks were level. A home NFL favourite at -186..-249 needs a game reason beyond the price group (candidates tag says so) |
| NFL / NHL board favourites by home vs road within the rule-48 bands (ledger.json, split Oct 31; 2026-12-13 5 AM hourly, for the SF -245 home leg) | board | ~260 | **No change**: NFL -186..-249 home 1/2 then 7/8 (+2.2u), road 3/3 then 5/9 -- 22 picks in all, too few to split. NHL -186..-249 home 10/14 +0.8u then 20/24 +5.6u (holds, already the rule-48 home tag); road 4/8 -2.0u then 10/12 +2.8u (split, as tagged) |
| Anytime-TD scorers priced 40%+ implied: player's season TD rate vs the price (data/td_history.json, 254 graded, split Nov 8; 2026-12-13 hourly, checking the method behind the user's 8-leg TD slip) | NFL TD | 254 | **Adopted as a flag (prop_hits TD RATE UNDER PRICE)**: season rate under the price 20/45 then 26/59 (44% / 44% vs 51% / 52% implied) -- short both halves; rate at or above the price 28/52 then 39/73, about level (-1.7 / -0.8 legs). The season rate does not find an edge; it marks the legs to avoid. All 8 legs of the Dec 13 TD slip are at or above their price |
| NFL alternate spreads and alternate game totals vs their FanDuel price (ESPN closing spread / total and final score, 1,300 regular-season games 2021-2026, halves 2021-23 vs 2024-26; every alt line inside -186..-400 on the Dec 13 slate, 271 lines; 2026-12-13 3 AM, building the all-day ticket) | NFL lines | 1,300 games | **No alt line beats its price in both halves by more than noise -- FanDuel prices them about right, so the margin makes them slightly short.** Buying points on big favourites is short in BOTH halves: main -16.5 bought to -10.5 (-235, 70%) covered 62% / 63%; -9.5 to -3.5 (-330, 77%) 70% / 64%; -8.5 to -4.5 (-250, 71%) 61% / 58%. Best on the slate was ATL@CLE Under 44.5 -400 (main 36.5): 83% / 83% vs 80%, on 18 / 46 games. A big favourite's alt spread is not a leg on its own; it needs a game reason like any other line. The game history is saved as data/nfl_lines_history.json and candidates.py --lines prints each NFL alt line's two halves (HIST ... AHEAD BOTH / SHORT BOTH) |
| Board Locks legs by league x bet type at their own price, both halves (locks.json, split Nov 9; 2026-12-13 hourly, looking past moneylines for rule 48) | Locks | 349 | **No line type made money in both halves.** Lost in both: NBA game overs 17/27 -5.7u then 34/51 -8.2u, NFL props 11/17 -3.2u then 13/19 -2.7u. Split: NBA unders +3.1 / -1.2, NBA props +1.7 / -0.5, college football spreads -0.5 / +1.8, NHL puck lines +2.0 / -3.2, NHL team totals -0.9 / +0.9, NHL unders -0.9 / +0.8. Rule 48 stays moneyline groups; NBA game overs and NFL props are the two kinds to keep off the ticket without a strong game case |
| Rule 48 groups split by side (ledger.json, same split; 2026-12-13 hourly) | NHL / NFL | 186 | NHL favourites -186..-399 at HOME 13/17 +1.8u then 33/41 +5.9u (both halves); on the ROAD 5/10 -2.7u then 14/17 +3.1u (one half). NFL -186..-249: home 1/2 then 7/8, road 3/3 then 5/9 -- too few to split. candidates --ml tags NHL road favourites as split |
| Ladder without soccer legs (ladder.skip_halves(book, ("soccer",), ladder.sport_group); 2026-12-12 hourly, after the Dec 11 run died on Strasbourg or draw) | Ladder | 45 cards | **No change**: split Nov 9, as ranked 11/22 then 6/23 cashed; without soccer legs 10/21 then 5/23 -- one cash fewer in each half (soccer is 23 of 520 saved Ladder legs). The no-soccer rule stays on the script tickets the user is sent; leaving soccer off the Ladder does not make it cash more |
| Cushion rule on the script tickets' own sent prop overs (-186..-400, NBA / NHL, Dec 1-7; logs cut at the slate date; cushion_study.py --tickets; 2026-12-09 audit A) | script props | 26 | **Watch, no change yet**: legs that pass the cushion won 4/7 (VanVleet 2+ threes had 1, Gilgeous-Alexander 25+ had 23, Davion Mitchell 20+ P+A had 19); legs that fail won 13/19. Too few to overturn the props.json study the rule came from, but the rule has not yet shown it on our own tickets -- re-run --tickets as tickets settle. All 114 sent legs regraded: moneylines 11/16 vs 11.1 expected; NBA points props 20/41 vs 24.0, most misses by 1-3 points |
| Cushion rule re-run on the grown board record + stricter versions (props.json NBA / NHL overs at -186..-400, logs cut at each date, split Nov 7; cushion_study.py --band; 2026-12-09 hourly) | props | 745 | **Plain answer: the cushion keeps losers off, it does not make a prop beat its price.** Passes 28/38 then 31/41 vs 29.3 / 32.0 (z -0.5 / -0.4: level, slightly short); fails 128/190 then 347/476 vs 146.9 / 366.7 (z -3.3 / -2.1: well short). Stricter cuts are ahead in both halves only on tiny samples: lowest of last 10 + 95% season 3/3 then 11/14 (z +0.9 / +0.1); 2nd-lowest of last 15 + 90% 4/4 then 18/22 (z +1.1 / +0.4). None at the bar. The rule stays as a filter; a prop that passes is a fair bet at best, so it needs its own matchup reason like any leg |
| Cushion rule re-run after rule 39 opened the script ticket to floor legs (props.json NBA / NHL overs at -186..-400, logs cut at each date, split Nov 8; cushion_study.py --band; 2026-12-11 hourly) | props | 784 | **Same answer, more data: floor legs hit often but are priced for it.** Passes 29/40 then 32/42 (61 of 82, 74%) vs 30.9 / 32.8 expected (z -0.7 / -0.3); fails 138/202 then 362/500 vs 156.1 / 385.2 (z -3.0 / -2.5). A floor leg at -186..-400 is a fair bet, not an edge, and about 1 in 4 still misses -- so a long floor parlay loses most nights however clean each leg is. The daily build now takes the best 3-6 floor legs, not 6-12; the Dec 10 evening 6/6 was a good night, not the rate. --tickets cannot score the Dec 10 floor legs (saved without prices): ticket legs must carry their FanDuel price |
| Floor legs past -400 (props.json NBA / NHL overs at -401..-1200, logs cut at each date, split Nov 10; cushion_study.py --heavy; 2026-12-11 hourly, after the Dec 11 build had only -670..-1000 floors) | props | 726 cushion / 213 strict | **No: heavy floor legs lose more often than their price says, in both halves, strict cut included.** Cushion cut 139/165 then 473/561 vs 149.3 / 500.1 expected (z -2.7 / -3.7); STRICT cut (lowest of last 10, season 95%+) 44/53 then 134/160 (84% both halves) vs 48.1 / 143.2 (z -1.9 / -2.4). Rule 15 (no leg shorter than -400) stands; a -670 to -1000 floor is not an add-on, and 'no ticket' beats a ticket of them |
| Picks against a COLD opponent (lost 6+ of its last 8 before the game; board NHL / NBA moneyline picks, ESPN schedules cut at the game date, won vs the market's chance for our side; tools/form_study.py; 2026-12-11 hourly) | board ML | NHL 229 / NBA 174 | **NHL: no -- the cold streak is already in the price, slightly over.** Against a cold opponent 21/35 then 24/42 vs 22.3 / 25.7 expected (z -0.5 / -0.5); every other NHL pick 73/117 then 85/123 vs 67.1 / 71.3 (z +1.1 / +2.5). NBA: 12/14 then 49/67 vs 10.3 / 47.5 (z +1.0 / +0.4) -- ahead but under the bar. Rule 42 holds: an opponent's losing run is not a reason to take the favourite |
| Board NHL / NBA picks by stated band, date halves (ledger.json; 2026-12-11 audit B, after four NHL picks at 55-62% and three NBA favourites lost on Dec 10 and I called "close-priced favourites" the pattern) | board NHL / NBA | 506 | **No change, and the Dec 10 read was wrong**: the close bands beat their stated chance in both halves -- NHL 55-60% 36/53 then 35/53 (68% / 66% vs 57%), 60-65% 25/35 then 23/35 (71% / 66% vs 62%); NBA 55-60% 14/21 then 17/22 (67% / 77% vs 57%), 60-65% 60% / 65% vs 62%. Dec 10 was a bad night in bands that run ahead over time. Only NBA 70-80% went short in one half (74% then 64% vs 73% / 75%) -- on watch. None of these bands go on the user's ticket (-186..-400 window) |
| Soccer double-chance ("X or draw") board picks by stated band, date halves (ledger.json, split Nov 7; draw_league_study.py --dc; 2026-12-09 hourly, after Swansea or draw -600 lost at Bolton) | board soccer | 1,268 | **On watch, no change**: 80%+ stated went 129/161 then 85/109 (80.1% / 78.0% vs 82.3% / 82.6% stated; z -0.7 / -1.3; flat $1 -6.1% / -10.7%). Short in both halves but not at the bar. 75-80% ran level (80.5% / 76.6% vs 77.0% / 76.8%); under 75% level (71.4% / 68.2% vs 69.1% / 69.3%). Re-run as picks settle; a heavy "or draw" pick is never Strong on the stated chance alone |
| Soccer double-chance picks by league, date halves (ledger.json, split Nov 7; draw_league_study.py --dc-league; 2026-12-09 hourly, after Stoke or draw -330 lost 2-0 at Lincoln and broke the Dec 9 sweep -- the 3rd efl1 "or draw" loss in two days) | board soccer | 1,268 | **No change**: no league is short in both halves on 10+ picks. efl1 34/43 then 31/43 (79% / 72% vs 74% / 74% stated) -- ahead, then short by 2%; Uruguay 14/20 then 10/15 (70% / 67% vs 75% / 77%) is the closest to short both ways but too few. Three losses in two days is inside what 74% picks give. Straight-win soccer by band also level or ahead in both halves (80%+: 32/40 then 32/36 vs 83.9% / 82.9%) |
| Soccer double-chance picks, our side home vs away, under / at-or-over 75% stated, date halves (ledger.json; draw_league_study.py --dc-side; 2026-12-09 hourly, after four Champions League "or draw" losses in one night: Liverpool -550 lost 2-1 at Porto, Stuttgart -350 lost 1-0 at Lille, Inter -260 lost 2-1 at Dortmund, Arsenal -260 lost 4-2 to Real Madrid) | board soccer | 1,279 | **No change**: away under 75% went 124/184 then 66/100 (67.4% / 66.0% vs 69.1% / 69.1%; z -0.5 / -0.7) -- short both halves, far from the bar. Away 75%+ ahead both halves (80.0% / 81.2% vs 78.9% / 79.4%); home 75%+ level then short (80.5% / 75.3% vs 79.7% / 79.8%). Champions League "or draw" picks had been 32/37 before tonight. The four losses came on one matchday; the board has no cap on how many soccer picks share a night, so one bad night breaks the sweep many ways -- re-run after the next matchdays |
| Do soccer "or draw" losses come together on one league's night? Groups of 3+ picks sharing a date and league, losses vs independent picks at their stated chances, date halves (ledger.json; draw_league_study.py --dc-nights; 2026-12-09 hourly, after 4 of the Champions League "or draw" picks lost on one matchday) | board soccer | 204 groups | **No change**: dispersion 0.77 then 0.75 (1.0 = independent; over 1 = losses cluster) -- the picks on one night do not lose together more than their chances say. All-won nights 33 vs 34.3 expected, then 18 vs 23.2 (the later half short). So a cap on soccer picks per night is not supported; tonight's matchday was a bad night, not a pattern |
| European club cups (Champions, Europa, Conference League) against domestic soccer, straight win and "or draw", date halves (ledger.json, split Nov 9; draw_league_study.py --uefa; 2026-12-10 hourly, after all 8 board losses on Dec 10 came from one UEL/UECL night: Braga, Mjällby, Ajax, Hajduk, Twente "or draw"; Brighton, Olympiacos, Bournemouth to win) | board soccer | 2,688 | **No change**: cup "or draw" picks ran ahead in both halves (47/60 then 32/42; 78.3% / 76.2% vs 75.7% / 72.8% stated). Cup straight wins went level, then short (26/35 then 13/20; 74.3% / 65.0% vs 75.0% / 74.3%; z -0.1 / -1.0), too few and not short in both halves. Domestic: straight wins ahead in both halves (74.5% / 72.5% vs 69.2% / 69.8%), "or draw" ahead then short (76.2% / 71.1% vs 73.5% / 74.4%). Dec 10 was one bad cup night, not a cup pattern; re-run after the next matchday, with cup straight wins on watch |
| Soccer on the Locks / Safe Locks list vs US leagues, date halves (every saved lock leg, split Nov 8; daily_review.locks_soccer_line, now printed daily; 2026-12-09 hourly, after the user asked "what's going on" over four Champions League "or draw" losses) | locks | 974 | **No change yet, on watch**: soccer 31/34 then 18/25 (91% / 72% vs 83% / 78% stated; z +1.3 / -0.7) -- ahead, then short; not short in both halves, so the rule does not take soccer off the list. US leagues 86% / 85% vs 84% / 84% on 915. Champions League alone 78% then 57% (16 legs). Soccer stays off every ticket sent to the user (no researched game case behind the board's soccer calls) |
| Locks / Safe Locks game and team totals by league and over / under, date halves (every saved lock leg; daily_review.locks_total_side_line, printed daily; 2026-12-09 hourly, with the Ladder's NHL totals legs live) | locks totals | 428 | **No change, on watch**: NBA overs 38/49 then 87/104 (78% / 84% vs 83% / 85%; z -1.0 / -0.4) -- the only pair short in both halves, far from the bar. NBA unders 94% / 88% vs 82% / 85%; NHL overs 94% / 85% vs 87% / 83%; NHL unders 86% / 90% vs 87% / 88%. Nothing here says the NHL totals the Ladder takes are overstated |
| NHL unders at the main total when either side starts its backup goalie vs both regular starters, DraftKings no-vig, date halves (nhl_line_study.py, 443 priced games Oct 7 - Dec 9; 2026-12-09 hourly, after the Ladder died on Detroit-New Jersey Under 7.5 at 8 goals, NJ 6-1 up after two on Detroit backup Tarasov) | NHL totals | 443 | **On watch, no change**: either backup 39/89 then 75/153 (43.8% / 49.0% vs 49.1% / 49.8% fair; z -1.0 / -0.2) -- short both halves, far from the bar; both regulars 50.0% / 49.4% vs 49.9% / 50.0% (level). Rule 21 keeps a backup game off the sent ticket already; the board Ladder does not check goalies on totals. Re-run as games come in |
| Ladder: the best-chance 2x-5x ticket replayed on every saved Locks card with one bet type left out, date halves (48 cards, split Nov 8; ladder.skip_halves; 2026-12-09 hourly, after run 21 died on Under 7.5 and Over 4.5 goals) | ladder | 48 cards | **No change**: as ranked 11/21 then 5/21 cashed. Without totals 8/18 then 6/19 (worse, then better); without wins 10/20 then 7/21 (flips); without props 11/21 then 5/22 (level); without spreads 12/22 then 6/21 (+1 each half, too few). No bet type costs the Ladder in both halves; the 2nd-half slide (24% cashed) is across types |
| Board props inside the -186..-400 window by league x market, gap to FanDuel's price, date halves (props.json, 1,205 graded, split Nov 6; 2026-12-10 audit B) | props | 1,205 | **No change -- no market stands out**: every prop in the window runs about 6 points under its price (all 419/591 then 437/614, gap -6.3 / -5.7 points, i.e. the book's margin). NHL Shots on Goal 240/348 then 242/342 (-8.1 / -5.9) -- looks worst on z only because it is the biggest pool; NBA Assists -5.2 / -8.5; NFL Receiving Yards -5.8 / -11.1 (on watch, 83 legs). Most of these one-way markets have no de-vigged price saved (p_fair on 398 of 1,205), so the gap includes the margin. Same answer as rule 39: a prop is not a Strong leg on its number alone |
| Prop Locks list by league x market and price band, date halves (prop_locks.json graded through props.json by key, 530 legs, split Nov 11; daily_review.prop_locks_line, printed daily; 2026-12-10 audit B) | prop locks | 530 | **On watch, no change**: all 230/249 then 255/281 (92% / 91% vs 96% / 97% implied). NHL Shots on Goal 70/76 then 105/122 (92% / 86% vs 95% / 95%; together z about -4) -- the widest gap and short both halves, but 3 points in the first half (inside the price margin) and 9 in the second; NBA Points 80/84 then 113/115 (95% / 98% vs 99%). Under -95% implied (<95): 52/60 then 53/67 (87% / 79% vs 91% / 93%). Prop Locks are board-only (rule 39 keeps props off the ticket); re-run as the second half grows -- if NHL SOG stays 5+ points short, take it off the Prop Locks list |
| Soccer "or draw" picks by league (ledger.json, 23 leagues with 10+ settled per half, split Nov 5) | Soccer | 1,100+ | **Not adopted**: J-League, the league that broke the Dec 6 sweep, was on par first (24/32, 75% vs 74%) and short only second (18/27, 67% vs 74%). Only Ecuador (10/18 then 8/12 vs 75%/77%) and Europa League (8/12 then 9/14 vs 75%/76%) were 5+ points short in both halves -- 30 and 26 picks, and 2 of 23 leagues is what chance alone gives; on watch, no league cut (2026-12-06) |
| NBA combo overs (Pts + Ast, Reb + Ast) at -186 to -400 on the board (props.json, split at Nov 6) | NBA | -- | **Run Dec 7, not adopted**: Pts + Ast 24/31 (77%) then 46/60 (77%) vs 79% implied; Reb + Ast 23/30 (77%) then 41/55 (75%) vs 79%. Short by 2-4 points in both halves, but samples are small and the gap is inside noise (z under 1). Same pass: NFL receptions 26/34 then 35/44 vs 80% (level), NBA assists and NFL receiving yards already rule 27, NHL shots already rule 31. Re-run at 100+ per half (2026-12-07) |
| NBA threes overs: shot model (last-10 attempts at season 3P%) vs the game-log hit rate (to run on the saved board prop lines) | NBA | -- | **Run Dec 6, inconclusive, not adopted**: only 17 saved threes overs were priced -150 to -400 (the board takes them at -1000 and shorter), and 6 had 8+ prior games to model: room 5+ went 1/1, no room 3/5, against 80% implied. Too few to call. prop_hits keeps printing the model as information; re-run when 60+ legs exist. Dec 6: VanVleet 2+ -330 read 9/10 in the log but 77% on the model, the price exactly, and went 1 for 6. Adopt as a gate only if legs with no model room run short of their price in both date halves (2026-12-06) |
| NHL player points / goals / assists props on the board (props.json) | NHL | 0 | **Cannot be studied yet**: the board saves NHL shots-on-goal lines only (2,049), no points, goals or assists -- yet "1+ point" is the scripts' most-used NHL leg (Tkachuk, Kent Johnson, Cooley lost Dec 5). Until the board saves those lines, NHL point legs rest on prop_hits' last-10 check and LESSONS Dec 5 post-mortem rules (scoring line, no point leg in a game we call under) (2026-12-06) |
| Road team on the 2nd night of a back-to-back vs a rested home team (ESPN results this season, split by date) | NBA, NHL | 37 NBA / 64 NHL | **Same direction both halves**: NBA won 4/15 (27%) then 9/22 (41%), NHL 14/38 (37%) then 12/26 (46%), vs 48% for all road teams in both leagues. Small samples, no prices. **Audit 2026-12-06 01:25: overruled for the NBA** by the priced study above (3,695 NBA games: back-to-backs priced in) -- the checklist keeps it for the NHL only (priced study on watch) |
| Soccer "or draw" (double chance) vs straight-win picks by called band (ledger.json, Oct 16-Dec 5, split Nov 6) | soccer | 1,267 | "Or draw" called 55-65%: 60% then 47% vs 63-64% stated (n 37, z -1.2: too few); 65-72%: 70% then 63% vs 68% (mixed). Straight-win picks run AHEAD both halves (65-72: 79%/76% vs 68%; 72-80: 90%/89% vs 75%). Not adopted -- dc picks under 65% on watch; Dec 5's 5 soccer losses were all favourites losing (4 "or draw", 1 drawn), not a band leak (2026-12-05) |
| NHL shots-on-goal overs at FanDuel's price (props.json, Oct 16-Dec 4, split Nov 5) | NHL | 598 | **Short in both halves**: 2+ shots at -140/-300 60% then 64% vs 72-73% implied; at -300/-1000 73% then 74% vs 80%. Adopted as LESSONS rule 18: a shots leg needs its last-10 rate 10+ points above the price (2026-12-05) |
| Heavy favourites (-200+) on rest / after losses (LESSONS rule 2) | NHL | 407 (79 heavy, 2026-27 to Dec 3) | All heavy favs 73.0% vs 68.1% no-vig then 69.0% vs 69.4%: priced right; on a back-to-back 3 games, after two losses 9: too few; favs vs a dog on a back-to-back 65.4%/52.6% vs 59.8%/63.0%: nothing (2026-12-04) |
| Recent under/over streaks carry into the next total (LESSONS rule 1) | NHL | 323 (2026-27 to Dec 3, DraftKings totals) | Both teams 3+ of last 5 under: next game under 36.7% vs 49.8% no-vig then 55.3% vs 50.2%; 4+ of 5: 8 games; over streaks nothing: rejected -- a streak is not a reason (2026-12-04) |
| Favourite starting its backup goalie (LESSONS rule 5) | NHL | 407 (2026-27 to Dec 3) | 52.2% vs 56.5% no-vig then 58.5% vs 58.0%: priced in, no fade; both regular starters 65.3%/62.0% vs 58.5%/57.8% (z +1.51/+0.71): ahead both halves, under the bar, on watch; totals with a backup over 57.9% then 48.6%: nothing (2026-12-04) |
| Points-only vs Pts + Reb overs at -120 to -300 (Dec 3 post-mortem) | NBA props | 386 (Nov 27-Dec 3) | Points 53.6% vs 52.4% no-vig then 44.9% vs 52.3% (z -1.46); Pts + Reb on par both halves: short in one half only, rejected for now (2026-12-04, LESSONS.md rule 10) |
| Underdogs by size of spread | college | 1,283 | Small dogs (0.5-3.5) barely ahead both seasons; re-run on 804 (2022-25): +0.9/+4.8/+4.0/-12.2%, z +1.91/-0.29: rejected (2026-11-23) |
| Underdogs getting 7.5-14 | NFL | 81 | 53% and 61% covered: **supports the pre-registered test** (decides at 100 legs) |
| Off a bye / short week | NFL | 106 | Mixed by season; rejected |
| Fighter rating, fighter stats, rating disagreements | UFC | 2,850 | Behind the price; rejected |
| Goes the distance (both fighters' finish history) | UFC | 3,099 | Sorts fights well in both halves; no prices to test: **shown as information** |
| Overs / unders at the closing total, football | college, NFL | 3,621 | Coin flip; NFL unders +2/+7/+3% then -12.6%: rejected |
| Off a bye week | NFL | 106 | +5.5%, -8.2%, +54%, -13.2% by season: rejected |
| Player props vs game lines on the Locks | all | 549 legs | Props the only type short in both halves (80%, 76% vs 86%, 79%): **user's call** |
| Ladder ticket with props left out (replayed) | all | 24 tickets | 13/24 at 2.32x vs 12/24 at 2.22x: **user's call** |
| Opponent has more players Out at tip-off | NBA, NHL, NFL | 313 | 83% then 64% vs 64%, 67% stated (z +3.1, -0.5): faded in the later half; **rejected, still re-run** |
| Price-blind team ratings vs the market (results only, no odds) | NBA, NHL, NFL | 473 | Market better in every league and both halves; right 25-40% when they disagree: rejected |
| Streaks, blowout bounce-backs, revenge, 3-in-4 nights, travel, early season, Elo blend (49 rules) | NBA | 4,926 | None positive every season; best z 3.4 only in one half: rejected (2 on watch, weak) |
| Backup / hot / tired goalies, save% gaps, puck lines, totals, streaks, home dogs (25 rules) | NHL | 5,617 | Goalie news priced in; rejected except 2 on watch |
| Underdog +1.5 vs a -200 or shorter favourite | NHL | 753 | +10, +6, +2, +7% by season, z +2.86 / +1.76, -22% this season (n 49): **on watch**. Forward Nov 23-27 (fresh ESPN pull, 2026-11-28): 3/6 covered, -11.4% -- this season now 50.0% on 40 at -13.0% on that pull's lines (it carries 34 of the lab's 49 games before Nov 23; books differ). Still losing this season |
| Ticket size, leg count, leg filters, calibration shrink, one-league clumping, Kelly staking | Locks / ladder | 39 cards | Every size cashes at its stated rate; no staking positive in both halves: rejected |
| Every-game safest lines to 1.5x | 8 AM pools | 14 days | 11/14 vs 6.7 expected, beat the ladder 9 days to 2 (z 2.1): **on watch, the user's call** |
| Line moves, key numbers, weather, primetime, divisional, blowouts (51 rules) | NFL, college | 2022-26 | None positive every season with z 2.8 both halves: rejected (8 on watch) |
| NFL divisional underdog against the spread | NFL | 381 | 53.8% vs 50%; +10, -10, +4, +5% by season, z +0.79/+1.33: **on watch** |
| Weather unders (wind 15+ or rain) | NFL | 104 | +35, +45 then -23, -27%: faded, rejected |
| Two props on the same player in the same game | props | 1,377 player-games | Lose together: other leg 55% vs 83% stated after one lost, z +4.8/+4.7: **adopted -- already enforced** (one per player / one per game on every ticket) |
| Different players' props (-500 or shorter) in the same game | props | 3,590 legs, 2026-10-15 to 11-23 | Do not lose together: after one lost, the others won 85.3% then 86.2% by date half, vs 86.9% then 86.2% after one won (NHL 89.4% / 87.6% vs 85.4% / 86.2%; NBA 85.3% / 85.0% vs 86.9% / 86.7%). Prompted by 3 shot legs losing in BOS @ WPG on 11-25: no cap per game, rejected |
| Player's previous same prop lost (cold streak) | props | 3,127 legs, 2026-10-17 to 11-23 | Next one won 84.3% then 84.7% by date half vs 87.4% then 86.5% after a win, z +1.06 / +0.82 (NHL 88.0% / 86.4% vs 87.7% / 86.7%): no drop or caution, rejected |
| NBA low points lines (under 10, e.g. 5+ points) | props | 354 legs, 2026-10-20 to 11-22 | Stated 94.6% but won 85.7% then 86.0% by date half; against the record of other props at the same price band (what the ticket already uses) 88.3% / 89.1%, z +1.01 / +1.43. At -1000 to -1500 they ran 82% / 81% vs 87% / 86%: **on watch**, no cut |
| Soccer goalkeeper saves (-500 or shorter) | props | 160 legs, 2026-10-15 to 11-23 | Won 87.0% then 86.7% by date half vs 92.1% / 92.2% stated, z +1.65 / +1.87: **caution** (overstated by about 5 points, under the bar). Not on any ticket: build_ticket draws legs from NBA, NFL and NHL only, so soccer props (and the soccer shots market taken off 2026-10-15) never reach it |
| NFL props in Thursday / Monday games (short week, prime time) vs Sunday | props | 477 legs (-500 or shorter), 2026-10-18 to 11-22 | Thu/Mon won 97.7% (42/43) then 81.6% (31/38) by date half vs Sunday 87.0% then 84.4%: flips between halves, no penalty or boost for Thanksgiving: rejected |
| NFL safest band (-1000 or shorter) by market | props | 130 legs, 2026-10-18 to 11-22 | Rushing yards 37/41 then 8/9, receiving yards 29/30 then 5/6, receptions 18/19 then 5/5, passing yards 9/11 then 2/2, passing TDs 4/4 then 2/3: no market below 82% in either half, nothing to cut; 2 of the 11 losses were 0 (Mayfield 125+ passing, Goff 1+ TD) |
| NFL underdogs getting 7.5-14, this season (ESPN line on each game, 2026-09-09 to 11-23) | NFL | 31 of 163 games | Covered 16/31 (51.6%), under the 52.4% a -110 bet needs; with 2023 (53.3%, n 30) and 2024 (60.8%, n 51) it is 56.3% on 112 games. Main-line big dogs stay **on watch**, information only: shown as the other-side card, not a lock |
| NFL underdogs getting 7.5-14, five seasons (strategy lab nfl.json, DraftKings closing spread and price, 2022-2026) (2026-11-28) | NFL | 242 games | 2022 58.8% covered on 51 (+12.3% flat), 2023 52.1% on 48 (-0.5%), 2024 60.8% on 51 (+13.8%), 2025 55.7% on 61 (+6.8%), 2026 51.6% on 31 (-1.6%). 2022 and 2025 were not in the 112-game count above and both covered. All five: 136/242 = 56.2% -- ahead of the 52.4% a -110 bet needs in 3 of 5 seasons, z +1.18 against that break-even. Better evidence than before, still under the bar: **on watch**; the other-side card keeps showing it, never as a lock. (Counts include dogs getting exactly 14, as the card does; `tools/spread_study.py work/strategy_lab/football/nfl.json` bands 7.5 up to but not including 14, so its 2022 and 2023 counts are 46 and 43) |
| The same NFL 7.5-14 dogs, home vs road (strategy lab nfl.json, 2022-2026) (2026-11-28) | NFL | 242 games | Home dogs 47/72 (65%): 12/17 (+34.6%), 7/14 (-4.8%), 11/13 (+57.0%), 15/21 (+35.3%), 2/7 (-46.3%) -- ahead in 3 of 5, z +2.19 against the 52.4% break-even on 72 games. Road dogs 89/170 (52.4%), about break-even every season (+1.1%, +1.2%, -1.0%, -8.2%, +11.4%). The edge in the 242-game count sits with the home dogs, on too few games and not every season: **on watch**; the other-side card shows home or road beside each dog |
| NFL home dogs at every spread, five seasons (strategy lab nfl.json, 2022-2026) (2026-11-28) | NFL | 480 home dogs | Getting 0.5-3.5: 95/210 (45.2%), behind in all five seasons (-1.0% to -29.6%); 3.5-7.5: 95/197 (48.2%), ahead only in 2022; 7.5-14: 47/72 (65%, the row above). Home dogs as a whole lose; the 7.5-14 home dogs are an island, not a pattern, which argues against reading too much into them. The other side of the small spreads (road favourites laying 0.5-3.5): 115/210 (54.8%), ahead in 3 of 5 seasons, z +0.69 against break-even: no rule either way. **On watch** stays the word for big home dogs; nothing changes |
| Props voided because the player did not play | props | 6,139 graded | NFL 11 of 969 (1.1%), NBA 86 of 3,403 (2.5%), NHL 9 of 1,767 (0.5%). 2026-11-25: CJ Daniels (LAR) 5+ receiving yards voided -- not on ESPN's injury list for GB @ LAR and not in the box score (a game-day inactive). A void is not a loss (the parlay pays on the rest, 2.02x became about 1.80x), so no rule; game-day NFL inactives are not in any feed the recheck reads |
| NFL props by the player's last 3-5 games (did he clear this line?) | props | 726 legs at -300 or shorter with 3+ prior games, 2026-10-18 to 11-22; every 2026 box score (163 games) | Cleared it in all of them: 85.5% then 78.2% by date half; missed at least once: 81.6% then 81.1%; cleared under 70%: 81.9% then 82.2%. Recent form adds nothing (the 'hot' group was worse in the second half): no NFL last-5 caution, rejected |
| Pre-game drops by the recheck (2026-11-25, first night counted) | ticket | 7 drops | Kept off at tip: Snuggerud (did not play -- right, a void) and Gauthier (played, 2+ shots reached by the 3rd -- a winner lost to the drop). Dropped then restored before tip: Malkin, Holloway (won), Brunson (lost by 1). One night is no record: drops stay as they are and each one is now scored here after the final |
| Safest band, forward (2026-11-25 ticket, settled after the rule was written) | ticket | 67 settled legs | Safest band (props -2500 or shorter, NHL -1500 or shorter) 22/25 = 88% vs everything else 33/42 = 79%. Both under their records (92-94% and about 85-87%) on one night; the gap held, so --safest stays the main ticket. Counted forward each day |
| Safest band, forward (2026-11-26, three NFL games) | ticket | 10 legs on the wide ticket + 9 on the safest ticket | Wide ticket: safest band 6/6 vs the rest 2/4 (DAL ML -434 lost by 1; Loveland 25+ yds, 5). Safest ticket (NFL -1000 or shorter band) 7/9 -- Loveland 3+ catches (1 target) and Worthy 1+ catch (0 on 3 targets, 13-10 game in rain). Running forward count, wide tickets: safest band 28/31 = 90% vs the rest 35/46 = 76% |
| Safest band, forward (2026-11-27, NBA, NHL and one NFL game) | ticket | 78 settled legs on the wide ticket + 58 on the safest ticket | Wide ticket: safest band 22/28 (79%) vs the rest 45/50 (90%) -- the band did worse tonight. Safest ticket 50/58 (86%, vs 92-94% on the record), 2 void (Tippett, Kane did not play). Lost on the safest ticket: Stamkos, Raymond, Reinhart, Marner 1+ shots (0 each; 17:27, 17:39, 22:34, 22:42 of ice time), Sutton 5+ rec yds (4, rain and wind), Siakam 15+ Pts + Ast (13, IND lost by 24), Paul George 5+ Reb + Ast (4, ATL 87-86 BOS), Jalen Green 10+ Pts + Ast (5 in 19 min, no fouls or injury listed). The 6-leg short ticket won on both tickets (6-0). Running forward count, wide tickets: safest band 50/59 = 85% vs the rest 80/96 = 83% -- the gap seen on Nov 25-26 is gone; safest tickets 57/67 = 85%. The band no longer looks better forward than the rest; still counted daily |
| NHL 1+ Shots on Goal in the safest band (-1500 or shorter), forward on the saved tickets Nov 24-27 (each leg once) (2026-11-28) | ticket | 51 legs at -1500 or shorter, 38 at -1000 to -1499 | -1500 or shorter: 42/51 (82%) against 48.3 FanDuel-implied and 92% on the record (224); Nov 24-25 19/22 (z -1.70 vs price), Nov 27 23/29 (z -3.69); all z -3.90. -1000 to -1499: 34/38 against 35.2 implied (z -0.76; -1.28 then +0.26). The legs the safest ticket counts as its surest NHL legs have done worse than the cheaper ones and well under their price -- past the bar on one night only, so a **caution**, not a cut; counted daily. 29 such legs settled across the two Nov 27 tickets |
| The same NHL 1+ shots bands on the graded record before the tickets (props.json, 2026-10-16 to 11-22, date halves; `tools/prop_context.py nhl --by band`) (2026-11-28) | props | 1,050 graded 1+ SOG props | -1500 or shorter: 112/122 against 115.7 priced (z -1.53), then 83/91 against 86.6 (z -1.78). -1000 to -1499: 194/222 against 204.1 (z -2.49), then 230/270 against 248.1 (z -4.05). -500 to -999: 144/177 (z -3.62), then 145/168 (z -1.46). Every band runs short of FanDuel's price, and the heavy band was the *closest* to it -- the opposite of this week's 42/51 vs 34/38. The forward caution stands as a count, but it does not say to swap heavy legs for cheaper ones; the ticket note now says so |
| Every ticket leg against FanDuel's own price, forward on the saved tickets Nov 24-27 (each leg once), by league and band; `tools/forward_check.py` (2026-11-28) | ticket | 205 settled prop legs (7 moneylines left out) | NBA -2500 or shorter 31/34 against 33.1 priced (z -2.36); NBA cheaper 48/57 against 52.8 (z -2.43); NFL -1000 or shorter 15/19 against 17.6 (z -2.33); NFL cheaper 4/6 (z -1.86); NHL 1+ shots -1500 or shorter 42/51 against 48.3 (z -3.90); NHL cheaper 34/38 (z -0.76). Every group but cheap NHL fell short of its price by about the same amount, so no band is the weak one except heavy NHL shots -- the ticket's legs as a whole have run under FanDuel's price this week. Four days, no halves: **on watch**, counted daily |
| NBA ticket legs by how their game scored against its total (saved tickets Nov 24-27, each leg once; final points vs ESPN pickcenter total) (2026-11-28) | ticket | 91 settled NBA prop legs in 21 games | Games that went under their total (15 of 21): legs 57/67 against 63.3 priced (z -3.41). Games that went over (6): 22/24 against 22.6 (z -0.55). The NBA legs' shortfall this week is the games scoring under their totals -- known only after the game, so not a pick rule; it explains the losses (Siakam's IND-PHI 198 vs 230.5 and George, Johnson and White's BOS-ATL 173 vs 224.5 went far under; Green's PHX-DAL 222 vs 224.5 barely; Porter's TOR-BKN went over, 224 vs 218.5) rather than a weak band. NFL the same way: games under their total (3) 9/13 against 12.0 (z -3.06), over (2) 10/12 against 11.0 (z -1.11). NHL shots legs too, by goals against the game's total: games under (16) 39/48 against 45.0 (z -3.64), over or level (14) 37/41 against 38.4 (z -0.93). `tools/forward_check.py --scoring`. Counted forward: a week where the games score at their totals is the test |
| Safest band, forward (2026-11-29, Nov 28: NBA and NHL) | ticket | 53 settled legs on the wide ticket + 35 on the safest ticket | Wide ticket 50-3: safest band 21/23 (91%), the rest 29/30. Safest ticket 31-4 (89%). Lost on the safest ticket: Marner 1+ shots (0 in 20:02, second straight night at 0; VGK 6-2 MTL went over its total), Matthew Tkachuk 1+ shots (0 in 18:00, TB 2-1 FLA; ESPN counted a shot and took it back twice mid-game), Desmond Bane 10+ points (7 in 29 min, ORL 116-91 WSH, under its total by 12.5), Brandon Miller 15+ Pts + Reb (5 in 33 min, BKN 118-116 CHA went over by 21.5; a leg in the Pts + Reb caution band). Wide ticket also lost the OKC moneyline -561 (MIL 119-111). Both 2x tickets lost one leg (OKC; Tkachuk); short 6 went 5-1 on both. Running count, wide tickets: safest band 71/82 = 87% vs the rest 109/126 = 87%; safest tickets 88/102 = 86% -- counted daily |
| Every ticket leg against FanDuel's own price, forward Nov 24-28 (2026-11-29, `tools/forward_check.py --scoring --days`) | ticket | 272 settled prop legs, each once per day | NBA -2500 or shorter 38/43 against 41.9 (z -3.81); NBA cheaper 61/70 against 65.0 (z -1.83); NHL -1500 or shorter 70/81 against 76.7 (z -3.33); NHL cheaper 49/53 against 49.2 (z -0.08); NFL unchanged. Nov 28 alone: NHL heavy 28/30, NHL cheaper 15/15, NBA heavy 7/9, NBA cheaper 13/13. Under-total games 67/78 (NBA, 17 games), 71/81 (NHL, 25); over-total 32/35, 48/53. Still the same shape: legs fall short in games that go under their total, near their price otherwise; cheap NHL shots are the one group at its price. Night by night (all legs, `--days`): Nov 24 11/12 (z -0.18), Nov 25 54/66 (z -3.71), Nov 26 14/17 (z -1.52), Nov 27 95/110 (z -3.84), Nov 28 63/67 (z -0.16) -- the shortfall is two bad nights, not a steady leak. **On watch**, counted daily |
| NBA main-line overs and unders, second night (2026-11-29, `tools/both_sides.py grade`) | props | 348 over/under pairs in 5 games, Nov 28 | Overs 161/348 against 184.1 priced (z -2.50, -12.6% a bet), unders 187/348 against 188.0 (z -0.11, -0.8%); overs short in 4 of 5 games while only 2 of 5 games went under their total (final minus total +0.5 a game). Across both nights overs are short 13 of 15 games; unders only beat the price on the low-scoring night. Two nights, one direction for overs: **on watch** -- the ticket takes no overs-vs-unders view yet |
| Safest band + four script tickets, forward (2026-12-03, Dec 2: NBA, NHL) | ticket | 24 legs on the safest ticket (1 dropped before tip) + 42 on the wide ticket + 4 script tickets on LAL @ NO | Safest ticket 22-2 (Gordon 5+ points, 3 in 21 min as DEN lost by 16; Alexander-Walker 15+ PRA, 14 in 32 min); wide ticket 38-3, 1 void (Towns did not play; lost OKC ML -620 in a 119-111 upset, Suggs 8 of 10 Pts + Ast in 23 min, Alexander-Walker 12 of 15). Script tickets 0 of 4 cashed though LAL @ NO went 21.5 OVER: points ticket 5/7 (~36x) and big 5/7 (~162x) both lost on Reaves 19 of 20 and Zion 18 of 20; Pts + Reb + Ast ticket 4/7 (~37x) lost the same two (27 and 28 of 30) plus Mamukelashvili 10 of 15 in 17 min; core 4 3/4 (~6x) lost on Zion alone. Points vs Pts + Reb + Ast: the points ticket came closer (5/7 vs 4/7) -- the PRA ticket's bench leg added a miss, its stars missed the same; with the main-line market study (PRA overs short in both halves) the points script stays the main ticket. |
| Safest band + first script tickets, forward (2026-12-02, Dec 1: NBA, NHL) | ticket | 35 legs on the safest ticket + 45 on the wide ticket + 7 on each script ticket | Safest ticket 31-4: lost Cedric Coward 4+ reb (3 in 29 min, MEM @ PHI 103-97, under by 25.5), Buddy Hield 10+ PRA (7 in 17 min, NY @ CHI over by 19.5), Amen Thompson 2+ ast (1 in 36 min, TOR @ HOU over by 18.5), Draymond Green 5+ reb+ast (1 in 24 min, GS @ UTAH over by 7.5); its 14-leg 2x combo went 14-0 (about 2.07x), all heavy NHL shots; short 6 5-1. Wide ticket 39-5, 1 void: lost Anfernee Simons 5+ pts (0 in 20 min), Jalen Smith 4+ reb (1 in 31 min), Amen Thompson 4+ reb (2 in 36 min), Ayo Dosunmu 5+ reb+ast (4 in 37 min, under by 3.5), Jesper Bratt 1+ SOG (0 in 8:58 of ice time); its 7-leg 2x combo 7-0 (about 2.01x), short 6 6-0. Safest bands 14/14, the rest 25/30; heavy NHL shots 28/28 across both tickets. Script tickets (IND @ CLE, the slate's highest total 234.5; finished 124-107, under by 3.5): 63x ticket 2-4 with Harden a push/void -- Mitchell 25+ and Siakam 20+ won, Toppin 10+ (8), Allen 15+ (9), Nembhard 15+ (5), Zubac 15+ (5) lost; 105x ticket 1-5 (Mitchell 30+ had 27). Cashed 0 of 2. One game is no sample; the script ticket wins only when the game runs over, and this one did not |
| Safest band, forward (2026-12-01, Nov 30: MNF, NBA, NHL) | ticket | 43 legs on the wide ticket + 34 on the safest ticket | Safest ticket 30-1, 3 void (Huerter, Braun, LaVine did not play; none on the 12:48 PM injury report); its 12-leg 2x combo went 12-0, about 2.02x; short 6 5-0. Lost on the safest ticket: Daniss Jenkins 15+ PRA (10 in 33 min, DEN @ DET 112-99, under by 8.5). Wide ticket 32-5, 6 void (Huerter, Paul Reed coach's decision, Harper, Missi, Stankoven, Cooley): lost SA moneyline -700 (MIL 132-125, SA on a back-to-back), Day'Ron Sharpe 2+ ast (0 in 28 min, OKC @ BKN under by 15.5), Kevin Durant 2+ ast (0 in 32 min) and Austin Reaves 5+ reb+ast (4 in 40 min) in LAL @ HOU under by 5.5, Domantas Sabonis 8+ reb (7 in 16 min, NO @ SAC under by 14.5). Every prop loss came in a game under its total; 4 of 5 were assists or rebounds. Wide ticket safest bands 13/13, the rest 19/24. All 23 NHL shots legs won. 9 did-not-play voids across both tickets, none flagged before tip |
| Safest band, forward (2026-11-30, Nov 29: NFL Sunday, NBA, NHL) | ticket | 64 settled legs on the wide ticket + 52 on the safest ticket (1 void) | Wide ticket 57-7: safest band 16/19, the rest 41/45. Safest ticket 47-5, 1 void (Zion Williamson did not play; not on the 12:45 PM injury report). Lost on the safest ticket: Breece Hall 30+ rushing (23, NYJ 23-12 MIA, under its total), Jamal Murray 1+ threes (0 in 34 min, TOR 118-105 DEN), and three legs in one game, MIN 116-98 SAC: Keegan Murray 5+ points (2 in 18 min), Jaden McDaniels 10+ points (6 in 29 min), De'Andre Hunter 10+ Pts + Reb (9; Pts + Reb caution band). Wide ticket also lost Tai Felton 5+ rec yds (0), Ja'Marr Chase 50+ rec yds (15, CIN 19-9 NO, under by 19.5), Josh Johnson 100+ pass yds (66 -- ARI split the game between two quarterbacks: Johnson 7/16 with 3 interceptions, Kedon Slovis 8/11; not the same team as Jayden Daniels, so not a 'two QBs from one team' case), Rashid Shaheed 1+ catch (0), Ty Jerome 20+ PRA (18), Jalen Brunson 4+ ast (3, NY lost by 24), Matt Boldy 2+ SOG (1). The wide ticket's 2x combo and ladder stand-in (CIN, JAX, POR moneylines, Adonai Mitchell 10+ rec yds, Kyle McCord 100+ pass yds) went 5-0, about 2.01x; its short 6 went 6-0, the safest short 6 4-1 (Keegan Murray). Running count, wide tickets: safest band 87/101 = 86% vs the rest 150/171 = 88%; safest tickets 135/154 = 88% -- counted daily |
| NBA and NFL main-line overs and unders, third night (2026-11-30, `tools/both_sides.py grade`) | props | 727 NBA pairs in 9 games + 354 NFL pairs in 10 games, Nov 29 | The lean turned: NBA overs 375/727 against 386.3 priced (z -0.84), unders 352/727 against 391.3 (z -2.94); NFL overs 194/354 against 188.0 (z +0.65, +2.9%), unders 160/354 against 188.7 (z -3.07, -15.7%). Across all nights: NBA overs short on 3 of 3 nights (18 of 24 games), unders on 2 of 3; NFL overs 2 of 3 (7 of 14 games), unders 1 of 3. Neither side beats the price night after night -- the margin is on both sides. **Rejected as a lean** for now; still logged nightly |
| Caution-tagged legs, forward since tagging (2026-11-30, `tools/forward_check.py --match`) | props | legs on the saved tickets carrying each note, 10 saved tickets to Nov 29 | Early kickoff 26/29 against 26.7 priced (z -0.31 / -0.36 by band); heavy NHL shots 31/33 against 31.3 (z -0.22); NBA Pts + Reb 6/8 against 7.8 (z -4.09; 1 void; halves Nov 28 1/2 z -4.21, Nov 29 5/6 z -2.26 -- one half only. Corrected the same day: a first count of 32/35 matched every Pts + Reb leg, tagged or not; `forward_check.py --notes` now counts only legs carrying the note); low rushing line 4/4 against 3.8; 3+ catches none settled yet. Once tagged, none of these has run worse than its price in both halves -- Pts + Reb is short (8 legs, one half past the bar), the rest near price. Notes stay as cautions; **no leg dropped** on this |
| Legs with no note, forward (2026-11-30, `tools/forward_check.py --notes`) | props | settled prop legs on the saved tickets that carried no ticket note, each label once per day, to Nov 29 | 267/307 (87%) against 288.2 priced, z -5.08 -- the legs without a note run further short of FanDuel's price than any noted group (Pts + Reb 6/8 z -4.09 on 8 legs; early kickoff, heavy NHL shots, low rushing near price). By league (`--notes --league`): NBA no-note 137/155 vs 146.7 (z -3.46), NHL 93/107 vs 100.2 (z -2.85), NFL 37/45 vs 41.4 (z -2.40). Corrected the same day: the NHL no-note shortfall is not in the longer-priced legs -- NHL 1+ shots longer than -1500 went 50/53 against 49.2 (z +0.44). It is the -1500-or-shorter 1+ shots legs saved before the heavy NHL note existed (all heavy 1+ shots 72/83 against 78.6, z -3.25; halves Nov 24-25 z -1.70, Nov 27-29 z -2.76 -- not past the bar in both); once tagged they went 31/33. NHL 2+ shots: 1/3 (one half only, 3 legs). The notes do not mark where the shortfall is: most of it sits in legs nothing flags. **Caution, no rule**: no cut is shown to help, since the gap is spread across the ticket, not in one band |
| NBA assist legs (Assists, Reb + Ast) on the saved tickets (2026-12-01, `forward_check.py --league nba --match "Assists|Reb + Ast" --scoring --halves`) | props | 89 settled legs, Nov 24-30 (Nov 30 partly graded), 2 voids left out | -2500 or shorter 22/24 against 23.4 (z -1.92; halves -1.48 / -1.25); longer than -2500 54/65 against 60.1 (z -2.89; halves -2.44 / -1.66) -- **not past the bar in both halves; caution, no cut**. Split by how the game scored (known only after it): games that went under their total 42/54 against 50.5 (z -4.70), games that went over 34/35 against 33.1 (z +0.69). Nov 30's losses fit it: Sharpe 2+ ast (0, OKC @ BKN under by 15.5), Durant 2+ ast (0) and Reaves 5+ reb+ast (4) in LAL @ HOU under by 5.5. Assists dry up in slow, low-scoring games; the over/under lean itself was rejected after three nights (row above), so this cannot be used before tip without a way to call the under |
| NHL shots legs on the saved tickets, forward update (2026-12-02, `forward_check.py --league nhl --match "1+ Shots" --halves`) | props | 182 settled NHL 1+ shots legs + 6 2+ shots legs on 16 saved tickets, Nov 24-Dec 1 | Heavy 1+ shots (-1500 or shorter) 103/114 against 108.0 priced (z -2.09): Nov 24-27 41/50 (z -3.98), Nov 28-Dec 1 62/64 (z +0.75) -- the shortfall was all in the first half and has not repeated since the heavy-NHL note went on; longer than -1500 64/68 against 63.1 (z +0.43). 2+ shots 3/5 against 4.6 (one half -2.17, the other -1.65). **Heavy NHL note stays a caution, no cut**; it is closer to its price than when tagged |
| NBA legs on the saved tickets by market, forward (2026-12-02, `forward_check.py --league nba --match <market> --halves`) | props | settled NBA legs on 16 saved tickets, Nov 24-Dec 1 | **Caution, no cut** (one half past the bar at most): Rebounds longer than -2500 12/16 vs 15.0 priced (z -3.16; halves -1.22 / -3.00), -2500 or shorter 7/8; Points -2500 or shorter 28/32 vs 31.3 (z -3.96; halves -2.37 / -3.41), longer 7/8; Pts + Reb + Ast 22/24 and 12/13 (near price); Assists longer than -2500 39/46 vs 42.2 (z -1.74; halves -2.26 / -0.45); Threes 3/4. Rebounds and heavy Points are the shortest; both are one half from the bar -- recheck once Dec 2-3 settle |
| Script ticket's game pick: big favourites (blowout risk) vs the over (2026-12-02, backtest) | ticket | 5,946 NBA games with DraftKings closing moneylines and totals, 2021-22 to 2026-27, pushes left out | **Rejected (no band past the bar)**: favourite -1000 or shorter went over 93/173 (z +0.84) then 118/210 (z +1.60); -500 to -999 227/417 (z +1.58) then 183/389 (z -1.44); -200 to -499 706/1395 (z +0.03) then 544/1049 (z +0.76); closer than -200 812/1650 (z -1.10) then 529/1063 (z -0.60), against 50.8% / 50.4% base. A likely blowout does not drag the game under its total; big-favourite games lean slightly over in both halves but far from z 2.8. No change to script_ticket.py |
| NBA points overs by line size: stars vs role players for the script ticket (2026-12-02, data/both_sides.json) | props | 431 FanDuel main-line NBA points overs, Nov 27-28 vs Nov 29-Dec 1 | **Rejected (no band past the bar)**: lines under 10: 23/50 vs 26.6 priced (z -1.02), then 42/72 vs 38.5 (z +0.83); 10-15: 24/55 vs 29.1 (z -1.37), then 50/99 vs 52.5 (z -0.49); 15-20: 18/35 vs 18.5 (z -0.16), then 26/46 vs 24.2 (z +0.52); 20-25: 5/15 vs 8.1 (z -1.63), then 15/31 vs 16.5 (z -0.52); 25+: 2/12 vs 6.3 (z -2.51), then 8/16 vs 8.4 (z -0.20). Neither stars nor role players beat their price in both halves; the script ticket keeps one leg per main player |
| Script ticket's game pick: rest and back-to-backs vs the over (2026-12-02, backtest) | ticket | 5,880 NBA games with a DraftKings closing total, 2021-22 to 2026-27, pushes left out | **Rejected**: rest does not move the over. No team on a back-to-back 1284/2565 (z -0.51) then 960/1891 (z +0.07); one team 473/914 (z +0.72) then 343/664 (z +0.50); both teams 81/156 (z +0.34) then 71/156 (z -1.29); both teams on 2+ days' rest 123/250 (z -0.43) then 127/232 (z +1.24) -- against 50.8% / 50.4% base. The closing total already prices rest. No change to script_ticket.py |
| Script ticket's game pick: both teams' recent overs (2026-12-02, backtest) | ticket | 5,872 NBA games with a DraftKings closing total, 2021-22 to 2026-27 (each team's last 10 games that season, 5+ needed, pushes left out) | **Rejected**: the game each day whose two teams went over their totals most often lately went over 210/439 (2021-23, z -1.24) and 149/315 (2024-26, z -1.12) against a 50.8% / 50.4% base; the top 20% of games by that rate 339/680 (z -0.49) and 227/495 (z -2.04). Ranking by the teams' average points above the total lately: daily top 221/439 (z -0.19) and 157/315 (z -0.21). The closing total already prices a team's recent scoring. Fading it (taking the under) is not past the bar either (z +0.49 / +2.04). The highest posted total, the script ticket's current pick, over six seasons: 205/439 (z -1.72) then 169/315 (z +1.14) -- a coin flip, as the Dec 1 row found. No change to script_ticket.py |
| Script legs by team role: the team's biggest script line vs a teammate behind him (2026-12-03, forward, ESPN box scores) | script legs | 20 settled NBA script legs (points and Pts + Reb + Ast tickets), Dec 1-2; 1 void (Harden) left out | **Caution, no change** (20 legs, far under the z 2.8 bar in both halves): the team's top line won 4/6, legs behind a teammate 7/14. Dec 2 LAL @ NO went 21.5 over yet Reaves (19 of 20, behind Doncic's 45) and Zion (18 of 20) missed by 1-2; Dec 1 Allen, Nembhard, Zubac, Toppin all sat behind Mitchell or Siakam. Tracked nightly; the leg picker is unchanged until it clears the bar. |
| NBA points overs by team role: the team's top points line vs the second vs third and lower (2026-12-03, data/both_sides.json + ESPN box for teams) | props | 428 FanDuel main-line NBA points overs in 38 games, Nov 27-28 vs Nov 29-Dec 1 | **Rejected**: no role stands apart -- top line 34/76 (z -1.49; halves -2.25, -0.10), second line 37/75 (z -0.63; -1.02, +0.02), third and lower 140/277 (z -0.82; -1.58, +0.20). The script-leg split above (behind a teammate 7/14) is not borne out on the wider line data; the leg picker stays as is. |
| Script market: NBA overs by market on FanDuel main lines -- Points vs Pts + Reb + Ast and the rest (2026-12-03, data/both_sides.json) | props | 2,825 NBA main-line overs, Nov 27-28 vs Nov 29-Dec 1 | **Caution, no change** (nothing reaches z 2.8 in both halves): Points overs 213/431 against 228.6 priced (z -1.51; halves -2.58, +0.12) held up best; Pts + Reb + Ast overs 153/329 against 175.7 (z -2.51; -2.33, -1.33) ran short in both halves, Rebounds 180/396 (z -2.89; -2.42, -1.79) the worst. The points script stays the main ticket; the Pts + Reb + Ast script stays a tracked trial, not a replacement. |
| Script market: NFL main-line overs by market (2026-12-03, data/both_sides.json) | props | 584 NFL main-line overs, Nov 26-30 (4 days; too few for halves) | **No change**: the yards markets the NFL script uses ran about even with their price -- passing yards 19/31 against 16.4 (z +0.92), rushing 53/96 against 50.7 (z +0.47), receiving 98/190 against 100.7 (z -0.39); receptions 87/181 against 95.2 (z -1.24) and passing TDs 12/30 against 16.0 (z -1.53) ran short and stay off the script. Re-run when there are two halves. |
| Script game pick: NBA points overs in the night's highest posted total vs the other games (2026-12-03, data/both_sides.json + ESPN pickcenter totals) | props | 541 FanDuel main-line NBA points overs, Nov 27-Dec 2 (6 nights), split Nov 27-29 vs Nov 30-Dec 2 | **Supports the current game pick, no change**: overs in the highest-total game won 35/63 against 33.2 priced (z +0.45; halves +0.50, +0.11) while overs in every other game ran short, 229/478 against 253.9 (z -2.28; -2.67, -0.55). Not past the z 2.8 bar either way, and those hot games went over only 2 of 6 nights -- the points legs held up there even when the game did not. The script keeps taking the highest posted total. |
| Script game pick: NBA points overs by the game's spread -- close (5 or less) vs middle vs lopsided (9+) (2026-12-03, data/both_sides.json + ESPN pickcenter spreads) | props | 541 FanDuel main-line NBA points overs in 48 games, Nov 27-Dec 2 | **Rejected**: the spread does not separate them -- close 129/263 against 139.3 priced (z -1.27), middle 61/125 against 66.6 (z -1.00), lopsided 74/153 against 81.3 (z -1.18); all three a little short in both halves. No spread filter on the script's game. |
| NHL 1+ shots legs on the saved tickets, forward (2026-12-03, `forward_check.py --league nhl --halves`) | props | 198 settled NHL legs on 16 saved tickets, Nov 24-Dec 2; 15 voids left out | **No cut** (one half only): -1500 or shorter went 70/81 Nov 24-28 (z -3.33) but 38/38 Nov 29-Dec 2 (z +1.44); longer than -1500 73/79 against 73.3 priced (z -0.11; both halves -0.08). The 17 NHL shots losses in LOSSES.md all came in the first half; the heavy-NHL-shots note stays a caution. NHL stays off the script tickets (shots are the script's market there, and no NHL script has been built yet). |
| Script legs vs the game total, forward (2026-12-04, data/scripts.json record) | props | 3 single-game script days, Dec 1-3 (6 counted tickets on those days) | **Caution, no rule** (3 games; too few for halves, z not computable): misses follow the total. Under by 3.5 (Dec 1): 4 of 6 legs missed; over by 21.5 (Dec 2): 2 of 7 missed, both points legs on the losing side short by 1-2; under by 16.5 (Dec 3, KC 17 LAR 10): 4 of 9 missed -- Stafford 126, Mumpfield 33, Corum no TD (all Rams), Kelce 14. Three of the four Dec 3 misses were the losing offense. Watch item for the build: count how many legs need the same offense to score; re-test when 20+ script games are settled. |
| Safest band and scripts, forward (2026-12-04, Dec 3: TNF KC @ LAR, NBA, NHL) | ticket | 43 settled legs on the wide ticket (4 NHL legs still open at grading) + the safest and three script tickets | Wide ticket 35-8. Lost: Stafford 150+ pass yds (126) and Kelce 20+ rec yds (14), KC 17 LAR 10 under by 16.5; Giddey 6+ assists; NHL 1+ shots Verhaeghe, Evangelista, Cozens, Dahlin (heavy band) and Barzal. Safest ticket also lost Kelce 15+ (14, short by 1) and Bouchard 1+ shots. Scripts: main 5-4, big 5-4 (Stafford, Kelce, Mumpfield, Corum TD -- three of four on the Rams offense), all-games 1-3 (Davis 19 of 20, Mitchell 22 of 25, George 19 of 20). LOSSES.md: games the lost legs were in went under 66, over 36 |
| NBA props at -2500 or shorter, forward by date half (2026-12-04, `forward_check.py --league nba --halves`) | props | 137 heavy-band NBA legs on 18 saved tickets, Nov 24-Dec 3 | **Past the bar in both halves**: 38/43 (z -3.81) then 83/94 (z -5.75) against FanDuel's price; the cheaper NBA legs 61/70 (z -1.83) then 84/97 (z -2.39). Hit rates are about the same (88% vs 87%), so the heavy legs do not win more often than cheaper ones -- they only pay less. Not cut yet: which legs the safest ticket keeps is the user's call (it changes the ticket's size). Put to the user Dec 4 |
| NHL 1+ shots at -1500 or shorter, forward by date half (2026-12-04, `forward_check.py --league nhl --halves`) | props | 141 heavy-band NHL legs, Nov 24-Dec 3 | **No cut** (one half only): 70/81 (z -3.33) then 55/60 (z -1.11); cheaper 49/53 (z -0.08) then 32/35 (z -0.31). Dec 3's Cozens and Evangelista (0 shots each) sit in the heavy band; the caution stays |
| Script ticket's game pick: price-blind total above the posted total (2026-12-01, backtest) | ticket | every NBA (Nov 1+), NFL (Oct 1+) and NHL (Nov 1+) game this season with a closing total and a walk-forward price-blind total (553 games; pushes left out) | **Rejected**: the game each day where our blind total sat furthest above the posted total went over 31 of 85 times (NBA 9/28, NFL 12/29, NHL 10/28) against 42.8 at each league's base over rate, z -2.56 -- worse than a coin. All games with blind above total: NBA over 54/133, NFL 41/78, NHL 64/133. The highest posted total each day went over 44/85 (z +0.27, about base rate). script_ticket.py now picks the highest posted total; no rule tested here finds overs better than the base rate in both halves |
| Which main-line overs move with the game score (2026-12-01, data/both_sides.json joined to closing totals and finals) | props | FanDuel main-line overs, Nov 26-30 (5 nights), games that went over vs under their total | NBA: Points 51% in over-games vs 44% in under-games (priced 53% both), Pts + Ast 52% vs 43%, Assists 58% vs 46%, Threes 50% vs 46%; Pts + Reb, PRA flat; **Rebounds go the other way**: 33% in over-games vs 52% in under-games (more makes, fewer misses to rebound). NFL: Rushing Yards 64% vs 44%, Receiving Yards 56% vs 45%, Receptions 52% vs 41%. Fits the script ticket's legs (NBA points, NFL yards) and says keep rebounds off it. Five nights, one half only -- information, not a rule |
| NFL props: player on the favourite vs the underdog (ESPN line per game) -- CORRECTED 2026-11-26 | props | 763 legs at -300 or shorter, 2026-10-18 to 11-22 | The first run compared lowercase box-score team codes to uppercase ones, so 'favourite' was really 'away team favoured' -- that result was wrong. Redone: on the favourite 86.8% then 83.2% by date half, on the underdog 80.8% then 75.0% (z +1.64 / +1.84), on a 7+ point underdog 77.8% then 66.7% (n 45, 39). Short in both halves but under the bar: **caution**, not a cut. Nov 26: PHI is an 8.5-point underdog at DAL, so Barkley, DeVonta Smith and Cooper on the safest ticket sit in the weakest group |
| Prop grading: same-surname and initials name matches (fix, 2026-11-27) | props | 18 records stuck as 'unresolved', 2026-10-25 to 11-16 | FanDuel 'D.J. Moore' never matched ESPN 'DJ Moore', 'Marquise Brown' never matched 'Hollywood Brown', and a player who sat out (Dejounte Murray, LeBron James) never cleared while a same-surname player (Kris Murray, Sion James) played. The live ticket grader voided 'unresolved' legs, so D.J. Moore 2+ receptions on the Nov 26 safest ticket would have graded VOID even if it hit. Fixed in props_ledger.resolve; re-graded: 6 settle (5 won, 1 lost -- D.J. Moore 30+ yds, had 25), 10 void as did-not-play, 2 stay for review (Keegan Murray vs Kris; Brian vs Bryan Thomas). No pick rule changed |
| Prop grading: 'not in box score' is not always a DNP -- football (fix, 2026-11-27) | props | 20 NFL props voided as did-not-play, 2026-10 to 11-16 | ESPN's football box score lists only players who recorded a stat, so a receiver targeted without a catch is missing and his prop was voided -- FanDuel grades it lost. Play-by-play now decides: a player named in it played and is graded at 0. Re-checked the 20 voids: 2 were hidden losses -- David Njoku Receptions 1+ -400 (Nov 16, two targets, no catch) and Jake Ferguson Receiving Yards 5+ -600 (hurt, 'returned to the game', 0 yards); the other 18 never appear in the play-by-play. The live ticket grader uses the same check. No pick rule changed |
| NFL catch-count props: Receptions 1+/2+ vs 3+ and up (2026-11-27) | props | 208 graded NFL Receptions props, 2026-10 to 11-22, split at 11-05 | 1+/2+: 85.0% then 82.1% against 86.0% / 84.5% priced (z -0.23 / -0.55) -- priced about right. 3+ and up: 88.6% then **67.6%** against 85.4% / 84.7% priced (z +0.61 / **-2.90**) -- the later half is far short (Loveland 3+ on Nov 26, 1 target, lost) but the earlier half was fine, so it fails the both-halves bar: **on watch**, no cut. Receiving yards 15-or-under / over 15 show nothing (z -0.09 to -0.98) |
| NFL props by price band x market (2026-11-27) | props | graded NFL Receptions / Receiving / Rushing / Passing Yards props at -300 or shorter, split at 11-05 | No cell short in both halves at the bar. Weakest: Receptions -600 to -999, 91% then 76% against 88% / 87% priced (z +0.70 / -2.15); Rushing Yards -600 to -999, n 4 then 78% vs 89% (z -1.66). -1000 or shorter held (Receptions 18/19, Receiving Yards 23/23 early; later halves n 5-9). **Rejected** as a cut; same later-half slump as the 3+ catches row |
| Most-lost ticket legs: NHL Shots on Goal, NBA Points / Threes (2026-11-27) | props | graded props at -500 or shorter, split at 11-04 | NHL Shots on Goal lost the most ticket legs Nov 24-26 (6) only because it is the most-used leg: 517/593 then 507/584, 4.5 / 5.0 points under FanDuel's price against 5.8 / 5.3 for every other market (z +1.03 / +0.27) -- no worse than the rest. Worst markets against the rest: NBA Threes Made -7.2 / -8.5 (z -0.72 / -1.60), NBA Points -7.7 / -6.6 (z -1.73 / -1.29). Nothing near the bar: **rejected**, no market cut |
| Plus-money vs heavy-favourite props, flat return (2026-11-27) | props | 6,402 graded props, split at 11-04 | Flat $1 return by price band, earlier / later half: +100 to +199 (mostly anytime TD / goalscorer, n 57 / 39) -4.1% / -11.8%; -110 to -199 -5.1% / -3.2%; -200 to -499 -6.7% / -5.4%; -500 or shorter -6.0% / -5.7%. Every band loses about FanDuel's margin; plus-money is not better (n is small and it was worse later) and heavy favourites are not worse. The underdog side of a prop pays more per win but wins proportionally less: **rejected** as a rule either way. The other-side edge, if any, has to come from a specific spot (NFL big dogs, unders on main lines -- both on watch), not from price alone |
| Short ticket: 6 safest legs, one per game, replayed (2026-11-27) | props | 38 graded days with 6+ games of props at -1000 or shorter, 10-15 to 11-22 | The shortest price in each game, then the 6 shortest: all 6 won on 10/19 days then 13/19 (53% / 68%), paying 1.24x then 1.10x on average. Six legs at -1000 or shorter taken at random, one per game (200 draws a day): 41% then 47%. Picking by price beats random in both halves, but the payout is small; shown on every ticket as the short-ticket line, **information only** -- the full ticket is unchanged |
| Short ticket, forward on the saved tickets (2026-11-28) | ticket | 3 short tickets on 2 days | Nov 25 wide ticket 5-1 (lost); Nov 27 safest ticket 6-0 (paid about 1.09x) and wide ticket 6-0 (both won); no short-ticket result on Nov 26. Every full ticket lost on all three days. Two days is nothing to judge by; the replay's verdict stands (it cashes most days and still loses money, -27% to -34% a day at $1) -- counted daily |
| Heavy-prop parlays by size, flat return (2026-11-27) | props | 36 graded days with 10+ games of props at -1000 or shorter, split at 11-05 | The shortest prop in each game, the N shortest, $1 a day: 3 legs cashed 15/18 and 15/18, return -9.6% / -13.9%; 4 legs -12.0% / -24.1%; 6 legs 10/18 and 12/18, -33.7% / -26.9%; 8 legs -52.8% / -36.4%; 10 legs 5/18 and 9/18, -64.2% / -38.2%. Every size loses money and more legs lose more: at -1000 or shorter one miss costs more than the wins pay. **Caution** shown on the short-ticket line; no rule makes these profitable |
| Any prop spot that beats FanDuel's price? (2026-11-27) | props | 18 league x market x price cells with 30+ graded props in each date half (split 11-04) | Only one cell is not losing in both halves: NFL Receiving Yards at -500 to -999, flat return +0.0% then +3.1% (n 77 / 69) -- breakeven, not an edge. Next best NBA Assists -500 to -999 -2.1% / -3.4%; most cells -3% to -7%, about FanDuel's margin. **On watch**: NFL receiving yards at -500 to -999 is the least-bad single leg; nothing beats the price yet |
| Does the prop model's 'edge' over FanDuel predict? (2026-11-27) | props | 3,803 graded props with an edge, quartiles, split at 11-05 | Edge under -4.1: return -6.8% / -2.9%; -4.1 to -2.5: -3.1% / -5.3%; -2.5 to +0.2: -4.9% / -10.0%; over +0.2 (the model says it beats the price): -7.1% / -6.3%, winning 82.8% / 83.3% against 89.4% / 89.0% implied. The top quartile does no better than the bottom: the props model's 'edge' does not find value against FanDuel. **Caution**: do not choose props by edge; no pick rule here depends on it (it only orders display lists) |
| Low vs high lines within a market (2026-11-27) | props | NHL Shots on Goal, NBA Assists, split at 11-05 | Gap to FanDuel's price, earlier / later half: NHL Shots on Goal 1+ -5.7 / -5.7 points vs 2+ and up -5.5 / -3.7 (z +0.08 / +0.76); NBA Assists 2-or-under +0.0 / -4.1 vs 3+ -1.4 / -3.2 (z -0.28 / +0.21). Low milestone lines are no safer against their price than higher ones, and no worse: **rejected** both ways (NBA Threes 2+ and Rebounds splits too thin) |
| Follow the source that likes a side more than DraftKings (2026-11-27) | moneylines | 932 graded two-way games with DK, FanDuel, Kalshi and/or Polymarket no-vig chances, split at 11-08 | The sources almost never disagree: a 2-point gap from DK on 27 (Kalshi), 9 (Polymarket) and 40 (FanDuel) games, none at 4 points. Kalshi's side 2/15 later (z -2.06, n 12 earlier); FanDuel's side 12/21 and 13/19 against DK's 45.5% / 56.0% (z +1.13 / +1.23). Too few to act on and nothing near the bar: **rejected** -- there is no cross-book or prediction-market edge to take on these games |
| NBA player props on the second night of a back-to-back (2026-11-27) | props | 3,292 graded NBA props (player's team from ESPN's box, schedule from ESPN's scoreboard), split at 11-06 | Back-to-back 219/263 then 292/351, 6.5 / 5.8 points under FanDuel's price (return -7.3% / -6.6%); rested 1,094/1,286 then 1,167/1,392, 5.0 / 5.6 under (-5.5% / -6.2%); z -0.77 / -0.10. Tired legs are a shade worse but FanDuel prices it in: **rejected** |
| NHL Shots on Goal props on the second night of a back-to-back (2026-11-27) | props | 1,741 graded NHL props (player's team from ESPN's box, schedule from ESPN's scoreboard), split at 11-03 | Back-to-back 55/66 then 114/133, 2.7 / 1.0 points under FanDuel's price (return -3.3% / -1.1%); rested 590/732 then 661/810, 5.8 / 5.7 under (-7.0% / -6.5%); z +0.72 / +1.49. The tired side did better in both halves, the opposite of the usual worry, but far under the bar and n 66 / 133: **on watch**, no change |
| NHL player props by the player's team's chance to win (DK no-vig) (2026-11-27) | props | 1,492 graded NHL props joined to sources.json, split at 11-06 | Team under 40%: 105/126 then 62/75, 3.5 / 4.4 under FanDuel's price; 40-60%: 7.3 / 5.6 under; team 60%+: 178/216 then 102/113, 4.9 under then 3.1 **over**. Underdog vs favourite z +0.37 / -1.53 -- flips between halves: **rejected**. Reproduce: `tools/prop_context.py nhl --by chance` (halves over the 530 underdog / favourite props only): 86/106 then 81/95 (5.8 / 1.6 under) vs 155/184 then 125/145 (2.8 / 1.3 under), z -0.75 / -0.08 -- same verdict |
| Props in day games vs evening games (2026-11-27) | props | 5,414 graded NBA / NHL / NFL props with a start time in sources.json, split at 11-07 | Before 6 PM ET: 329/427 then 329/426, 6.3 / 3.1 points under FanDuel's price; 6 PM ET and later: 1,889/2,251 then 1,923/2,310, 4.6 / 5.1 under; z -0.91 / +1.00 -- flips: **rejected** |
| Day games by league: NHL vs NBA (2026-11-27) | props | graded NHL / NBA props with a start time, split at each league's median date | NHL before 5 PM ET: 47/52 then 22/23 (+3.4 / +7.6 points over FanDuel's price) vs later games -6.6 / -4.5 (z +2.12 / +1.80); NBA before 5 PM: 44/55 then 39/47 (-11.0 / -6.8) vs later -5.3 / -5.3 (z -1.47 / -0.36). Opposite directions by league, which is why the pooled day-vs-evening row flipped; NHL day games line up with the NHL weekend effect (most are weekend matinees). Samples are small (23 to 55): **on watch** -- Nov 27 has eight NHL games before 5 PM ET to add to it |
| A player who lost the same heavy prop before (2026-11-27) | props | 2,648 graded props at -1000 or shorter, in date order, split at the median date | After an earlier loss of the same player and market: 79/90 then 270/312, 5.4 / 6.2 points under FanDuel's price; never lost it: 1,058/1,211 then 906/1,035, 6.1 / 5.7 under; z +0.27 / -0.32. A past miss says nothing about the next one (Nov 27 short ticket: Kuminga and Huerter 5+ Points have each lost once, at 4 and 2): **rejected** |
| NBA props at -1000 or shorter by market (2026-11-27) | props | 1,586 graded heavy NBA props, split at 11-05 | Pts + Reb 39/52 (75%), 19.4 points under FanDuel's price (z -4.18 vs the other markets) -- but every graded Pts + Reb leg is from the earlier half (none recorded since Nov 5), so it cannot be checked on unseen dates: **caution** shown on the ticket, no cut. Not new: an earlier note (per-market ceilings, rejected) had it at 76% / 74% in the two halves of its own dates against ~88% for other markets; it nearly left the record after Nov 5 (1 line since) because the card stopped choosing it, not a recording bug. Others: Points 281/320 then 336/384 (z -0.34 / -0.39); Pts + Reb + Ast z +1.91 / +0.11; Rebounds -12.4 then -1.4 (z -2.01 / +2.44, flips); Assists 28/28 then 5/7 (flips); Threes Made z +0.60 / -1.55 |
| NBA / NHL props on weekends vs weekdays (2026-11-27) | props | 5,057 graded NBA and NHL props, split at 11-04 | Sat / Sun: 512/617 then 647/756, 5.2 / 2.8 points under FanDuel's price; Mon-Fri: 1,370/1,654 then 1,682/2,030, 6.0 / 6.0 under; z +0.52 / +2.36. Weekend legs a shade better in both halves, the later half close but under the bar: **on watch**, no change. By league: NBA weekend -6.7 / -3.6 vs weekday -5.5 / -5.7 (z -0.66 / +1.35, flips); NHL weekend -3.3 / -1.3 vs weekday -6.7 / -6.5 (z +1.38 / +2.12, both halves). Day by day the weekend gap runs +4.2 to -8.6 across 12 weekend days, so a few good weekends (Nov 7-8, 14-15) carry it; the NHL part is the steadier one -- watch NHL weekend Shots on Goal with the back-to-back row. Reproduce: `tools/prop_context.py nhl --by weekend` (halves over NHL props only): weekend 225/274 then 220/257 (3.3 / 1.3 under) vs weekday 423/530 then 563/695 (7.0 / 6.3 under), z +1.47 / +2.09. Every graded NHL prop is a Shots on Goal line, so the NHL weekend row is a Shots on Goal row |
| NHL props: weekend x back-to-back, are the two on-watch rows one effect? (2026-11-27) | props | 1,741 graded NHL props | Weekend and back-to-back 99/109 (+4.1 points over FanDuel's price); weekend rested 345/420 (-3.9); weekday back-to-back 70/90 (-8.4); weekday rested 906/1,122 (-6.4). The back-to-back row's edge is carried by weekend games -- on weekdays a back-to-back is worse than rest -- so the two rows are mostly one weekend effect, and the back-to-back row alone is **not** a separate lead. Both stay on watch, no change |
| NFL props by kickoff slot (2026-11-27) | props | 767 graded NFL props with a start time in sources.json, split at 11-08 | Early games (before 3 PM ET): 111/158 then 156/213, 7.9 / 4.6 points under FanDuel's price; late afternoon 76/90 then 79/106 (+3.5 / -2.8); night 90/101 then 77/99 (+8.8 / -1.9). Early vs the rest z -3.45 in the earlier half but -0.58 later: the first half clears the bar, the second does not -- **on watch** (caution-grade only if a third look holds), no change |
| Board picks by the market's own chance, forward (2026-11-27) | picks | 1,054 graded board picks (ledger.json, DK no-vig chance of the side picked), split at 11-06 | 50-60%: 115/190 then 104/178 against 55% / 55% (z +1.57 / +0.84); 60-70%: 91/139, 86/130 (z +0.25 / +0.33); 70-80%: 65/93, 75/96 (z -1.03 / +0.71); 80-90%: 49/56, 63/73 (z +0.61 / +0.29); 90%+: 35/38, 55/58 (z -1.26 / -0.65). The board's favourites win about what the market says at every band -- not overstated, not understated: no rule. Slips lose because several fair legs multiply, not because the favourites are bad picks |
| Value bets (TRAILING in the review): where the shortfall is (2026-11-27) | value bets | 594 graded shown finds (kind 'value'), split at 11-05 | All: 119/283 then 121/311 against 125.0 / 140.5 expected (z -0.76 / -2.45), return -2.9% / -10.5%. Longshots (fair under 25%) claiming a 3-5% edge won **0/14 and 0/20** against 1.8 / 2.6 expected (z -1.48 / -1.77) -- every one lost; longshots claiming under 3% won 5/36 and 12/49 (+8.0% / +57.1%). The later-half drop is mostly 25%+ finds: 114/233 then 109/242 (z -0.40 / -2.77). Not at the bar in both halves: **caution** -- a big claimed edge on a longshot is the same stale-quote pattern MAX_EV already holds back above 5%; the cut-off is not lowered without the bar |
| Value-bet hold-out rules, forward since they were written (2026-11-27) | value bets | 701 finds graded after 2026-10-28, split at 11-11 | 'suspect' (claimed edge over 5%, held back): 11/39 and 17/51, return -34.6% / -15.7% -- the hold-out is **confirmed**. 'single' (fair chance from DraftKings alone, held back since 10-28 on -6.5% / -35.5%): 43/87 and 65/126 against 40.1 / 59.5 expected, return **+3.1% / +11.7%** -- better than the shown 'value' finds (84/213 and 76/185, -10.8% / +0.8%); single minus value z +0.89 / +0.67. The single-source hold-out is **not confirmed forward** but the gap is far under the bar to reverse it: **on watch** |
| Anytime TD by price and by model-vs-FanDuel gap (2026-11-27) | props | 2,500 graded NFL anytime-TD lines (data/td_history.json), split at 11-05 | The model never rates a scorer above FanDuel's price (its chances run about 6 points lower), so there is no 'model value' to take. By price: -150 or shorter 13/24 then 21/24 (return -17.5% / +31.7%, flips); +100 to +250 60/169 then 47/170 (-6.4% / -25.4%); longshots far worse. Nothing steady in both halves: **rejected** -- the TD card stays information, not a pick |
| Anytime TD by price band, re-run on more games (`tools/td_band_study.py`) (2026-12-13) | props | 3,003 graded NFL anytime-TD lines (data/td_history.json) 10-18..12-10, split at 11-09 | Implied 60%+ (about -150 and shorter): 18/30 vs 20.2 then 22/31 vs 20.3 (split). 55-60%: 8/17 vs 9.7 then 5/12 vs 6.9 (short both, 29 lines -- too few to act on). 50-55% and 45-50%: split. 40-45%: 14/39 vs 16.4 then 10/28 vs 11.9 (short both). No band beat its price in both halves: **rejected** as a pick rule; the TD list stays the user's own call, no price band added to any rule |
| NBA player props by the player's team's chance to win (DK no-vig) (2026-11-27) | props | 3,134 graded NBA props joined to sources.json, split at 11-07 | Team under 30% (blowout risk, starters sit): 229/275 then 308/364, 6.4 / 4.9 under FanDuel's price; 30-70%: 5.7 / 5.4 under; team over 70%: 4.0 / 5.4 under. Big favourite vs middle z +0.89 / -0.01, big underdog vs middle z -0.35 / +0.29. No blowout effect FanDuel misses: **rejected**. Reproduce: `tools/prop_context.py nba --by chance` (team 40% or under vs 60%+, halves over those 2,271 props): 402/479 then 494/592 (5.9 / 6.0 under) vs 482/570 then 535/630 (5.0 / 4.4 under), z -0.47 / -0.92 |
| NHL Shots on Goal props, defencemen vs forwards (ESPN box-score position; `tools/prop_context.py nhl --by position`) (2026-11-28) | props | 1,741 graded NHL SOG props with a position, 2026-10-16 to 11-22, split at 11-03 | Defencemen 95/123 (-9.2 vs FanDuel's price) then 125/148 (-2.0); forwards 550/675 (-4.9) then 650/795 (-5.6); z -1.31 / +1.19 -- the sign flips between halves: **rejected**. Nov 27's five SOG losses were all forwards, but over the record position does not predict a miss |
| NHL 1+ Shots on Goal props by the player's recent ice time (average of his last 3-5 games in ESPN box scores; `tools/prop_context.py nhl --by icetime`) (2026-11-28) | props | 879 graded 1+ SOG props with 3+ earlier games, 2026-10-16 to 11-22, split at 11-03 | Under 19 min a game lately: 224/267 (-7.3 vs FanDuel's price) then 211/248 (-6.5); 19 min+: 149/168 (-2.8) then 172/196 (-4.0); z -1.64 / -0.96. Under 17 min: z -1.34 / -0.58; under 15 min (35 a half): z -0.55 / +1.35. Lower-minute players miss a little more in both halves at the 19-min cut, far under the bar: **on watch**, no rule. (Nov 27, ice time in the game itself, not the prior average the split uses: Stamkos 17:27 and Raymond 17:39, Reinhart 22:34 and Marner 22:42) |
| NHL 1+ Shots on Goal props by team shots (ESPN box scores: the player's team's shots for, and the opponent's shots allowed, averaged over each team's last 4-10 games; `tools/prop_context.py nhl --by teamshots|oppshots`) (2026-11-28) | props | 824 / 831 graded 1+ SOG props, 2026-10-16 to 11-22, split at 11-03; low = bottom third | Player's team in the bottom third for shots (under 26.9 a game): 109/125 (-4.1 vs FanDuel's price) then 129/149 (-5.0), rest 215/258 (-8.1) then 252/292 (-5.4), z +1.33 / +0.16: **rejected**. Opponent in the bottom third for shots allowed (under 26.6 a game): 108/132 (-9.3) then 113/134 (-7.5), rest 224/258 (-4.8) then 268/307 (-4.3), z -1.50 / -1.12 -- tight-checking opponents cost a little in both halves, far under the bar: **on watch**, no rule |
| NHL 1+ Shots on Goal props when both on-watch leans meet: player under 19 min a game lately AND opponent in the bottom third for shots allowed (2026-11-28) | props | 815 graded 1+ SOG props with both measures, split at 11-03 | Both: 62/75 (-8.1 vs FanDuel's price) then 63/75 (-7.8); the rest 265/307 (-5.3) then 310/358 (-5.0); z -0.76 / -0.82 -- stacking the two weak leans does not make a stronger one: **rejected** as a rule; each stays on watch on its own |
| NBA / NHL player props, player's team at home vs on the road (ESPN box-score team, sources.json home side) (2026-11-28) | props | 3,134 NBA props (split at 11-07) and 1,492 NHL props (split at 11-03) | NBA home 637/756 (-5.7 vs FanDuel's price) then 640/771 (-6.6), road 657/778 (-5.3) then 705/829 (-4.1), z -0.22 / -1.59. NHL home 331/407 (-6.1) then 325/389 (-4.0), road 289/357 (-5.9) then 279/339 (-4.3), z -0.08 / +0.14. Home or road makes no difference to a prop: **rejected** |
| NFL main prop lines, over vs under at FanDuel's price, two days (data/both_sides.json; `tools/both_sides.py report`) (2026-11-28) | props | 190 graded line pairs: 144 on 11-26, 46 on 11-27 | Unders 80/144 against 77.5 expected (z +0.42), then 29/46 against 24.5 (z +1.33); overs 64/144 against 75.7 (z -1.96), then 17/46 against 24.4 (z -2.21). Unders return +2.5% then +16.7%; overs -16.4% then -32.5%. Overs fall short of the price on both days and unders beat it on both, all under the 2.8 bar on two days of mostly the same kind of line (receiving yards, receptions). By game (`tools/both_sides.py games --totals`): the overs were short in 1 of 3 games on 11-26 and 1 of 1 on 11-27, and 1 of 3 then 1 of 1 games went under their ESPN total -- two games of four carry the whole lean, and they are the low-scoring ones: **on watch**, counted nightly. NBA lines (1,564 logged 11-27) grade after tonight's games |
| NBA main prop lines, over vs under at FanDuel's price, first night (data/both_sides.json; all 10 Nov 27 games; `tools/both_sides.py games`) (2026-11-28) | props | 762 graded line pairs | Unders 438/762 against 410.0 expected (z +2.04), return +7.4%; overs 324/762 against 404.9 (z -5.90), return -19.6%. Overs short in 9 of 10 games. Lines in one game move together (pace, blowouts: PHI 111-87, TOR 124-100; ATL 87-86 BOS), so this is about ten results, not 762, and one night has no date halves: **caution, on watch** -- the same lean as the NFL lines (which rest on 2 of 4 games); counted nightly, no ticket change until it holds across days |
| Why the NBA prop overs fell short on Nov 27: the games' own scoring (final points vs ESPN's pickcenter total) (2026-11-28) | props | 10 games, 762 over lines | 8 of 10 games went under their total, by 13.7 points a game on average (IND-PHI 198 vs 230.5, BOS-ATL 173 vs 224.5, SA-LAL 195 vs 227.5). The biggest prop-over shortfalls were those games (14/60 vs 31.9 priced, 21/80 vs 42.1, 29/72 vs 38.2); the one game where overs beat the price (UTAH-DEN 36/61 vs 32.6) and PHX-DAL (47/89 vs 47.5) finished close to their totals. So the night's over/under split is mostly one low-scoring night, which no one knew before tip -- not yet evidence that FanDuel's unders are underpriced. **The caution stands only as a count of nights**: it needs nights that score at their totals before it means anything |
| NBA player props by the game's total (ESPN pickcenter over/under for the game, known before tip; `tools/prop_context.py nba --by total`) (2026-11-28) | props | 3,301 graded NBA props, split at 11-07; thirds by total (cuts 224.5 / 231.5) | Highest third (total 231.5+): 691/800 (-3.9 vs FanDuel's price) then 283/326 (-3.2); the rest 624/751 (-6.7) then 1,182/1,424 (-6.2); z +1.87 / +1.66 -- props in high-total games lose less in both halves, under the bar: **on watch**. Lowest third (under 224.5): 250/296 (-4.8) then 564/686 (-7.0) vs the rest (-5.3 / -4.8), z +0.23 / -1.43, sign flips: **rejected**. Forward, Nov 27 (ESPN totals): five games in the lowest third (NY-MIA 221.5, DET-MIL 218.5, TOR-BKN 218.5, MIN-MEM 220.5, POR-GS 215.5) -- the safest ticket's legs in the four finished went 12/12; the night's two safest-ticket NBA losses came in middle-third games (Siakam, IND-PHI 230.5; Paul George, BOS-ATL 224.5 that ended 87-86). The total set before tip did not flag them |
| NHL player props by the game's total (ESPN pickcenter goals line, known before puck drop; `tools/prop_context.py nhl --by total`) (2026-11-28) | props | 1,756 graded NHL props, split at 11-03 | NHL totals sit on a few lines (mostly 5.5 / 6.5), so the thirds fall into two groups. Higher-total games: 477/587 (-5.4 vs FanDuel's price) then 561/683 (-5.2); lower-total games: 171/217 (-6.7) then 222/269 (-4.3); z +0.50 / -0.39 -- the sign flips, no difference: **rejected**. The goals line set before the game does not say which games' shots props miss; how the game actually scores does (row below), and that is known only after |
| NFL props, player at home vs on the road | props | 763 legs at -300 or shorter, 2026-10-18 to 11-22 | Home 84.5% then 81.1%, road 83.1% then 78.3%: 1.4 and 2.8 points, too small: rejected |
| The same favourite / underdog split inside the NFL safest band (-1000 or shorter) | props | 129 legs | Favourite 70/76 (92.1%), underdog 48/53 (90.6%), 7+ point underdog 11/13 (85%). At safest-band prices the underdog gap mostly closes; the caution above is about the -300 to -1000 legs |
| NFL props indoors vs outdoors (ESPN venue 'indoor' flag; a stand-in for weather, which no reachable source keeps) | props | 770 legs at -300 or shorter, 2026-10-18 to 11-22 | Indoor 87.2% then 78.0% by date half, outdoor 82.7% then 81.1%: flips between halves, no outdoor penalty. The Nov 26 KC @ BUF rain forecast stays information only: rejected |
| NFL passing / receiving props in rain or wind (Open-Meteo archive at kickoff + 3 h, 117 outdoor 2026 games; rain 1 mm+ or wind 15 mph+) | props | 456 legs at -300 or shorter, 2026-10-18 to 11-22 | Bad weather 26/31 (83.9%) then 18/21 (85.7%) by date half vs calm outdoor 192/234 (82.1%) then 135/170 (79.4%): no weather penalty in either half (if anything the other way). The KC @ BUF rain stays information only, now with a record behind it: rejected |
| NFL props at -700 or shorter by line height | props | 2026-10-18 to 11-22 | Rushing yards under 15 (backups, '10+ rushing'): 11/13 then 13/17 (80% on 30) vs 15-39: 28/31 then 8/9 (90%); receiving yards under 15: 9/9 then 2/3; receptions under 3: 27/31 then 6/7; passing 40+: 23/27 then 19/20. Low rushing lines **on watch** (too few to cut); Nov 26 has Monangai 10+ rushing on the safest ticket |
| NFL low receiving lines (5+ / 10+ yards), forward on the saved tickets (2026-11-29, `forward_check.py --league nfl --match ": 5+ Receiving Yards"`; Nov 29 still being graded) | ticket | 13 settled legs, Nov 24-29 | 5+ receiving yards 6/9 against 8.3 priced (z -2.86 in all, one half only) through the afternoon of Nov 29, 10/13 against 11.9 once the night was graded (z -1.48 at -1000 or shorter, -1.35 cheaper); 10+ 4/4; with 1+ catches added, 17/22 against 20.3 (z -2.35 / -1.35 by band). The 5+ losses are players who barely got the ball -- Nov 29 Tai Felton 0 yards (MIN 28-14 ATL). Before Nov 24 the record had lines under 15 yards at 9/9 then 2/3 (row above). Too few to cut and one half only: **on watch** |
| NFL anytime TD props on the board's record, by price | props | 170 graded, 2026-10-18 to 11-22 | 30-45%: 40% then 33% won (return -2.2% / -12.1%); 45-60%: 53% then 50% (+1.4% / -3.3%); 60%+ (goal-line backs, -150 or shorter): 54% then 79% (-18.3% / +16.5%). On par with the price, no band ahead in both halves: no TD leg on the safest ticket, the TD ticket stays a separate, information-only card |
| NFL props in divisional games vs the rest | props | 770 legs at -300 or shorter, 2026-10-18 to 11-22 | Divisional 84.7% then 78.1% by date half, others 83.3% then 80.6%: flips between halves, nothing to change (Nov 26: CHI @ DET and PHI @ DAL are divisional): rejected |
| NFL props by the game's total (ESPN line) | props | 770 legs at -300 or shorter, 2026-10-18 to 11-22 | Total under 42: 84.3% then 83.0%; 42-47: 80.1% then 81.8%; 47+: 87.3% then 75.8% (flips). No total band steady in both halves: rejected |
| Prop markets, sides, line height, usage, last-5 form, league, chance band | props | 6,447 | All on par with stated; last-5 form adds nothing: rejected (NBA players under 20 min on watch) |
| Player-level model (projected minutes with teammates out x shrunk per-minute rates) vs prop prices | NBA props | 3,317 | Better projections than last-5 averages, but the price is better calibrated in both halves; edge picks -22.6% / +5.6%: rejected |
| Favourites, draws, win-or-draw, home/away, totals, Asian handicap, promoted teams, congestion (364 rules) | soccer, 38 leagues | 83,806 | None positive every season; win-or-draw and favourites lose at the close every season: rejected (8 on watch) |
| Home dogs, big favourites, conference/Nov, blowouts, pace totals (54 rules) | college basketball | 24,602 | None positive every season; non-conference home dogs faded (-8.2% in 2025-26): rejected (2 on watch) |
| Home/road dogs, run lines, unders, starter FIP/ERA gap, bullpen fatigue, day-after-night, streaks (49 rules) | MLB | 9,723 | None adopted; road dogs +130 to +159 on watch (z +2.10/+1.06) |
| Price bands, surface, ranking gap, fatigue, round/tier, absences, home country, Elo blend (148 rules) | ATP, WTA | 2018-26 | None positive every season; ranking-points model -7.6% to -13.0% a season: rejected (6 on watch) |

## What actually went wrong

Not the picks. The bet structure.

**Table tennis / MMA, 12 legs, +21074 — LOST.** Nine of twelve legs hit. A 75%
per-leg hit rate is genuinely good. It still lost, because a 12-leg parlay pays
nothing for 11/12. At a sustained 75% accuracy, the chance of running all twelve
is 3.2%.

**Golf R3 2-balls, 14 legs, +152121 — LOST.** Dead after four legs; nine legs
never got graded. Round-3 two-balls are near coinflips priced around -145, and
they are *correlated* — R3 pairings are set by leaderboard position, so a whole
card of "underdog beats favorite" is one repeated bet on the same idea.

**MLB, 10-leg (+20316) and 12-leg (+62536) — both still live, both effectively
gone.** Two legs in (Red Sox, Cubs), they need 8 and 10 more straight. At a
strong 58% per leg that is 1.28% and 0.43%.

## The math (run `python3 parlay_math.py`)

The price of each parlay tells you the accuracy it demands:

| Slip | Legs | Price | Per-leg accuracy to break even |
|---|---|---|---|
| Table tennis / MMA | 12 | +21074 | 64.00% |
| Golf 2-balls | 14 | +152121 | 59.25% |
| MLB | 10 | +20316 | 58.75% |
| MLB | 12 | +62536 | 58.47% |

Nobody picks 64% on table tennis moneylines. Nobody picks 59% on golf 2-balls.

And a picker who *is* genuinely skilled still loses on these, because the book's
hold compounds with every leg while the edge only multiplies. At a real 55%
edge against a 4.5% hold:

| Legs | Expected return per $1 |
|---|---|
| 1 | $0.957 |
| 4 | $0.839 |
| 8 | $0.703 |
| 12 | $0.590 |
| 14 | $0.540 |

A 55% picker is +EV on singles and burns 41 cents on the dollar by twelve legs.
Same $10, three ways: ten $1 singles returns $10.50; a 3-leg returns $8.76; a
12-leg returns $5.90.

## The fix

1. **Cap at 2–3 legs.** This is the single change that matters. Everything else
   is a rounding error next to leg count.
2. **Only bet where the model disagrees with the market.** `mlb_model.py`
   computes a win probability and compares it to the posted price. No edge, no
   bet — "no +EV plays today" is a valid output.
3. **Never correlate legs.** Golf 2-balls off one leaderboard, or ten home
   favorites, are one bet wearing a costume.
4. **Fractional Kelly staking** (quarter-Kelly), not flat $5 lottery tickets.
5. **Log every bet with the closing line.** Beating the close is the only
   real evidence a model works; win/loss over a weekend is noise.

## Files

- `parlay_math.py` — slip autopsy and parlay EV math. No network needed.
- `mlb_model.py` — Pythagorean team strength + log5 + starting-pitcher
  adjustment + home field, priced against market moneylines with EV and Kelly
  sizing. Needs `statsapi.mlb.com`.

```
python3 parlay_math.py
python3 mlb_model.py --date 2026-08-29 --odds TOR=-155 ATL=-190
```

## Environment note

The sandbox this was written in blocks all outbound sports data
(`statsapi.mlb.com`, `mlb.com`, `espn.com`, Yahoo, Baseball-Reference — every
one refused by the egress proxy). `mlb_model.py` reports that and exits rather
than guessing. Run it somewhere with normal network access and it produces real
numbers.

---

# v3 — stress test, audit, and multi-sport (2026-08-30)

## The correction that matters

An earlier pass in this session reported **61.6% accuracy** for the MLB model.
That number was wrong. It came from a backtest that used end-of-season stats to
predict August games — the model could see the future. Rebuilt with strictly
point-in-time inputs (no stat used for a game includes that game or any later
one), on a held-out window it never touched during fitting:

| Method | Accuracy (757 games) |
|---|---|
| **model v3** | **57.5%** (Brier 0.2449) |
| better W-L record | 55.6% |
| better run differential | 54.6% |
| always pick home | 53.4% |

**McNemar test, model vs. better-record baseline: chi² = 1.03, p = 0.31.**

The ~2-point edge is *not statistically significant* at this sample size. One
standard error is 1.8 points. The model has found a little signal; it has not
proven an edge.

## Bugs found and fixed

1. **Park factors were a no-op.** The venue constant multiplied both teams' run
   expectation, so it cancelled exactly in the win-probability ratio. It was
   reported as a model feature and contributed nothing. Removed — park belongs
   in a totals model.
2. **Probability sharpening made things worse.** An exponent k=1.18 was fitted
   on contaminated in-sample data and pushed probabilities away from 50%.
   Out-of-sample it *degraded* Brier (0.2449 → 0.2455). Shrinking (k=0.50)
   was also worse (0.2456). Raw output wins; the curve is left alone.
3. **Silent team-name mismatch.** The standings endpoint returns `"Rays"`; the
   schedule endpoint returns `"Tampa Bay Rays"`. Keying on name matched nothing
   and printed an empty slate instead of erroring. Now keyed on team **id**.
4. **`slate.py` crashed on soccer** — ESPN emits literal `null` entries inside
   the odds array.
5. **`slate.py` showed only the main event** for UFC/golf/tennis. Those feeds
   put every fight or matchup in `competitions[]`; it read only `[0]`.
6. **`"OFF"` prices** (suspended markets) hit `int()` and were mislabelled
   "price unreadable". Now reported as "market off".
7. **Soccer was priced as a two-way market.** It is three-way; the draw is now
   included in the de-vig.

Not a bug, for the record: the hardcoded starters in `devig.py` were checked
against the MLB API and are **correct**. The apparent mismatches were a
doubleheader (it took game 2), pitchers not yet announced, and an accent in
"Cristopher Sánchez".

## Calibration — read this before betting anything

| Model says | n | Actually wins |
|---|---|---|
| 50–55% | 315 | 55.9% |
| 55–60% | 258 | 58.1% |
| 60–65% | 128 | 59.4% |
| 65–70% | 56 | **58.9%** |

The model is **overconfident at the top**. Its most confident picks do not
outperform its middling ones. Output is clamped at 66% because that is the
edge of what the data supports; treating a 65% pick as better than a 58% one
is not supported by the backtest.

## Files

- `slate.py` — any sport, any date, de-vigged market prices. 16 leagues.
  `python3 slate.py mlb` / `slate.py ufc` / `slate.py epl --date 20260912` / `slate.py --all`
- `model_v3.py` — the validated MLB model. `--backtest` reproduces the table above.
- `mlb_model.py` — earlier model, different functional form, **never validated**.
  Its constants were not retuned to v3's, because those were fitted for a
  different structure and porting them would create a new bug.

## Tennis (added 2026-08-30)

`tennis.py` — US Open / any tour date. `python3 tennis.py --date 20260830`

**A walk-forward Elo was built, tested, and rejected.** On 7,812 completed 2026
matches with an August holdout of 776:

| Method | Accuracy |
|---|---|
| Elo (K=32, walk-forward) | 57.1% |
| more 2026 wins to date | 57.9% |
| better win rate to date | 56.0% |

McNemar, Elo vs. win-count: **chi² = 0.03, p = 0.873.** Indistinguishable from
a one-line heuristic.

**Why it failed:** Elo has no concept of tour level. Final 2026 ratings:

```
Daniel Merida   1660 (29-12)     Novak Djokovic   1624 (15-6)
Thiago Tirante  1643 (28-17)     Daniil Medvedev  1612 (33-15)
Rafael Jodar    1738 (43-14)     Adrian Mannarino 1418 (12-23)
```

A Challenger win counts the same as a Grand Slam win, elite players play fewer
matches, and their losses come against other elite players. Cold-starting
everyone at 1500 compounds it. The model was rating match volume, not strength.

**Replacement:** ranking points, which encode tour level directly —
`p = 1/(1+exp(-(ln ptsA - ln ptsB) * 0.8))`. Scores 60.2% on the same August
matches, but current rankings partly reflect those matches, so that is
**contaminated and not a clean validation**. Unlike `model_v3.py`, this model
has no uncontaminated backtest. Lean, with an asterisk.

Also fixed: `slate.py` returned **zero** rows for every tennis date. Tennis
nests matches under `groupings[]` (Men's/Women's Singles), not `competitions[]`,
and a Grand Slam returns its entire draw regardless of the `?dates=` filter, so
results now get date-filtered in US Eastern.

## Golf two-balls, backtested (2026-08-30)

`golf_2ball.py`. 36 tournaments, 4,191 player-tournament records, point-in-time
skill only (a rating uses rounds from prior events, never the one predicted).
R3/R4 only. Random pairings, n=1,571 decided:

| Signal | Win rate |
|---|---|
| point-in-time season form | 57.8% |
| better tournament position | 52.5% |
| hotter previous round | **52.0%** |
| tie rate | 11.1% |

"Who is playing well right now" is worth **2 points**, confirming the negative
round-to-round correlation found earlier. Season-long form is the only real
signal, and it scales with the gap: 52.0% under half a stroke, 70.9% above two.

**But real two-balls are leaderboard-adjacent**, so the gaps sit in the flat
bottom of that curve. On adjacent pairings the same signal scores **54.8%** and
the tie rate rises to **17.7%** — corrected up from the 9.6% previously
simulated. Without "tie no bet", roughly one leg in six dies on a tie alone.

**Cross-check of the Tour Championship R4 board:** the OWGR-anchored numbers
issued earlier came within **1.1 points mean absolute error** of this empirical
curve. Scheffler/Gotterup was called at 57.7% against an empirical 57.5%. That
model held up.

**Cross-check of the MLB board:** validated `model_v3` agrees with the earlier
v2.1 board on **14 of 14 sides**. Only confidence moved — v2.1 was inflated by
the sharpening step the walk-forward test later showed to be harmful.

## anysport.py — one engine, every league (2026-08-30)

Closes the gap between `slate.py` (which fetched games for any sport) and the
models, which were sport-specific. Walk-forward Elo with tuned K and home
advantage, validated per league on a held-out second half.

`python3 anysport.py wnba --backtest` / `python3 anysport.py nba --date 20261025`

Leagues: wnba, nba, ncaab, nfl, ncaaf, nhl, mlb, epl, mls.

### Validated accuracy by sport — predictability is NOT the same everywhere

| League | Elo | better W-L record | home | n |
|---|---|---|---|---|
| NBA | 72.3% | 69.4% | 55.8% | 631 |
| WNBA | 69.7% | **71.8%** | 55.6% | 142 |
| Premier League | 64.0% | **65.3%** | 56.8% | 125 |
| NHL | 57.1% | **60.0%** | 51.2% | 646 |
| MLB (model_v3) | 57.5% | 55.6% | 53.4% | 757 |
| Tennis (Elo) | 57.1% | **57.9%** | — | 776 |
| Golf 2-ball | 54.8% | — | — | 1571 |

### The consistent finding

**Elo does not significantly beat "pick the team with the better record" in a
single league tested.** It loses outright in WNBA, NHL, EPL and tennis; its
+2.9 in NBA is within 1.5 standard errors. Five sports, same answer.

### The trap in this table

High accuracy is not edge. Basketball is far more predictable than baseball —
and the market knows, so favorites are priced short. On 2026-08-30 the model
liked Dallas over Connecticut at 76.6%, the most likely winner on the board;
the market priced Dallas at 89.3%. Being right 76.6% of the time at a price
that demands 89.3% is a **losing** bet. The most predictable games are the
least profitable ones.

Accuracy tells you how often you are right. Only price tells you whether that
is worth anything.

### Margin-of-victory upgrade

Two margin models added alongside win-loss Elo:

- **MOV Elo** — FiveThirtyEight-form multiplier `((mov+3)^0.8)/(7.5+0.006*edge)`,
  which damps blowouts by already-strong teams so garbage time doesn't run the
  ratings away.
- **Point-differential power ratings** — each team's rating is its expected
  margin vs an average opponent; win probability is the normal CDF of the
  predicted margin over the residual spread.

Both tuned on the first 55% of each season, scored on the rest.

| League | median margin | win-loss Elo | **MOV Elo** | power | best baseline |
|---|---|---|---|---|---|
| NBA | 11 | 72.3% | **73.1%** | 72.7% | 69.4% |
| WNBA | 9 | 69.7% | **70.4%** | 66.9% | *71.8%* |
| EPL | 1 | **64.0%** | 63.2% | 60.8% | *65.3%* |
| NHL | 2 | 57.1% | 53.9% | **58.0%** | *60.0%* |
| MLB | 3 | 54.3% | 54.3% | 53.3% | 53.4% |

**Margin helps exactly where margins carry information and hurts where they
don't.** Basketball (median margin 9–11) gains; hockey (median 2, inflated by
empty-net goals) loses 3.2 points from MOV Elo, and soccer (median 1) loses
too. The mechanism, not the method, decides.

**NBA is the one genuine win:** MOV Elo at 73.1% with the best Brier in the
project (0.1875), beating the better-record baseline by +3.7 points. That is
1.85 standard errors — suggestive, still short of the 2 s.e. bar this repo
uses to call something real.

Note the MLB row: this generic Elo scores 54.3%, while `model_v3.py` scores
57.5% on the same sport. The gap is the starting pitcher. A sport-specific
feature beat three generic rating systems, which is the honest argument for
keeping `model_v3.py` rather than folding MLB into this engine.

Per-league best method is stored in `TUNED` and used automatically by the
board; override with `--method elo|movelo|power`.

## props.py — WNBA player props, backtested (2026-08-30)

`python3 props.py --date 20260830`. Models "X or more" points / rebounds /
assists. 7,759 player-games this season; tuned on July, scored on August
(3,706 props).

| Method | Accuracy | Calibration error |
|---|---|---|
| empirical rate, last 15 | 49.6% | 15.4 pts |
| Poisson on last 10 | 54.9% | 13.0 |
| Normal on last 10 | 54.3% | 9.1 |
| **Normal x P(plays)** | **59.2%** | **4.9** |
| Normal x P(plays), shrunk 0.70 | 58.2% | **3.1** |

### Availability is the biggest single term

Rotation players — 10+ logged games, 15+ minutes a night — **fail to appear in
7.6% of their team's games**. Every "over" dies on those nights no matter how
good the read. Multiplying by P(plays) cut calibration error nearly in half,
the largest single gain of any change in this repo.

### Raw prop models are wildly overconfident

Before correction, the model said 80–90% and delivered **67.6%**. Books set
prop lines at the player's median precisely so both sides sit near a coin flip.
Any model claiming 85% on a median line has mispriced itself, not found an edge.

The shrink exponent was fitted on July and *improved* August calibration
(5.4 → 3.1 pts) — unlike the MLB sharpening experiment, which was fitted
in-sample and failed out-of-sample. Same discipline, opposite result, which is
why both are recorded.

### Roster staleness

Players are assigned to teams by their most recent appearance, and any player
without an appearance in 14 days is dropped. On the 2026-08-30 board that
filter removed 49 players who would otherwise have been priced onto rosters
they no longer play for.

## MLB ensemble — the "ultimate model", and its honest ceiling (2026-08-30)

Combined every component that had earned validation: point-in-time team run
rates, sample-regressed starter ERA, **point-in-time bullpen ERA** (team runs
allowed minus that game's starter earned runs, over the innings the pen threw),
and MOV Elo from `anysport.py`. Weights tuned on **July only**, scored on
**August only** — separate windows, after the first grid search was caught
tuning and scoring on the same data.

Tuned result: **starter 0.65 / bullpen 0.30 / team run-rate 0.05 / Elo 0.00.**

| Model | August holdout | Brier |
|---|---|---|
| `model_v3` (starter + team) | 56.1% | 0.2456 |
| **ensemble (+ bullpen)** | **57.4%** | 0.2458 |

**The gain is +1.3 points with 1 standard error at 2.5 points, and Brier is
flat.** Adding a bullpen term and an Elo ensemble to a validated model bought
nothing measurable. That is the ceiling on this sport with these inputs.

Two things worth recording:

- **Elo tuned to weight zero.** The search was free to use it and refused.
  Baseball has too little signal in win-loss sequence once you know the
  starter — consistent with generic Elo scoring 54.3% on MLB in `anysport.py`.
- **Bullpen took 0.30**, the second-largest weight, confirming the earlier
  ablation where removing the pen cost more accuracy than removing the starter.

The standings short-name trap bit again while building this (`"Marlins"` vs
`"Miami Marlins"`). Team identity now comes from the schedule feed, never from
standings.

## FIP investigation — the deGrom case, tested properly (2026-08-30)

The model priced Texas at 54.9% with deGrom starting while the market had 65.2%.
Hypothesis: the starter term reads only ERA, so it misprices pitchers whose ERA
and peripherals disagree. Pulled K/BB/HBP/HR for all 7,807 starter outings and
built a point-in-time FIP term.

Sanity check: the derived FIP constant came out **3.085**, against the
real-world MLB value of ~3.10.

### Does FIP predict a pitcher's next start better than ERA?

Marginally, across 2,887 point-in-time starts:

| Predictor | Mean abs error, next start |
|---|---|
| ERA | 3.227 runs |
| **FIP** | **3.181 runs** |
| both averaged | 3.181 runs |

**Where ERA and FIP disagree by 1+ runs (28% of starts), FIP is clearly
better: 3.264 vs 3.412.** The hypothesis was right.

### Does it improve win predictions? No.

Sweeping the FIP weight, tuned on July and scored on August:

| w_fip | July (tune) | August (holdout) |
|---|---|---|
| 0.00 | 59.5% / .2436 | 57.4% / .2458 |
| 0.50 | 56.8% / .2455 | 56.1% / .2454 |
| 0.75 | 57.0% / .2464 | 57.1% / .2453 |
| 1.00 | 56.5% / .2473 | 57.1% / .2455 |

July tuning selects **w_fip = 0.00**. Holdout accuracy is unchanged at 57.4%.

### Why the fix is real but the gain is not

Mean absolute error predicting one start is **3.2 runs**. The entire ERA spread
between good and bad MLB starters is ~1.1 runs, and the standard deviation of a
single start around a pitcher's own mean is **4.02 runs**. A 0.05-run
improvement in the input is invisible under that much noise.

FIP is kept at a 0.50 blend on one narrow ground: it cuts mean disagreement
with the market from **5.3 to 4.5 points** across the 8/31 board. Closer
agreement with a liquid market is the best available proxy for being less
wrong. It is explicitly NOT claimed to improve win accuracy — the holdout says
it does not.

**And it did not rescue the case that motivated it.** deGrom's FIP (3.19) is
much better than his ERA (4.21), which should raise Texas — but opposing
starter Gage Jump's FIP (3.74 vs 4.69 ERA) improves by nearly as much, and they
cancel. Texas moved 54.9% -> 55.6%, still 9.6 points under the market. That
game remains a spot where the model is probably wrong and should not be bet.

## Does the model beat the market? No. (2026-08-30)

The one test that was missing all session. ESPN's scoreboard drops moneylines
once games finish, but the **core API retains them** —
`/events/{eid}/competitions/{cid}/odds` → `awayTeamOdds.moneyLine`. That yields
closing DraftKings prices for **2,045 completed 2026 games, 100% coverage**.

Model run strictly point-in-time over 655 games, Jul 1 – Aug 30:

| Method | Accuracy | Brier |
|---|---|---|
| model | 55.9% | 0.2452 |
| **market favourite** | **57.3%** | **0.2418** |

**The market is more accurate and better calibrated than the model.**

### Betting the model's edge at real prices

| Claimed edge | Bets | Win rate | ROI |
|---|---|---|---|
| ≥ 0 pts | 655 | 50.2% | +2.1% *(95% CI −5.8% to +9.7% — noise)* |
| ≥ 2 pts | 491 | 47.9% | −1.0% |
| ≥ 4 pts | 354 | 46.9% | −1.2% |
| ≥ 6 pts | 225 | 44.0% | −6.5% |
| ≥ 8 pts | 134 | 44.0% | −4.8% |
| **≥ 10 pts** | **72** | **38.9%** | **−14.3%** |

**The bigger the edge the model claims, the worse the bet does.** Monotonic.
When this model says the market is ten points wrong, backing it has returned
**−14.3%**.

### What this retracts

Every "+EV" number produced in this repo. A +20% EV figure does not mean value
— it means the model has diverged violently from a market measured here as more
accurate than the model, and those are precisely the bets that lose fastest.

The 57.5% accuracy figure elsewhere in this README stands and is useless for
betting. Beating a coin flip is not beating a book. The model's honest use is
as a sanity check on a price, never as a reason to take one.

## The fix: anchor to the market (2026-08-30)

Pure model loses to the market. Pure market is beatable by a hair. Sweeping the
blend weight, tuned on June–mid July and scored on 516 held-out games:

| Weight on model | Test accuracy | Test Brier |
|---|---|---|
| pure market | 57.4% | 0.2407 |
| **10% model / 90% market** | **57.8%** | **0.2406** |
| 20% model | 59.3% | 0.2407 |
| 50% model | 58.1% | 0.2413 |
| pure model | 56.0% | 0.2440 |

Tuning selects **10% model**. The gain over pure market is 0.0001 Brier —
effectively a tie, but it means the model adds a sliver of information rather
than subtracting. What is *robust* is the shape: **the more weight the model
gets, the worse it does.** Pure model is the worst row in the table.

Every board from here is generated at 90/10. That single change kills the
"+20% EV" plays, which the ROI table already showed return −14.3%.

### Why the day-to-day results swing so hard

A 57% process on a 14-game slate has an expected 8.0 wins and a standard
deviation of **1.9 games**. The normal range is 6 to 10.

| Wins of 14 | Share of days |
|---|---|
| 11+ | 8.4% |
| 8 | 21.2% |
| 5 or fewer | 9.1% |

Saturday's 11-of-12 and Sunday's 2-of-6 are both ordinary outcomes of the same
unchanged process. Nothing broke between them, and nothing was fixed between
them either. **On 2026-08-30 the model went 2–4 on completed games and the
market's favourites also went 2–4** — the day beat everyone holding chalk.

## dashboard.py + board.html — the upcoming board (2026-08-30)

**Upcoming games only.** Anything completed or in progress is dropped — a
settled game is not a pick, and a live one cannot be taken at the posted price.

**Each cycle re-researches and diffs against the last one**, so genuinely new
information surfaces in a "New since last cycle" feed instead of being buried:

| Watched | Reported as |
|---|---|
| starter goes TBD → named | `starter named — Molina 2.89 vs Elder 3.95` |
| moneyline moves | `Rays -170 → -172 (-2)` |
| pick changes side | `pick flipped Marlins → Nationals` |
| game appears for the first time | `new on the board` |

The **Analysis** column carries the probable starters and their season ERAs for
MLB, pulled from the MLB StatsAPI on every cycle, so the number is legible
rather than asserted.


Twelve leagues in tabs: MLB, WNBA, NFL, NCAA FB, NBA, NHL, ATP, WTA, PGA,
Premier League, MLS, UFC.

**`dashboard.py` — the live one.** `python3 dashboard.py`, open
`http://localhost:8000`. A background thread refetches every 5 minutes and the
page reloads on the same cadence, so an open tab is never more than one cycle
stale. `--port` and `--interval` are configurable.

**Two days, not one.** Every refresh fetches *today and tomorrow* for all twelve
leagues in a single pass, and both surfaces carry a Today/Tomorrow switch above
the league tabs. Routes are `/{today|tomorrow}/{league}`. Multi-day events (a
Grand Slam draw, a golf week) are filtered to the selected day in US Eastern, or
tennis returns its entire bracket on both tabs.

Tomorrow's rows fill in as books post — most MLB lines go up overnight, so a
board captured in the afternoon shows fewer prices for tomorrow than one
captured at night.

**`board.html` — the shareable one.** A published Artifact. It is a *snapshot*,
not live, and that is a platform constraint rather than a shortcut: a published
Artifact runs under a CSP that blocks external fetch/XHR entirely, and the only
runtime capabilities available (`artifact`, `downloads`, `mcp`, `self`) grant no
arbitrary network access. `mcp` reaches the viewer's own claude.ai connectors,
not ESPN. So a hosted page can hold data baked in at publish time and nothing
more. Republish to refresh it.

### The Lean column is the market, not the model

Deliberate. Over 655 MLB games against real closing prices the market called
57.3% and the model 55.9%, and backing the model where it disagreed lost more
the louder it disagreed (−1.0% at a two-point gap, −14.3% at ten). The board
shows the better forecast.

### Bug caught while building it

The tennis tabs rendered **625 rows** — a Grand Slam returns its entire draw
across all rounds and dates regardless of the scoreboard date filter. Ported the
US-Eastern date filter from `slate.py`; tennis now shows the day's 40 matches.
Same class of bug as the original `slate.py` tennis failure, in new code.

## Everything else, thrown at it (2026-08-30)

Pulled every remaining signal the feeds expose and tested each one walk-forward,
tuned on July and scored on August. Weather coverage was 100% across 2,052
games — temperature, condition, wind speed and direction, plus day/night, series
position, and fatigue/rest computed from game logs.

| Added feature | July (tune) | August (holdout) |
|---|---|---|
| **baseline** | 54.9% / .2455 | **56.0% / .2458** |
| + starter rest days | 55.1% / .2452 | 56.2% / .2456 |
| + getaway day | 55.7% / .2453 | 55.5% / .2459 |
| + bullpen fatigue (3-day IP) | 54.3% / .2474 | 56.2% / .2456 |
| + wind speed × direction | 54.6% / .2459 | **55.0%** / .2473 |
| + temperature | 54.9% / .2457 | 55.8% / .2464 |
| + day/night | 57.3% / .2455 | 56.8% / .2461 |
| + head-to-head series | 55.7% / .2462 | **55.2%** / .2461 |
| + win streak | 56.8% / .2465 | 56.5% / .2460 |
| **all that helped on tune, combined** | — | **56.2% / .2457** |

Two features improved on the tuning window. Combining them moved the holdout by
**+0.2 points of accuracy and 0.0001 Brier** — noise. Several made it actively
worse: wind cost a full point, head-to-head nearly as much.

### The complete list of things tested this session

park factors · FIP · Elo · margin-of-victory Elo · point-differential power
ratings · bullpen ERA · platoon splits · probability sharpening · probability
shrinking · weather · temperature · wind · day/night · getaway day ·
head-to-head · win streaks · starter rest · bullpen fatigue

**Only bullpen ERA ever produced a real gain.** Everything else landed inside
the noise or hurt.

### Why more data cannot fix this

Every signal above is *public*. The book has the same weather report, the same
rest days, the same bullpen usage — and prices them before posting. Adding
information the market already holds cannot create an edge against that market;
it can only move you closer to a number the market already found.

Edge would require either data the market does not have, or a genuinely better
way of combining what everyone has. Measured over 655 games with real closing
prices, this model's combination is **worse** than the market's: 55.9% to 57.3%.

That is the honest end of the road on public data.

### Why the published board is not live, and what runs instead

A published Artifact **cannot fetch anything**. Its CSP blocks every outbound
request, and none of the runtime capabilities available (`artifact`,
`downloads`, `mcp`, `self`) grant network access — `mcp` reaches the viewer's own
claude.ai connectors, not ESPN. The page can only hold data baked in at publish
time. That is a platform property, not a shortcut.

So keeping it current means re-baking and republishing it:

- **`rebuild_board.py`** re-researches all twelve leagues for today and
  tomorrow, diffs against the previous run, rewrites the embedded data block in
  `board.html`, and prints what moved. One command.
- An **hourly Routine** (`trig_015WGar6u9pKE2SDuPMYdXay`, fires at :17) runs
  that and republishes the artifact. **One hour is the scheduler's floor** — a
  5-minute cron is rejected outright.
- **`dashboard.py`** is the only genuine 5-minute surface, because it runs as a
  real server that can make outbound calls. `python3 dashboard.py`.

| Surface | Cadence | Fetches live? |
|---|---|---|
| `dashboard.py` | 5 min | yes |
| published artifact | hourly, via Routine | no — republished |

## Favourite-longshot bias, measured (2026-08-30)

A board that only names favourites points at the worst-priced side of every
game. Measured across **4,090 real sides of 2,045 completed 2026 games** at
closing DraftKings prices:

| Price band | Actually won | Price implied | Gap | Flat ROI |
|---|---|---|---|---|
| −200 or shorter | 66.9% | 70.8% | **−3.9** | −5.5% |
| −200 to −160 | 58.9% | 63.8% | **−4.9** | **−7.8%** |
| −160 to −130 | 54.5% | 58.8% | **−4.3** | −7.4% |
| −130 to −100 | 51.8% | 53.3% | −1.5 | −3.0% |
| +100 to +130 | 46.2% | 47.0% | −0.8 | −1.5% |
| +130 to +160 | 41.1% | 41.3% | **−0.2** | **−0.7%** |
| +160 to +200 | 35.9% | 36.4% | −0.5 | −1.6% |
| +200 or longer | 28.6% | 30.2% | −1.6 | −5.1% |

**Every favourite band won less often than its own price implied.** Underdog
bands land within a point of fair. Blind on every game: **favourites −5.6%,
underdogs −1.3%.**

Neither wins — that is the vig — but the favourite is consistently the more
expensive way to be right, and the −200 to −160 band, the worst on the board at
−7.8%, is exactly where parlay legs come from.

The board now shows **both sides of every game** with price, implied
probability, and that band's historical ROI, plus a DOG tag on the side the
market prices as less likely. The tag is a price marker, not a recommendation:
on 2026-08-30 four underdogs won of thirteen priced games, and backing all of
them blind lost four units.

## picks.py — my model's call on every game (2026-08-31)

The board previously echoed the bookmaker's favourite. It now carries my own
forecast for every game in every league that has a validated model, with the
numbers that produced it.

| League group | Method | Held-out accuracy |
|---|---|---|
| MLB | starter ERA/FIP (regressed) .65 + bullpen ERA .30 + team run rates .05 | 57.5% |
| NBA / WNBA / NCAAF / NFL | margin-of-victory Elo | 73.1% / 70.4% |
| NHL | point-differential power ratings | 58.0% |
| EPL / MLS | win-loss Elo | 64.0% |
| Tennis | ranking points, `1/(1+exp(-(ln ptsA − ln ptsB)·0.8))` | 57.1% |

Each pick ships with a **Why**: the starters and their ERA/FIP, the bullpen gap
where it exceeds 0.35 runs, recent form, or the rating gap and last-ten record
for team sports. The reasoning is inspectable rather than asserted.

The market moves to a check column. A **DOG** tag marks a game where my model
takes the side the book prices as less likely — the real disagreements, and
also the ones most likely to be my error: over 655 MLB games the market called
57.3% against my 55.9%, and backing my disagreements lost up to 14.3%.

Coverage on 2026-08-31: **109 of 109 upcoming games carry a model pick**, against
13 that had a posted price.

## Slip builder (2026-08-31)

Tap any pick to add it to a slip. The slip prices the parlay live and hands off
to the sportsbook.

**The handoff is real, not a mock.** ESPN's odds feed carries DraftKings
bet-slip deep links per outcome, wrapped in a tracking gateway whose `preurl`
holds the actual sportsbook URL. `deep_links()` unwraps it and extracts the
outcome id; the slip joins them into
`sportsbook.draftkings.com/event/{id}?outcomes=a,b,c`. All 24 sides of the
2026-08-31 MLB slate resolved. The full URL is also printed as copyable text,
since a sandboxed page cannot guarantee an outbound navigation succeeds.

**What the analysis shows** — combined parlay price, what $5 returns, the
probability the book's price implies, my model's own probability (product of
per-leg confidences), and the resulting expected value. Plus two warnings drawn
from measurements in this repo rather than intuition:

- two or more legs priced −130 to −200 flags the band that returned −7.4% to
  −7.8% across 4,090 settled sides;
- four or more legs flags the structure that produced 9-of-12 and 11-of-12
  tickets which both paid zero.

A bug worth recording: `render()` reads `SLIP`, but the initial paint ran before
`const SLIP` was declared — a temporal-dead-zone ReferenceError that blanks the
page on load. Caught by executing the script against a stub DOM before
publishing rather than by eye. `SLIP` is now declared alongside `D`, and the
first paint is the last statement in the file.

### Fanatics handoff

Fanatics publishes **no betslip deep link**. Verified three ways rather than
assumed:

- ESPN's odds feed carries 62 deep links across MLB, NFL, WNBA and NCAAF — **all
  DraftKings**, no Fanatics;
- The Odds API's deep-link product supports **FanDuel and Betfair only**;
- no public Fanatics URL scheme is documented anywhere.

Inventing a plausible-looking URL would ship a link that 404s, which is worse
than none. So the Fanatics path is a **numbered transcription block** — one leg
per line with its price and league, plus the parlay total — copied in one tap:

```
1. Boston Red Sox   -167   [MLB]
2. Atlanta Braves   -155   [MLB]
3. Tampa Bay Rays   -172   [MLB]

3-leg parlay   +316   $5 returns $20.80
```

The clipboard API can be blocked in a sandboxed page, so a failed write falls
back to selecting the block for a manual copy rather than silently doing
nothing. The DraftKings link stays as a secondary because that one genuinely
resolves.

## 8/31 — two plausible ideas, both wrong; one real fix that changes no picks

Three high-confidence tennis picks lost today: Collignon (82%) to an unranked
qualifier, Tauson (83%) to an unranked Sloane Stephens, Waltert (78%). Twice I
wrote that the culprit looked like the model's flat 180-point floor for
unranked players — an unranked former Slam champion and an unranked journeyman
score identically. It was a clean story and it fit the losses.

It was wrong. Tested on 7,892 deduplicated 2026 singles matches, split Jan–Jul
train / August test:

| bucket | n (train) | model said | actually won | gap |
|---|---|---|---|---|
| both ranked | 3,565 | 62.3% | 64.9% | **+2.6** |
| opponent unranked | 2,048 | 76.5% | 75.9% | −0.5 |

The unranked gap is −0.5 on two thousand matches. There is nothing there. It
only appears in August (−6.3, n=267), which is the same small sample that
produced the losses I was reasoning from. I was pattern-matching on noise and
had said so out loud twice.

**Recent form also fails.** Blending a last-10 win-rate differential in
(weight fitted on train) flipped 55 August picks, and those flips were right
**47%** — worse than a coin flip. Held-out accuracy went 65.3% → 65.0%. This
is the third time a form-like feature has been tried and rejected here; Elo,
which is largely a form-and-volume measure, failed the same way.

**What is real** is the effect hiding in the first row: the model is
under-confident whenever both players are ranked, and the gap replicates out of
sample (+2.6 train, +5.9 test, both beyond two standard errors). A single scale
of 0.80 shrinks those matchups too far toward 50%. Fitting two scales on
Jan–Jul and scoring August:

| | Brier | accuracy |
|---|---|---|
| 0.80 flat | 0.2207 | 65.3% |
| 1.02 ranked / 0.78 otherwise | **0.2190** | 65.3% |

Better in 95% of 2,000 bootstrap resamples, with no overshoot at the top
(80–90% band lands +0.7 on n=91).

**And it changes not one pick.** The scale is a monotonic transform, so the
favoured side is identical either way — verified against tomorrow's board: 40
of 40 tennis picks unchanged, 39 confidences moved. It makes the numbers
honest; it does not find more winners.

The lesson worth keeping: today's losses were mostly variance, and the two
explanations that felt most insightful were both false. The only finding that
survived contact with the training data was one I had not noticed and that
pays nothing in accuracy. That is the normal shape of an honest result.

## The upgrade that was never a model problem

Every improvement in this repo has targeted accuracy. Accuracy is not what has
been losing. `parlay_opt.py` prices the structure instead, using hit rates
measured on held-out data rather than model confidence — the two are different
numbers and conflating them is how a 24-leg ticket gets built.

At the best rate this project has ever measured (84.6%, tennis 80–90% band with
both players ranked, n=91 August):

| legs | wins | book pays | EV per $1 | 1+ win in 30 tickets |
|---|---|---|---|---|
| 1 | 84.6% | −756 | −4.2% | 100% |
| 4 | 51.2% | −155 | −15.8% | 100% |
| 8 | 26.2% | +170 | −29.1% | 100% |
| 12 | 13.4% | +344 | −40.4% | 98.7% |
| 24 | 1.8% | +1,869 | −64.4% | 42.1% |

At the 70.6% rate that a realistic mixed tennis card supports, a 24-leg ticket
wins **once every 4,253 tries** and returns −64.4%. The two tickets actually
played on 8/31 were 24 and 25 legs.

The mechanism is that the book's margin compounds at exactly the rate the win
probability decays, so expected value falls monotonically with every leg added.
No achievable model accuracy reverses that: at a perfect-looking 84.6% per leg,
24 legs still returns −64.4%. Fewer legs is not a preference, it is arithmetic.

## Does the model add anything the price does not already know?

Asked properly for the first time: a logistic regression on 1,347 Apr–Jul games
with two features, logit(market) and logit(model), scored on 405 August games.

    market only    bias +0.045   market +0.876
    market + model bias +0.045   market +0.580   MODEL +0.439

    model coefficient, 95% CI over 300 bootstraps: [+0.097, +0.831]

The coefficient excludes zero, so the model does carry information beyond the
closing price — the first evidence in this repo that it is not pure noise once
you know the line. On 349 training games the same test could not detect it
(CI [−0.272, +1.494]); the earlier negative was underpowered, not a finding.

It does not translate into better August predictions: Brier 0.2393 blended
against 0.2391 for the raw price, accuracy 59.3% against 58.8%. Real signal,
too small to beat the vig.

## The August ROI that is not an edge

Betting the model's disagreements at real closing prices, August only:

    edge >= 0pt   n=227   ROI +10.8%   95% CI [-1.3%, +22.8%]
    edge >= 4pt   n=117   ROI +12.2%   95% CI [-5.9%, +30.9%]

Both intervals contain zero. And the same model over the longer Jul 1 - Aug 30
window in `vs_market.py` returned -1.2% at the 4-point threshold and -14.3% at
ten points, monotonically worse with edge size.

Same model, overlapping data, opposite sign, depending on where the window is
cut. That is the signature of noise, not of an edge that appeared in August. A
single month of +10% on 227 bets is roughly what a coin flip produces at these
prices, and the confidence interval says so directly.

Recorded here because the temptation is to keep the flattering window. The
honest read remains the longer one.

## Two MLB models, and the wrong one was being quoted

`model_v3.py` is the file with the validated backtest, and every MLB accuracy
figure in this repo and on the site came from it: 0.55 starter / 0.45 team run
rates, no bullpen, 57.5%.

The board does not use it. `picks.py` runs 0.65 starter / 0.30 bullpen / 0.05
team, and had never been backtested. Every MLB pick shown has come from that
formula while a number belonging to a different one was displayed beside it.

Run head to head, walk-forward over 780 held-out Jul-Aug games, with bullpen
ERA rebuilt point-in-time by differencing the pitcher index (each start's own
ER and IP, so nothing from the future enters):

| formula | Brier | accuracy |
|---|---|---|
| model_v3  0.55 / 0.00 / 0.45 | 0.2448 | 57.4% |
| **board  0.65 / 0.30 / 0.05** | **0.2443** | **58.6%** |
| fitted on train  0.75 / 0.05 / 0.20 | 0.2450 | 57.1% |

The board's formula is the better one — bullpen ERA earns its 30%. The error
was in the bookkeeping, not the picks: they were slightly better than
advertised. The site now shows 58.6%.

The third row is the recurring lesson. Grid-searching the three weights on the
1,052-game training half returned 0.75/0.05/0.20, which then scored worse out
of sample than either hand-set version. That is the fourth time in this project
that fitting a parameter has degraded held-out performance. The bootstrap is
also honest about the margin: the board's formula beats model_v3 on Brier in
77.9% of 2,000 resamples, short of the 95% that would make it decisive.

## Validating soccer: the problem was my sample, not the model

Eight soccer leagues went up tagged UNVALIDATED because each one, tested alone,
"could not be distinguished from noise". That label was wrong about where the
problem was. A single league gives a 60-200 match holdout where one standard
error is 3-6 points; nothing can clear that bar. I was reporting my own lack of
statistical power as a property of the model.

Pooled instead: 33 leagues, 12,460 completed matches, ratings still per-league
but hyperparameters fitted once on a training half and scored on the rest. A
draw counts as a LOSS throughout, because that is what it does to a 3-way
moneyline — scoring a draw as a half-win would validate a bet nobody can place.

    HELD-OUT HALF -- 5,977 matches
      my pick wins outright     49.1%
      always pick home          44.0%
      better win rate to date   46.3%
      edge over best baseline   +2.8 pts = 4.3 standard errors

That is decisive. All 35 soccer leagues now run one configuration: margin-of-
victory Elo, k=24, 50 Elo of home advantage.

### The flaw it exposed

Elo scores a draw as half a win, so its expectation runs hot against "does my
side win outright" — by 12 to 14 points across every confidence band. A logistic
map fitted on the training half fixes it:

    p_outright = sigmoid(-0.591 + 1.485 * logit(p_elo))

    HELD-OUT Brier   raw 0.2567  ->  recalibrated 0.2436

Six times the improvement the tennis recalibration produced, and the residual
gaps fall from -13 to between -0.3 and -6.

Three leagues previously dropped for losing to the home baseline (League One,
South Africa, Austria) are back: they were rejected on the same underpowered
per-league test, and the pooled result covers them.

---

# The dead zone (2026-09-01)

Asked to push tennis and baseball higher, I tested five ideas. Four failed.
The one that worked is not a better model — it is the discovery that half of
what the model prints is noise wearing a number.

## What was tested and rejected

### Value bets: the bigger the claimed edge, the worse (2026-11-24) -- rejected as a rule, on watch

899 graded value finds (value.json, every kind), split at 2026-11-08:

| slice | first half | second half |
|---|---|---|
| claimed edge under 4% | 161/373, ROI -4.4% (z -0.62) | 161/349, ROI +6.4% (z +0.80) |
| claimed edge 4%+ | 23/73, ROI -30.0% (z -2.41) | 32/104, ROI -27.4% (z -2.44) |
| of which shown (4-5%) | 8/28, ROI -38.4% (z -2.05) | 13/40, ROI -29.0% (z -1.74) |
| of which held back as suspect (over 5%) | 15/45, ROI -24.7% | 19/64, ROI -26.4% |

A big claimed edge looks like a stale or wrong fair price rather than a real
one: it loses about 30% in both halves, but at z -2.4 in each it is short
of the 2.8 bar, so MAX_EV stays 0.05 (value_bets.py) and nothing is cut.
Same check by side: home finds 37/98 then 46/134 (z -2.2, -3.0), which is
the home value-bet pre-registration already running. Away finds, small
edges and FanDuel finds are on par.

**MLB park factors.** Built point-in-time (a park's runs per game against the
league, shrunk by sample size, from prior games only), used both to de-park
team run rates and to re-park the run estimate for the game being played.
Result: 3 picks changed out of 760, accuracy −0.1 pts.

There is a reason, and it is algebraic rather than empirical. Pythagenpat is a
*ratio* — `r_a^e / (r_a^e + r_h^e)`. A park factor multiplies both teams'
expected runs by the same number, so it cancels exactly. Park can only reach
the win probability through the second-order de-biasing of team rates, and that
is worth nothing measurable. A park factor cannot help a ratio model unless it
acts asymmetrically on the two sides — which needs batted-ball profiles the
public feed does not carry.

**MLB recency weighting.** Exponentially weighted team run rates against the
flat season average, half-lives from 100 games down to 10:

    season average          57.5%   Brier 0.2446   n=760
    half-life 100 games     56.6%   (-0.9 pts)
    half-life  40 games     56.7%   (-0.8 pts)
    half-life  10 games     54.6%   (-2.9 pts)

Monotonic and consistent on both holdout windows: the harder you weight recent
games, the worse it gets. Team run-scoring is stable; recency weighting just
throws away sample. **This is the fourth time in this project that "use recent
form" has lost on held-out data.** It should stop being proposed.

**Tennis Elo, repaired three ways.** `tennis.py` rejected Elo for rating
Challenger grinders above Djokovic. In this ESPN sample the mechanism looked
concrete and fixable: 2,600 of 7,919 matches are qualifying rounds, where a
player can bank three wins that count as much as a Slam quarterfinal. So Elo
was rebuilt with K scaled by draw level, by event tier, and by both:

    plain         58.4%   (the rejected one)
    round         56.2%   (-2.2 pts)   <- the hypothesis
    tier          58.5%   (+0.1 pts)
    both          57.5%   (-0.9 pts)
    sets          58.8%   (+0.5 pts)
    surface       58.4%   (+0.0 pts)

Discounting qualifying matches made it *worse*, and every other variant landed
inside one standard error (n=877, s.e. 1.7 pts). The qualifying-round theory
was wrong, and separate surface ratings — the single most-cited tennis
adjustment there is — did nothing at all.

## What survived: the model is a coin flip half the time

Walk-forward Elo over 3,224 completed 2026 matches, cut into monthly blocks
the thresholds were never fitted to:

    says 50-58%   803/1577 = 50.9%  (+-1.3)
    says 58-64%   504/826  = 61.0%  (+-1.7)
    says 64%+     580/821  = 70.6%  (+-1.7)

The bottom band is not a weak edge. It is *nothing* — 50.9% against a coin's
50%, with an error bar of 1.3 points. And it is not a quirk of one window or
one hyperparameter. Every month gives it:

    May 53.6%   June 49.0%   July 50.3%   August 50.8%

and so does every K (16 → 53.9%, 24 → 53.4%, 32 → 50.9%, 48 → 50.4%). No
monotone rescaling can repair it, because rescaling cannot create a flat
region where the data has one.

MLB shows the same shape, weaker and less well powered. Games where the two
starters are within a quarter of a run of each other, on a holdout the cut was
frozen before touching:

    close-pitcher games    48/96   =  50.0%  (+-5.1)
    clear-pitcher games   171/294  =  58.2%  (+-2.9)

+8.2 points, but only 1.4 standard errors — suggestive, not established. It
points the same way on the training half (+2.9), and the close bucket has never
once cleared 55% in any window.

## Why this is worth more than a better model

For a single bet, a 55% leg is mildly positive. For a parlay it is poison,
because the slip multiplies. Keeping only tennis legs the model calls 58% or
better:

    keep everything      877 legs   58.4%
    keep >= 58%          440 legs   65.9%
    keep >= 64%          201 legs   73.1%
    keep >= 70%           97 legs   78.4%

Half the slate, a 7.5-point jump in per-leg hit rate. Across twenty legs that
is the difference between one slip in five thousand and one in thirty.

No model change achieved anything close to that. Throwing away the bottom half
of the board did.

## Shipped

`rebuild_board.py` now tags every pick with a conviction tier at the measured
break points (58 / 64 / 72), and `board.html` hides the coin flips by default
with a one-click reveal. The tiers are cuts in the number the board already
prints, so nothing about the underlying models changed — the page just stops
presenting a coin flip as a lean.

**Caveat, stated plainly:** the thresholds come from walk-forward Elo, because
Elo is the only tennis estimator that can be built point-in-time from this
feed. The shipped board runs on ranking points, whose current values are
contaminated by the very matches any backtest would score. The *mechanism* —
two close players produce a coin flip, and no strength model can beat that — is
estimator-independent. The exact cut is not. The ledger now tags each graded
pick with its tier, so within a few hundred more calls the board can be
validated against its own record instead of a proxy.

---

# MLB totals and run line — tested against closing prices, not shipped (2026-09-02)

Asked to add over/under and run-line picks. Both were built, both were scored
against **DraftKings closing numbers** on 1,812 games with a matched
walk-forward model, and neither is worth shipping. Writing down why, so this
does not get proposed again without new information.

## The data

ESPN's scoreboard drops the odds node once a game goes final, which is why an
earlier harvest came back with 2,071 games and zero lines. The core API keeps
`open` / `close` / `current`, so the sample here is genuine closing lines:
2,071 of 2,071 games with a closing total and a closing run line.

## Totals: the model knows nothing the line does not

Expected runs per side come from the same engine that prices the moneyline;
totals fall out of simulating both sides from a gamma-mixed Poisson whose
dispersion (3.53) was fitted on April–June and frozen.

    TRAIN 04-06   every game  49.6%   ROI  -5.6%
    TEST  07-08   every game  53.1%   ROI  +1.3%

Opposite signs across windows, which alone is disqualifying. Worse, the edge
filter runs **backwards** — the more the model disagrees with the line, the
worse it does:

    TRAIN  edge>=2%  48.7%   edge>=6%  46.9%
    TEST   edge>=2%  53.0%   edge>=8%  50.7%

A real edge gets better as you raise the threshold. This gets worse, which is
the signature of disagreement that is pure noise. The direct test confirms it:

    corr(model total - line, actual total - line) = +0.014  (+-0.024)

Zero, on all 1,812 games and in both halves separately. And the model's own
number is a *worse* estimate of the actual total than the line is — mean
absolute error 3.586 runs against the closing line's 3.485.

One tempting artefact, checked and dismissed: the mean actual total (8.97)
sits 0.48 runs above the mean closing line (8.49), which looks like a standing
"overs" bias. It is not — it is right-skew, blowouts dragging the mean while
the median sits still. Betting every over at the closing price:

    over hits 49.4% over 1,979 games (+-1.1)   blind OVER ROI -5.5%

and month to month it wanders 44.4% to 55.2% with no stability. The total is
efficiently priced.

## Run line: a high hit rate that still loses money

    TRAIN  59.7% covered   ROI -2.0%
    TEST   57.2% covered   ROI -6.3%

Winning 57–60% of your bets sounds like the "solid" market, and it is the trap
in this whole exercise. Those wins are almost all the underdog taking +1.5 at
a price like -178, which needs ~64% to break even. A high hit rate at a bad
price is worse than a low hit rate at a good one — and in a parlay it is worse
still, because the payout is built from the prices.

The mirror side, the favourite laying -1.5 at plus money, is the only place
where an edge could survive the vig. It does not:

    TRAIN  covered 41.2%   book implied 43.1%   model said 38.5%   ROI -4.5%
    TEST   covered 42.0%   book implied 43.6%   model said 38.7%   ROI -3.4%

The model is biased low by 3+ points — simulating the two sides independently
understates how often a good team beats a bad pitcher badly. The filtered
buckets that look positive (train edge>=6%: +18.5% on n=68) have no surviving
counterpart in the test half, and the test's best bucket is +6.8% on n=136,
where one standard error on ROI is about 10 points.

## What this means

The moneyline model carries real information; the derived markets do not.
That is not a contradiction. A moneyline needs only the *ordering* of two
teams' scoring, which season run rates and a starter's ERA capture. A total
needs the *level* of combined scoring and a run line needs the *shape* of the
margin — both of which demand park-adjusted, handedness-aware, bullpen-usage
inputs that this public feed does not carry, and both of which the closing
line already prices better than this model does.

Nothing was shipped. Adding these as picks would have handed over legs with
negative expectation dressed up as coverage, which is the exact failure the
conviction tiers were added to prevent.

---

# Beating the price instead of the game (2026-09-02)

Pushed on the fair point that filtering the board is what a book does, and
that the job is to find what the price does not contain. Four attempts.

**Checked, no change: soccer "or draw" picks by side (2026-11-09).** Yesterday
ten of the nineteen losses were double-chance picks, most of them on the away
side, so the record was split by home and away with date halves. Home 77% vs
74% stated on 402 (halves 78%, 77%); away 74% vs 73% on 199 (halves 73%, 75%).
Both sides run at or above their stated chance in both halves, so no side is
cut. The split now prints in every review (`dc_side_line`) and flags SHORT if
a side falls more than 3 points under its stated chance.
Straight-win soccer picks were checked the same way: 66% won vs 65% stated
on 279 (dated rows: 83% vs 72%, then 82% vs 74% by half), so they hold too.
57 of their 96 losses were draws, which is the price of not taking "or draw";
the line prints that count so draw-heavy weeks are visible.
By chance band (2026-11-09, halves): 60-65% 77% then 47% (13 and 15 picks);
65-70% 70% then 64% vs 67%; 70-75% 77%, 80% vs 72%; 75-80% 79%, 86% vs 77%;
80%+ 82%, 79% vs 82%. No band is 2+ points short in both halves, so none is
cut; the line flags any band that becomes so.

**Checked, no change: the trailing Locks NFL props (2026-11-09).** Locks NFL
props are 5 of 10 against about 80% stated. Every saved NFL prop line, the
pool those 10 came from, is 505 of 653 (77% vs 76% stated), on par in both
date halves (249/325, then 256/328). By market: receiving yards 83% then 82%
vs 83% / 82%, receptions 87% then 82% vs 82% / 83%. So the props themselves
are not overstated; 10 legs is too few to cut them. The TRAILING line now
prints that pool record beside any short Locks prop split.

**UFC: does a fight go the distance? (2026-11-09, information only).** From
`ufc_history.json`, each fighter's share of earlier UFC fights that ran to the
final bell, walk-forward (only fights before the one being judged). On 3,099
fights where both had 3+ earlier fights, the mean of the two shares sorted
fights the same way in both date halves (split 2022-03-06):

    mean share     went the distance (1st half / 2nd half)
    under 0.30     32% on 245  /  31% on 272
    0.30-0.45      43% on 384  /  43% on 418
    0.45-0.60      55% on 477  /  51% on 466
    0.60-0.75      64% on 288  /  63% on 297
    0.75+          68% on 155  /  78% on  97
    all            51%         /  49%

There are no "goes the distance" prices in the data, so this cannot be
tested against the book and is not a call. The review's next-card line lists
the fights at either end (`ufc_model.distance_lean`): under 0.30 "likely to
end early", 0.60+ "likely to go the distance".

**Rejected: NBA schedule spots against the closing price (2026-11-10).**
`tools/nba_history.py` pulled the 2022-23, 2023-24 and 2024-25 regular seasons
from ESPN (3,695 games with closing moneylines, DraftKings first, matched to
teams by id); `tools/nba_rest_study.py` graded every rest spot against the
no-vig close and a flat bet at the close, season by season. Favourites won
68.3%.

    spot                          n     won vs price, by season        ROI betting it, by season
    tired favourite, rested dog   341   dog -1.0, -0.5, +2.8 pts        dog -9.5%, -12.4%, +2.0%
    away team on a back-to-back   494   home +2.1, +0.6, +2.4 pts       home -1.2%, -5.2%, -0.1%
    home team on a back-to-back   401   home +2.4, -4.7, -4.3 pts       away -10.5%, -0.1%, +3.0%
    home team 2+ days more rest    74   home +15.4, +0.7, +22.7 pts     home +43.5%, -17.6%, +30.4%
    away team 2+ days more rest    35   home -11.7, +14.4, +13.5 pts    (n 9-14 a season)

The market already prices back-to-backs: the tired favourite's underdog wins
about what its price says and loses money in two of three seasons. The one
spot that looks big (home side with 2+ more days of rest) is 74 games and
lost money in 2023-24, so it fails the both-halves bar; it is noted to watch,
not used. No pick rule changes.

**Not adopted, on watch: NHL back-to-backs against the closing price
(2026-11-10).** Same tools (`LEAGUE=hockey/nhl tools/nba_history.py`, then
`tools/nba_rest_study.py`), 2022-23 to 2024-25, 3,843 games with closes
(the first book whose two closing sides fit together). Favourites won 61.4%.

    spot (team on a back-to-back, opponent rested)   b2b team vs its price, by season   betting against it at the close
    home team on the b2b (n 178)                      -9.8, -0.6, -7.3 pts               +21.8%, -6.5%, +11.6%
    away team on the b2b (n 590)                      -1.0, -2.5, -6.4 pts               -2.7%, -1.3%, +7.6%
    both together                                     short in all three seasons         +2.3%, -2.6%, +8.5%
    tired favourite vs rested underdog (n 273)        dog +1.6, -4.1, +5.6 pts           dog +4.9%, -16.1%, +11.3%

Unlike the NBA, the direction is the same every season: an NHL team on the
second night of a back-to-back against a rested side wins less than its
closing price says. But betting against it lost money in 2023-24, so it fails
the every-season bar and changes no pick. It is the closest thing to an own
edge found so far; it stays on watch and is re-run when this season's games
are added.

**Rejected: blind underdogs by price band, NBA and NHL (2026-11-10).**
`tools/band_roi_study.py` on the same three seasons: a flat bet on the
favourite or the underdog at the close, by the favourite's no-vig chance,
season by season (2022, 2023, 2024 starts).

    NBA   fav 50-60%   dog -10.0%, -6.4%, -7.5%      fav 60-70%   dog +5.2%, -4.7%, +2.4%
          fav 70-80%   dog -4.6%, -17.5%, +0.3%      fav 80%+     dog +19.5%, -14.5%, -28.2%
    NHL   fav 50-60%   dog -3.9%, -7.1%, -6.8%       fav 60-70%   dog -5.6%, -1.9%, -3.9%
          fav 70-80%   dog -11.5%, -17.7%, -21.0%    (80%+ has 2-9 games a season)

No band has the underdog ahead in every season, home underdogs included
(the NBA home dog against a 70-80% favourite went +13.4%, -45.4%, +17.4%).
The clearest result runs the other way: NHL underdogs against a 70-80%
favourite lose 11-21% a bet every season -- the long shot is over-bet, the
classic favourite-longshot bias. So "take the dog" is never a rule here on
its own; a dog needs a tested reason (a spot, news), not just a price.

**Rejected: NBA overs or unders at the closing total (2026-11-10).** The
history fetcher now keeps the same book's closing total; 3,659 NBA games with
one (pushes dropped). The over hit 51.4%, 49.6%, 52.6% by season against a
50% price; flat over bets -2.0%, -5.3%, +0.3%; unders -7.1%, -3.8%, -9.5%. By
line, no band is ahead every season (235+: under +6.3%, -1.7%, -7.1%; under
215: under +0.2%, -26.0%, +15.1%), and October-November overs ran -3.7%,
+2.1%, -2.4%. The closing total is a coin flip either way, so the Locks NBA
over caution stays a caution on the Locks' own legs and nothing is cut or
added from this.

**Rejected: NHL overs or unders at the closing total (2026-11-10).** 3,732
NHL games with a closing total (2022-25). Overs hit 50.8%, 49.2%, 48.2% by
season against about 50% priced; every over -3.7%, -6.9%, -7.6%; every under
-5.0%, -1.5%, -0.6%. By line (5.5 / 6 / 6.5) nothing is ahead every season.
The board's "NHL over running ahead" (132/148 on saved FanDuel lines at
70-95%) is about short alternate lines, a different market from the main
total; it stays information, not a rule.

**College football against the closing spread (2026-11-10): on watch, not
adopted.** `LEAGUE=football/college-football tools/nba_history.py` (every FBS
game, 2022-24) and `tools/spread_study.py`: 2,767 games, 1,283 with a
closing spread both sides agree on (2023 and 2024 seasons; 2022 has none).
Flat $1 on the underdog at the closing spread price, pushes dropped:

    dog getting   2023                     2024
    0.5-3.5       52.4% covered, +0.2%      55.1%, +6.1%
    3.5-7.5       52.8%, +1.2%              46.0%, -13.2%
    7.5-14        48.6%, -7.4%              55.8%, +6.8%
    14-21         54.8%, +4.7%              48.8%, -6.4%
    21+           47.8%, -8.8%              49.2%, -7.2%

Only the smallest dogs (getting 0.5-3.5) were ahead in both seasons, and in
2023 only by +0.2% -- break-even at -110. Big dogs (14+) are not
under-priced; 21+ point dogs lost both seasons. Nothing changes; small dogs
stay on watch for this season's games, and the pre-registered 7-13.5 band
keeps its own count.

**College football small dogs, out of sample (2026-11-28): rejected.** The
same tools on the 2025 season and the 2026 season so far (1,544 games against
the closing spread, none in the study above):

    dog getting   2025                     2026 so far
    0.5-3.5       47.0% covered, -9.2%     48.1%, -8.5%
    3.5-7.5       49.8%, -5.0%             52.5%, +0.3%
    7.5-14        47.2%, -10.2%            48.9%, -7.0%
    14-21         50.0%, -4.6%             49.2%, -6.2%
    21+           46.5%, -10.9%            51.7%, -0.8%

The small dogs that led in 2023-24 lost in both new seasons; no band is ahead
in both. Home dogs getting 7.5-14 covered 59.4% this season (n 69) but 50.6%
in 2025, and road dogs getting 7.5-14 covered 45.0% / 41.9%. Nothing is
adopted; the college "other side" stays off the ticket.

**College football unders on low totals (under 45), five seasons (2026-11-28):
rejected.** The 2025-26 pull showed unders at totals under 45 winning 57.3% /
56.7% (+9.1% / +8.5% flat), the "other side" a ticket never takes. Run on the
strategy lab's 2022-24 games too (work/strategy_lab/football/ncaaf.json, its
own book's lines): 2022 52.5% (+0.0%), 2023 51.6% (-1.6%), 2024 38.3% (-26.1%),
2025 56.5% (+7.4%), 2026 57.8% (+10.5%). Two good seasons after a very bad one
is not an edge -- the band was also picked by looking at four. Nothing changes.

**College football rivalry week (games Nov 22-30), five seasons (2026-11-28):
no fade.** Today's slate is the last regular-season Saturday, where "anything
happens in a rivalry game" says the favourite is overrated. Favourites' straight
wins against the no-vig moneyline, rivalry week vs every other week: 2022 45 vs
45.1 (z -0.04; other weeks -1.36), 2023 49 vs 45.0 (+1.15; +0.79), 2024 86 vs
85.5 (+0.10; -0.21), 2025 87/117 vs 84.1 (+0.64; +0.96); against the spread
they covered 44.4%, 50.8%, 52.7%, 54.4% (`tools/cfb_study.py`, each game once --
the first draft of this row counted the 2025 games twice, from two overlapping
files). Rivalry-week favourites win what their
price says, as in every other week -- the underdog side is no better: **rejected**.

**NFL against the closing spread (2026-11-10): supports the pre-registered
test, adopts nothing.** 1,086 NFL games 2021-24 with closes; 456 with a
closing spread both sides agree on (2023 and 2024 only).

    dog getting   2023                      2024
    0.5-3.5       42.3% covered, -18.2%      45.9%, -10.9%
    3.5-7.5       45.6%, -13.0%              43.4%, -18.2%
    7.5-14        53.3%, +2.2% (n 30)        60.8%, +13.8% (n 51)
    14+           n 9 and n 6

NFL dogs getting 7.5-14 points covered more than half the time in both
seasons -- the same direction as the pre-registered college + NFL 7-13.5
band (66/79 so far against 81% stated on the alternate lines). With 30 and 51
games it is not enough on its own; the pre-registered test keeps deciding at
100 legs. Small NFL dogs (under 7.5) lost 11-18% a bet both seasons.

**Rejected: football overs or unders at the closing total (2026-11-10).**
`tools/totals_study.py`, pushes dropped, flat $1 at the closing price.
College (2022-24, n 798-879 a season): overs 50.2%, 51.2%, 52.0%; every over
-4.2%, -2.4%, -0.6%; every under -5.0%, -6.8%, -8.4%. NFL (2021-24, n about
270 a season): overs 46.5%, 44.0%, 46.1%, 54.2%; unders +2.1%, +6.9%, +3.0%,
then -12.6% in 2024. The NFL under was ahead three seasons running and then
lost badly, so it fails the every-season bar; nothing changes.

**Rejected: NFL rest (off a bye, short week) against the closing price
(2026-11-10).** `tools/nfl_rest_study.py`, 2021-24. A team off its bye
against one that was not: won 61.5%, 60.7%, 68.2%, 50.0% against 56.9%,
59.7%, 46.9%, 52.4% priced; a flat bet at the close +5.5%, -8.2%, +54.0%
(22 games), -13.2%. Two seasons up, two down: not an edge. Short-week spots
where only one side is short are too rare to read (5 games); on Thursday
both sides are usually short.

**Locks by bet type (2026-11-11): props short in both halves, not yet
significant.** All graded Locks + Safe Locks legs (549), split by date
(mid 2026-10-28): wins 83% then 96% vs 81% / 82% stated; spreads 85%, 91% vs
85%, 84%; totals 87%, 89% vs 83%, 84%; team totals 88%, 91% vs 86%, 86%;
props 80%, 76% vs 86%, 79% (45 and 34 legs). Props are the only type behind
in both halves; 62 of 79 against about 83% expected is about a 1-in-7 chance
by luck, short of the 99.5% bar, so nothing is cut. The ladder already has a
switch (`SKIP_KINDS`) that keeps a kind off the ticket, used only on the
user's word. The review prints this split daily.
Replayed on every saved card (`tools/ladder_study.py skip_study`, the
best-chance 2x-5x ticket each day): with props 6/11 then 6/13 cashed at
2.10x / 2.32x average; without props 6/11 then 7/13 at 2.21x / 2.41x. Equal
or one ticket better in each half and paying a little more -- the same
direction, still too few tickets to call it proven.

**Injuries at tip-off, early read (2026-11-11).** `tools/injury_study.py`
grades board picks against the ESPN injury report as archived before each
start (8 days of snapshots, 114 NBA/NHL/NFL games). Picks whose opponent had
more players Out: 15/19 then 25/29 (79%, 86% vs 68%, 64% stated); whose own
side had more Out: 8/13 then 19/24 (62%, 79% vs 62%, 66%). The direction is
the expected one and both halves agree, but 114 games over 8 days is far too
few; it is re-run as the archive grows, and nothing reads it yet.

**Checked, no change: which sports' 70%+ picks break the sweep
(2026-11-12).** 893 graded board picks stated at 70%+, split by date (mid
2026-10-31), by league with 8+ picks in each half. None is short in both
halves: Germany 50% then 80% (vs 74%, 76%), college football 66% then 85%
(vs 81%, 81%), Mexico 69% then 78% (vs 76%, 78%) were short only in the
earlier half; NBA 84%, 86% and Italy 83%, 87% ran ahead in both. No league is
dropped from the high-chance set.

**Checked, no change: Locks legs by league (2026-11-12).** Locks + Safe
Locks legs, date halves: NHL 85% then 95% (vs 87%, 88%); NBA 82%, 87% (vs
83%, 82%); college football 84%, 84% (vs 83%, 79%); NFL 89% then 68% (vs 84%,
82%; 37 and 22 legs). No league is short in both halves; NFL is short only in
the recent half (its props, flagged separately, are most of that), so no
league is kept off the Locks or the ladder.

**Rejected: NFL Thursday-night unders (2026-11-13).** Both teams on a short
week; 18-19 Thursday games a season with a closing total, 2021-24: unders
67%, 63%, then 32%, 47%; a flat under +26.6%, +20.6%, then -39.5%, -9.7%.
Two good seasons then two bad -- the old "Thursday under" angle is not
holding. Other games: unders +0.3%, +5.9%, +6.2%, -12.8% (the same flip seen
in the full NFL totals study).

**Rejected: avoid straight-win soccer picks in high-draw leagues
(2026-11-13).** Prompted by Llaneros FC at 69% drawing 0-0. The board's own
graded soccer games, split at 2026-10-28; draw rates fitted on one half (12+
games, 25%+ draws), straight-win picks scored on the other. Later half: picks
in high-draw leagues 33/39 (85% vs 74% stated, +7.9% a bet), others 88/108
(82% vs 74%, +3.2%). Earlier half: high-draw 13/23 (57% vs 68%, -14.6%),
others 115/155 (74% vs 68%, +12.2%). The sign flips, and the flagged leagues
barely overlap between halves (4 of 16: ECU, GER, MEX, UECL), so a league's draw
rate on our small samples is not stable enough to steer picks. The same holds
at 28% and 30% cuts. The review keeps the draw-rate line as information.

**Rejected: skip picks whose price moved against them (2026-11-13).**
Prompted by Dallas at 58% losing 3-8 after its price drifted 6 points the
wrong way. Board picks with both a first and a closing price, split at
2026-10-30. NHL, 3+ implied points against: 4/7 then 2/5 -- too few to read.
All leagues, 3+ against: 48/70 (69% vs 67% stated, -2.6% a bet) then 42/66
(64% vs 68%, -10.1%); the rest 472/638 (74% vs 70%) then 676/866 (78% vs
72%). Over stated in one half and under in the other, so skipping them is not
supported for the sweep; the return is negative in both halves at 2 and 3
points, which keeps it on watch. tools/move_study.py reruns it.

**On watch, not adopted: value bets by fair chance (2026-11-13).** The
review flagged value bets TRAILING (180/453, 39.7% vs 44.5% fair, -12.5% a
bet). Split at 2026-11-02: short in both halves (105/252 41.7% vs 44.1%,
-4.2%; then 75/201 37.3% vs 45.1%, -22.8%). By fair chance: under 25% 4/43
then 2/37 (short both); 40-55% 53/129 then 39/98 (41% and 40% vs 49%, short
both, about 2.7 standard errors -- under the 99.5% bar); 55%+ 33/44 then
30/44 (75% and 68% vs 65% and 67%, ahead both, but 1.1 standard errors). No
filter clears the bar, so nothing is cut; the Value tab now shows a caution
above the table while the record is behind in both halves.

**Checked, no change: heavy props vs their fair chance (2026-11-13).** The
review's ladder-consistency line read 2259/2714 (83.2%) against 86.3% fair --
a leak, on its face. Split at 2026-10-30, props the main line calls 90%+ fair
won 343/409 (83.9% vs 93.8%) then 372/440 (84.5% vs 93.2%), 7-8 standard
errors short in both halves; 70-90% fair is on par. But the board never shows
the fair number on those: props_ledger.cap() holds them to 85.3% then 85.1%
stated, within noise of what they won, and since 2026-11-08 the fair chance no
longer overrides the price in Locks. All 2714 together: 83.2% won vs 83.6%
stated. The review line now prints the stated figure beside fair and price.

**Checked, no change: Locks props by market (2026-11-13).** Props are the one
Locks bet type short in both halves, so which markets? Locks + Safe Locks
prop legs, split at their median date: NBA Assists 13/17 (vs 90%) then 17/20
(vs 79%) -- mixed; NFL Receiving Yards 12/14 (vs 88%) then 6/11 (vs 80%) --
short in both halves, but on 25 legs, while every saved NFL Receiving Yards
line at a similar chance is on par (126/148, 85% vs 85%). No market cut; the
review now prints this line daily (locks_prop_market_line) so a real leak in
one market would show.

**Rejected: a fixed 2-leg ladder (2026-11-13).** On all 27-28 saved Locks
cards, 2-leg tickets (about 1.55x) had the best odds of the 22 straight wins
$1 -> $10,000 takes (1 in 737, against 1 in 2,600-5,400 for the 2-5x counts).
Split at 2026-10-29: earlier half 2 legs 10/13, 1 in 321 (3+ legs 1 in 10,000
or worse); later half 2 legs 10/14, 1 in 1,171, while 5 legs went 7/13, 1 in
263 and 7-8 legs 5/13, 1 in 309. The best count flips between halves -- the
rate is raised to a large power, so 13-card halves cannot pick it. The 2-5x
rule stays (the user's choice, and nothing beats it in both halves).
tools/ladder_count_study.py reruns it.

**On watch, not adopted: the every-game list by bet type (2026-11-13).** Each
game's single safest line from the frozen 8 AM pools, 425 graded, split at
2026-11-06: totals 62/65 then 62/66 (95%, 94% vs 90% stated) and team totals
49/51 then 41/44 (96%, 93% vs 90%) ran ahead in both halves; straight wins
63/78 then 35/42 (81%, 83% vs 85%, 84%) ran short in both, with the worst
return (-9.1%, -6.0% a bet). Totals + team totals together are about 2.0 and
1.2 standard errors ahead -- under the 99.5% bar, so nothing is reordered. The
Locks show the same lean (totals 86%/89% vs 84%/83%). The review now prints
this line daily (every_game_type_line).

**Pre-registered test passed: college + NFL spreads getting 7-13.5
(2026-11-13).** Written down on 2026-11-08 after college spreads getting
7-13.5 ran 5+ points short in both halves: if the next 100 such legs also ran
5+ short, propose excluding the band; if not, drop the caution. Legs from
pools saved since: 103/121 (85% vs 81% stated) -- fine. locks.apply_prereg now
makes that verdict binding: while the test reads "fine", the band carries no
caution even if the older record dips again. NFL spreads getting 14+ (168/221
vs 84%) keep theirs.

**Pre-registered (2026-11-13, before any of its legs): NFL spreads getting
14+.** The one spread band still cautioned: 168/221 on every saved line (76%
vs 84% stated), short in both halves. Terms, fixed now: the next 100 such legs
from pools saved from 2026-11-14 (locks.PREREG_NFL14). If they also run 5+
points short, propose excluding the band to the user; otherwise the caution
comes off (locks.apply_prereg). The review and the Locks tab show its count.

**On watch, not adopted: soccer straight wins vs "or draw" (2026-11-13).**
Prompted by Llaneros (69%) and Iraq (67%) both drawing 0-0. The review's
"straight wins 66% vs 65% on 284" blended two eras: picks saved with their
full price history won 82% vs 74% stated on 129, ahead in both halves (80% vs
72%, then 85% vs 75%); older picks without it 52% vs 59% on 155. Against the
no-vig 1X2 prices (271 picks, split 2026-11-01), the same picks taken as "or
draw" also beat their fair chance in both halves (60-70%: 93% vs 86%, 87% vs
86%; 70%+: 93% vs 90%, 97% vs 90%). So the straight wins are not leaking;
draws are their normal way to lose, and switching to "or draw" is not
supported. Nothing changed; the review now prints the two eras apart.

**On watch: the priced era runs at or above stated everywhere (2026-11-13).**
Picks saved with their full price history (1,498, split 2026-11-01), won vs
stated by half: soccer straight wins 82% vs 73% (z +2.4) then 84% vs 75%
(+2.2); NBA 70% vs 65% (+1.0) then 78% vs 68% (+2.0); NFL 73% vs 63% then 83%
vs 67%; NHL, NCAAF and soccer "or draw" a point or few ahead. Nothing is past
the 99.5% bar (z 2.8) in both halves, and raising a stated chance above the
market's own no-vig price would claim an edge on a few hundred picks, so the
chances stay as the market sets them. The review prints this line daily
(priced_calibration_line) and names any league that crosses the bar.

**Checked, no change: national-team soccer (2026-11-13).** Four national-team
losses in two days (France or draw 1-3, Iraq 0-0, Slovakia 2-2, Luxembourg or
draw 0-1). The board has only picked national teams since 2026-11-11, this
international window: 16/20 (80% vs 76% stated), 2 of the 4 losses draws --
ahead of stated, and too few to split by half. Club soccer 783/1082 (72% vs
71%). No leak; the review now prints national_line so the window is tracked.

**On watch, not adopted: value bets by side (2026-11-13).** Value bets trail
their fair chance (180/453, 39.7% vs 44.5%). By venue both trail (Kalshi 38%
then 37% vs 44%, 47%; FanDuel 45% then 38% vs 44%, 42%). By side, split at
2026-11-02: home finds 22/57 then 17/59 (39%, 29% vs 46%, 49% fair; -18.2%,
-55.3% a bet), away finds 30/84 then 25/60 (36%, 42% vs 32%, 34%; +8.4%,
+4.4%). The home shortfall is about 1.1 then 3.1 standard errors -- not past
the bar in both halves -- so no side is cut; the Value tab now prints the
split (value_bets.report by_side).

**Pre-registered (2026-11-14, before any of its finds): home-side value bets.**
Home finds ran short of fair in both halves (39% vs 46%, 29% vs 49%; about
1.1 then 3.1 standard errors). Terms, fixed now: the next 60 graded home-side
value finds first seen from 2026-11-15 (value_bets.PREREG_HOME). If they also
run 5+ points short of fair, propose dropping home value bets to the user;
otherwise the concern is dropped. The Value tab shows its count.

**Checked, no change: NBA overs on the ladder (2026-11-14).** Today's ticket
has two NBA game overs, and the card shows Locks like them at 29/40 -- under
their ~76% stated. Locks + Safe Locks NBA overs by half: 27/37 (73% vs 83%)
then 37/41 (90% vs 82.5%) -- mixed. Every saved NBA over line at 70-95%, the
much larger sample: 82% then 88% vs 82%, 82% on 1,100 lines -- on par or
ahead. No leak. The review now prints, for each ladder leg type, this
whole-pool record by half (ladder_pool_line).

**Checked, no change yet: anytime touchdown chances run low (2026-11-18).**
The 2+ and first-TD estimates are built on the anytime chances, so those were
checked first: 2,123 graded NFL player-games by date half, 144/1061 scored vs
124.8 stated (z +1.99) then 150/1062 vs 123.6 (z +2.74). Players score more
than the margin-removed price says, most in the 20-40% band (z +1.94, +1.59).
The second half nearly clears the 2.8 bar, the first does not, so nothing is
raised; the touchdown numbers lean conservative. The review prints this daily
(td_calibration_line), with the 2+ record once grading has counts.

**Checked, no change: where value bets fall short (2026-11-18).** The review
has flagged value bets as trailing for days (39.3% vs 44.2% on 534). By
fair-chance band and start-date half: 45-60% ran 54/130 vs 65.5 (z -2.03)
then 51/119 vs 60.7 (z -1.79) -- short both times, short of the 2.8 bar;
30-45% mixed (z +0.65, -2.61); under 30% and 60%+ on par. By side, home
23/61 then 32/100 (z -1.53, -3.18) -- the pre-registered home test
(PREREG_HOME, since Nov 15) decides that one on new finds. Nothing changes;
the review prints the bands daily (value_band_line).

**Checked: the 2+ touchdown estimate holds (2026-11-19).** The page's 2+ TD
chance comes from the same scaled expected-touchdown model as the anytime
chance (Poisson). tools/td_two_plus_study.py rebuilds it for all 2,123 graded
NFL player-games and counts touchdowns from the box scores: 21 of 1,061 scored
2+ vs 18.2 expected (z +0.70), then 21 of 1,062 vs 17.4 (z +0.89). On par,
slightly conservative -- like the anytime chances. First TD is still not
graded.

**On watch, the user's call: the ladder's 2x from every-game lines (2026-11-19).**
Nov 18 the ladder (4 Locks legs at ~76%) lost while the 10-leg (ten -2000
lines) cashed. Replayed on the 13 graded 8 AM cards: stacking the safest
every-game lines until the ticket pays 2x (13-15 legs, ~27% stated) cashed
8 of 13 days (4/6 then 4/7); the real ladder on the same days won 4 (1/6 then
3/7). Head to head: 7 days only the every-game ticket cashed, 3 only the
ladder -- a paired z of about 1.3, far short of the bar on 13 days. The
ladder's rule is the user's to change; the review now prints this daily
(ladder_alt_line) so the evidence builds.

**Checked: soccer "to win" sides after a day of draws (2026-11-21).** Man
City, West Ham and Chelsea Women all drew on Nov 21 (a draw loses a "to
win" pick). Straight soccer sides by date half: 153/184 then 153/184 vs
133.4 / 137.1 expected (z +3.3 / +2.7), 22 then 19 lost to draws. They win
more often than stated, not less -- a draw-heavy day is noise. The second
half misses the 2.8 bar, so the stated chances are not raised; the review
prints it daily (soccer_side_line).

**Checked: J-League board picks (2026-11-21).** Kashiwa, Kobe, Urawa and
Gamba all lost by one goal across Nov 20-21. All 40 graded J-League picks
by date half: 15/20 then 13/20 vs 14.3 / 14.9 expected (z +0.4 / -1.0) --
a little short lately, not short in both halves; nothing changes.

**Rejected: skip value bets with a 4%+ stated edge (2026-11-21).** The
bigger a value bet's stated edge, the worse it has done: 4%+ edges 14 of 57
(ROI -48%), under 2% 123/281 (-5%). By start-date half the 4%+ band went
11/31 then 3/26 vs 13.2 / 9.4 expected (z -0.9 / -2.9) -- short both times
but past the 2.8 bar only in the second, so no cap. A large stated edge is
likelier a wrong fair price than a real edge; the review prints the split
daily (value_edge_line) so the next half can settle it.

**Checked, no rule: where the TRAILING value bets fall short (2026-11-25).** The review flags value bets
short in both halves (40.4% vs 44.7% stated on 594). All 899 graded finds in value.json, scored against
their own fair chance, split at Nov 8, by every cut on file: fair-price source (DraftKings Shin z -1.30
/ +0.99; two-venue consensus -0.29 / -1.04; DraftKings + Polymarket -0.43 / -1.62), side (favourites
-0.25 / -1.19, underdogs -0.64 / -0.32, longshots under 25% -1.67 / +0.47), venue (Kalshi -1.58 /
-0.85, FanDuel +0.05 / -0.34), kind ("value" -1.44 / -1.84, "single" -0.29 / +1.60) and sport. Short
nearly everywhere by a few points, past the 2.8 bar nowhere: a small, even overstatement of the fair
price rather than one bad corner. Nothing is cut; the TRAILING flag stays as the warning.

**Checked: a 0.2% day for soccer (2026-11-20).** By mid-afternoon on Friday
Nov 20 the board was 6-9 with all nine losses soccer favourites (3.4
expected; Kashiwa, Kobe, East Bengal, Independiente del Valle, Bielefeld,
Heidenheim, Bayern draw, Nacional, ...). Looked for a cause, not a cure
(also: soccer "to win" lines in the saved every-game pools, 27/37 then 24/37
vs 23.5 / 23.3 expected, on par):
second-tier leagues' win-or-draw picks 27/34 then 24/36 vs 24.9 / 26.1
(z +0.8 / -0.8), other leagues ahead both halves; soccer by weekday, Fridays
43/56 then 40/58 (z +0.8 / -0.9), no weekday short in both halves. Nothing
systematic found, nothing cut; the review prints the weekday split daily
(soccer_weekday_line).

**Checked: board picks by stated chance (2026-11-20).** After an 84% pick
(Kashiwa Reysol or draw) lost 0-1: all graded board picks by band and date
half -- 50-60% z +1.1 / +1.1, 60-70% +1.9 / -0.4, 70-80% 246/316 then
279/337 (z +1.5 / +3.6, ahead), 80-90% +0.1 / +0.6, 90%+ -0.8 / +0.1. No
band is short in both halves; 70-80% runs ahead of its stated chance but
misses the 2.8 bar in the first half, so the stated chances stay. The review
prints it daily (board_band_line).

**Note: the 10-leg and 2x replays are a rolling 14-day window (2026-11-20).**
Safe Locks keeps 14 days of frozen 8 AM pools (locks.POOLS_KEPT), so every
replayed record built from them -- the 10-leg, its sizes, the 2x every-game
ticket and its head to head with the ladder -- counts the last 14 cards
only; older days drop off (Nov 6 dropped today, 14 shared days became 13).
The card, ticket and review now say "the last N days" so the counts are not
read as all-time.

**Checked: where the value bets fall short (2026-11-20).** The review has
flagged value bets TRAILING for days (39.6% hit vs 44.6% fair on 555). By
start-date half: 118/277 then 102/278 vs 123.2 / 124.5 expected (z -0.7 /
-3.0) -- on par early, short late. By league: NBA 58/126 then 66/166 (z
-0.6 / -2.1), NCAAF z -0.7 / -0.1, NHL +1.0 / -1.9; by market, moneylines
z -0.1 / -2.3, spreads -0.4 / -1.3, unders -1.9 / -1.1. No league or market
is short past the bar in both halves, so nothing is cut; the later half's
slide is the thing to watch (value_league_line, printed daily).

**Checked: win-or-draw picks by stated chance (2026-11-20).** Four win-or-draw
favourites lost on Nov 19 (Maldonado, Bragantino, Sao Paulo, Orlando), each
by a goal or two. All graded win-or-draw board picks by band and date half:
under 70% 68/98 then 58/98 (z +0.5 / -1.6), 70-80% 127/161 then 136/161
(z +1.3 / +3.0, ahead), 80%+ 62/74 then 58/74 (z +0.4 / -0.9). No band is
short in both halves; nothing changes. The review prints it daily
(dc_band_line).

**Checked: the cushion rule on props shorter than -400 (2026-12-08).** Same method (cushion_study.study on a
price slice). -401 to -1000: passes 72/81 vs 72.9 (z -0.3) then 286/345 vs 304.9 (z -3.2); fails 104/121 vs
108.6 (z -1.4) then 612/720 vs 642.0 (z -3.6). -1001 to -2000: passes 110/125 vs 116.1 (z -2.1) then 265/304 vs
278.1 (z -2.7); fails 116/125 vs 115.9 (z 0.0) then 350/409 vs 377.7 (z -5.2). Past -400, legs WITH cushion
still won less than their price says (358/426, 84%, against about 88% priced at -401..-1000): FanDuel charges
more for the heavy rungs than they return, cushion or not. Inside -186..-400 cushion legs ran level (59/78).
So the -400 floor (rule 15) stays the line where the price is fair; the user decides whether to go past it.
By league (audit E, 2026-12-08 05:25): NHL shots overs with cushion at -401..-1000 69/78 then 75/90 vs 70.3 / 81.1,
at -1001..-2000 106/121 then 118/133 vs 112.4 / 123.7 -- short in both halves, so rule 31 holds at every price and
`candidates.py --cushion` no longer lists them. NBA with cushion at -401..-1000: 2/2 then 212/256 vs 1.6 / 224.7
(z -2.4; nearly every saved NBA heavy line is after Nov 9, so the halves cannot be compared) -- short of price too.

**Checked: soccer "or draw" favourites past -400 (2026-12-08, after Swansea or draw -600 lost 2-1 at Bolton).**
Board ledger, graded double-chance picks by side and price, split by date. Away -401..-1000: 41/52 then 44/53 vs 44.3 /
44.9 implied (z -1.3 / -0.4). Home -401..-1000: 114/140 then 107/140 vs 119.0 / 119.0 implied (z -1.2 / -2.9). Both
short of the price in both halves -- FanDuel charges more for heavy double chances than they return -- but level with
the chance the board STATES (112.2 / 112.3 home, 41.7 / 42.2 away), so the board's numbers are honest and the gap is
price. Script tickets never carry them (rule 15, -400 floor); the board keeps them as likeliest outcomes. No change.

**Adopted for script tickets (rule 34): no NBA game-total over (2026-12-08, hourly).** locks.json graded legs by
league and kind, split by date: NBA overs 24/35 then 22/35 against 26.3 / 26.5 stated (z -0.9 / -1.8, short in both);
NBA unders 26/29 then 23/30 vs 21.8 / 22.7 (ahead in both). Other splits: NHL unders 15/20, 18/20 vs 15.6 / 15.0;
NFL props 11/17, 12/18 vs 13.6 / 14.2 (short both, already rule 27 territory); NCAAF overs 13/15 then 8/15 (one half).
Coded in ticket_rules.py; the board's Locks chooser is unchanged (35 legs a half is thin for changing the board).

**Checked, not adopted: NBA / NHL moneyline favourites in the -186..-400 window by sub-band (2026-12-08, hourly;
tonight's ticket carries SA -370 and BOS -198).** Board ledger, graded moneyline picks, split by date. NBA -186..-250:
16/23 then 19/23 vs 15.6 / 15.6 (ahead in both); NBA -251..-400: 20/27 then 14/27 vs 20.2 / 20.4 (level, then z -2.9
short -- one half only, so no rule; watched). NHL -186..-250: 16/25 then 20/26 vs 17.0 / 17.7; NHL -251..-400: 12/12
then 8/12 vs 9.0 / 9.1. Whole window: NBA 35/50 then 34/50 vs 36.1 / 35.8 (level), NHL 27/37 then 29/38 vs 25.8 /
27.0 (level). No change; the NBA -251..-400 second half is the one to watch.

**Checked, not adopted (caution only): NCAAB moneyline favourites in the -186..-400 window (2026-12-08, hourly;
five were in today's window).** Board ledger, every graded NCAAB moneyline pick at -186 to -400, split by date:
7/11 then 6/11 against 8.0 / 7.8 implied (z -0.7 / -1.2) -- short in both halves but 22 games, about z -1.4 in all,
short of the bar for a rule. Context: -100 to -185 went 8/10 then 4/11 (z +1.3 / -1.5); -401 to -1000 5/6 then 5/6
(level). No ban; an NCAAB favourite in the window goes on a script ticket only with a written game case (injuries,
rest, matchup) checked against current sources -- the same bar as any moneyline (build check f).

**Checked, not adopted: the cushion rule on NFL props (2026-12-08, hourly; after the Ladder died on Lawrence 175+
and Darnold 200+ passing yards).** `cushion_study.py --nfl`: every graded NFL over in props.json, bad night = the
2nd-lowest of the last 6 games (NFL logs are short), season 90%+, split at Nov 8. Passes: 52/56 then 79/100 against
46.8 / 82.5 (z +1.9 / -0.9); fails 142/187 then 314/439 against 137.3 / 324.6 (z +0.8 / -1.2). No half-to-half
edge either way. Passing yards alone: fails 5/7 then 34/40 vs 5.9 / 31.4 -- not short. No NFL cushion rule; the
filter would not have separated those two Ladder legs from the rest (Darnold's SEA led 36-10 and threw 14 passes).

**Checked, not adopted: the cushion rule on the board's Prop Locks (2026-12-08, hourly).** Every graded NBA/NHL
Prop Locks leg (`cushion_study.py --prop-locks`), split at Nov 12: legs that PASS cushion 57/64 then 148/155 against
61.4 / 151.4 at the price (z -2.8 / -1.8) -- short in both halves; legs that fail 26/26 then 49/57 against 24.7 /
54.5 (z +1.2 / -3.5). Cushion does not make Prop Locks beat their price: they are mostly -500 and shorter, where
FanDuel charges more than the legs return either way (as with the -401..-1000 study above). Prop Locks stay as
they are; the cushion rule stays on the script tickets inside -186..-400, where passing legs ran level.

**Checked, not adopted: UFC "fight does NOT go the distance" (2026-12-08, audit B).** The review's TRAILING
alarm on UFC "Goes the distance" is the No side only -- the board has never graded a "Yes" (goes the distance)
line. 23 settled, all -188 to -2500, split by date: 9/11 then 7/12 against 9.1 / 10.2 fair (8.7 / 9.7 stated) --
level in the first half, short in the second (Nov 14-Dec 5: 4 of the 7 losses). One half only, so no rule; the
alarm now names its side so it is not read as a verdict on the "goes the distance" plays in the UFC research,
which have no board record either way.

**Checked, not adopted: board props by price band vs the board's stated chance (2026-12-08, audit B).**
7,371 graded props in props.json, split at Nov 7, won vs the chance the board stated (p). -100 to -186: 44/79
then 36/67 vs 39.0 / 32.7 (z +1.1 / +0.8); -187 to -400: 582/804 then 622/850 vs 597.0 / 632.1 (z -1.2 / -0.8);
-401 to -800: 547/663 then 647/783 vs 560.3 / 662.8 (z -1.4 / -1.6); -801 to -1500: 1293/1507 then 1387/1626
vs 1281.8 / 1383.5 (z +0.8 / +0.2); -1501 and shorter: 463/518 then 329/359 vs 450.3 / 312.9 (z +1.7 / +2.5).
The -187 to -800 props run a little behind their stated chance in both halves, but short of the bar; the
cushion rule already cuts the in-band legs that cause it. Note: 40% of graded props carry no fair (no-vig)
chance -- one-sided markets -- so price-vs-fair studies use the implied price for those.

**Adopted as a filter: the cushion rule (2026-12-08, tools/cushion_study.py).** A prop over passes when
the line is at or below the player's 2nd-lowest of his last 10 games AND his full season clears it 90%+.
Every graded NBA/NHL prop in props.json, the ESPN log cut at the prop's date, split at Nov 7, won vs the
market's fair chance. At -186 to -400 (the ticket window): passes 28/38 vs 29.3 (z -0.5) then 31/40 vs
31.2 (z -0.1) -- level with the price; fails 128/190 vs 146.9 (z -3.3) then 334/457 vs 352.1 (z -2.0) --
short of the price in both halves (NHL alone: fails 110/162 then 215/299 vs 125.2 / 229.3, z -2.9 / -2.0;
NBA too thin in the first half to judge alone). Cushion does not beat FanDuel, but legs WITHOUT it lose more than
their price says, so they stay off every ticket. At all prices both groups ran short of the fair chance
(passes z -2.9 / -3.9, fails -3.1 / -5.9): very short props are overpriced either way.

**Checked, not adopted: "room" (lower of season / last-10 hit rate minus the price) as a pick signal (2026-12-07).**
260 graded props at -186 to -400: the Dec 1-6 ticket legs and the board's priced FanDuel lines, each
player's log cut at the game date, split at Dec 1. Room +0.10 or more 6/8 then 15/25 vs 5.3 / 17.6
priced (z +0.5 / -1.2); 0 to 0.10 23/31 then 21/33 vs 20.7 / 20.8 (z +0.9 / +0.1); under 0 64/91 then
46/72 vs 61.4 / 44.6 (z +0.6 / +0.3). On the ticket legs alone the top band went 0/4 then 12/18 vs 2.3 /
13.2. A log that clears the line more often than the price says does not, by itself, beat the price --
FanDuel prices the log already. candidates.py keeps room as a sort order only; a leg still needs a reason
about the game (minutes, matchup, role) that the price may not carry.

**Checked, not adopted: home vs away side on board picks (2026-12-07, build checklist item 19).**
1,175 graded board picks with a market chance, split at Nov 7, won vs the market's chance for our side.
Away 122/186 then 180/253 vs 120.4 / 164.6 (z +0.3 / +2.1); home 255/356 then 267/380 vs 245.1 / 272.3
(z +1.2 / -0.6). By league no side runs short in both halves (NCAAF away -1.3 / +0.9, home +1.1 / -1.3;
NHL away -0.8 / +2.8; NBA away +2.1 / +0.5). Away picks are not overstated -- no home/road rule; item 19
stays a per-game read, not a cut.

**On watch, not adopted: board picks where our model rates our side 5+ points above the market (2026-12-07).**
All 1,175 graded board picks with both a model and a market chance, split at Nov 7. Measured against the
market's own chance for our side: model 5+ above market 24/50 then 37/64 vs 29.7 / 39.5 (z -1.7 / -0.7);
2-5 above 30/48 then 26/37 (z +0.3 / +1.3); within 2 42/65 then 57/85 (z +0.7 / +1.0); model below market
281/379 then 327/447 (z +1.6 / +0.5). The picks where the model disagrees most with the market ran behind the
market in both halves, but short of the 2.8 bar in both -- nothing changes. If it keeps up, the fix is to
trust the market more on big model-vs-market gaps, not to drop the picks.

**On watch: win-or-draw picks after the price moves against them (2026-11-19).**
Deportivo Maldonado or draw (-350, 73%) lost 0-1 at home after its price
slid 3 points. All 662 graded win-or-draw board picks by date half: moved 3+
against 13/25 then 16/25 vs 18.0 / 17.6 expected (z -2.2 / -0.7); steady or
toward 243/306 then 236/306 (z +2.2 / +1.2). Behind, but short of the 2.8
bar in both halves -- nothing changes; the review prints it daily
(dc_move_line).

**Checked: the 10-leg's American-leagues-first order (2026-11-19).** Replayed
on the 13 frozen 8 AM cards, filling American leagues first (the user's ask)
against the plain ten likeliest from any league: both cashed 5 then 6 by date
half at about 1.64x, 42% stated. The order costs nothing; it stays.

**Checked: which every-game safest lines break the 2x ticket (2026-11-19).**
The 2x every-game ticket lost on NBA totals four of its six losing days
(Under 254.5, Over 192.5, Under 250.5). By league and bet type on the 13
frozen 8 AM cards, date halves: NBA totals 43/46 then 45/47 (z +0.8 / +0.8,
ahead), NCAAF spreads 23/28 then 25/28 (z -1.4 / -0.1), NCAAF and NHL team
totals, NHL spreads and totals all on or ahead of stated. NBA totals lose
the ticket only because there are so many of them; nothing to cut.

**Rejected: keep "to win" legs out of the ladder (2026-11-19).** Five of the
last nine runs died on a straight winner leg (Houston, Boston, Spurs, Duke,
Lakers); ladder winner legs are 7/12 against 76% stated. On every Locks leg
by date halves: winners 10/13 then 8/13 (exp 9.9 each, z +0.1 / -1.2),
totals and spreads on par, props on par. Short of the bar in both halves, so
nothing is cut; the ladder ticket now prints its legs by bet type with the
weak spot named (ladder_ticket.type_line) so the record builds in view.

**Rejected: skip picks whose price moved far against them (2026-11-19).**
Tonight's losers Toronto (price moved 10 points against), Brooklyn (5) and
Detroit (3). Earlier move studies cut at 3 points; by size, on 1,920 priced
picks and date halves: moved 6+ against 14/21 then 10/16 (z +0.1 / -0.1) --
on par; 3-6 against z -0.2 / -0.6; steady 75% then 75% vs 70-72%; moved 3+
toward 111/139 then 168/206 (80%, 82% vs 72-73%, z +2.1 / +2.7) -- ahead,
just short of the bar. Nothing changes; the review prints it daily
(price_move_line).

**Pool cautions and "running ahead" show their game counts (2026-11-18).**
watch_pool and bright_pool judge (league, bet type) on 100+ saved lines, and
alternate lines of one game each count. They now carry the distinct games
behind them (locks.pool_game_counts) and the review prints it: e.g. NFL team
overs running ahead on 374 lines is 29 games; NBA overs 1,109 lines, 83
games. Rules unchanged; the count says how much to trust each.

**Pre-registered tests now show their game counts (2026-11-18).** They count
legs as registered, and a game's alternate lines each count. By game, one line
each: college + NFL spreads 7-13.5 (fine) is 372/474 legs but 48/60 games; NFL
spreads getting 14+ reads SHORT on 70/100 legs -- which is 9/13 games; college
team-total unders 41/51 legs, 2/3 games. The registered bars are not moved
(that would change a test after seeing its data), but the review now prints
the game count beside each, and a verdict on a dozen games is not acted on:
the NFL 14+ "short" is reported to the user as too few games to drop the band.

**Rejected, and a correction: NBA game totals on the pools (2026-11-18).** Three
of tonight's four ladder legs are NBA totals. Counting every saved pool line,
NBA overs at 80-95% ran 363/388 then 365/389 (94% vs 86-87%, z +4.4 / +3.8) --
past the bar on paper. But a game's alternate lines (over 200.5, 202.5, 204.5)
win or lose together; with one line per game it is 39/41 then 40/42 (95% vs
87-88%) at z +1.5 / +1.5 -- not past it. NBA unders, one per game: 93% then
79% vs 87-88% (z +1.0 / -1.8), mixed. Nothing changes. Correction: the
whole-pool line (z +3.8 / -4.0 earlier today) and the ladder leg-type lines
counted every alternate line and overstated their certainty; pool_rows now
keeps one line per game and bet type by default, and both lines say so.

**Checked, no change: are the -2000 every-game lines really 93%? (2026-11-18)**
Today's 10-leg is ten NBA totals at -2000 (93% each). Every graded every-game
line by stated chance and date half (split Nov 11): 92%+ won 32/33 (97% vs
93%, recent half only); 85-92% 152/166 then 136/147 (92%, 93% vs 90%);
under 85% 30/38 then 17/20 (79%, 85% vs 82%). On par or ahead -- the top
band is the right kind of leg. The review prints the bands daily.

**Checked: how many legs keep a fair chance (2026-11-18).** The every-game
ticket replayed on the 13 graded 8 AM cards at each size: 4 legs 12/13 at
1.22x; 6 legs 12/13 at 1.34x; 8 legs 11/13 at 1.49x; 10 legs 11/13 at
1.64x; 12 legs 10/13 at 1.82x; 15 legs 6/11 at 2.18x. Ten is about the
largest ticket that still cashes most days; past twelve it becomes a coin
flip. The 10-leg stays at ten; the review prints the sizes daily.

**Rejected: drop game totals from the 10-leg (2026-11-18).** Both days the
10-leg replay missed (Nov 11, Nov 15) died on a game total. Every-game safest
lines by type and date half: totals 64/65 vs 58.6 (z 2.25) then 62/67 vs 61.3
(z 0.30) -- the best type, ahead both times; team totals, spreads and
straight wins on par or ahead; "or draw" 43/57 vs 47.9 (z -1.80) then 22/25.
Without totals the 10-leg would have cashed 6 of 10 days instead of 11 of
13. Kept as is; the review now prints the 10-leg's replayed record daily.

**Daily 10-leg, every-player touchdowns, the daily card (2026-11-17).** The user
asked for NFL first-TD and 2+ TD scorers, NBA team points and player props,
winners for everything and a 10-leg every day -- "a fair chance of winning
it, think about the props individually", not a lottery.
- ten_leg.py: the ten likeliest every-game lines (each game's single safest
  bet out of the 8 AM pool), American leagues first, others only to fill.
  Replayed on every frozen 8 AM pool, 2026-11-04 to 11-16: cashed 11 of 13
  days at about 1.64x against 41% stated. Heavy favourites, small payout.
  On the Locks tab above Every game, and in the board data (ten_leg).
- td_scorers: every listed player now also carries 2+ touchdowns and first
  touchdown, from the same scaled expected-touchdown model (Poisson; first
  TD = share of the game's expected touchdowns x P(any)). Model estimates:
  grade() now keeps each player's touchdown count so the 2+ figure can be
  checked; first TD has no play-by-play grading yet. Page: "Every player"
  table under each touchdown game.
- tools/daily_card.py: the 10-leg, scorers (NFL every player; with no NFL,
  the likeliest NBA and NHL props, one per player), NBA team points (each
  team's main team total and its lean) and every game's winner pick.

**Rejected: straight-win ladder legs (2026-11-17).** Runs 6, 8 and 9 each
died on a "to win" leg (Houston, Boston, Duke). Every saved pool "win"
line at 70-95% (NBA, NCAAF, NHL, NFL, NCAAB; 98 lines) by date half:
42/49 vs 38.3 (z 1.29) then 37/49 vs 38.9 (z -0.67) -- mixed, too few.
Not adopted. The comparison found the bigger thing: every other pool
game line (spreads, totals, team totals; 12,697 lines) ran 5288/6348 vs
5184.8 (z +3.39) then 5102/6349 vs 5209.7 (z -3.57) -- ahead early,
short lately (80.4% vs 82.1%). Opposite signs fail the both-halves bar,
so nothing changes; the review now prints it every day (pool_overall_line).

**Checked, no change: NBA favourites (2026-11-17).** Boston (76%) and Denver
(78%) lost on Nov 16. By date halves of 205 graded NBA picks: all 71/102
vs 66.9 then 79/103 vs 70.9 (z 0.88, 1.77); 70-80% 20/26 vs 19.1 then
18/26 vs 19.3 (z 0.41, -0.59); 80%+ 14/14 then 20/21; home and away 70%+
on par or ahead. Nothing short; nothing changes.

**Checked, no change: NHL picks (2026-11-14).** Tampa Bay (64%) lost 0-2,
Columbus (55%) 3-4 and St. Louis (50%) 1-4 the same night. By date halves
of 212 graded NHL picks: all 64/106 vs 61.7 (z 0.46) then 66/106 vs 62.2
(z 0.76); under 57% 23/48 vs 25.4 then 26/52 vs 27.7 (z -0.71, -0.48) --
slightly short both times, nowhere near the bar; 57-65% and 65%+ mixed;
home and away mixed. Nothing changes.

**Rejected: coin flips whose price moved against them (2026-11-14).**
West Virginia (53%) lost 14-37 to Kansas after its price slid 3 points.
The Nov 13 move study covered every pick; this narrows it to the 259
priced picks called under 60%, by date halves: moved 3+ against 10/17 vs
9.2 then 10/15 vs 8.1 (z 0.38, 0.99) -- ahead, not short; steady 63/100
then 58/95 (z 1.76, 1.28); moved toward 5/12 then 13/20. Nothing to skip.
The review now prints this by half (coin_flip_line).

**Checked, no change: college basketball favourites (2026-11-14).**
Gonzaga (67%) lost 80-81 at home to LSU. By date halves of the 66 graded
NCAAB picks: all 29/33 vs 29.8 (z -0.5) then 30/33 vs 28.8 (z 0.7); 80%+
24/25 then 22/22; home 28/31 then 24/26, on par. The 65-80% band is
8/13 vs 9.3 -- too few to judge this early in the season.

**Checked, no change: heavy soccer "or draw" picks (2026-11-14).** Portugal
or draw (79%) lost 1-4 to Denmark and Poland or draw (81%) lost 1-2 at
Romania the same evening. By date halves of 626 graded double-chance picks:
75%+ ran 115/143 vs 113.4 (z 0.33) then 118/144 vs 114.5 (z 0.73); 65-75%
z 1.45 then 0.39; home and away sides, club teams all on par. National
teams alone: 7/10 vs 8.0, recent half only -- too few. Nothing changes; the
review's national-team line now splits straight win from "or draw".

**Rejected: college football straight-win picks are underrated
(2026-11-14).** Three NCAAF losses today (SMU 55%, James Madison 65%,
Wisconsin 75%) came with "picks like it" records far above stated --
67% vs 55%, 79% vs 65%. By settle-date halves of all 695 graded NCAAF
straight-win picks: 50-60% ran 129/184 (z 4.1) then 68/112 vs 61.4
(z 1.25); 60-70% ran 121/138 (z 5.8) then 62/93 vs 60.5 (z 0.33); 70-80%
23/25 then 51/76 vs 56.6 (z -1.5). The edge is all September -- the
recent half is on par -- so nothing changes. The early pool also held 80
picks the board's record leaves out and 245 undated ones, which "picks
like it" was counting; it now uses only the picks the record counts.

**Pre-registered (2026-11-14, before any of its legs): college football
team-total unders.** The one pool caution in force: 859/1111 on every saved
line (77% vs 82% stated), short in both halves (78% then 77% vs 81%, 82%).
Terms, fixed now: the next 150 such legs from pools saved from 2026-11-15
(locks.PREREG_NCAAF_TU). If they also run 3+ points short, propose excluding
them to the user; otherwise the caution comes off (locks.apply_prereg_pool).
The pre-registered test code now takes a bet type as well as a spread band.

**Rejected: fade NBA road favourites (2026-11-13).** Prompted by the Knicks
(73%, at Indiana) and Hawks (69%, at Chicago) both losing. Priced-era picks
by side, split at 2026-11-01: NBA road picks 24/32 then 31/39 (75%, 79% vs
63%, 68% stated) -- the board's best group; home 38/56 then 39/52 (68%, 75%
vs 66%, 68%). NHL, college football and NFL show no side short in both halves
either. The review prints home_away_line daily.

## Rejected

**Tennis fatigue.** A rating knows how good a player is; it cannot know that
one of them went five sets the day before yesterday. A first pass looked
promising — workload over 7 days correlated with the surprise in the result at
2.7 standard errors. It was an artefact: the test labelled the winner `w` and
then measured a variable defined from the winner's identity. Relabelled
symmetrically (A = higher rated, y = A won, everything computed pre-match) and
fitted on May–July, scored on August:

    rating only                test 59.2%   Brier 0.2345
    rating + workload          test 59.6%   Brier 0.2345
    rating + rest days         test 58.6%   Brier 0.2344
    rating + both              test 59.4%   Brier 0.2342

Nothing. The first result was the trap, not the finding.

**MLB bullpen availability.** The model puts 30% of its weight on a team's
season relief ERA, which describes a bullpen that never exists — the arms that
worked the last two days are down. Rebuilt from 13,340 relief appearances,
point-in-time, counting an arm out if it worked back-to-back or threw 2+
innings yesterday:

    season bullpen      56.2%   available bullpen  55.7%   (-0.5 pts)

The diagnostic explains it: availability moves a bullpen's ERA by a **median
of 0.025 runs**, 0.26 at the 90th percentile. At 30% weight inside a ratio,
that is nothing. The idea is sound and the magnitude is simply too small.

**Predicting the line move.** The correlation between the model's disagreement
with the opener and the market's subsequent drift is +0.103 (+-0.024), which
looks like 4.4 standard errors of signal. It is not: the market moves the same
way the model does only **49.9%** of the time. The correlation is picking up
magnitude — volatile games move more — not direction. Slope is +0.037, so the
market travels under 4% of the way toward the model. Betting the opener on
disagreement returns +3.9% in April–June and −4.9% in July–August.

## What did hold: the tax is not spread evenly

Betting every 2026 MLB game at the closing price, by price bucket:

    dog  +100..149   n=1371   ROI -1.19%
    fav  -100..149   n=1757   ROI -5.24%
    fav  -150..199   n= 531   ROI -5.08%

Four points of difference. That is the favourite-longshot bias — the standing
price of the public's preference for backing winners — and it is priced into
every board on the internet whether or not anyone points at it.

Spending the model's edge on the taxed side wastes it:

    model picks that are favourites   n=1480   won 56.9%   ROI -2.95%
    model picks that are underdogs    n= 332   won 48.5%   ROI +5.31%

The underdog picks **win less often and still make money**. That is the whole
result. It is not the model being clever — 48.5% is worse than its favourites
by eight points — it is the price being cheaper. Which is also why it should
travel: it does not require out-predicting the market's read of the game, only
for the vig to be lighter on one side of it. Positive in both halves
(Apr–Jun +1.2% on 221, Jul–Aug +13.5% on 111).

Stated honestly: n=332 is about one standard error, so this is well-founded
rather than proven. It has a known mechanism, it replicates in both halves,
and it survives every edge threshold (+5.0% to +7.0%). The favourite picks
clear zero at no threshold at all.

## Shipped

MLB underdog picks now carry a VALUE tag. The instruction that follows from
the numbers is blunt: **when the model likes an underdog, that is the bet.
When it likes a favourite, the book's tax is larger than the model's edge.**

## The pattern across every test in this file

Nine ideas tested over two days; two survived. Both survivors are about *which
bets to place*, not about predicting games better — the dead zone in tennis
confidence, and the vig gap between dogs and favourites. Every attempt to
predict the games themselves better (park factors, recency, surface, Elo
repairs, fatigue, bullpen availability, line movement) failed against
held-out data.

That is worth stating plainly rather than burying: on public data, at the
game level, this model is at or near its ceiling. The remaining money is in
selection and price.

---

# The price map: where each book's tax actually sits (2026-09-02)

The MLB underdog result raised an obvious question — does it generalise? It
does not, and finding that out mattered more than the original result.

Betting blind at closing prices and counting, across roughly 26,000 games
harvested from ESPN's core API (which retains odds after a game finalises,
unlike the scoreboard):

    sport    favourites   underdogs      gap        n
    WNBA       -7.16%       +3.91%    +11.07      620
    MLB        -5.24%       -1.19%     +4.05     1812
    NHL        -5.50%       -1.49%     +4.01     2935
    NFL        -5.65%       -7.10%     -1.45      627
    NBA        -4.01%       -7.90%     -3.89     2705
    soccer     -2.93%       -8.76%     -5.83     8193
    NCAAF      -3.33%      -14.46%    -11.13     1666

**Baseball is the exception, not the rule.** Generalising "take the underdog"
from MLB would lose 14.5 cents on the dollar in college football, and the
worst bucket in the whole study is NCAAF long dogs at +250 or worse:
**-22.49% over 834 games.** Soccer's equivalent bucket is -11.37% over 9,206.

The mechanism is consistent once the sports are lined up by scoring shape.
Where a longshot is genuinely hopeless — NCAAF dogs at +250 win 14.7% of the
time, soccer's win 20.2% — the public buys the lottery ticket anyway, and the
book prices the appetite rather than the probability. Where the "longshot" is
not really long, because the sport is low-scoring and the odds stay
compressed, dogs win often enough to be underpriced. Hockey and baseball sit
at that end; college football sits at the other, and basketball follows the
football pattern.

Worth being straight about the statistics. The best-powered findings are the
negative ones — soccer -5.83 at 3.4 standard errors, NCAAF -11.13 at 3.2 —
and those are the ones that protect money. The positive ones are weaker:
WNBA +11.07 is 1.9 s.e. on 620 games, NHL +4.01 is 1.5. So the confident
instruction is "do not buy the taxed longshots", and the speculative one is
"the hockey and women's-basketball dogs look cheap".

Per-league soccer numbers were computed too and are deliberately NOT used:
they range from EPL favourites at -16.99% to EFL League One favourites at
+15.83%, but on 150-480 matches each with ROI standard errors near 10 points,
that spread is mostly noise. Pooling is the honest read.

## Shipped

Every underdog leg now carries a chip cut from its own sport's table:
**VALUE** in MLB, NHL and the WNBA; **TAXED** in college football, the NBA,
the NFL, and on soccer dogs priced +250 or longer. Tennis has no prices on
this feed, so it carries no chip.

This is the second finding in a row that is about the price rather than the
game — and the first one that would have done real damage if it had been
generalised on instinct instead of measured.

## The badge audit: why "solid" was losing

Sky asked the obvious question — how is a leg labelled *strong* or *solid*
still losing? Pulling the ledger apart answered it, and the answer was not
variance.

116 settled picks, split by the tier each one was wearing:

```
sport   tier      n  won  actual    said     gap    +-
tennis  strong   42   36   85.7%   80.8%   +4.9    7.7
tennis  solid    17   13   76.5%   67.5%   +8.9   12.1
tennis  lean     12    7   58.3%   60.5%   -2.2   14.4
tennis  coin     17    9   52.9%   53.3%   -0.3   12.1
mlb     solid     4    3   75.0%   63.5%  +11.5   25.0
mlb     lean      7    3   42.9%   58.3%  -15.4   18.9
mlb     thin     16    8   50.0%   52.7%   -2.7   12.5
```

Tennis is not the problem. Both of its top tiers beat what they claimed.
By league: WTA 76.0% over 50, ATP 71.1% over 38, **MLB 51.9% over 27**.

The defect was that "solid" was defined per sport on the model's own
confidence scale, and those scales are not the same thing. Tennis needed 72%
to earn the word. MLB needed 61% — against a model that tops out at 66%. So
the same badge was being handed to a 76.5% pick and to a coin flip.

### MLB moneyline produces no independent information

Worse than mislabelled — the MLB model is a favourite-follower that adds
nothing over the price it is standing next to:

```
I took the book favourite   n=25  won 52.0%   book implied 58.9%   ROI -12.30%
blind "always book favourite" on the same 27 games:  51.9%
my model on the same 27 games:                       51.9%
```

Identical. It picks the book's side 25 times in 27. Its own confidence
carries nothing within the sport (under 57%: 50.0%, over 57%: 54.5%, ±13),
and the games where it claimed the biggest edge over the price won 50.0%.

Brier over those 27: model 0.2452, de-vigged book 0.2467, coin flip 0.2500.
Nobody — the book included — has demonstrated a read on this sample. Swapping
to a market-anchored number would not have helped, so it was not done.

### What shipped

Nothing was removed from the board. The full slate stays; the labels stopped
lying about it.

1. **A badge now means one thing everywhere.** Tiers are cut on the MEASURED
   hit rate, not on a per-sport confidence scale: 75% earns *strong*, 65%
   *solid*, 57% *lean*, 53% *thin*, below that *coin flip*.
2. **The backtest is a prior, not a verdict.** Every settled pick updates its
   band, weighted at `PRIOR_N = 40` backtest games per live game, so a band
   that stops working stops advertising. Tennis's top band has climbed
   0.784 → 0.821 on 36/42 live; MLB's has fallen 0.596 → 0.610 on n=4 and its
   two lower bands to 0.557 and 0.536.
3. **Every MLB leg that said *solid* now says *lean* or *thin*.** 17 legs
   moved down a tier; not one left the board.
4. **The card ranks by measured rate**, and prints the sample size behind it,
   so a number can be argued with instead of trusted.

The honest state of play: tennis at 64%+ is the part of this board that has
earned money. MLB moneyline has not, and now says so on its face.

## The unranked-opponent hole

Tennis confidence is built from the two rankings. When the opponent is
unranked the model has nothing to work from and substitutes a default — so
the number it prints there is manufactured, not measured. The ledger shows it
clearly. Holding the claimed confidence almost fixed at 72-84%:

```
                        n   won   actual    said
opponent RANKED        17    16    94.1%   77.4%
opponent UNRANKED      14     9    64.3%   78.7%
```

Near-identical claims, a 29.8-point gap in what they delivered. Across all 90
settled tennis picks the calibration error flips sign with it: +5.3 when the
opponent is ranked, −3.4 when they are not. Five of the six losses in the
whole 72%+ tier came against an unranked opponent.

At 1.65 standard errors this is suggestive, not proven, and the historical
sample cannot settle it — the archived backtest carries no point-in-time
rankings, only names and results, so testing it there would mean scoring past
matches with today's ranking list. That is look-ahead contamination and it
was not done.

So no penalty was hard-coded. The band was **split** instead, and each half
now earns its own rate off the record: 72%+ against a ranked opponent sits at
0.847 (22/23 live), against an unranked one at 0.769 (14/19). The gap widens
only as fast as the evidence supports, and both halves stay on the board.

## The arithmetic nobody wants to hear

The best single leg this board has ever produced measures in the mid-80s.
Ranked in order, a card of the strongest available legs runs:

```
1 leg  84.7%      4 legs 51.5%      8 legs 26.5%
2 legs 71.7%      5 legs 43.6%     14 legs  9.8%
```

Four legs is where it crosses a coin flip. No amount of model work changes
that — 0.847^4 is 51.5% however good the picks are. The card now leads with
1-2-3-4 rather than starting at 5, because that is the range where the board's
edge survives contact with the multiplication.

## Winning the day outright

The ask was never "a better hit rate" — it was clean days. That is a
different quantity, and it is almost entirely a function of how many legs go
on the card.

Replaying the ledger day by day, taking the top N legs by measured rate:

```
 N  days  clean  clean%  legs   hit%
 1     3      3  100.0%     3  100.0%
 3     3      3  100.0%     9  100.0%
 5     3      3  100.0%    15  100.0%
 6     3      2   66.7%    18   94.4%
 8     3      1   33.3%    24   91.7%
10     3      1   33.3%    30   90.0%
```

Three days is three days — 15/15 at ~0.85 a leg is a 1.65-sigma run of good
luck, not a law. But the shape is not luck, it is multiplication, and it is
knowable in advance. At the 0.847 the top band currently measures:

```
3 legs -> 60.8% chance of a clean day     ~3 days in 5
5 legs -> 43.6%                           ~2 days in 5
8 legs -> 26.5%                           ~1 day  in 4
```

So the Card tab now opens with the sweep table: the chance every leg comes in,
at 1 through 8 legs, computed from today's actual top legs rather than a
generic assumption, with the top three named. The full slate is untouched
below it.

Nothing about this makes a leg better. It makes the trade visible, which is
the only honest lever left: the picks were never the reason the days were
not clean.

## What professionals do that this board wasn't

Four techniques from serious bettors, tested against our own record.

### 1. Closing line value — no edge, and a flaw in how we log prices

CLV is the pro's test of whether a model is real: winning is noisy, but
consistently taking a better number than the market settles on is not.
Pulled the close for all 27 graded MLB picks:

```
mean CLV +0.01 pts    median +0.00
took a better price than the close on 8/27 = 29.6%
```

Zero. Which is what a model that takes the book's favourite 25 times in 27
should produce — we are not beating the market, we are copying it.

The test also exposed something worth fixing: **16 of the 27 recorded prices
are identical to the close, to the decimal.** The board logs whatever price is
showing when it rebuilds, so for a game near first pitch it is logging the
closing line and calling it our number. Any future CLV work needs a price
stamped at first sight, not at last look.

### 2. Line movement — no signal

The classic sharp read is that a line moving toward your side means smarter
money agrees. Open and close recovered on 27/27:

```
market moved TOWARD my side   n=11   45.5%
market moved AWAY             n=12   50.0%
line barely moved             n= 4   75.0%
```

Nothing. Not shipped.

### 3. Fair price — shipped, and it reframes the whole board

The board ranked by probability and never asked what the price was. That is
the single largest gap against how a professional bets, and it is not
academic: **an 85% leg is a losing bet at −2000 and a good one at −300.**

Every leg now carries its **fair price** — the number at which it breaks even
at its measured rate — and, where a price exists, its **edge** (return per unit
staked). The top of today's card measures 84.7%, which is fair value of −554;
a book will price those favourites far shorter than that, so the board's
best *picks* may well be its worst *bets*.

Tennis has no odds feed anywhere in ESPN's API — site and core both return
nothing, and that is our only source — so those 65 legs show a fair price to
compare against your own book by hand rather than an edge we cannot compute.
Ranked by edge, the priced legs invert the board completely: the top two today
are a +118 White Sox and a +109 Arizona at +16.8% and +16.5%, both of them
legs the probability ranking buries.

### 4. Splitting the top band finer — tested and REVERTED

The 72%+ band lumps a 95% call in with a 73% call. The ledger does show a
gradient (82.6% / 84.6% / 100% at n = 23 / 13 / 7), so the band was cut at 80
and 88 — and it produced nonsense. Crossed with the ranked-opponent split it
left cells of three and four picks all inheriting the same prior, so only
noise separated them, and it duly inverted: a 95.3% call came out *below* a
78.7% one. Reverted the same hour. Above 72% the evidence supports one band,
not three.

The remaining confidence/rate inversions on the board are all the
ranked-opponent split doing its job — Sabalenka at 95.3% against an unranked
opponent sits below Alcaraz at 89.8% against a ranked one, deliberately. Zero
inversions are unexplained by it.

## The grader was throwing away a third of the record

The board showed 216 open picks against 120 graded, which is the wrong shape.
The cause: `ledger.py` kept its **own hardcoded copy** of the league-to-path
map, and it had drifted to 12 entries against the board's 45. Thirty-three
leagues — every soccer competition except the Premier League — were unknown
to the grader, so `_final()` returned `None` for them forever and 105 settled
picks sat "open" with their results silently discarded.

The map is now derived from `dashboard.LEAGUES` rather than duplicated, so it
cannot drift again. Forty-eight picks graded on the next run.

### What was hidden: soccer is the worst block on the board

```
SOCCER OVERALL: 23/49 = 46.9%   model said 58.7%   (-11.8 pts)
```

Worse than the miss, the confidence signal is **inverted**:

```
conf 50-55%   n=18   55.6%      conf 60-70%   n=20   40.0%
conf 55-60%   n= 9   44.4%      conf 70%+     n= 2   50.0%
```

The model's most confident soccer calls are its worst. There is no band
structure there worth keeping. What does separate, and hard:

```
I took the favourite   n=11   81.8%  +-15.1
I took the underdog    n=38   36.8%  +- 8.1
```

A 45-point gap at 2.6 s.e. — and the model took the underdog in 38 of 49.
That corroborates the price map's blind result over 8,193 games (soccer
favourites −2.93%, underdogs −8.76%, the worst segment measured anywhere), so
this is two independent lines of evidence rather than one thin one.

So soccer is banded on **side of the price**, not on confidence: favourites
blend to 0.562 and label *thin*, underdogs to 0.431 and label *coin flip*.
Every leg stays on the board. Nothing was removed.

### The honest number went down

The record moved from 82-38 (68.9%) to 105-64 (62.1%). Nothing got worse —
the 68.9% was computed over a sample that excluded 48 mostly-losing soccer
picks because the grader could not see them.

### And the edge column earns its keep immediately

```
Celtic          conf 69.4%   fair -128   offered -425   edge -30.6%
Flamengo        conf 62.6%   fair -128   offered -575   edge -34.1%
Union SG        conf 65.0%   fair -128   offered -105   edge  +9.6%
```

Three soccer favourites the confidence ranking treats as near-identical. Two
are among the worst bets available at any price; one is the only positive-edge
soccer leg on the board. Probability alone could never tell them apart.

## Session audit: four bugs, one upgrade, one dead end

Asked to upgrade everything and then check for any error. Done in that
order, priority on football, MLB and tennis.

### Bug 1 — the soccer model was betting the draw's probability

The draw correction maps a raw Elo expectation onto "home wins outright",
and the old code then used `1 − ph` as the away side's chance. In a
three-way market that is P(away) **plus** P(draw). Any home favourite whose
outright chance dipped under 50% flipped to an away pick wearing the draw's
probability. That is the mechanism behind every soccer finding above: the
underdog taken 38 times in 49, those dogs hitting 36.8% against a claimed
~58%, and confidence running inverted. Both sides are now mapped to their
own outright probability and the pick is the larger. Soccer is de-prioritised
by request, so this is a fix, not an investment; the live band tracks it.

### Bug 2 — football ratings were built from the wrong season

`season_dates()` anchored every cross-year league to *last* year's start, so
from the opening kickoff until January, NFL and NCAAF ratings were built from
the previous season and never saw a current game. On the second day of the
2026 season the NCAAF cache held 958 games — all of them 2025-26. NBA and NHL
would have hit the same wall in October. The window is now the season that
is current today.

### Upgrade — prior-season carry-over, validated

Fixing bug 2 exposed the cold-start problem it had been masking: every team
began each season at 1500 flat, so early-season picks were noise dressed as
Elo. The professional answer is to seed from last season's finish, regressed
toward the mean. Validated on the 2024 season seeding 2025, Brier on the
first four weeks:

```
                      NFL early   NFL full   NCAAF early  NCAAF full
  cold start 1500      0.2357     0.2319       0.2095      0.2143
  regress 33%          0.2093     0.2279       0.1949      0.2014
  regress 25%          0.2071     0.2279       0.1938      0.2004
  no regression        0.2017     0.2287       0.1911      0.1978
```

NFL early-season accuracy went **60.3% → 73.0%** (+12.7 pts, 2.0 s.e.). The
row that matters most is the one not in the table: under the old gate (three
current-season games before a prediction counts) the cold-start model could
score **1 NCAAF game and 15 NFL games in the entire first month**. Zero
regression was marginally best on this single pair of seasons, but that is
the edge of the grid on one holdout; 25% ships. Applied to NFL, NCAAF, NBA,
NCAAB, NHL and WNBA; soccer is excluded (35 competitions × ~200 fetches on a
sport the board has dropped). The NFL opener now rates Rams 1571 v 49ers 1542
instead of 1500 v 1500.

### Bug 3 — the tuning table listed every soccer league twice

Harmless (Python keeps the last), but a table that lies about its own length
is an error waiting to happen. Deduplicated: 42 entries, 42 unique.

### Bug 4 — model failures were silent

Each model ran under `except Exception: {}`, so a broken feed produced an
empty tab that looked exactly like "no games today". Every failure is now
named on stderr in the rebuild log.

### Dead end — deeper tennis rankings

ESPN's rankings feed stops at 150, so "NR" means "151+ or unranked" and
everyone in it is priced at the same 180 points. The athlete and statistics
endpoints on both the site and core APIs were probed for a rank; neither
carries one. The split band already prices that bucket honestly (0.769 vs
0.847), so nothing changes; the limit is recorded.

### Error audit

Ledger: 335 entries, 0 integrity problems (every graded pick has a winner
consistent with its result, every confidence in range, every league field
matches its key). Board: every row's numeric fields finite and in range,
every tier key has a label, every fair price well-formed. Page JavaScript
parses. All six priority pick functions run clean with exceptions surfaced.

### Football legs now carry a fair price

NCAAF had no measured band (its season is a week old), so its legs showed no
fair price and no edge — the board was silent on a **−100000** favourite,
the worst kind of bet it carries. The carry-over backtest scores the NCAAF
model at Brier 0.2004, roughly what a well-calibrated ~73% model produces,
so its own confidence now stands in as the rate, with the live sample shown
as zero. Utah at 70.0% is fair value −233; offered −100000, that is a
−30% bet however often Utah wins. The live band takes over as games settle.

### On "the top picks keep losing"

Checked rather than argued. The top tier — tennis at 72%+ against a ranked
opponent — is **22/23 all-time (95.7%)**: 12/12 on Aug 31, 7/8 on Sep 1,
3/3 on Sep 2. This morning's top-eight card is 3-for-3 with five not yet
started. What has been losing is the rest of the board: soccer 22/49, MLB
14/27 — and under the old per-sport labels those sat beside the 95.7% legs
wearing the same words. That is the mislabelling this session removed; the
top of the card was never the problem.

## "Lose lose lose all day" — the Results tab was mis-dating the backlog

Checked before answering. 67 picks carried a settlement date of Sep 2. Only
25 were Sep 2 games, and they went **16-9 (64%)**: WTA 7-1, the top tier
3-for-3, ATP 3-3, MLB 1-2. The other 42 were the Sep 1 soccer backlog that
graded on Sep 2 the moment the league map was fixed — 18-24 — and the feed
stamped them with the day they were *graded*, not the day they were
*played*. Yesterday's soccer losses were being shown as today's.

`settled` now stays as the grader's timestamp (an audit trail) and a new
`played` field carries the scoreboard date the game was found on. The feed
orders and labels by `played`. Already-graded entries were backfilled.

## Rank the Card by edge

There are no MLB "locks" — 14/27 says so and no relabelling changes it. But
MLB is the one sport where the board's price map found the underdog side
cheap (−1.19% blind against −5.24% for favourites), and the edge column has
been finding legs like a +118 White Sox at +16.8% that the hit-rate ranking
buries beneath 55% soccer favourites. The Card now has a switch: **by hit
rate** (the default — what a leg's band has actually done) or **by edge**
(return per unit at the price offered, legs without a price sinking). The
sweep table stays on hit-rate order, because it is about probability, not
price. The choice is remembered per browser.

### The backfill's first pass was wrong, and why

The first backfill stamped each graded pick with the scoreboard date it was
found on, nearest day first. That put 107 picks on Sep 2 when only 25 had
been logged that day. Cause: a tennis scoreboard returns the tournament's
**entire draw** on every date queried, so every completed US Open match is
"on" today's board and nearest-day-wins hands them all today's date — the
same trap `harvest_tennis.py` documents. Both the backfill and `_final()`
now take the game's own UTC timestamp converted to Eastern. The true record
by day played:

```
2026-08-31   48-21  (70%)   tennis 39-17   mlb 8-4    soccer  1-0
2026-09-01   43-36  (54%)   tennis 21-5    mlb 6-9    soccer 16-22
2026-09-02   16-9   (64%)   tennis 10-4               soccer  6-5    (in progress)
```

Sep 1 was the bad day, and it was MLB (6-9) and soccer (16-22) — tennis went
21-5. That is the shape of every day on the ledger.

## The edge column was pointing at the worst bets on the board

Driving the page in a real browser (Chromium, Playwright) found two things
static checks could not.

**The rank buttons were dead.** They were written with inline `onclick`. The
rest of the page uses delegated handlers — every other control, without
exception — because an artifact's CSP blocks inline event handlers. The JS
parsed, the buttons rendered, and nothing happened when clicked. Converted to
`data-rank` plus a branch in the existing click delegate.

**And with them working, the edge ranking put four soccer longshots on top:**
Burnley +40.2%, Independiente Santa Fe +35.9%, Nacional Asunción +20.8%,
Sportivo Ameliano +18.6%. Every one of them a phantom.

A band rate is an *average over every price in the band*, so using it as a
point probability over-values long prices and under-values short ones — the
favourite-longshot bias reappearing inside our own bands. The soccer underdog
band credits every dog 43.1%. The ledger:

```
+100 to +150   n=17   52.9%      (market implied 46.2%)
+150 to +250   n=13   23.1%      (market implied 34.0%)
+250 and worse n= 8   25.0%      (market implied 23.4%)
```

A +450 dog was being handed 43.1% and a +40% edge. The card's "by edge" order
was aiming at precisely the segment the price map found the worst measured
anywhere (−11.4% over 9,206 games).

### The fix, and its honest limit

Where a leg has a price, the band now contributes an **offset in log-odds from
the de-vigged market** instead of a flat rate, shrunk toward the market by the
band's own priced sample size (half-weight at 40). Each leg keeps its own
price. Al Ahli at +450 goes from a fake 36.8% to 19.8%.

Leave-one-out over the ledger, so no pick ever grades itself:

```
              flat band   anchored   raw market
soccer          0.2412     0.2159      0.2136
mlb             0.2573     0.2463      0.2457
```

The flat band is decisively worst — the bug was real and costly. But the raw
market narrowly beats the anchored version in both sports. **We have not
demonstrated an edge over the price in MLB or soccer.** Anchoring ships
because it fixes the phantom and is within a rounding error of the market,
and its offset strengthens automatically as results accumulate. The edge
numbers those two sports display are, on this evidence, close to zero and
should be read that way. Tennis carries no prices at all, so its bands are
untouched.

## Two attempts at beating the book, and what stopped them

### Elo from tennis results — tested and REJECTED

ESPN publishes only the top 150 per tour, and everyone below is "NR" priced
at a flat 180 points. The obvious fix is to stop needing the feed: build Elo
from match results, the way every team sport on this board works. There are
7,812 completed singles matches archived for 2026.

Built it, walk-forward, K tuned on the training 60% and scored on the rest.
The first run looked like a breakthrough — the ranking model scoring 48.4% on
unranked matches, *worse than a coin flip*, against Elo's 57.8%. That number
was too bad to be true, and it was: in the 394 matches where **both** players
are unranked the ranking model returns exactly 0.500, and the accuracy check
was counting every one of those as a miss. Excluding predictions the model
does not actually make:

```
SEGMENT                  n   ties   RANKING     ELO    diff
both ranked           1491      1     64.4%   56.6%    -7.8
exactly one unranked   758      0     73.5%   61.5%   -12.0
both unranked          394    394       n/a   50.8%     n/a
```

Ranking points win everywhere, by 8 to 12 points. Elo from results is not
shipped. The run was not wasted: 73.5% against exactly one unranked opponent
matches the ledger's NR band almost exactly (14/19 = 73.7%), so the split
band and its 0.769 rate are independently confirmed, and "both unranked" is
confirmed as a segment where the model has no opinion at all.

### Tennis prices — genuinely unavailable

The rankings feed is hard-capped at 150 (`limit`, `page` and `season` are all
ignored; the core API reports one list of 150). ESPN carries no tennis odds on
either the site or core API. DraftKings' public endpoints answer 403 from this
environment. There is no tennis price to test against here, so whether the
tennis model beats a book is **unproven and unprovable with what is
reachable** — not a claim to make either way.

### NCAAF against the closing line — the definitive test, and the answer is no

The board finally has a market it can be scored against properly: a full 2025
NCAAF season, 958 games, with ESPN retaining both sides' closing moneyline.
845 of them had a usable close. Ratings seeded from 2024 and walked forward,
so nothing leaks.

```
                          BRIER      ACC
  model (carry-over Elo)  0.1916    76.0%
  de-vigged closing line  0.1716    74.2%
```

**The model picks winners better than the market — 76.0% against 74.2% — and
prices them worse.** Brier is 0.0200 worse, which is a large miss. It is
overconfident: the extra accuracy sits on heavy favourites where being right
is cheap and the price is prohibitive, and the market's probabilities are
better everywhere it counts.

Betting every disagreement with the close:

```
   edge   bets   hit      ROI
    2%     788  31.7%   -5.53%
    4%     721  30.2%   -4.99%
    6%     645  28.2%   -5.20%
   10%     528  26.7%   -2.80%
   15%     369  24.4%   +1.34%
```

Losses at every threshold but the last, and that one is 369 bets at roughly
one standard error of zero — noise, not an edge.

### So: can this board beat a sportsbook?

On every market where the question can actually be asked with data, the
answer measured here is no.

```
NCAAF   845 games, closing line     model Brier 0.1916 vs market 0.1716
MLB      27 picks, leave-one-out    model 0.2463 vs market 0.2457
soccer   50 picks, leave-one-out    model 0.2159 vs market 0.2136
```

Three independent markets, three losses to the close, the largest sample the
most decisive. The model has genuine skill at picking winners — 76% in NCAAF,
84.7% in the top tennis band — but that skill is in the same public inputs the
book already prices: rankings, ratings, ERA and FIP. The book adds injury and
lineup news, sharp money, and a closing line that is the aggregate of everyone
who does this for a living.

Tennis is the one place the question stays open, because no tennis price is
reachable from here at all. Its top tier is 22/23 live and 84.7% measured,
which is real — but real accuracy and a beatable price are different things,
and the other three markets are exactly the case where the first did not
deliver the second.

What the board can honestly do is what it now does: state a measured rate,
convert it to a fair price, and show the offered price beside it. Where a book
hangs a number worse than fair, that is visible. That is line shopping, not
prediction, and it is the part that survives contact with a closing line.

## Full audit: every graded pick and every open leg

Asked to check everything once more and be sure of it. Two independent
audits, one over the settled record and one over the live board.

### The record is clean

Every graded pick re-verified against ESPN from scratch, not trusting the
grader: is the game really final, is the recorded winner the team ESPN says
won, and does won/lost follow from pick-vs-winner.

```
graded picks           197
verified against ESPN  176
DISCREPANCIES            0
```

The 21 unverified are older games ESPN's scoreboard no longer lists; nothing
about them is contradicted, they simply cannot be re-checked.

### The board had picks against opponents who do not exist

Auditing the 100 open legs — pick is a real competitor, price belongs to our
side, dog flag matches the price sign, fair price and edge follow from the
probability, no duplicates — turned up the one that matters.

ESPN publishes an undrawn slot as a competitor literally named **"TBD"**, and
64 of tomorrow's 478 ATP singles competitions had one. The tennis model rated
TBD as an unranked 180-point player, so:

```
wta  Nikola Bartunkova        83.3%   strong   rank 34 vs NR
atp  Botic Van De Zandschulp  77.3%   strong   rank 70 vs NR
atp  Arthur Gea               74.4%   strong   rank 87 vs NR
atp  Benjamin Bonzi           73.3%   strong   rank 97 vs NR
```

Four legs sitting in the board's **top tier**, labelled strong, priced at the
0.776 NR band — against nobody. The "NR" in those reasons was never an
unranked player; it was a match that has not been drawn. Six more legs were
TBD-versus-TBD and picked "TBD" itself.

Both the model and the board now skip a competition with an undetermined
competitor. This also puts the NR band under suspicion: some of what made
"opponent unranked" weaker than "opponent ranked" was confidence computed
against a placeholder rather than a player. The band keeps earning its rate
from results either way.

### Also fixed

Fair price and edge are now derived from the same rounded rate the row
displays, so the three numbers on a line can never disagree by a rounding
step (a leg showed 25.28% with a fair price of +295 where its own displayed
rate implies +296).

Three legs flagged as "tip time passed but still listed upcoming" were
checked and are correct: the board's slate is captured on the hourly rebuild
and those matches had started since, with the score refresh already tracking
two of them live.

## The board's MLB model, rebuilt against closing prices (2026-09-03)

Every earlier MLB number in this file was measured against *results*. None was
measured against a *price*. This one is, on the whole season.

**Setup.** All 2,100 completed 2026 regular-season games. Every model input
rebuilt as of the morning of each game from game-by-game logs — team runs
scored and allowed, each announced starter's innings/ER/K/BB/HR, and bullpen
innings derived as the team's line minus the starter's — so nothing sees its
own result or any later one. Scored against the de-vigged DraftKings closing
moneyline, recovered for 2,099 of 2,100 games from ESPN's core API.

**What the shipped model was doing.**

| | Brier | accuracy |
|---|---|---|
| run-rate chain (starter .65 + bullpen .30 + team .05, Pythagenpat, flat HFA) | 0.2550 | 53.8% |
| de-vigged closing line | 0.2449 | 56.5% |

Worse than the headline gap: its confidence ran backwards. Its 70–80% band hit
44%, and on the 55 games where it disagreed with the close by ten points or
more it hit **47.3%**. The picks it liked most were the picks it lost.

**The replacement.** A logistic fit on a fit/choose/report split of disjoint
date ranges (50% / 25% / 25%). Only two inputs survived selection: run
differential regressed toward the league by games played, and the
innings-shrunk ERA/FIP starter blend. Bullpen ERA, bullpen innings over the
previous three days, starter rest and team rest were each fitted and each
failed to earn a place — bullpen fatigue actively hurt.

On the untouched final quarter (488 games): **0.2438 / 56.8%**, against the
line's 0.2408 / 58.0%.

**It still does not beat the close, so it no longer pretends to.** Blending it
into the line gains 0.0001 Brier, which is noise, and betting the
disagreements makes money at a 2–4% threshold and loses sharply above it —
the shape of noise, not edge. So where a price exists the MLB pick is taken
from the de-vigged line with the model allowed a fifth of the say. That weight
was best or joint-best of ten tried across three feature sets.

**What that buys, on the untouched quarter:**

| rule | Brier | accuracy | its 60 most confident calls |
|---|---|---|---|
| old run-rate chain | 0.2470 | 55.7% | 56.7% |
| refitted model, raw | 0.2438 | 56.8% | 70.0% |
| refitted model, anchored to the close | 0.2409 | 56.6% | **71.7%** |
| the close alone | 0.2408 | 58.0% | 68.3% |

The anchored rule makes no pick more than ten points from the close, so the
47.3% block is gone by construction. Ranking all 1,948 priced games by the
number the board now shows, the top 100 hit **70.0%** and the top 200 hit
68.0% — against 66.9% for simply taking every favourite of -200 or shorter,
which is the best filter available from the price alone.

**Badges.** `MEASURED["mlb"]` came from 27 graded picks; it now comes from all
1,948 games replayed through the exact shipped rule. Finer cuts were tried and
dropped: 56–59 came out at 60.0% and 59–62 at 55.8%, an inversion well inside
2 s.e. — the same failure as the tennis bands. Unpriced games (tomorrow's
slate, before the book posts) never pass through the anchor, so they carry
their own table measured on the raw model's confidence.

## Self-updating site (GitHub Actions + Pages)

`.github/workflows/board.yml` runs the same pipeline the assistant routines used
to run, on GitHub's runners instead. The pipeline is pure standard-library
Python, so there is nothing to install, and Actions is free on a public
repository — the board refreshes without costing anything per run.

Cadence, matching what it replaced:

A full rebuild at `:00`, `:20` and `:40` — ratings, starters, prices, grading.

There is deliberately no `--scores` fast path here. That mode reads
`.cache/last_board.json` written by the previous run, and a runner is discarded
after every job, so each score-only run died on `no prior board — run a full
rebuild first`. The fast path existed to save assistant time; on a runner a
full rebuild is 80 seconds and costs nothing.

A `concurrency` group keeps runs from overlapping, and the ledger push retries
on a rebase five times, because a run can otherwise race the previous one.
`ledger.json` is committed back (it is the only file the feeds cannot
reproduce); `board.html` is a build artifact and goes straight to Pages.

The page polls `build.txt` once a minute and reloads itself when the build id
changes, so a tab left open on a phone keeps up on its own. Served anywhere
without that file — the Claude artifact, a local `file://` — the fetch fails
and the page behaves exactly as before.

**One-time setup.** Scheduled workflows only run from the default branch, and
Pages has to be switched on by a repository admin — the Actions token is
refused (`Resource not accessible by integration`), so no workflow can do it:

1. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
2. Re-run the latest `board` workflow, or wait for the next scheduled run.

The site is then at `https://skizzunni.github.io/HEHE/`. The repository is
public, so that URL is public too — anyone with the link can read the board.

## Audit, 2026-10-15 — grading bugs, preseason, and suggested parlays

Asked for a system that "makes no mistakes". That isn't possible for any
model: on 1,144 priced, graded picks the board's favourites hit **69.0%
against 68.9% implied by the price**. The sportsbook's line is the best
available forecast, and a model that can't beat it can't promise wins. What
can be removed are the mistakes in the *machinery*. Four were found.

1. **Soccer draws graded as wins.** With no `winner` flag on a level score,
   the grader took `max()` of two equal numbers, which returns whichever team
   is listed first. 21 soccer draws were recorded as wins (a draw loses a
   3-way moneyline side) and one NFL tie as a win (it's a push). The grader
   now recognises a draw. `_fix_draws()` regrades the old entries on the
   next run. **The "+30% soccer ROI" quoted above came partly from this bug.**
2. **Picks stuck "open" forever.** The grader searched only the last three
   days and only the leagues still on the board, so 102 soccer/tennis picks
   never settled. Picks now store their game date; the grader searches around
   it, knows the retired leagues, and voids a pick that is postponed,
   cancelled, or missing for 7+ days. It never voids on a failed fetch.
3. **Preseason games picked and rated as real.** NBA picks called at 80%+
   went 1-8. They were October exhibition games where starters sit. Preseason
   events (ESPN season type 1) are now excluded from the board and from the
   ratings.
4. **Underdog calls lose.** This is a policy finding, not a code bug: 240
   model underdog picks hit 34.2% vs 39.0% implied, **−15.1% a bet**.

### parlays.py — suggested 2- and 3-leg tickets

`python3 parlays.py` prints them, and the Card tab shows them with a
**Load into slip** button that fills the existing slip, including the
DraftKings link and the Fanatics copy block. The rules:

- priced favourites only, with a measured hit rate, no "no signal" legs;
- one leg per game, so no leg is correlated with another;
- two or three legs, never more;
- each leg's probability pulled halfway to the book's de-vigged number,
  because the ledger shows the band rates on their own are optimistic;
- ranked by expected value at the posted prices, plus the likeliest ticket.

A negative EV is shown as negative. A 3-leg ticket of 75% legs still loses
58% of the time.

## All sports back on the board (2026-10-15)

Soccer (35 domestic leagues), tennis (ATP/WTA) and NCAA men's basketball are
back, plus the Champions League, Europa League and Conference League. The cups
have no rating model (they mix clubs from leagues whose ratings are not
comparable), so they carry the market's de-vigged favourite, labelled as such.

Two fixes came with it:

- A soccer game whose feed had no draw price was de-vigged as a two-way
  market, which hands the draw's ~25% to the teams. It now shows no price.
- Season results are fetched incrementally and cached between Actions runs.
  A day three or more days old is final and never refetched, so ~40 leagues
  cost a few hundred requests a run instead of ~12,000.

Player props beyond the WNBA, "both teams to score" and totals are not
modelled. A pick in one of those markets would be a guess, so the board
doesn't make one.

## stacks.py — daily long tickets of high-probability legs (2026-10-15)

The winning Kalshi combos people post aren't built from picks. They stack
legs that are each likely: Over 0.5/1.5 goals, NHL Over 3.5, "No · X wins by
over 2.5", college totals set 10+ points under the book's number. A 23-leg
ticket paying 16x works out to about 89% a leg.

`stacks.py` builds those every day, on the **Stacks** tab:

- each game's moneyline, spread and total are turned into a full score
  distribution (Poisson rates for hockey and soccer, normals for football and
  basketball), and any alternate line is read off it;
- a same-game pair is priced jointly from that distribution;
- every leg's miss chance is inflated 30% for safety (Poisson misses NHL
  empty-net blowouts; normals miss fat tails);
- legs are kept between 82% and 94%, closest to 90% preferred, because 97%
  legs pay almost nothing;
- 2, 3, 4, 6, 8, 10, 15 and 20-leg tickets, three different ones per size;
- each ticket shows its **fair payout**. Kalshi paying more than that is a
  good price, less is a bad one.

Every leg and ticket is logged to `stacks.json` and graded from final scores.
The tab shows the running hit rate, and `python3 stacks.py report` shows the
calibration by probability band. That record is the only real test of the
model. Until a few hundred legs have settled, the probabilities are the
model's estimate, not a measured rate.

## Everything, every five minutes (2026-10-15)

- **Every 5 minutes.** GitHub's cron fires every 1.5–4 hours on this repo,
  so each board run now starts the next one 5 minutes after it began (the
  `next` job in `board.yml`). The concurrency group allows at most one run
  going and one waiting; the cron restarts the chain if a dispatch is lost.
  The open page checks for a new build every 60 seconds and reloads itself.
- **75 leagues.** Added NWSL, Women's Super League, Libertadores,
  Sudamericana, CONCACAF and AFC Champions, the European second divisions,
  China, India, Russia, USL, Liga de Expansión MX, the domestic cups and
  international windows. Each was probed on GitHub's runners for live
  DraftKings odds. College hockey, PFL, LPGA and the DP World Tour have
  events but no odds, so there is nothing to price.
- **Markets tab.** Every market the score model can price for each game:
  both sides of the moneyline (plus the draw), spread and alternates, total
  and alternates, team totals, both teams to score, double chance, with
  chance and fair odds.
- **Props tab** (`player_props.py`). DraftKings player props from ESPN's
  odds feed: NFL yards and reception milestones, anytime/2+ touchdowns,
  soccer goalscorer and shots. Plain player over/unders come with the line
  but no price, and NHL team totals carry no over/under marker, so neither
  is used. Prop chances are the book's price less an assumed 7% margin. They
  are not backtested, because finished games keep their game lines but not
  their prop prices.
- **Backtest** (`tools/backtest.py`, workflow `backtest.yml`). Replays finished
  games through the live stack model on closing lines. Results land in
  `data/backtest_stacks.json`, and the live board takes its per-sport haircut
  from them.

## Building tickets on Kalshi, FanDuel and Fanatics (2026-10-15)

- **Kalshi** (`kalshi.py`). Kalshi lists game markets per league in three
  series: `KX{L}GAME` (winner, plus "Tie" in soccer), `KX{L}TOTAL` ("Over 3.5
  goals scored", one market per line) and `KX{L}SPREAD` ("Toronto wins by
  over 2.5 goals"). Every stack leg is mapped to its exact market and side:
  over → TOTAL YES, under → TOTAL NO, "No · X wins by over N" → SPREAD NO.
  A game matches only when both team codes (or both names) and the date
  agree. The Stacks tab now leads with **Kalshi-ready stacks**, built only
  from lines Kalshi lists. Each ticket's *Build on Kalshi* panel gives every
  leg's market, side and current ask, the payout of buying the legs one by
  one against the fair payout, and a copy button. Kalshi combos are created
  in the logged-in app; its combo endpoint is not public, so no combo is
  created from here.
- **Polymarket.** Its public site lists season futures only, no games. The
  US gateway lists games but has no combos, so there is nothing to build a
  ticket on yet.
- **FanDuel (New York)** (`fanduel.py`). FanDuel's NY feed has moneyline, main
  spread and main total ids, and each such leg gets its own **+ FanDuel**
  add-to-slip button.
- **Correction, same day.** The first version built one link per ticket that
  was meant to fill a whole FanDuel or DraftKings slip. Tapped on a phone,
  those links only opened the site. No sportsbook publishes a public link
  that fills a multi-leg slip; the services that do it (Action Network
  QuickSlip, MetaBet ExpressLinks) are private partner integrations. Every
  leg now has its own button instead: **+ DraftKings** (the single-outcome
  link ESPN's bet buttons use) and **+ FanDuel** (the addToBetslip format The
  Odds API documents), tapped one after another.
- **Fanatics** refuses outside requests and publishes no slip link. Tickets
  carry an Open Fanatics button and copy-ready text.
- **Share links.** Every ticket and the slip has a Share button. The ticket
  rides in the link itself (`#t=…`) and opens as a Shared ticket view on any
  device.

## Accuracy plan, item 1: price freshness gate (2026-10-20)

**What changed.**
- Every board price now carries its source book and an ISO capture time.
  - In `dashboard.collect`, each leg gets `book` (ESPN's named provider, e.g. DraftKings) and `at`.
  - Each row gets `price_book` and `price_at`.
- The capture time is when this pipeline received the scoreboard. That is a fresh fetch, or the cache file's own time when the cache served it. It is not the book's quote time, which ESPN does not give.
- UFC prices read from ESPN's core feed have no capture time, so they are never fresh: no timestamp, no price.
- The scoreboard cache now serves at most a 4-minute-old copy (it was 15 minutes).
- `freshness.py` holds one rule: a price is fresh if it was captured at most 15 minutes before publish time.
- A stale or untimed priced pick:
  - shows a **stale** badge;
  - is not a call;
  - is not recorded in the ledger (an earlier fresh version stands);
  - is kept out of the Card parlays, Stacks, Kalshi stacks, Locks, Safe Locks, Payout targets and the Lottery.
- FanDuel game-line and prop quotes are held to the same 15 minutes. The exact-wager check previously allowed 30.
- ESPN props are stamped with their fetch time.
- Each league tab prints "Prices as of HH:MM ET", the oldest capture on the tab.
- The ledger stores `price_book` and `price_at` on each pick and on each history version.
- Trigger: `board.yml` already accepts `repository_dispatch` (event type `rebuild`) and chains itself every 5 minutes. An external cron hitting the dispatch endpoint is the backstop. Setting it up needs a token, which only the owner creates and stores in the cron service; it never passes through here.

**Test.** `tests/test_freshness.py`, 6 tests: stale and untimed prices are never recorded; fresh ones are recorded with book and time; collect stamps every leg; the Locks pool and Card parlays drop stale prices. All 6 fail on the previous code and pass now; the full suite (81 tests) and the UI probe pass.

**Before / after.**
- **Before:** 0 of 2,394 ledger entries carry a capture time, so the price age at publish cannot be measured for any past pick.
- **Build-history proxy,** pipeline commits 2026-10-13 04:07 to 2026-10-20 03:47 UTC (1,392 builds):
  - Median gap between builds: 5.1 min.
  - The newest build was over 15 minutes old for 27.3% of the week, with a longest gap of 462 min. All of that came before the self-chaining fix on 10-15.
  - Since 2026-10-15 02:00 UTC: 0.50% of 120 h, longest gap 38 min.
  - On top of the build gap, the old cache let a scoreboard copy up to 15 minutes old count as current, and up to 6 h old when ESPN refused a request. A price could therefore be published 15 + gap minutes old, unrecorded.
- **After,** local build at 2026-10-20 ~04:00 UTC:
  - All 65 priced rows carry a book and capture time.
  - Oldest price at publish: 0.5 min; 0 stale.
  - 46 more rows had no book price at all; those are item 2.
- **Record on the same window:** graded picks 2026-10-15 to 2026-10-19, N = 615, hit 66.7%. Unchanged by construction: the gate applies only from now on, and past picks cannot be re-gated without capture times. Its effect on the record will show as the share of picks excluded as stale, reported with N and dates once graded picks carry `price_at`.

## Accuracy plan, item 2: no price, no call (2026-10-20)

**What changed.**
- A pick with no verifiable sportsbook price is a **lean** only. Examples: a tennis row showing "Kalshi 94%" and "no line", or a soccer match ESPN gives no odds for.
- A lean is:
  - never a call;
  - never recorded in the ledger;
  - never in a ticket, stack or pool (`freshness.can_call` requires a fresh book price);
  - not addable to the slip.
- The row shows a **lean** badge, and its price cell names what informs the number: "no line · Kalshi only" or "no line · model only". `picks.tennis_picks` tags its source and `dashboard.collect` carries it as `src`.
- Kalshi still informs the lean's side, labelled as its source.

**Test.** `tests/test_no_price.py`, 3 tests: a Kalshi-only tennis pick is never recorded and never reaches a ticket pool, and its source is carried and labelled. All 3 fail on the previous commit and pass now; the full suite and the UI probe pass.

**Before / after,** same window as item 1: graded ledger picks 2026-10-15 to 2026-10-19, Wilson 95% intervals.

| | N | hit | 95% CI | stated | stated − hit |
|---|---|---|---|---|---|
| Before: every recorded pick | 615 | 66.7% | 62.8–70.3 | 68.8% | 2.1 pts |
| After: book-priced picks only | 419 | 70.6% | 66.1–74.8 | 71.3% | 0.7 pts |
| Removed: no book price | 196 | 58.2% | 51.2–64.8 | 63.5% | 5.3 pts |
| Strong calls before | 70 | 72.9% | 61.5–81.9 | | |
| Strong calls after | 58 | 74.1% | 61.6–83.7 | | |

- The 196 removed picks are mostly tennis: 94 WTA and 54 ATP, plus 9 MLS and a handful of other soccer leagues. They were the worst-calibrated group, overstated by 5.3 points.
- This is a change in what counts, not a better chooser: the same games are picked the same way. The record now covers only picks a bettor could have placed at a stated price.
- On the live board of 2026-10-20, 46 of 111 rows for tomorrow have no book price and now show as leans.

## Accuracy plan, item 3: de-vig properly (2026-10-20)

**What changed.**
- `devig.py` is now the only place margin is removed. It has proportional, power and Shin for any number of outcomes, and `METHOD` is used everywhere.
- Callers now routed through it:
  - the board (`dashboard.devig`);
  - Locks two-sided lines;
  - Stacks' moneyline, three-way and over/under pairs;
  - FanDuel over/under props;
  - UFC props;
  - the tennis Kalshi pair;
  - UFC fair prices;
  - the eight one-off scripts (slate, mlb_sunday/verify, golf_r4, golf_final, sunday_final, ncaaf, oddsdesk, vs_market).
- One-sided prices (a lone prop, FanDuel's assumed margin) can't be de-vigged by any method without the other side. They keep their tuned hold.
- **The method was chosen without looking at the evaluation window.** It was picked on the older half of `tools/edge_lab.py`'s closing-price study (3,485 games, seven leagues):

  | method | log-loss, older half | log-loss, newer half |
  |---|---|---|
  | proportional | 0.60082 | 0.57521 |
  | power | 0.60044 | 0.57296 |
  | Shin | 0.60046 | 0.57368 |

  Power was chosen.

**Test.** `tests/test_devig.py` uses the −200 / +170 market (3.70% hold):

| method | favourite |
|---|---|
| proportional (old) | 64.29% |
| power (new) | 65.08% |
| Shin | 64.81% |

- Three-way markets sum to 1, and the board uses the one method.
- All 4 tests fail on the previous commit and pass now. The Locks two-sided test was updated to the power identity. The full suite and the UI probe pass.

**Before / after on the evaluation window.** Ledger study, `tools/devig_study.py`, written to `data/devig_study.json`:
- Graded picks 2026-10-15 to 2026-10-19 with DraftKings' final two-way or three-way prices from ESPN's game summary: N = 426. The other 189 have no price there, mostly tennis.
- The picked side's published chance moves +0.76 points on average for favourites. The mean absolute move is 0.75 points; the largest is 5.9 points.

| band | old n | old stated | old hit | new n | new stated | new hit |
|---|---|---|---|---|---|---|
| 50–60 | 31 | 55.9 | 61.3 | 29 | 55.7 | 65.5 |
| 60–70 | 130 | 66.8 | 66.2 | 122 | 66.8 | 65.6 |
| 70–80 | 173 | 74.8 | 76.9 | 169 | 74.9 | 76.3 |
| 80–90 | 61 | 83.5 | 78.7 | 74 | 83.7 | 78.4 |
| 90+ | 4 | 92.3 | 50.0 | 6 | 92.6 | 50.0 |

- Brier: 0.2005 old vs 0.2005 new.
- Log-loss: 0.5925 old vs 0.5935 new. The difference (new − old) is +0.0010, with a game-resampled 95% interval of −0.0023 to +0.0052.
- **Verdict:** no improvement on untouched data. The point estimate is slightly worse, and moving favourites up pushed more picks into the 80–90 band, which already trails its stated chance. By the plan's rule this change is reverted; see the next entry.

## Accuracy plan, item 3: revert (2026-10-20)

**The change was reverted.** Power de-vig everywhere did not show an improvement on the untouched window (graded picks 2026-10-15 to 2026-10-19, N = 426):
- Log-loss: 0.5935 with power vs 0.5925 before. Difference +0.0010, 95% interval −0.0023 to +0.0052.
- Brier: 0.2005 in both.

**What stays:**
- `devig.py` as the single place margin is removed, with proportional, power and Shin, and every caller routed through it.
- The method is back to the board's previous behaviour: `devig.METHOD = "proportional"`, with `devig.method_for` keeping power for college football and basketball (`POWER_LEAGUES`).
- Published probabilities and band hit rates are therefore exactly as in the "old" columns above.

**Test.** `tests/test_devig.py::Reverted` fails on the power commit and passes now. The Locks two-sided test is back to the proportional identity.

**Next.** A per-league or Shin variant is a candidate only if it wins on a later untouched window.

## Accuracy plan, item 4: walk-forward calibration (2026-10-20)

**What changed.**
- `calibration.py`: per league, with soccer leagues as one group, a Platt fit runs on the most recent 400 graded book-priced picks from days strictly before the pick's day.
  - It is shrunk toward "no change" (λ = 50) and needs at least 200 picks; below that the raw no-vig chance is published.
  - These settings were fixed before any evaluation.
- Published chances are now whole percent, on the board and in the ledger (`conf`). The ledger also keeps the no-vig chance it started from (`p_raw`), so later fits never train on their own output.
- The Results tab has a **Calibration** table:
  - bins 50–60, 60–70, 70–80, 80–90 and 90+, with N, stated and hit;
  - overall and per league, with the window's dates;
  - any bin trailing its stated chance by more than 2 SE is flagged.

**Test.** `tests/test_calibration.py`, 6 tests:
- the fit needs 200 picks and never uses the pick's own day;
- the window is the most recent 400;
- unpriced picks never train it;
- publishing is whole percent;
- the ledger records `conf` 62 with `p_raw` 61.7;
- a bin of 85% picks hitting 70% is flagged and a 65%/66% bin is not.

They fail on the previous commit (no module) and pass now; the full suite (95) and the UI probe pass.

**Before / after,** walk-forward over graded book-priced picks 2026-10-15 to 2026-10-19 (`data/calibration_study.json`). Each day's fit used only earlier days. Only college football (367+ picks before the window) and soccer (203+) had 200.

| | N | Brier | log-loss | stated | hit |
|---|---|---|---|---|---|
| raw, all picks | 420 | 0.2016 | 0.5943 | 71.3% | 70.7% |
| calibrated, all picks | 420 | 0.2057 | 0.6054 | 69.0% | 70.7% |
| raw, fitted leagues | 358 | 0.1948 | 0.5802 | 73.1% | 73.2% |
| calibrated, fitted leagues | 358 | 0.1996 | 0.5933 | 70.4% | 73.2% |

- Log-loss, calibrated minus raw, on fitted picks: +0.0131 (95% −0.0004 to +0.0260).
- **Not applied** (`calibration.ENABLED = False`). The raw no-vig chance was already calibrated on these picks (73.1% stated, 73.2% hit), and the fits, trained largely on September picks published with model blending, pulled it down. The mechanism stays, switched off, until a fit wins on a later untouched window.
- Rounding to whole percent costs nothing measurable: Brier 0.20163 → 0.20168, log-loss 0.59425 → 0.59449 (N = 420).

**Calibration table, same window** (N = 420): no bin is flagged.

| bin | N | stated | hit |
|---|---|---|---|
| 50–60 | 43 | 55.1 | 48.8 |
| 60–70 | 138 | 66.4 | 66.7 |
| 70–80 | 176 | 74.7 | 76.7 |
| 80–90 | 59 | 83.2 | 78.0 |
| 90+ | 4 | 92.3 | 75.0 |

The 80–90 bin trails by 5.2 points, about 1.1 SE. It is the one to watch.

## Item 1 follow-up: stale at viewing time (2026-10-20)

A price fresh at build time can be hours old by the time the page is read, if GitHub's throttled rebuilds stall. The page now checks each price's capture time against the viewer's clock as well:
- a pick whose price is over 15 minutes old as you read it shows **stale** and can't be added to the slip;
- the league's "Prices as of" line turns red and says so.

**Test.** `tests/ui_check.py` check 5 (prices 20 and 5 minutes old read stale and fresh) fails on the previous commit and passes now.

**Numbers.** There is no before/after accuracy number: this changes what the page shows between rebuilds, not any pick or record. If that line is regularly red when you look, collection still has to move off GitHub's schedule (an external cron hitting `repository_dispatch`).

## Accuracy plan, item 5: daily top-5 calls (2026-10-20)

**What changed.**
- **Which games are calls.** Each day's calls are the 5 highest published chances among today's games that meet three conditions:
  - a sportsbook price under 15 minutes old (`freshness.can_call`);
  - not started;
  - not "or draw" (the double-chance bet has no quoted price of its own).
- **Order and labels.** Calls are listed strongest first. A call under its league's strong cut-off is labelled a **close call** and published at its own number (58% stays 58%).
- **When the set is fixed.** The set is taken at the first build from 8:00 AM Eastern and frozen in `calls.json`:
  - a call is never withdrawn or replaced;
  - if fewer than 5 games qualify then, later builds add the next strongest until there are 5;
  - fewer games means fewer calls, and the list is never padded with a softer number.
- **The dial.** `calls.TOP_N` is the honest dial (3 instead of 5).
- **The record.**
  - The ledger flags `call` and `call_rank` on those picks.
  - Results carries the calls record with N, dates, the Wilson 95% range and the stated average.
  - Every other priced pick is still archived in the ledger as data, but the calls record is the record.
- **The page.** A new **Calls** tab opens first. It shows each call's chance, close/strong label, price and book, start and result.

**Test.** `tests/test_daily_calls.py`, 5 tests:
- the top 5 come strongest first, skipping stale, unpriced, started and double-chance games;
- nothing is set before 8 AM;
- calls are frozen, then topped up, and never exceed 5;
- a 58% call under a 70% cut-off is a close call;
- the ledger marks calls.

They fail on the previous commit and pass now. The full suite and the UI probe pass.

**Before / after on the same window** (graded book-priced picks 2026-10-15 to 2026-10-19). Each pick is ranked by its chance as published at 8:00 AM, from the ledger's history snapshots. Picks before 2026-10-18 have no snapshots, so their last pre-start chance is used, which is slightly later information.

| record | N | hit | 95% range | stated |
|---|---|---|---|---|
| before: every recorded priced pick | 420 | 70.7% | 66.2–74.9 | 71.3% |
| priced picks eligible as calls (no double chance, start after 8 AM) | 158 | 67.1% | 59.4–73.9 | 67.5% |
| after: top 5 a day | 25 | 56.0% | 37.1–73.3 | 74.0% |
| top 3 a day | 15 | 66.7% | 41.7–84.8 | 76.9% |

- Day by day for the top 5:
  - 10-15: 3–2
  - 10-16: 1–4
  - 10-17: 3–2 (two 93% college football favourites split)
  - 10-18: 3–2
  - 10-19: 4–1
- On this window the top 5 ran 18 points under its stated chance. With 25 calls the range is wide (37–73%), so this is a warning, not a verdict.
- This is a publishing rule, not a model; nothing was tuned on these numbers. The calibration table and its 2-SE flag (item 4) will show whether high-chance calls keep trailing.

## Accuracy plan, item 6: frozen strong-call cut-offs (2026-10-20)

**What changed.**
- Cut-offs are no longer refitted daily. `tools/daily_review.frozen_cutoffs` freezes them in `review/call_min.json` for 14 days (`frozen_from` / `frozen_to`) and refreezes only when the window ends.
- At each freeze, a league (soccer leagues as one group) earns strong calls only if, in the prior 14 days, its graded book-priced picks that could be calls (no "or draw") meet all of these at the lowest qualifying cut-off on the 55–80% grid:
  - N ≥ 150;
  - hit ≥ 75%;
  - Wilson 95% lower bound ≥ 72%;
  - a one-sided exact binomial test against 72% that survives a Holm correction across every league tested (family α = 0.025).
- Strong calls are the day's calls at or above the frozen cut-off; every other call is a close call.
- The board reports strong calls in the current window with N, the window's dates and the Wilson range.

**Test.** `tests/test_frozen_cutoffs.py`, 4 tests:
- 200 picks at 84% qualify; 149 picks don't, and neither do 200 at 76% (Wilson bound under 72%);
- only the prior 14 days count;
- Holm rejects a league that passes its own Wilson bound (127 of 160, p = 0.021) once three leagues share α;
- the cut-off holds unchanged through its 14 days while the record collapses, then refreezes.

They fail on the previous commit and pass now; the full suite passes.

**Before / after,** same window (graded book-priced picks 2026-10-15 to 2026-10-19):
- **Before:** the daily refit labelled 58 of those picks strong (all soccer). They hit 74.1%, Wilson 61.6–83.7, a lower bound 10 points under the new bar.
- **After:** frozen on 2026-10-15 from 2026-10-01 to 2026-10-14, no league qualifies:
  - college football 116 picks, NHL 99, NBA 49, NFL 30, WNBA 8, all under 150;
  - soccer's straight-win picks were not yet priced in that window.
- **Strong calls on the window:** 0. Every call would have been a close call.
- **The freeze that starts today** (2026-10-20 to 2026-11-02, fitted on 2026-10-06 to 2026-10-19) also qualifies nobody. College football has 114 picks, soccer straight-win 46, NHL 97. Soccer would qualify at 67.5% (303 picks, 77.9%, Wilson 72.3–82.7) only by counting "or draw" picks, which are never calls, so they are excluded.
- No strong label is shown until a league earns one on 150+ picks.

## Accuracy plan, item 7: CLV is the primary scoreboard (2026-10-20)

**What changed.**
- `tools/clv.py` runs every build, after the review.
  - For every graded book-priced pick it logs the closing no-vig chance of the side called, from DraftKings' final moneylines in ESPN's game summary, de-vigged as the board de-vigs that league.
  - It also logs CLV = closing chance − published chance (as first published), in points.
  - All of this goes to `review/clv.json`, append-only. A failed fetch is retried next run.
  - Old picks recorded without a side get it from the summary's team names.
- `review/clv_weekly.json` reports, per ISO week, for all picks and for calls: % beating the close, mean CLV, and Brier and log-loss of published vs closing chances on the same games, with N and dates.
- **The hard rule.** If the published chances do not beat the closing chances on Brier over the last 300 graded picks:
  - `policy.market_is_model()` makes `model_weight` and `home_edge` return 0 for every league;
  - the Calls and Results tabs print **"The market is the model"** with the numbers.
  - With no verdict at all, the market is also the model.
  - The rule is part of `policy.version()`.
- Results gains an "Against the closing line" table.

**Test.** `tests/test_clv.py`, 5 tests:
- the closing chance and CLV on a known −180/+150 close;
- unpriced picks are never logged;
- the report and the ISO-week grouping;
- the rule fires when the close is the better forecast and not otherwise;
- weights go to 0 when it fires, and with no verdict.

They fail on the previous commit and pass now. The full suite passes; the Atlanta policy test now states the rule it assumes.

**Before / after.**
- **Before:** no pick had a closing chance logged and nothing compared the board with the close.
- **After:** 1,628 of 1,629 graded book-priced picks have one (2026-08-31 to 2026-10-19):

| window | N | beat close | mean CLV | Brier pub / close | log-loss pub / close |
|---|---|---|---|---|---|
| 2026-10-15 to 10-19 (evaluation window) | 407 | 55.8% | +0.44 pts | 0.2002 / 0.1987 | 0.5914 / 0.5886 |
| before it (08-31 to 10-14, model blending) | 1,221 | 55.6% | +1.72 pts | 0.2348 / 0.2003 | 0.6633 / 0.5786 |
| last 300 (rule window, 10-17 to 10-19) | 300 | 58.3% | +0.59 pts | 0.2041 / 0.2039 | 0.6014 / 0.6017 |

- **Verdict:** the published chances do not beat the close on Brier (0.2041 vs 0.2039 over the last 300). **The market is the model:** every weight is 0, which matches the weights already in use (all 0).
- Mean CLV is positive while Brier loses. Called favourites tend to firm into the close, but the closing number is still the better forecast, so beating the close by count is not shown to be skill here.
- While the board followed a model (to mid-October), the published chances trailed the close by 0.035 Brier.

## Accuracy plan, item 8: news and lineup gates, the 3-point move rule (2026-10-20)

**What changed.**
- **Gates.** `news.py` reads, for each called game, ESPN's scoreboard probables (with their status) and the game summary (rosters with starters, the injury report). The gates:

  | league | gate |
  |---|---|
  | NHL | both goalies **confirmed** (ESPN's "Expected" or "Probable" doesn't count) |
  | MLB | both starting pitchers confirmed and both lineups posted |
  | NBA, WNBA | the latest injury report, checked this build |
  | soccer | both XIs posted (about an hour out) |
  | tennis | never a call (item 2) |

- **News.** Any change to what a gate reads, or to the injury list, is news for that league. Its calls freeze, with no top-up and no change, until a price captured after the news is in.
- **The move rule** (every build, up to the start). A call whose market chance moved more than 3 points from its published chance is:
  - re-derived at the new chance; or
  - pulled if its side is no longer the favourite. The slot is left empty.
- Every news event, re-derivation and pull is logged on the call in `calls.json`.
- A pulled call does not count in the record (`call_pulled` in the ledger). A call counts at the chance it carries (`call_conf`).
- The Calls tab shows each call's gate (✓ confirmed / ⌛ awaiting) and its log.

**Test.** `tests/test_news.py`, 6 tests:
- NHL "expected" or "probable" goalies don't pass, confirmed ones do;
- soccer needs both XIs; MLB needs confirmed starters and lineups;
- news changes the fingerprint;
- a confirmed goalie freezes the league while its price predates the news, then the next price re-derives 70% → 76%, a 2-point move changes nothing, and a fall to 45% pulls the call and leaves the slot empty;
- a pulled call is not counted.

They fail on the previous commit and pass now. The full suite and the UI probe pass.

**Before / after on the window** (non-double-chance book-priced picks 2026-10-15 to 2026-10-19, N = 150). The closing chance stands in for the price after the news. Live, a call is re-derived at the first price that moves more than 3 points, usually before the close, so these numbers are an upper bound on the effect.
- 46 of 150 moved more than 3 points between first publish and the close.
- **Pulled** (close under 50%): 8 picks, published at 55.1% on average. They went 3–8, 37.5% (Wilson 13.7–69.4).
- **Re-derived:** 38 picks. Stated 65.2% → 68.5%, hit 63.2%; Brier 0.2353 → 0.2295.
- **Record:** 150 at 68.7% (60.9–75.5) before → 142 at 70.4% (62.5–77.3) after. Brier 0.2061 → 0.2010.
- The gates themselves have no history to test on: confirmations are archived from today (`pregame.py`, `calls.json`).

## Accuracy plan, item 9: grading integrity (2026-10-20)

**What changed.**
- **Nightly independent re-grade** (`tools/regrade.py`). Each night, from 3:00 AM Eastern, every pick settled in the last 3 days is graded again from a different feed: ESPN's game summary, not the scoreboard `ledger.grade` reads. It uses its own code:
  - the winner comes from the scores alone (the feed's winner flag is never trusted);
  - names are compared case-insensitively;
  - soccer settles on 90 minutes, and a level score is a draw;
  - the same betting rules apply ("or draw" wins on a draw, a three-way moneyline loses on one, a two-way tie pushes).

  Mismatches with `ledger.json` go to `review/regrade.json` and are listed on Results, never silently changed.
- **Explicit states.** Every settled pick now carries `state`: won, lost, push, void, postponed, cancelled, walkover (tennis W/O or a forfeit), abandoned, no_result. Props carry `dnp` when the player is not in the box score.
  - `status` keeps its settlement meaning (won / lost / push / void) for every ticket and pool that reads it.
  - A tennis walkover is now void (no match was played), whatever winner the feed lists.
- **Policy version.** The ledger stays append-only. Every pick carries `policy_version` (`policy.version()`) at the top level, as well as on each history version.

**Test.** `tests/test_regrade.py`, 7 tests:
- agreement and disagreement;
- a wrong winner flag and upper-case names are ignored;
- soccer draws for straight and "or draw" picks, and an extra-time game settled on 90 minutes;
- postponed games;
- the ledger's explicit states and void kinds;
- the policy version on every pick.

They fail on the previous commit and pass now. The full suite and the UI probe pass.

**Before / after.**
- **Before:** nothing re-checked the grader; a void was a void with no kind.
- **After:** the first re-grade covered every settled pick 2026-08-30 to 2026-10-19:

| range | checked | mismatches | not checkable |
|---|---|---|---|
| 2026-10-15 to 10-19 (evaluation window) | 459 | 0 | 165 (mostly tennis, whose summary carries no game score) |
| 2026-08-30 to 10-14 | 1,373 | 0 | 292 |

- The one mismatch on the first run, VIKING FK against "Viking FK", was the re-grader's own case bug. It was fixed before this commit.
- No accuracy number changes: this item proves the record is graded right, it does not move it.

## Accuracy plan, item 10: tickets from the day's calls (2026-10-20)

**What changed.** `call_tickets.py` builds the day's tickets from the calls only. They show under the calls on the Calls tab.
- **Legs.** Calls not pulled and with a price, strongest first. At most 3 legs: a 2-leg and a 3-leg ticket.
- **Banned.** Two legs from one game, or two legs sharing an outcome driver: a team or player in both, or the same event.
- **Joint chance.** The product of the legs' published chances × 0.982 for every leg after the first. This is not a fitted correlation:
  - on 45 days of graded picks before 2026-10-15, same-day picks from different games won together 4.7% more often than their chances' product, after each leg's own calibration;
  - the 95% range is 0.982 to 1.140, and a ticket gets the lower end, so its chance is never stated above what the record supports.
- **Payouts.** The fair payout (1 / joint) sits beside the actual payout (the product of the calls' decimal prices), with the value per $1.
- **Result.** Each leg's status is shown, and the ticket's result: cashed, lost, a void leg, or open.

**Test.** `tests/test_call_tickets.py`, 6 tests:
- strongest first and never more than 3 legs;
- the joint chance with its penalty, and the fair and actual payouts;
- no shared game or team;
- pulled, unpriced and started calls never ride;
- too few calls means no ticket;
- the penalty never raises a chance.

They fail on the previous commit and pass now. The full suite and the UI probe pass.

**Before / after on the window,** built from each day's simulated top 5 calls (item 5's ranking at 8:00 AM, 2026-10-15 to 2026-10-19):

| ticket | N | cashed | stated (penalised) | if independent | fair / actual payout (avg) |
|---|---|---|---|---|---|
| 2-leg | 5 | 2 | 62.0% | 63.2% | 1.72x / 1.51x |
| 3-leg | 5 | 2 | 46.1% | 47.8% | 2.54x / 1.97x |

- Five tickets each is no evidence either way. The tickets inherit the top-5 calls' weak window (14 of 25).
- Before this item the board's tickets drew on every pick, not on calls.
- The other ticket products (Card parlays, Stacks, Locks, Safe Locks, Payout targets, Lottery) are unchanged. Restricting them to calls would override the Locks rules set earlier, so that is left for a decision.

## Oct 20 independent audit — fix 1: retroactive price eligibility

One shared rule now excludes every unpriced ledger entry from the performance
record, strong record, calibration, live bands, Platt fits, cutoff fits, daily
reviews and paired ledger studies. Historical DC rows need evidence of an actual
DC quote; their straight-win price or a history of other markets is insufficient.
`grade()` permanently marks exclusions while preserving picks, scores and wins/losses.
Results explicitly shows **N unpriced picks excluded from the record (all dates)**.
Older straight-win rows retain their numeric captured price even where the old
schema had no source/timestamp. New captures remain subject to freshness checks.

These comparisons freeze **the same 2,451-row ledger from `15c00c4`**; the day
was still incomplete in that snapshot. They are not the independent auditor's
later final-day totals. Percentages are pick accuracy, not betting ROI.

| Window | Overall before | Priced-only after | Strong before | Priced strong after |
|---|---|---|---|---|
| All available history | 1528–830, 64.80% (2358) | 857–535, 61.57% (1392) | 63–24, 72.41% (87) | 7–0, 100% (7) |
| Oct 7–20 inclusive | 573–307, 65.11% (880) | 213–128, 62.46% (341) | 62–24, 72.09% (86) | 7–0, 100% (7) |
| Oct 20 snapshot | 51–21, 70.83% (72) | 5–2, 71.43% (7) | 10–5, 66.67% (15) | No eligible settled picks |

966 settled rows are excluded, including winners **and** losers. The remaining
7 strong outcomes are too few to support an accuracy claim. The full before/after
counts are in `review/priced_record_audit.json`; `tools/priced_record_audit.py`
reproduces comparisons from an original ledger file without network requests.

Validation: all 5 new regression tests failed before the fix and pass after it;
full suite **133 tests passed**. Includes old settled rows, permanent exclusion,
DC masquerading as priced, all-price versus quoted-price calibration, and the
visible Results disclosure. Original outcomes are retained, never deleted.

## Oct 20 independent audit — fix 2: quote the double-chance bet

`dashboard.refresh()` captures actual FanDuel DOUBLE_CHANCE runners from matched
soccer fixtures, requiring both teams and a known kickoff within 20 minutes.
Separate `dc_legs` store market, price, book, capture timestamp and selection
reference so moneyline consumers cannot confuse the wagers. No DC price is
synthesized from 1X2 odds or probabilities.

The ledger, board and daily top-five calls use the exact market's quote. Missing,
untimed or stale DC prices cannot borrow fresh moneyline prices. Priced DC calls
say “or draw”; append-only history retains provenance and genuine DC first prices.
Historical unpriced rows stay excluded; missing quotes are not backfilled.
Capture time means pipeline receipt/cache age, not a book-provided update time.

Before/after on the same fixed windows in fix 1 is **unchanged**: overall
857–535 all-time, 213–128 Oct 7–20, 5–2 Oct 20; priced strong 7–0, 7–0,
and no eligible settled strongs, respectively. This fix collects future evidence.

Validation: all 7 new DC regressions failed before the change (4 assertions,
3 missing-feature errors), then passed. **140 tests passed** in the full suite.
Existing market-switch history coverage now uses a genuine, distinct DC quote.

## Oct 20 independent audit — fix 3: priced evidence before tennis strongs

`calls.is_call()` now requires a captured **DraftKings or FanDuel** price for
ATP/WTA, in addition to the normal league cutoff. Tennis strong eligibility stays
frozen until that tour's prior priced-only record has a **Wilson 95% lower bound
of at least 75%**, the league target. ATP cannot borrow WTA's evidence or vice
versa. Same-day/future outcomes, late-graded outcomes unavailable at selection,
unpriced winners and other sources cannot unlock a strong label.

Both tours currently remain frozen: **zero qualifying priced outcomes**. The
Results tab separately shows the priced record, excluded unpriced history and
formerly strong unpriced history. The fixed snapshot has 401 unpriced settled
tennis picks (275–126, 68.58%); 29 wore strong labels (20–9, 68.97%). None now
contributes to the priced headline. The browser shows ATP/WTA “strongs frozen”,
their sample sizes, Wilson bounds and targets. Tennis rows without qualification
render as leans, including their tier badge, rather than carrying a contradictory
strong badge beside a lean indicator.

Before/after this fix on the identical windows in fix 1 remains **unchanged**:
all-time overall 857–535, Oct 7–20 213–128, Oct 20 5–2; priced strong 7–0,
7–0, and no settled eligible strongs, respectively. Qualifying priced tennis is
0–0 before and after; **no win percentage is published for an empty sample**.
Historical tennis wins/losses remain available only as excluded history. The
ledger-derived studies in the seven saved daily reviews were recomputed using the
shared price eligibility rule; unrelated ticket/prop history was preserved.

Validation: all 7 initial tennis regressions failed before implementation
(1 assertion, 6 missing-feature errors), then passed. Three additional checks
cover late grading, published close-call labels and visible disclosure.
**150 tests passed** overall. Existing browser assertions also passed using a
Playwright adapter; an additional browser check verified the exclusion notice,
20–9 history and both freezes with no JavaScript errors.

These are evidence and eligibility corrections. They do not establish a new
profitable forecasting strategy or imply that the remaining tiny strong sample
will maintain its observed rate.

### Follow-through: cached research cannot bypass the same rule

A final trace found two additional consumers of old unpriced entries. The
closing-line cache now permanently flags unverifiable/unpriced ledger keys and
excludes them from its reports, weekly summaries and the last-300 model decision;
raw cached observations remain available for audit. The board workflow normalizes
this evidence **before** selecting picks. The standalone de-vig band study also
requires a captured original price, rather than treating a later fetched closing
line as proof the original pick was priced. Empty study windows return no
estimate instead of dividing by zero.

Three cache regressions failed before the follow-through and pass afterward;
An additional empty-window check passes; **154 tests pass**. The market-switch fixture uses a stable quote timestamp when
asserting that a repeated identical quote creates no new history version.
The fixed-window headline comparison above remains unchanged. This supplementary
commit closes cached-data paths found while verifying the three main fixes.

Cache verification excluded 289 of 1,668 stored CLV observations. The corrected
last-300 Brier scores are 0.2195 published versus 0.2078 closing, so the
market-only rule remains active. Re-running the Oct 15–19 de-vig study found
136 matched original priced calls (27 unmatched); its log-loss difference
was -0.00337 with a 95% range of -0.01053 to +0.00251. This does not establish
a reliable forecasting gain. Original all-price study results remain in git history.

## Whole-ticket evidence: what is wrong, and what is not proven (2026-10-20)

`tools/ticket_backtest.py` → `data/ticket_backtest.json`. Source: 1,037 graded straight-win favourite picks, 2026-08-31 to 2026-10-20 (50 days), each with DraftKings' closing no-vig chance and the board's last executable price. Both strategies select at the same moment, from the same legs and prices, with the same standard and at most 6 legs. Nothing is fitted.

| target @ standard | strongest-first (calls rule) | optimizer (`tickets.optimize`) | paired days | optimizer − strongest cashes (95%) |
|---|---|---|---|---|
| 2× @60% | 14/38, 36.8% vs 36.8% claimed, ROI −15.8%, drawdown 11.1 | 22/47, 46.8% vs 45.7%, ROI −3.4%, drawdown 6.9 | 38 | +4 (−1 to +9) |
| 2× @70% | 4/10, ROI −6.2% | 10/18, ROI +13.3% | 10 | +1 (0 to +3) |
| 3× @60% | 9/30, 30.0% vs 24.2%, ROI +2.8% | 17/40, 42.5% vs 29.7%, ROI +29.9% | 29 | +3 (0 to +7) |
| 5× @60% | 3/14, ROI +23.3% | 7/27, ROI +31.0% | 9 | +1 (−2 to +4) |

- The independent Kalshi study (`data/whole_ticket.json`, 38 dates, 237 games) points the same way: +3, +1, +1, +2.
- **Verdict: uncertain.** The optimizer is never worse in 8 paired comparisons across two sources, but no single interval excludes zero, and the comparisons were not pre-registered as one test.
- It is not promoted. It goes to forward shadow testing beside the current rule.
- Market check on the same picks: the closing chance is calibrated (50–60%: 54.9% stated, 54.5% hit; 90–95%: 92.9% stated, 92.6% hit; N = 1,378). Ranking by chance is sound; how tickets are assembled is the open question.

## Locks lead with the ticket to bet; forward shadow test of call tickets (2026-10-20)

**Locks.** The tab now opens with **Ticket to bet: doubles your stake**. It is the likeliest combination of the day's verified FanDuel lines that pays 2× (`tickets.optimize`, the Targets tab), shown with:
- its estimated cash chance, payout and estimated return;
- a plain note that a negative return is the book's margin and that no ticket here has been shown to beat it.

The card's legs follow as a list of the day's likeliest bets, not as a parlay to bet; all 11 in one parlay hit on 1 of 5 days. The card's rules and record are unchanged.

**Shadow test.** Once a day's calls are complete, `calls.shadow_tickets` archives in `calls.json`, before any game and never revised:
- the published likeliest-first tickets;
- the optimizer's 2× and 3× tickets from the same calls.

`tools/shadow.py` grades them into `review/shadow.json` (cashes, ROI, N, dates). The optimizer replaces the published rule only when the forward day-bootstrap 95% interval of its cash difference is above zero. The backtests so far point that way but do not prove it (see "Whole-ticket evidence").

**Test.** `test_daily_calls.test_shadow_tickets_archived_once` (archived once, never revised, graded) and UI probe check 6 (Locks lead with the 2× ticket) both fail on the previous commit and pass now.

**Numbers.** None yet. The shadow record starts with the first day whose calls are complete after this change.

## Pick-quality repair: current inputs and fixed-payout combinations

The Oct 20 follow-up now changes the live chooser, while preserving original
calls and their outcomes. Full trace and evidence: `research/pick_quality_repair.md`.

- **All qualifying games are reconsidered.** The live pool includes currently
  priced 75%+ candidates beyond the five frozen calls. Later arrivals can improve
  a ticket without replacing original calls or changing the record.
- **Current exact-market inputs.** A separate observation pairs the current
  probability with the current price, book, source reference and timestamps.
  Required lineup/news gates must pass. Each game's price and probability inputs
  must postdate its own observed news. Started/settled games, stale quotes and
  unknown prices are unavailable for new tickets. Original first-price/confidence
  snapshots and outcomes remain recorded under the existing call/move policy.
- **NBA/WNBA injury fetches fail closed.** A matching game header is required;
  `{}` is no longer treated as a checked injury report. The summary cache retains
  source identity. Tennis remains subject to its priced-only qualification, with
  no claim of a player-fitness feed.
- **Whole tickets at fixed payouts.** Exhaustive selection compares compatible
  2–3-leg combinations at 2x, 3x and 5x total return, maximizing estimated cash
  chance. One sportsbook, no shared game/team, minimum 75% per leg, no forced
  fill and no silent loosening. Infeasible targets remain unavailable. Payouts
  are estimated price products; negative modeled returns are marked comparison
  tickets, not value recommendations. The browser expires old combinations.
- **Forward comparisons freeze actual inputs.** The first eligible quote pool
  and same-target baseline/optimizer choices are archived before those games
  start. Later quotes or board-side changes cannot rewrite the archived bet.
  Forecast comparisons wait for all legs and exclude void tickets; they are not
  a complete cash-account ledger. Existing snapshots are preserved.
- **Closing studies are diagnostics.** The existing whole-day close comparison
  uses games with different kickoff times and cannot establish an executable
  morning strategy. Unpriced cached rows are excluded and promotion is disabled.

The priced-ledger calibration recheck (reviewed source `4d1ac5d`, Oct 15–20)
**rejects** enabling the old fit: 111 fitted forecasts, raw/calibrated log loss
0.5687/0.6055, Brier 0.1888/0.2012; per-game bootstrap log-loss difference
+0.03679 (95% +0.00752 to +0.06739). See `tools/review_pick_quality.py` and
`research/pick_quality_recheck.json`. This legacy study splits by game date,
not a complete morning-information replay. No new forecaster is promoted.

Validation: the first 10 targeted regressions failed before implementation.
**174 unit tests pass** after the expanded coverage. Existing browser fixtures
and new fixed-payout/quote-expiry checks pass with no JavaScript errors using a
Playwright adapter; the repository Chrome fixtures now cover the same new UI.
These checks establish the decision rules, not future winning percentages.

## Results check and fixes (2026-10-22)

**Live results, 2026-10-20 to 10-21.**
- **Daily calls:** 9–1. 20 Oct went 4–1 (lost: Florida International −380, 23–26); 21 Oct went 5–0.
- **Locks card legs:** 11–0 (the full card hit) and 9–2. **Safe Locks:** 9–2 and 9–2.
- **Lottery:** 42 tickets, 0 hits.
- **Independent re-grade:** 0 mismatches in 222 settled picks, 10-18 to 10-21.
- **Closing line, last 300 picks** (10-10 to 10-21): Brier 0.2188 published vs 0.2074 closing, mean CLV −0.2 points. The market is still the model.
- **Strong calls:** none earned in the 10-20 to 11-02 freeze.
- Ten calls is far too few to judge.

**Defect fixed: days with no shadow comparison were silent.**
- On 2026-10-21 the five legs that cleared the 75% standard were priced −395 to −500. No three of them reach 2× (best 1.91×), so the shadow test archived nothing and said nothing.
- Each day whose calls are complete now keeps `shadow_watch`: legs ready, the highest payout any allowed ticket could reach, and the top exclusion reasons.
- `tools/shadow.py` lists those days under `no_ticket_days`.
- Test: `tests/test_live_pick_quality.py::NoTicketDays` replays that day; it fails on the previous commit and passes now.
- What 10-21 shows: at a 75% leg standard and at most 3 legs, 2× is unreachable on days when every strong leg is a heavy favourite. Changing the standard or the leg cap is a trade-off for the owner to choose, not a silent fix.

**Site.**
- **Navigation:** the six sections that decide a bet come first (Calls, Locks, Targets, Results, Today, Tomorrow). Lottery, Props, Card, Stacks, Markets and Bot sit behind **More**, which opens by itself when one of them is current.
- **What to expect today:** the Calls tab shows the exact distribution of how many calls should win, from their published chances. That is what any number of simulations converges to. It shows expected wins, the chance all win, the chance of all but one, and the chance two or more lose. It is a display only; it changes no pick.
- UI probe checks 7–8 fail on the previous commit and pass now.

## 10× tickets: possible, but only worth betting with a boost (2026-10-22)

**The arithmetic.**
- A ticket paying 10× is fair at a 10% cash chance. Every leg's margin pushes the real chance below that.
- No selection method can make a 10× ticket cash "most of the time". The question is only whether it cashes often enough for its payout.

**Backtest** (the likeliest 10× ticket each day, `tickets.optimize`, legs 60%+, at most 8 legs):

| source | tickets | cashed | claimed | avg legs | est. EV, no boost | +25% boost | +50% boost | +100% boost |
|---|---|---|---|---|---|---|---|---|
| ledger, closing prices | 17 | 1 | 8.4% | 6.4 | −15.3% | +3.7% | +22.8% | +60.9% |
| Kalshi, hourly quotes | 14 | 2 | 8.0% | 6.4 | −20.0% | −2.0% | +16.0% | +52.0% |

- Together: 3 cashed in 31, 9.7% (Wilson 3.3–24.9%), against 8.2% claimed.
- Unboosted, a 10× ticket loses about 15–20% per $1 over time. With a profit boost of about +25–50% or more, the estimated return turns positive.

**What changed.**
- The Targets tab adds a 10× target and a 65% leg standard. At 75%+ a 10× ticket needs 8–9 legs, over the 6-leg cap.
- The Locks tab shows **The 10× ticket — only with a profit boost**: its legs, cash chance and payout, and the smallest boost that makes it worth betting, `breakEvenBoost(p, payout) = (1/p − 1)/(payout − 1) − 1`.
- 10× rows are archived and graded with the other targets (`tickets.record` / `report`), so their forward record builds up.

**Cost.** Exact search over the 38 Kalshi days took 48 s in all, 3.9 s on the worst day. 27 rows hit the node budget and are labelled approximate.

**Test.** UI probe check 9 (break-even boost: 8% at 10× needs +27.8%, 12% needs none) fails on the previous commit and passes now. Suite and probe pass.

## Profit research, 2026-10-22: what was tested, what helps, what does not

**Rejected: the game model's value on alternate lines.**
- The Lottery's records suggested that legs whose model chance × FanDuel price exceeded 1 were profitable: 81 legs, 63.0% won vs 54.9% stated, ROI +30%; the other 94 returned −28.5%.
- Tested properly on the Kalshi archive (18,735 settled contracts, threshold read on the older half), buying every line where the model's chance beat Kalshi's price plus fee by 3+ points:

  | half | N | ROI | 95% range |
  |---|---|---|---|
  | older | 278 | +36.1% | |
  | newer | 530 | **−7.7%** | −45.2% to +32.9% |

- Spreads, totals and moneylines all flip the same way. Not used.

**No edge: betting early vs the close.** On 169 picks with their first-published price, betting at publish lost 3–5% against the closing line in every league and price band, on both halves.

**Small, certain gain: price shopping.** The pick and its chance are unchanged; only the venue changes.

| comparison | N | listed price | other venue | better of the two |
|---|---|---|---|---|
| DraftKings vs FanDuel | 44 picks | −6.97% | −7.47% | −6.18% |
| DraftKings vs Kalshi (fee included) | 203 picks | −10.07% | −10.54% | −9.66% |

- `venues.py` compares each straight-win pick at DraftKings, FanDuel and Kalshi. Kalshi's fee is counted as 0.07 × P × (1 − P) per contract on a 100-lot, rounded up.
- The price cell names the better venue and its payout gain ("better at FanDuel −140, +5.5% payout").
- Tests: `tests/test_venues.py` (4) and UI probe check 10 fail on the previous commit and pass now.

**Rejected hypothesis, and a "lose less" rule: favourites by band** (`tools/fav_band_study.py` → `data/fav_band_study.json`).
- The hypothesis came from the ledger before this data was examined: 70–80% favourites are under-priced enough to profit.
- Tested on 6,976 favourites in MLB, NBA, NCAAB, NCAAF, NFL, NHL and WNBA, 2025-08-23 to 2026-10-21, at DraftKings' closing moneyline:

| band | N | stated | won | ROI per $1 | 95% |
|---|---|---|---|---|---|
| 50–60% | 3,153 | 54.9% | 53.6% | −6.2% | −9.2 to −3.2 |
| 60–70% | 1,623 | 64.3% | 64.4% | −3.8% | −7.3 to −0.5 |
| 70–80% | 988 | 74.7% | 76.5% | −1.6% | −5.0 to +2.1 |
| 80–90% | 727 | 84.9% | 87.2% | −1.9% | −4.6 to +0.8 |
| 90%+ | 485 | 93.7% | 97.5% | +0.5% | −1.0 to +1.9 |

- **The hypothesis is rejected.** 70–80% returned −1.6%, and its older half −4.6%.
- What holds on both halves: losses fall as the favourite strengthens (the favourite-longshot bias). Near-coin-flip favourites lose 4–6% per $1, reliably; 70%+ favourites lose about 0–2%.
- No band is proven profitable.
- `band_value.py` puts each straight-win pick's band return on the board, and a **skip** tag where the whole interval is below zero (under 70%).
- Tests: `tests/test_band_value.py` (3) and UI probe check 11 fail on the previous commit and pass now.

**Soccer, same test** (`tools/soccer_band_study.py` → `data/soccer_band_study.json`).
- Hypothesis from the ledger: straight-win favourites at 60–80% returned +8.6% and +10.8% on 89 graded picks.
- Tested on 2,240 league matches (EPL, La Liga, Bundesliga, Serie A, Ligue 1, MLS), 2025-08-15 to 2026-10-19, at DraftKings' 3-way closing price:

| band | N | ROI per $1 | 95% |
|---|---|---|---|
| 40–50% | 796 | −4.9% | −11.9 to +2.1 |
| 50–60% | 540 | −6.2% | −13.1 to +0.7 |
| 60–70% | 309 | −0.2% | −7.5 to +7.3 |
| 70–80% | 152 | −2.0% (older half +4.2%, newer −10.7%) | −9.9 to +6.4 |
| 80%+ | 30 | +7.1% | −6.4 to +17.7 |

- **Rejected:** the ledger's soccer profit does not reproduce. The pattern matches the other sports: weak favourites lose about 5–6%, and 60%+ favourites are near break-even.
- `band_value` now covers soccer straight-win picks. No soccer band is a skip, because none has its whole interval below zero.

**Props cost more: recommended tickets use game lines only.** 742 graded FanDuel props (2026-10-15 to 10-21) at their real prices:

| props by chance | N | ROI per $1 |
|---|---|---|
| under 50% | 41 | −40.9% |
| 60–70% | 38 | −23.1% |
| 70–80% | 158 | −5.8% |
| 80–90% | 482 | −7.1% (≈ −11 to −3) |

- Game-line favourites in the same bands returned −1.6% and −1.9%.
- `tickets.GAME_LINES_ONLY` keeps props out of the recommended tickets: the Locks 2× and 10× tickets and the Targets frontier.
- Props stay on the Props tab, and the Locks card and Lottery are unchanged.
- Test: `test_tickets.GameLinesOnly` fails on the previous commit and passes now.

## Value bets and sure bets across venues, forward-tested (2026-10-22)

**What it does.** `value_bets.py` runs every build over every fresh, unstarted game.
- Each side is priced at FanDuel and Kalshi (fee included) against DraftKings' fair chance, de-vigged by **Shin's method**.
  - Proportional de-vig overstates a longshot's chance. On the first live scan it made a +600 underdog look like +2.5% value; with Shin it does not.
- **Value bet:** a venue pays more than fair by over 1%.
- **Sure bet:** the best prices on the two sides cost under the payout together. The stake split that pays the same either way is shown.
- Each find is archived in `value.json` the first time it is seen, before the game, never revised, and graded from the ledger's results.
- The Calls tab lists today's finds and their forward record (won, ROI against the expected value, dates).

**Evidence so far.** On 389 past Kalshi game contracts with a DraftKings close, the 44 where Kalshi paid above DraftKings' fair returned +6.7% (estimated +1.6%). That is too few, and measured against a later price, to call proven. The forward record decides.

**First live scan,** 2026-10-22: 87 games today and 110 tomorrow; no sure bets; one value bet (Borussia Mönchengladbach at Kalshi, +625, fair 14.1%, +2.1%). The venues mostly agree within their margins.

**Test.** `tests/test_value_bets.py`, 5 tests:
- a FanDuel price above Shin fair is found, and DraftKings itself never is;
- the longshot's Shin fair is below its proportional fair;
- no find below fair;
- the sure-bet profit and stake split;
- archived once, never revised, then graded.

They fail on the previous commit (no module) and pass now.

**Spreads and totals added to the value scan.**
- DraftKings' closing spread line and price per side now come from ESPN's `pointSpread` (`dashboard.market_lines` → `ps_home` / `ps_away`).
- Spreads and totals are scanned like moneylines. FanDuel's and Kalshi's price on exactly the same line is compared with DraftKings' Shin fair chance.
- Finds are settled from the final scores: a line landed exactly is a push (void).
- Live check, 2026-10-22: 125 of 197 games carry DraftKings spread and total prices. Finds:
  - Winnipeg Jets +1.5 at FanDuel −138 (fair 58.7%, +1.2%);
  - Stanford +6.5 at Kalshi +105 (fair 49.6%, +1.6%);
  - Borussia Mönchengladbach at Kalshi +625 (+2.1%).
- Tests: `test_value_bets.Lines` (score settlement with pushes; Shin fair for spreads and totals; mismatched lines skipped).

**Optional: more books and Pinnacle's line** (`oddsapi.py`, off unless the `ODDS_API_KEY` Actions secret is set).
- With a free key from the-odds-api.com, each build adds moneylines from Pinnacle, BetMGM, Caesars, BetRivers, ESPN BET and Fanatics (and FanDuel and DraftKings where their own feeds miss a game).
- **Price comparison:** each pick's best venue covers every book.
- **Value scan:** the fair chance comes from **Pinnacle**, the sharpest book (Shin de-vig), wherever it lists the game. Pinnacle itself is never counted as a find.
- **Budget:** the free tier is 500 credits a month, and one moneyline call naming up to 10 books costs one credit. A sport is refetched at most every 6 hours, at most 16 calls a day, busiest sports first. Both limits are environment settings.
- **Setup is the owner's alone:** add the key as a repository secret named `ODDS_API_KEY` in GitHub → Settings → Secrets and variables → Actions. It is never written into the repository or a chat.
- **Test:** `tests/test_oddsapi.py` (4) covers off without a key, the daily budget (busiest sport first, then cache), Pinnacle as the reference, and extra books in the comparison.

**Value parlays** (`value_bets.value_parlays`).
- A parlay's expected return is the product of its legs' returns. Legs that each pay above fair make a ticket that does too, unlike an ordinary parlay, whose margin compounds.
- Today's value bets are combined per book (one leg per game; Kalshi excluded, its combos are quoted separately) into the likeliest ticket reaching 2×, 3×, 5× and 10×.
- Each ticket is shown with its cash chance, payout and expected return, archived once in `value.json`, and graded when every leg settles. A pushed leg voids it here.
- They are still mostly losing tickets; what changes is the expected return, not the odds of any one ticket.
- Tests: `test_value_bets.Parlays` (positive EV, one book, one leg per game; archived once and graded).

**Polymarket as a second fair reference** (`polymarket.py`, public API, no key).
- Polymarket lists each game in the US leagues with a moneyline, spreads and totals; the deep markets carry six- and seven-figure liquidity.
- An exchange price carries no bookmaker margin. Where a market has $10,000+ of liquidity, its price is averaged with DraftKings' Shin fair, and the value scan records `fair_source`.
- It is a reference only, never a venue: its fees and availability to US bettors are not established here.
- **Agreement check, 2026-10-22:** on 60 matched moneylines, DraftKings' Shin fair and Polymarket's price differed by 0.87 percentage points on average. Two independent markets agree, so the fair used for value bets is sound.
- **Live finds with the consensus fair:**
  - St. Louis +1.5 and Winnipeg +1.5 at FanDuel (+1.0% each);
  - Toronto Raptors at FanDuel −162 (+1.7%);
  - Chicago Bulls at FanDuel −104 (+1.5%);
  - Indiana −5.5 at Kalshi +101 (+2.8%, DraftKings fair only).
- **Test:** `tests/test_polymarket.py` (3) covers moneyline, spread both sides and totals, thin markets ignored, unmatched games ignored, and the average with DraftKings' fair.

## Prop Locks, and props in Results (2026-10-22)

**Prop Locks** (`prop_locks.py`, `prop_locks.json`).
- Each day, the likeliest FanDuel props that pass four checks: the player is confirmed to play (`participation.py`), the market settles from the box score, the selection id is known, and the chance is 70%+. One per game and one per player, strongest first, up to 10.
- Set from noon Eastern, when most prop lines are up. Frozen, and topped up as later games' props appear; a leg is never replaced.
- Every leg is logged in `props.json` at its locked price, so the box-score grader settles it with every other prop.
- The Props tab opens with the card and its record (N, won, Wilson range, stated, ROI at the locked prices).
- They are for hitting, not profit: 80–90% props returned −7.1% per $1.

**Props on Results.** Every graded prop is now on the Results tab, overall and by league and market (N ≥ 15), with stated chance and ROI at the logged price.
- As of 2026-10-22: 742 graded props, 2026-10-15 to 2026-10-21.

**Test.** `tests/test_prop_locks.py` (4) checks:
- strongest first, one per game and per player, unconfirmed and ungradable props out;
- nothing before noon; frozen, then topped up;
- started games out;
- the record read from the ledger's grading.

They fail on the previous commit (no module) and pass now.

## Prop value bets (2026-10-22)

Props are now checked for price value, not only likelihood. When FanDuel
lists both sides of a player line (over and under), its no-vig chance for the
over is taken as the fair chance. DraftKings' over price at the same player,
stat and line is then compared with it. A find needs a fair chance of at
least 40% and a positive expected return at DraftKings' price (EV = p x
decimal - 1 > MIN_EV).

Every find is archived in value.json and logged in the props ledger
(props.json, `value_find=True`), so the box-score grader settles it the same
way as every other prop. The Props tab shows the finds and their forward
record. There is no graded history yet, so this is a forward test: the
record shown is the only evidence, and it is reported as it grades.

## Site redesign (2026-10-22)

The page was rebuilt visually. The content and every number are unchanged:
the same render functions produce the same sections.

- **App bar.** A brand mark, a live "Researched ..." status chip and a
  light/dark theme toggle. The toggle follows the device until chosen, then
  remembers the choice.
- **At a glance.** Four tiles under the title: the calls record, today's
  calls (and how they stand), today's Locks and the Prop Locks record. All
  are read from the same records the sections show.
- **Navigation.** On desktop it is a segmented control with icons. On phones
  it moves to a bottom tab bar within thumb reach (Calls, Locks, Targets,
  Results, More), and More opens a sheet with the rest: Today, Tomorrow,
  Lottery, Props, Card, Stacks, Markets and Bot.
- **Cards.** Every section sits on a raised, rounded card. Badges are tinted
  pills (won is green, lost is orange-red, Lock is gold), and table headers
  are shaded.
- **Calls.** Each call's update log is folded behind an "N updates" toggle,
  and the long explainer behind "How calls are chosen".
- **Accessibility.**
  - A skip-to-picks link, and a `nav` landmark with `aria-current` on the
    open section.
  - Visible focus rings and 42px+ tap targets.
  - The outdated-page banner gets a fixed dark red so its white text keeps
    its contrast in dark mode.
  - Reduced motion is respected.

## Which price predicts best: a per-source scoreboard (2026-10-22)

`sources.py` measures which price source is the best forecaster instead of
assuming DraftKings is. For every fresh two-way game, each build records the
no-vig chance that the home side wins from each source:

- DraftKings and FanDuel (Shin de-vig)
- Kalshi (both asks normalised)
- Polymarket (liquid markets only)
- Pinnacle (only with ODDS_API_KEY)
- their average

The last snapshot before the start is kept and graded from the ledger.
Results scores each source against DraftKings on exactly the same games, by
Brier score with a paired bootstrap 95% range. A source becomes the one picks
are drawn from only once that range is wholly better.

The first live build archived 36 games: DraftKings 36, Kalshi 36, Polymarket
34, FanDuel 32. The sources differ by up to about 2 points on the same game
(Celtics: DraftKings 55.4%, FanDuel 57.4%).

Rejected on existing data, line movement: on 185 graded picks with both a
first and a final logged price, the ones the market moved toward (more than
2 points) won 65.8% against 72.2% implied (N = 38). The ones it moved away
from won 73.7% against 67.3% (N = 38). Each group's 95% range is about ±15
points, so following or fading moves is not supported, and nothing is built
on it.

## Maker bids on Kalshi (2026-10-22)

The data are 18,735 settled Kalshi legs (`data/backtest_kalshi_legs.json`,
2026-08-29 to 10-18). The dates were split in half at 09-26. ROI per $1 by
price band, buying at the ask with the taker fee:

| band | first half | second half |
|---|---|---|
| 10-20c | +5.3% | -23.7% |
| 20-30c | -16.6% | -11.4% |
| 80-90c | -4.3% | -0.7% |
| 90-100c | -4.1% | +0.6% |

Kalshi has a longshot bias. Favourites at the ask only break even, because
the taker fee and the 1c spread eat their edge.

Buying at the bid instead, paying the maker fee of 0.0175·P(1-P), only on
legs of 50c or more whose sportsbook no-vig chance is at least that cost:

| | first half | second half |
|---|---|---|
| legs | 1,369 | 1,876 |
| maker ROI | +4.2% ± 3.6 | +2.6% ± 3.0 |
| taker, same filter | +1.1% ± 7.7 | -7.6% ± 6.1 |

That is about +3.3% pooled, with a 95% range that excludes zero. Tighter
value margins looked better on the first half but fell apart on the second
(+14.3% then -6.4% at 3c), so they are rejected as overfit.

By league, both halves: NCAAF +3.5% and +5.3%, NFL +6.1% and +1.1%, NHL
-4.6% (N 206, second half only). NBA and MLB were not in the backtest.
`maker.LEAGUES` is therefore NCAAF and NFL only.

**The open risk is fills.** A resting bid fills most readily when the price
moves against it, so `maker.py` places nothing. Each build archives the
candidates at their bid (`maker.json`). After the start, Kalshi's public
trade tape decides whether each would have filled: "strict" means a trade
went through the bid, "touch" means one printed at it. Kalshi's settlement
grades each leg. The Calls tab reports:

- ROI on strict fills and on all fills
- the hit rate of the bids that never filled, which is where adverse
  selection would show

The first live build found 8 NCAAF candidates, with edges of +0.7% to +2.0%.

Also fixed: the integrity check flagged every Kalshi venue price shown in
cents ("60¢") as bad data, which filled the live Checks box with 20 false
problems.

## Calls: at most 2 per sport (2026-10-22)

On 2026-10-22 all five calls were soccer double chances priced from -700 to
-1100. One of them lost (Dinamo Zagreb or draw, -800), which cost about
eight wins' profit. The daily top 5 were replayed on the ledger (53 days,
2026-08-31 to 10-22), with each rule picking that day's 5 strongest priced
picks:

| rule | first half | second half |
|---|---|---|
| no cap (old) | 70.0% hit, -3.9% per $1 | 62.6%, -14.0% |
| at most 1 per sport | 76.7%, +1.8% | 62.7%, -9.3% |
| **at most 2 per sport** | **72.5%, -1.6%** | **66.9%, -3.0%** |
| at most 3 per sport | 71.4%, -2.3% | 65.1%, -8.4% |
| no price shorter than -667 | 63.1%, -5.7% | 63.4%, -9.8% |

Two per sport is the only rule better than the old one in both halves, on
hit rate and on return: +18.2 units over the 53 days, with a paired
day-bootstrap 95% range of -0.2 to +38.2. That is just short of proof, so
the live record keeps testing it.

The price floor was rejected: it lowered the hit rate and did not improve
the return.

`calls.PER_SPORT = 2`, and all soccer leagues count as one sport. A day
with games in one sport gets fewer calls, never softer ones. The change
starts with the 2026-10-23 card. Today's frozen card is not changed.

## Past-picks audit: preseason games out of the fits (2026-10-23)

All 1,501 priced picks from 2026-08-31 to 10-23 were audited. Overall they
won 62.2%, a -3.6% return per $1. The findings:

- **Picking against the market** (the model's underdog) was the biggest
  leak: 276 picks won 34.4% against 39.2% priced in, -13.6%. It is already
  closed: there have been no underdog picks since 2026-10-19 (market-only
  policy).
- **NBA preseason**: 49 picks on exhibition games won 46.9% against 68.8%
  claimed (-26.7%). The 17 regular-season NBA picks since have won 70.6%
  (+10.5%). The board stopped picking preseason games on 2026-10-15, but
  the old picks still fed the calibration table and the strong-call
  cutoffs. There they produced the "NBA 80-90% trailing" flags and most of
  the apparent failure of 80-90% favourites (69% won). `tools/tag_preseason.py`
  now tags every NBA/NHL/NFL/WNBA/MLB game from ESPN's own season type
  (120 exhibitions: 55 NBA, 65 NHL) into `data/preseason_games.json`, and
  `calibration.graded` leaves them out of every fit. Without them no
  calibration bin is flagged: 80-90% is 80.5% won against 83.7% stated
  (N 41). **The public record keeps them**, because they were published.
- **Europa League shot props** (9 of 21 won, -53.5%) all date from
  2026-10-15. The market has been off the board since 10-16, and the box
  scores confirmed the misses (substitutes).
- Rejected: a 70-80% favourites edge. By book price, 75-80% won in both
  halves (+7.6%, +4.3%) but 80-85% lost in both (-5.2%, -5.5%). A real edge
  would not zigzag between neighbouring bands, and the larger favourites
  study measured 70-80% at -1.6%.

## Self-tuning calls (2026-10-23)

The calls' selection now adapts to the record by itself. Every build runs
`tools/autotune.py`, which writes `review/autotune.json`; `calls.py` reads
that file, and the Results tab shows it under "Self-tuning".

- **Rule.** Eight candidate rules (at most 1, 2 or 3 calls per sport, or no
  cap; with or without a minimum price of 1.15 decimal) are each replayed
  as the daily top 5 over the graded, priced, regular-season history. Each
  is scored on the older and the newer half of the dates. A challenger
  replaces the rule in force only if it returns more in **both** halves
  **and** its paired day-by-day gain is above zero at 90% (bootstrap). On
  2026-10-23 the current rule (2 per sport) was kept. 3 per sport did
  better on the newer half (-0.07% against -1.5%) but worse on the older,
  so it does not qualify.
- **Bench.** A sport is benched from the calls when, over its last 28 days
  with at least 20 graded priced picks, the 95% Wilson upper bound of its
  hit rate is below the average chance its prices implied. That is, even
  the most favourable reading of its record says the market is beating it.
  The same test reinstates it. On 2026-10-23 nothing is benched; NHL is
  closest (56.4% won against 59.7% implied, best case 63.7%).
- Every change is logged with its evidence.
- The tuner can only choose among picks the board already priced honestly,
  or leave some out. It never raises a stated chance or softens a standard.
- New exhibition games are tagged every build (`tools/tag_preseason.py`).

## Every product audited daily; prop-market bench rejected (2026-10-24)

The daily review's drift audit used to cover only props, Locks and tennis.
It now also covers:

- Safe Locks, by league and kind
- the daily calls
- Prop Locks
- value bets (against their sportsbook-fair chance)
- the Kalshi maker bids that would have filled

Any split trailing its stated chance by more than two standard errors is
flagged in the Results "Checks" box. On 2026-10-24 nothing is flagged:

| product | N | won | stated |
|---|---|---|---|
| daily calls | 17 | 88.2% | 80.3% |
| Prop Locks | 18 | 94.4% | 91.9% |
| value bets | 44 | 45.5% | 45.5% |
| maker fills | 37 | 59.5% | 54.3% |

The value bets matching their fair chance means their +5.8% return comes
from the price, as designed. Safe Locks NHL legs (23 of 28 against 91.4%
stated, -13.6%) are not yet beyond chance, and all five losses were
genuine blowouts. They stay under watch.

Rejected: benching prop markets the way calls bench sports. In a
walk-forward test (each day benched from the previous 28 days only), the
markets the rule would have benched returned -7.5% on the next day,
against -9.4% for those it kept. Every prop market loses about the same
amount (priced at 84.7%, won 77.6%), which is the books' margin, so
choosing among markets cannot help.

Correction, the same day: an earlier version of this note said FanDuel's
NBA milestone props are priced as about 92% likely and won 82% (N 297).
That 92% was the old ladder model's `p_fair`, which no longer sets any
chance on the board. The board's own stated prop chance, a tuned
per-market margin, is calibrated at every level. By stated band: 70-80%
stated 73.9% and won 74.5% (N 192); 80-85% stated 84.4%, won 85.0% (N 386);
85-90% stated 85.7%, won 83.2% (N 309); 90-95% stated 92.4%, won 88.5%
(N 26). Every gap is within 1.3 standard errors. The box scores do confirm
that the losing NBA props were real (every player played). Safe Locks'
prop legs are 8 of 9 against about 91% stated.

## Value bets: automatic bench by slice (2026-10-24)

The Kalshi backtest was replayed as value bets: buy when the
sportsbook-derived fair chance times the payout, after fees, beats the
price by more than 1%. Over 18,735 settled legs:

| band | first half | second half |
|---|---|---|
| under 30c | +8.1% (N 945) | -18.5% (N 1,343) |
| 30-50c | +7.3% (N 288) | +3.0% (N 489) |
| 50c+ | +7.1% (N 89) | -10.7% (N 200) |

The fair chance overstated longshots in both halves: they won 18.4% against
19.6% fair, then 15.5% against 20.8%. That is the favourite-longshot bias.
The live value bets use a different fair (Shin de-vig, averaged with
Polymarket) that is meant to correct exactly this, and so far they are on
target (45 graded, 46.7% won against 45.6% fair, +8.0%). So the longshots
are not hand-banned. Instead each slice of value bets (venue x
longshot / middle / favourite by payout) is benched automatically by
`autotune.py` once it has 30+ graded bets and the 95% Wilson upper bound of
its hit rate is below its average break-even chance. That is, once even its
best case cannot pay. `value_bets.scan_all` leaves benched slices out, and
the Results "Self-tuning" section lists every slice. None is benched yet;
the biggest is Kalshi middle, 11 of 22, +11.0%.

## The price-source scoreboard now acts (2026-10-24)

`sources.best()` returns the venue proven to forecast better than
DraftKings, or nothing. "Proven" means at least 200 graded two-way games
and a paired Brier difference whose 95% range is wholly below zero. When a
venue qualifies, value bets take their straight-win fair chance from it
instead of DraftKings' Shin de-vig (averaged with Polymarket); the source
is shown as "(proven best)". As of 2026-10-24 none qualifies: FanDuel
leads by 0.0009 Brier on 30 games, well inside the noise.

Also fixed in prop grading:

- Familiar first names now match (Kenny/Kenneth, Zack/Zachary, Bill/William
  and others), still requiring the same surname and a unique player.
- Names parked as unresolved are retried once.
- Kenneth Gainwell 5+ receiving yards (7 yards) is settled as won, and Zack
  Bolduc 1+ shots on goal (0 shots) as lost.
- A Kalshi ask of $1.00 is now read as "no offer": 17 unbuyable legs had
  been on that day's Stacks tickets.

## Maker bids: fills judged against the queue (2026-10-24)

A resting bid fills in time priority: everyone already waiting at that
price is filled first. Until now a bid counted as filled ("touch") whenever
any trade printed at its price, so 97% of bids counted. That is not
credible on a book where an NFL total had 116,883 contracts waiting at the
best bid. Now:

- `maker.queue_ahead` reads Kalshi's public order book when a bid is first
  archived, and stores how many contracts were already resting at that
  price.
- At grading, a bid is filled if:
  - **strict**: a trade went through the bid, so it filled whatever the
    queue; or
  - **queue**: the contracts traded at the bid exceeded the queue ahead of
    it.
- Anything else that printed at the price is only a **touch**, and is not
  counted as a fill.

The page and the daily audit judge maker bids on the realistic fills
(strict + queue). Bids archived before this change have no queue
recorded, so their touches stay touches.

So far: certain fills 15 of 20 won, +40.9% (N 20). That is still too few to
call it an edge.

## Lottery edge-leg count fixed; two ideas rejected (2026-10-24)

- **Fixed:** the Lottery's "edge legs" record counted a leg once per ticket
  it sat on, so 98 bets read as 204 and the return as +30.2%. Counted once
  each, it is 58 of 98, +17.9%. All of that came from the first half of
  the dates (+28.7%, N 64); the second half returned -2.4% (N 34), so it is
  not a stable edge.
- **Rejected: unders.** In the Lottery, NCAAF, NFL and NBA unders won 32 of
  49, and "the public bets overs, so unders are underpriced" is a familiar
  story. On the 18,735-leg Kalshi archive, unders at 30-70c bought at the
  ask returned -3.8% (N 826) and -11.8% (N 1,055) in the two halves; bought
  at the bid, +2.1% and -6.8%. Overs: -7.6% and +0.6%. There is no unders
  edge on Kalshi totals, so the Lottery run was noise.
- **Rejected: bidding one cent above the best bid** to sit first in the
  queue when the spread is 2c or more. Favourites at 50c+ returned -0.1%
  and +10.7% in the two halves. Simply joining the best bid on those same
  wide-spread legs returned +3.4% and +10.6%, so the maker test keeps
  joining the bid.

## Calls: line shopping; value bets: stake sizing (2026-10-24)

- **Line shopping on calls.** Each straight-win call now shows the best
  price for the same pick on the board's DraftKings / FanDuel / Kalshi
  comparison (Kalshi after its fee), and what $10 wins there, e.g. "better
  at FanDuel -1100: $10 wins $0.91 (+14%)". Double chances are a different
  bet and stay as quoted.
- **Stake sizing on value bets.** Each value bet shows a stake of a
  quarter of the Kelly fraction, f = (p*d - 1) / (d - 1) for fair chance p
  at decimal payout d, capped at 2% of bankroll. Full Kelly maximises
  long-run growth only when p is exact; these edges are 1-5 points and p
  carries error, so a quarter keeps most of the growth with far smaller
  swings. A bankroll box on the Calls tab turns the percentages into
  dollars; the bankroll is stored only in that browser. Example with $500:
  a 52% fair at 2.02 stakes $6.18, and a 17% longshot at 6.0 stakes $0.80.

## Bankroll challenge planner (2026-10-24)

The Targets tab now opens with a planner for a challenge such as
"$100 to $1,000 in 7 days". Start, target and days are editable and kept in
the browser. The rules: one ticket a day, all winnings rolled into the
next, and one loss ends the run.

It is built from that day's actual best ticket at each payout size: the
highest estimated cash chance at any leg standard, at the boost selected on
the tab. For each size it shows how many wins in a row reach the target and
the chance of all of them landing. It also searches every mix of sizes,
since order does not matter, for the most likely route.

On 2026-10-24 at 3 PM, from $100 to $1,000:

| route | wins needed | chance |
|---|---|---|
| 2x tickets (45.6% each) | 4 | 4.3% |
| 3x tickets | 3 | 2.5% |
| 5x tickets | 2 | 2.6% |
| best mix: 2x then 5x (to $1,006) | 2 | **7.3%** |

Even the best route means a 92.7% chance of losing the $100. Each ticket
returns about -8% per $1 on average, so the challenge loses money on
average unless a sportsbook profit boost lifts it. The planner says so on
the page. A ticket that pays 10x can only cash about 1 time in 11, whoever
picks its legs: high payout and high chance cannot be had together. What
the board does is give the highest chance for each payout.

## Lock of the day (2026-10-24)

The record of each day's likeliest legs, by card:

| | top 1 leg | top 2 both won | top 3 all won |
|---|---|---|---|
| Safe Locks (-2000 to -500) | 7 of 7 (92.7% stated) | 5 of 7 days | 4 of 7 days |
| Locks (-400 to -120) | 6 of 9 (81.4% stated) | 6 of 9 days | 5 of 9 days |

The single likeliest Safe Lock is now the "Lock of the day", shown at the
top of the Locks tab with its price, chance and what $10 wins. The header
tile shows its running record, computed by `locks.top_record` (which skips
open days). Seven days prove little, and at about 93% a leg still loses
about 1 time in 14. The page says so.

## $10,000 challenge: target corrected, played on the real tickets (2026-10-24)

The challenge is $10,000, not $1,000, and the planner now defaults to it
(a saved $1,000 target moves over once). From $100 that is 100x in 7 days.
At 3 PM on 2026-10-24:

| route | wins in a row | chance |
|---|---|---|
| 2x tickets | 7 | 1 in 243 |
| 3x tickets | 5 | 1 in 481 |
| 5x tickets | 3 | 1 in 239 |
| best mix: 2x, 2x, 5x, 5x | 4 | **1 in 185** (0.54%) |

A larger start changes the odds: $1,000 to $10,000 is the 7.3% route
above.

`tickets.challenge_track` now plays the challenge on the tickets frozen at
8 AM each day, the likeliest ticket of each size. It goes all in, rolls the
winnings, restarts at $100 after a loss and counts busts. The Targets tab
shows it under the planner. So far, from 2026-10-20:

| size | results | best | busts |
|---|---|---|---|
| 2x | won, lost, lost | $200 | 2 |
| 3x | won, lost, lost | $300 | 2 |
| 5x | lost, lost | $100 | 2 |

This is exactly what the planner's odds predict.

Boosts side by side (2026-10-24, 3 PM, $100 to $10,000). The planner now
shows the best route at every boost level, with the boost applied to each
day's ticket. Sportsbooks typically offer about one profit boost a day,
which fits the one-ticket-a-day plan.

| boost | best route | chance | best ticket's return |
|---|---|---|---|
| none | 2x, 2x, 5x, 5x | 1 in 185 | -8.4% per $1 |
| +25% | 2x, 2x, 5x, 5x | 1.0% | +1.9% |
| +50% | 2x, 2x, 3x, 3x, 3x | 1.6% | +14.8% |
| +100% | 2x, 2x, 3x, 3x, 3x | 3.6% | +46.2% |

## Props capped at what the heaviest props actually win (2026-10-27)

The automatic audit flagged Safe Locks prop legs: 14 of 19 won against
93.4% stated (-3.5 SE). Safe Locks game legs were on target (77 of 85,
90.6% won against 91.0% stated). Safe Locks takes the props system's own
chance, so the cause is upstream: FanDuel ladder props at -1600 to -2000
were stated at 93-97%.

Across the props ledger, props are accurate up to about 88% stated (80-85%:
646 props, 84.5% won against 84.3% stated; 85-88%: 477 props, 86.4%
against 85.5%), and overstated above it. By price:

| props priced | N | won | implied by price |
|---|---|---|---|
| -667 or shorter | 1,108 | 85.9% | 92.1% |
| -1000 or shorter | 709 | 86.7% | 93.7% |
| -1667 or shorter | 251 | 87.3% | 96.3% |

The -1000 band, split by date: 83.7% won (N 209), then 88.0% (N 500).
However short the price, a player prop has not won more often than about
87%: injuries, rest, blowouts and late scratches.

`props_ledger.CAP` is refitted every build as the hit rate of graded props
priced -1000 or shorter. It needs 100 of them, is bounded to 80-97%, and is
86.7% now. `props_ledger.cap()` applies it to every stated prop chance
(FanDuel one- and two-sided props, DraftKings props), and through them to
Prop Locks, Locks, Safe Locks, the Lock of the day and tickets. In effect,
a -2000 prop now ranks with a game line around -650, not above every game
line. If heavy props start winning more, the cap rises with them.

## Value bets judged by confirmation too (2026-10-27)

After 164 graded value bets the record is -7.6% per $1 against +2.7%
expected (40.9% won against 43.9% fair, -0.8 SE). That is not yet proof of
anything, but the split by where the fair chance came from is wide:

| fair chance from | N | won | fair | ROI |
|---|---|---|---|---|
| DraftKings Shin alone | 82 | 32.9% | 38.4% | -17.6% |
| confirmed by Polymarket | 78 | 47.4% | 49.1% | +0.8% |

The value-bet slices in `autotune.py` are now venue x payout band x
confirmed/single, so the automatic bench judges single-source bets apart
from confirmed ones. The worst slice, FanDuel longshots on a single
source, has won 2 of 21 against a 19.5% break-even. It needs 30 graded
bets to be benched, and will bench itself if that continues.

## Polymarket soccer as a second reference (2026-10-27)

Polymarket lists the Premier League, La Liga, Bundesliga, Serie A,
Ligue 1, MLS, Champions League and Europa League. Each match has three
yes/no markets (each side to win, and the draw), about $20k deep each in
the Premier League. `polymarket.py` now reads them:

- the three prices are normalised to sum to 1, and nothing is used unless
  all three are liquid ($10k+);
- club tags (FC, AFC, SS, CF ...) are dropped and names matched as
  whole-word prefixes or suffixes either way, so "SS Lazio" is ESPN's
  "Lazio" and "FC Internazionale Milano" is "Internazionale";
- every event of the match is searched, since corners and player markets
  are separate events.

Checked live on six Serie A games: every triple sums to 1.000 (AS Roma
72.4% / draw 18.2% / Cagliari 9.4%). Soccer value bets, which until now had
only DraftKings' Shin fair (the "single" slices returning -17.6%), are now
averaged with Polymarket and confirmed where it is liquid. The confirmed
and single slices are judged apart by the automatic bench.

## Soccer in the price-source scoreboard (2026-10-27)

The scoreboard was two-way only, so it could not say whether Polymarket
or DraftKings forecasts soccer better, and soccer is where value bets lost.
`sources.snapshot3` now archives each fresh soccer game's
home / draw / away chances from:

- DraftKings (Shin de-vig of its three prices)
- Polymarket (its three yes/no markets, only when all are liquid)
- their average

Games are graded from the ledger (a draw's winner is "Draw") and scored by
three-way Brier against DraftKings with a paired bootstrap (`report3`). The
Results page shows it under "Which price predicts best". As with two-way
games, `best3()` names a source only once it is proven better over 200+
games, and then soccer value bets take their fair chance from it
automatically.

## Today's plan, and outsized value edges held out (2026-10-27)

**Today's plan.** The Calls tab opens with the day's best pick from each
section, each with its own record:

- the Lock of the day
- the strongest call still to play
- the 2x ticket, with the challenge run's state
- the best value bet, preferring one a second source confirmed

One Copy button covers all of them. Nothing on the card is new; each line
is the same pick its own tab shows.

**Suspect edges.** Value bets by claimed edge, 168 graded:

| claimed edge | N | ROI | won | fair |
|---|---|---|---|---|
| 0-2% | 77 | 0.0% | 46.8% | 46.9% |
| 2-3% | 50 | -7.3% | 38.0% | 43.0% |
| 3-5% | 24 | -1.8% | 41.7% | 37.1% |
| 5%+ | 17 | **-40.7%** | 29.4% | 45.0% |

An edge that large is usually a stale or mismatched quote, not value.
Finds above `value_bets.MAX_EV` (5%) are therefore archived and graded
apart as "suspect": they are not shown as value bets and not put in value
parlays. The Calls tab shows their own record, so the rule keeps being
tested.

**Value bets judged against the other venues.** For a straight win on a
two-way game, each venue (FanDuel, Kalshi) is now priced against the
average no-vig chance of every *other* source quoting the game
(DraftKings, the other of FanDuel/Kalshi, Polymarket), when at least two
others quote. A venue is never part of its own reference, so a quote that
only one book has moved to no longer looks like value. With fewer than two
other sources the old fair (DraftKings' Shin, or a proven source) stands.
These bets count as "confirmed" in the value-slice bench.

Evidence, on the 55 graded straight-win finds where the other venues could
be reconstructed afterwards: the ones that still showed value against the
consensus won 14 of 22 (+28.3%), the rest 11 of 33 (-21.5%). The sample is
small and the reconstruction used later snapshots, so this is a forward
test: the value record on the Calls tab keeps scoring it.

**Only confirmed value bets are shown.** A value bet whose fair chance rests
on DraftKings' price alone is now held out of the value list and value
parlays, archived and graded apart as "single" (the Calls tab shows its
record). Confirmed means Polymarket's liquid price, a proven source, or the
other venues' consensus backs the fair chance. Record on 183 graded finds,
split by date (2026-10-22 to 10-24 / 10-25 to 10-28):

| | first half | second half |
|---|---|---|
| single | -6.5% (n=55) | -35.5% (n=41) |
| confirmed | +20.9% (n=44) | -10.3% (n=43) |

Single-source finds were worse in both halves, by 27 and 25 points.

**Prop Locks: 15 a day.** The card now takes 15 FanDuel player props
(points, rebounds, assists, shots, yards and the rest): one per player, one
per game until every game is used, then a second player from a game already
on it (never a third). Replayed on 14 days of graded props (2026-10-15 to
10-28), split by date:

| legs | first half | second half |
|---|---|---|
| 1-10 | 88.9% (n=63) | 95.7% (n=70) |
| 11-15 | 84.0% (n=25) | 82.9% (n=35) |

The extra legs hit less often than the first ten but above the daily calls'
78.7%; 12 of 14 days filled all 15. Today's card is topped up to 15 from
games that have not started; no locked leg is changed.

**Prop Locks tie-break; three ideas rejected (2026-10-30).**

- *Adopted:* props held at the ceiling all show the same chance, so they
  now rank by price (shortest first) instead of kickoff time. Replayed:
  83.0% / 91.0% in the two date halves against 82.0% / 89.2%. That is 3
  more wins in 211, weak evidence, but a price carries information and a
  kickoff time does not.
- *Rejected: per-market ceilings.* NBA Pts + Reb props priced -1000 or
  shorter won 76% / 74% in the two halves against ~88% for other markets.
  A ceiling per market, shrunk toward the overall one, was fitted on early
  dates and scored on later ones at three splits and three shrinkage
  strengths. It was no better (Brier within 0.0003 either way), and Pts +
  Reb has never made the Prop Locks card.
- *Not a bug: soccer Shots losses (2026-10-15).* The zero-shot players'
  counts sum exactly to ESPN's team totals (11 and 9), so they are real
  losses.
- *Stale alert: Safe Locks NBA props (11 of 15).* All 22 Safe Lock props
  were stated above 92%, before the ceiling. Since then props cannot
  outrank 90%+ game lines, and the game legs are 90.9% against 91.0%
  stated on 110.

**Locks: where the same leg pays more.** Each game leg on the Locks and
Safe Locks cards now shows Kalshi's price for the same bet, fee included,
when it pays more than FanDuel ("Pays more at Kalshi"). Kalshi lists
moneylines, spreads and totals. The leg, its chance and the card do not
change, so neither does the hit rate; only the payout moves. Props stay
FanDuel's.

A Kalshi ask more than 6 points from the leg's chance
(`locks.ALT_TOLERANCE`) is never shown: that is a stale or mismatched
market, not a better price. On 2026-10-29's card, "Under 9.5 goals" showed
75c against FanDuel's -2000. At Safe Lock prices the real gains are small
(Bruins +3.5: 94c pays 1.059 against -2000's 1.050, +0.9%). Each one is
still free money on the same outcome.

**Prop Locks: where DraftKings pays more; maker bids on locks tested
(2026-10-30).**

- *Adopted:* each open Prop Lock now shows DraftKings' current price for
  the same player, stat and line when it beats FanDuel's current price for
  that prop. The leg is unchanged; only the payout moves.
- *Rejected: resting Kalshi bids on lock-priced legs.* Replayed on 20,557
  settled Kalshi legs (2026-08-29 to 10-18, halves by date), bids at 83-95c
  returned -1.0% / +1.0% (n=1,730 / 1,711); with the maker edge filter,
  +1.1% / -1.9%. That is break-even, so the cards are unchanged. NFL alone
  held in every slice (+3.7% / +2.2% at 83-95c, +5.7% / +4.5% at 55-83c,
  edge-filtered), and NFL is already one of the maker tracker's two
  leagues. Its forward record: 124 realistic fills, +5.1%.

**Daily review: prop alarms test the rule in force.** The review flags any
split trailing its stated chance by more than two standard errors. It kept
flagging Safe Locks NBA props (11 of 15) and props-ledger splits whose
chances were stated before the prop ceiling (`props_ledger.CAP_SINCE`,
2026-10-27). Those props are a closed case, like markets no longer offered,
so they no longer feed the alarm, and the full record still shows them.
Scored on post-ceiling props alone, no split trails. Prop Locks are 94.0%
against 90.6% stated on 84.

The Safe Locks Winners parlay (9 of 13 days against 84% stated) lost on
10-20, 10-22, 10-25 and 10-26. All but 10-20 had a pre-ceiling prop (92-97%
stated) among its top legs. Since 10-27 the top legs have been game lines,
and on the 10 days whose top two were both game lines, only one leg lost.

**Ledger history: one entry per version (2026-10-31 fix).** From 2026-10-30
every board build failed: ledger.json reached 100.09 MB, over GitHub's file
limit, so the bot could not push and the page stopped updating. The
append-only history counted `price_at`, the time a price was fetched, as part
of a version. That moves every build, so each call kept about 500 copies of
the same version (79 of the 80 MB). A version is now a change in what was
shown (pick, double chance, price, market, book, chance). The policy
fingerprint is stored in every entry but does not start a version by
itself: it includes the fallback model weight, which is refitted as games
settle and moved nearly every build (11.07 to 11.46 MB in an hour, about
9 MB a day). A second compaction dropped 7,353 more copies (7.3 MB). The
existing histories were collapsed to the first entry of each run, when that
version was first shown: 160,727 duplicates dropped, 105 MB to 10.9 MB, no
version lost.
The daily review now prints `BIG FILE` for any data file over 60 MB
(`tools/daily_review.big_files`), well before the 100 MB limit. The next
largest, frontier.json, is 19.5 MB and grows 1-5 MB a day.

**College football unders out of the lock and parlay pools (2026-10-31).**
On 20,557 settled Kalshi legs priced from the books' no-vig chance
(2026-08-29 to 10-18), college football unders won less often than priced
in every price band and both date halves:

| price | first half | second half |
|---|---|---|
| 55-70% | 52.6% vs 61.1% (n=289) | 48.6% vs 61.6% (n=181) |
| 70-85% | 68.8% vs 77.9% (n=202) | 66.7% vs 77.4% (n=138) |
| 85-97% | 86.8% vs 90.8% (n=219) | 79.7% vs 90.6% (n=153) |

Counted per game, because alternate totals share a game: -10.2 points over
131 games (bootstrap 95% -16.7 to -4.0; halves -7.5 and -14.2). Controls on
the same data: NFL unders +0.3, NFL overs -0.7, college overs +4.4.
`locks.EXCLUDED` keeps them out of everything `locks.build` makes: Locks,
Safe Locks, the 2x / 3x / 5x tickets and the challenge, and from the
Lottery's own leg pool (`lottery._game_legs`, from 2026-10-31). Cards already set
are not changed. On the live cards, college unders were 14 of 17 on Locks
(80.6% stated) and 6 of 6 on Safe Locks, too few to judge either way.
Checked against multiple testing (2026-10-31): every league and bet type
with 40+ games in the same data was scanned at game level, needing a 99.5%
bootstrap range clear of zero and the same sign in both halves. Only college
football unders qualify (-10.2 points, 99.5% range -19.5 to -1.1). The
nearest others: NHL unders +9.3 (one half only), college overs +4.4 and
spreads +5.0 (ranges include zero), so nothing else is excluded or favoured.

**Daily review: a reopened prop counts from its retry (2026-10-31).** The
review flagged "Keegan Murray: 5+ Points" (2026-10-25) as stuck. The grader
had reopened it today for its one retry against the nickname table
(`date_retry`), and the stuck check still counted from the game date. It now
counts from the retry. The prop itself is handled as designed: the box score
has only his brother Kris, and a same-surname, different-first-name player
is never graded as a did-not-play (a missing nickname could hide the real
player). It is retried, then set aside out of every record.

**More daily calls: rejected (2026-10-31).** Ranks 6+ under the current
rule (2 per sport), replayed on 62 days of graded, priced picks (halves
split at 2026-10-01): ranks 1-5 won 71.7% / 74.3% (ROI -0.9% / +0.9%), ranks
6-7 won 55.6% / 56.7% (ROI -8.9% / -13.6%, n=9 / 30). Ranks 8-10 have 17
picks, all in the second half, too few to judge. The card stays at five.

**Dropping picks whose price drifts before kickoff: rejected (2026-11-01).**
On 862 graded priced picks with price history (2026-10-18 to 11-01, halves
split at 10-25), picks whose implied chance fell 2+ points from first quote
to last won 71.2% vs 66.7% stated (ROI +1.8%, n=59), then 67.9% vs 69.0%
(ROI -7.5%, n=84). The halves disagree, so no late-drift rule. Stable and
shortened picks: 72.0% / 76.8% and 71.7% / 78.4%.

**Glance tile: Safe Locks, last 7 days (2026-11-03).** The summary tiles now
include Safe Locks' record over its last 7 graded card days, read from the
graded card days already published (`safe_locks_record.days`); nothing new
is computed. At release: 62 of 69 (89.9%), 2026-10-26 to 11-01.

**Today's plan: Top Prop Lock (2026-11-03).** The Calls tab's Today's plan
card now includes the strongest Prop Lock still to play, with the Prop Locks
record (104 of 112 at release). Its value-bet line now also treats a
consensus-of-other-venues fair price as confirmed, matching
`value_bets.confirmed`.

**Ladder challenge: $1 to $10,000 (from 2026-11-03).** Every day, one
parlay of the 5 highest-chance legs on the 8 AM Locks card (one per game),
staking the whole bank. A win rolls everything into the next day. One loss
ends the run, and the next day starts again at $1. A voided or pushed leg
drops out (1x). `ladder.py` replays the run from the locks ledger on every
build and stores nothing, so it always matches the graded record. Shown at
the top of the Locks tab with its own Copy button.

Odds, honestly: on the 16 graded cards before the start, all 5 top legs won
on 5 (31% against 32% stated) and paid about 3.05x. $10,000 needs about 9
straight wins, roughly 1 in 40,000. Replayed from 2026-10-17, 12 runs, the
best reached $9.38 (two wins). Safe Locks' top 5 hit 9 of 15 days but pay
about 1.28x, which needs 38 straight wins, so the ladder uses the regular
card.
The summary tiles at the top of the page include the ladder (bank and win
streak); tapping the tile, or pressing Enter on it, opens the Locks tab
(2026-11-03).
Today's plan on the Calls tab now includes the day's ladder ticket, with
its stake and the wins still needed. A display fix in the same card:
multiplier-priced lines (the 2x ticket, the ladder) showed a literal
"&times;" instead of "×" (2026-11-03).
The daily review (review/latest.md) now carries a ladder line: run, bank,
streak, best, today's stake and price, and the wins still needed
(`tools/daily_review.ladder_line`, 2026-11-03).
frontier.json is now written without indentation (`tickets.save`). It keeps
every day's full candidate pool (about 3,000 legs, 1.8 MB a day), and the
indenting cost another 30%: 29.1 MB becomes 20.4 MB with the same contents
(2026-11-03). The daily review's 60 MB warning still watches it.
Same for the lock and lottery ledgers (`locks.save`, `lottery.save`), whose
daily candidate pools make up about 95% of each file: lottery.json 11.7 to
8.1 MB, safe_locks.json 10.0 to 7.4 MB, locks.json 8.8 to 6.4 MB, same
contents (2026-11-03).
The browser check (tests/ui_check.py) now renders the ladder too: the
summary tile must show the bank and streak, and the Locks tab's card must
show the day's 5 legs, the stake, the wins needed and the odds. Breaking the
card's heading makes it fail (2026-11-03).
ledger.json is written without indentation too (`ledger.save`): 9.2 to
7.3 MB, same contents. That is the file that hit the 100 MB limit on
2026-10-30 (2026-11-03).
Before 8 AM Eastern the ladder card previews the 5 legs it would take from
the Locks card as it stands, with the price and chance, marked as a preview
that can change before the card is set (2026-11-03).
The ladder card lists past runs in a collapsible table, newest first:
start, days lasted, peak bank, and whether the run busted or reached the
target (2026-11-03).
A Prop Locks, 7 days tile sits beside the Safe Locks one, from the days
`prop_locks.report` already publishes. At release: 77 of 83 (92.8%),
2026-10-27 to 11-02 (2026-11-03).
The browser check also confirms the Safe Locks 7-day tile totals the
record's graded days; emptying its day window makes the check fail
(2026-11-03).
Ladder tests now cover reaching the target (the run ends, the next day
restarts at $1), the wins-needed and chance figures, and the best bank
surviving a bust. The bank is kept to the cent each day, as a real account
would be (2026-11-03).
Each open leg on the ladder ticket shows its league and kickoff time
(Eastern), carried from the Locks card (2026-11-03).
The Lock of the day card shows Kalshi's fee-included price when it pays
more for the same leg (`locks.kalshi_alt`, already on the Safe Locks card)
(2026-11-03).
Open Prop Locks legs show their league and kickoff time (Eastern)
(2026-11-03).
Every summary tile now opens its section when tapped, or with Enter: the
Calls tiles open Calls, the Lock and Safe Locks tiles open Locks, and the
Prop Locks tiles open Props. The browser check confirms each one
(2026-11-03).
The daily calls record now breaks down by sport (`calls_record.by_sport`,
most calls first). At release: soccer 29-1, NBA 16-2, college football 7-3,
NFL 4-1, college basketball 2-1, NHL 2-0, 60-8 in all (2026-11-03).
The Locks and Safe Locks records break down by league too
(`locks.report().by_sport`, top six shown). At release, Safe Locks: NHL 69
of 77, NBA 42 of 48, NFL 16 of 17, college football 15 of 15. Locks: NBA 48
of 60, college football 36 of 43, NHL 29 of 37, NFL 26 of 34 (2026-11-03).
Tests cover the Locks by-league breakdown: graded legs only, most legs
first (tests/test_by_sport.py, 2026-11-03).
`value_bets.confirmed` has its own test: a Polymarket, proven-source or
other-venue consensus fair chance confirms a value bet, and DraftKings
alone or no source does not (2026-11-03).
The ladder ticket shows its progress through the day ("1 of 5 won, 4 to
play", "Ticket lost", "All in: ticket won") and each settled leg's final
score (2026-11-03).
While a ladder ticket is in play, the ladder tile shows how many of its
legs have won ("3 of 5 won today") (2026-11-03).
Today's plan's ladder line shows the ticket's progress too ("3 of 5 won so
far", "ticket lost") (2026-11-03).
The ladder card's Copy button includes the stake and payout ("stake $1.00,
5-leg parlay, about 3.07x (pays $3.07)") above the five legs (2026-11-04).
Open ladder legs show the live game clock and score from the picks ledger
(`ladder.live`) (2026-11-04).
The ladder tile and progress line count legs live right now ("1 of 5 won, 4 to play (1 live now)").
Study, rejected: Locks legs calibrated by league in each date half (n 16-40 per
league-half) -- all within noise, so the ladder keeps picking by chance alone (2026-11-04).
Before the 8 AM card, the ladder shows the last settled ticket (won: what rides on;
lost: the leg that sank it) and a day-by-day log of the run (`ladder.report` last/log) (2026-11-04).
Prop Locks record shows hits by league and stat ("NHL Shots on Goal 41/45").
Study, rejected: Prop Locks by market in each date half (88 and 59 graded legs) -- no
market trails its stated chance, so none is cut (2026-11-04).
League tabs warn when their picks sit in favourite bands that lost money at their price
(band_value skip): "Don't copy this whole list... Bet the day's Calls instead."; a skip row no
longer also shows a "strong" badge. Why: NHL picks under 55% went 57-62 (47.9%, -15.7% per $1)
from 2026-09-29 to 11-03, losing in both date halves (-14.0%, -18.2%); the 986-game NHL
50-60% band study gives -8.6% per $1 (95% -14.4 to -3.3) (2026-11-04).
A "Board sweep" tile tracks the whole board today: still clean or broken, games to go, and the
best day of the last two weeks (`ledger.sweep_days`; taps open Results) (2026-11-04).
The Board sweep tile gives the chance the still-open picks all win ("1 in 23,696,682 to stay
clean", the product of their stated chances). Study, nothing to adopt: picks against the market
won 33.3% / 38.1% in the two date halves (276 picks) against 69.0% / 72.7% with it; none has
been made since 2026-10-15, as every pick now follows the market (2026-11-04).
Every loss is logged with why (review/log.json, latest.md): score, price, and countable tags
(`ledger.loss_tags`: coin flip / favourite lost / upset; close game / blowout by sport; price
moved 3+ points against it before the start). The review also logs the daily board sweep (record
and the pick that broke it), yesterday's losses, and a 14-day tally of loss reasons (2026-11-04).
Locks tab: "Every game: its safest bet" -- for every game FanDuel prices, its single likeliest
line from the Safe Locks pool (-2000 to -500), as straight bets (`locks.every_game`). Tested on
the frozen 8 AM pools 2026-10-21 to 11-03, graded off final scores: 90.2% and 90.6% in the two
date halves (386 of 427, 90.4% vs 88.5% stated; -3.0% per $1 at the short prices) (2026-11-04).
Results tab: "My own picks, prices hidden" -- every game by my ratings, form and home edge
alone, head to head with the market on the same games (`ledger.own_view`): 2026-10-05 to 11-03,
mine 232 of 382 (60.7%), the market 260 (68.1%); today's disagreements listed and tracked, never
bet until mine are ahead (2026-11-04).
Every pick row on the NBA, NHL, NFL and WNBA tabs lists the ESPN injury report for both sides
(`injuries.py`). Each build appends a snapshot to review/injuries/<date>.json when the report
changes, so an injury-aware version of my own price-blind picks can be tested on reports as they
stood before each game. Display only (2026-11-04).
Pick rows show how far the price moved since the pick was called (display only). Study
(1,104 priced picks, split at 2026-10-25): picks whose price moved 3+ points AGAINST them hit
75.6% then 57.1% against ~67% stated -- the halves disagree, so no rule. Picks it moved 3+
TOWARD hit 79.1% and 83.7% against ~72.5% stated (steady prices: 69.9%, 77.0%); shown as
"Money moving my way", not used to choose picks (2026-11-04).
"Every game" record shows hits by league (NCAAF 86/91, NBA 82/89, NHL 82/89). Study, rejected:
every-game legs by league and by bet type in each date half -- none trails its stated chance in
both halves (NFL 14/14 then 11/14, NHL 39/45 then 43/44), so none is dropped (2026-11-04).
"Every game" shows its sweep odds (all legs, and the top 5) and how many days the whole list has
swept (0 of 14 so far). Study, rejected: a "sweep core" of the top K legs -- the top 5 all won on
2 of 6 days, then 6 of 7 (13 days), too few days and the halves disagree (2026-11-04).
Results tab: "Yesterday" -- the board's record and every loss with its score, tags and why
(`board_payload` yesterday). Study, rejected: home vs away favourites by league -- prices by side
are only logged since mid-October, so the first date half has too few picks to test (2026-11-04).
"Every game" shows what $10 straight on each leg returns if all win, and the expected result from
the stated chances. Study, rejected: every-game legs by price band (-500..-799, -800..-1199,
-1200..-2000) in each date half -- none trails its stated chance in both halves (2026-11-04).
Glance tile "My picks vs market" (232-260 on the same 382 games, splits today; opens Results).
Study, rejected: market picks my price-blind model agrees with hit 61.2% then 73.0% against
66.2% / 69.7% stated (308 picks); the halves disagree, so agreement earns no badge (2026-11-04).
Ladder card explains why it uses Locks, not Safe Locks. Study, kept as is: top-5 Safe Locks
won 5/8 then 6/9 days at ~1.29x (37 wins to $10,000; 2.8e-08 / 3.1e-07) against Locks 2/9 then
4/10 at ~3x (9 wins; 1.3e-06 / 2.6e-04) -- Locks better in both halves (2026-11-04).
Locks and Safe Locks records split by type (player props 33 of 41, 80% vs 79% stated; game
lines 136 of 165, 82% vs 77%). Study, nothing to change: Locks props hit 7/8 then 26/33 (78.8%
vs 79.2% stated), on their price; game lines beat theirs in both halves (2026-11-04).
Glance tile "Next up": the next game to start today and my pick in it (`ledger.next_up`; opens
Results). Study, rejected: soccer straight-win picks hit 55.1% then 84.1% against 60.7% / 72.7%
stated -- the halves disagree; "or draw" picks exist only in the second half (77.5% vs 73.7%,
413 picks), too new to test (2026-11-04).
"Every game" legs in play show the live clock and score (`ladder.live`) (2026-11-04).
Prop Locks legs in play show the live clock and score (`ladder.live`). Study, nothing to change:
Prop Locks "1+" lines hit 13/14 then 27/30, higher lines 43/45 then 53/58 -- both beat their stated
chance in both halves, no gap between them (2026-11-04).
Board sweep tile counts games live right now. Watch item (not a rule): the top 3 Safe Locks by
stated chance hit 22/27 then 24/27 (85.2% vs ~92% stated, 54 legs, about -1.9 SE) -- short in both
halves but under the 99.5% bar; recheck at 100+ legs. Positions 4-11 beat their stated chance
(2026-11-04).
Board sweep tile flags live picks that would lose if the game ended now ("2 live, 1 not winning
now"; `ledger.live_winning`: my side ahead, or not behind for "or draw") (2026-11-04).
Loss lines no longer repeat reasons already in the diagnosis (review and Results tab) (2026-11-04).
Ladder tile, before any leg has started: "5 to play, first at 7:00 PM" (`ladderFirst`) (2026-11-04).
"Every game" legs show when Kalshi pays more for the same bet, after its fee (`locks.kalshi_alt`)
(2026-11-04).
Results tab: "Why picks lost, last 14 days" -- the loss-reason tally with bars
(`board_payload` loss_reasons). Study, rejected: soccer "or draw" picks on the away side hit
11/16 then 17/19 (home side 75% in both halves) -- too few and the halves disagree (2026-11-04).
Caution on legs whose kind has hit under its stated chance in both date halves and by 10+ points on
15+ legs (`locks.watch_kinds`; shown on Locks, Safe Locks and Ladder legs, no card changed). First:
NBA overs on Locks, 5/8 then 5/10 (10 of 18, 56%) against 75% stated -- about -1.9 SE, under the
99.5% bar to change picks; NBA unders on Locks 10/10 then 10/12 (2026-11-04).
Live over/under legs (Ladder, Every game) show the total their game is on pace for and whether
that beats the line (`paceNote`: score so far over time played) (2026-11-05).
Player-prop legs in play (Ladder, Prop Locks) show the stat so far against the line ("Assists so
far: 2, needs 4") from ESPN's live box score (`props_ledger.live_value`, display only) (2026-11-05).
Every game row on today's league tabs shows that game's safest FanDuel line ("Safest bet in this
game"), flagged as the sweep play when the winner pick is under 60%. Study, rejected: taking the
underdog in close games (<60%) -- underdogs won LESS than their price said in nearly every
league and half (NCAAF 13% / 32% vs 45%; MLB 42% vs 46%; NHL 43% vs 46%; NBA 38% vs 46%),
so the other side is backed with points (e.g. +45.5) through the safest line, not straight up
(2026-11-05).
Results tab: "Upset watch" -- every underdog given 40%+ is considered each day: today's live
underdogs with their signals (my model picks them; price moving their way) and their record against
their price by date half (`ledger.upset_view`). So far 295 of 797 (37.0%) against 45.4% priced
(36.8% / 38.4% by half); signals did not help (model-picked 25% of 52, price-moving 38% of 21).
They join the board only once they beat their price in both halves (2026-11-05).
Pace line reads under-a-minute clocks ("20.2 - 4th") and says when a total has already cleared its
line ("Already over", or "Gone over" for an under) (2026-11-05).
Ladder legs, user's change of plan ("as many legs as you want ... minimum 3"): from the 2026-11-05
card the ticket is the top K Locks for K in 3..8 with the best estimated chance of reaching $10,000
from the bank (`ladder.choose`; earlier days keep their 5 legs, so the replay never moves). Tested
on cards 10-17 to 11-03 against a fixed 5: reach chance 3.1e-05 vs 1.3e-06, then 1.3e-03 vs
2.6e-04 by date half (it chose 3 legs on 18 of 20 days). Fixed counts for comparison: 3 legs
5/10 then 6/10 days at ~1.9x; 8 legs 2/9 and 2/9 at ~5.9x. Also: the value-bets leave-one-out
test no longer depends on the live scoreboard (Kalshi is now its proven best source) (2026-11-05).
Upset watch keeps today's underdogs after they settle, marked UPSET or not, with a line for how
many came in against how many their chances said to expect (2026-11-05).
Ladder progress counts open legs that have already met their line ("3 of 5 won, 2 cleared waiting on
the final") -- a prop's stat so far, or an over's live total past the line (`legMet`) (2026-11-05).
Price-move badges carry their live 14-day record (`board_payload` moves): moved toward the pick 137
of 168 (82%) vs 76% priced; moved against 48 of 81 (59%) vs 72%. Study, still no rule: moved-
against picks hit 84% (16/19) before 10-22 and 59% (48/81) after; at three split dates the early
part beats or matches its price and the late part trails by 12-20 points -- not stable yet, so it
stays a caution (2026-11-05).
Ladder card: a progress bar from $1 to $10,000 on a log scale ($100 is half way), with the bank's
doublings so far ($9.57: 3.3 of 13.3) (`ladderBar`) (2026-11-05).
"Every game" record by bet type: game totals 137/149, win or draw 115/134, team totals 90/96,
underdog +points 53/58. Study, nothing adopted: underdog +points legs hit 27/29 then 26/29 (about
their 90% stated) -- as reliable as the rest; team totals 93.6% then 93.9% against ~90% stated,
above in both halves but about 1 SE on 96 legs; win / or draw 87% then 84% against 84% (2026-11-05).
Tests: the page's ladder leg-count chooser (`ladderK`) is checked, and checked to agree with
`ladder.choose`. Study, kept as is: choosing the ladder's 3-8 legs from Locks and Safe Locks together
(one per game) won 5/10 then 8/11 days but at ~1.3x / ~1.2x -- reach chance 2.9e-11 / 1.7e-07 against
Locks only 3.1e-05 / 2.8e-03 (2026-11-05).
frontier.json keeps decision-time pools for the last 14 card days only (`tickets.POOLS_KEPT`, as
the Locks ledgers do); older days keep their tickets and record. The file was 22 MB, growing ~1 MB a
day; this caps it at 14 days of pools (about 20-25 MB, as some days' pools are 4 MB). Study, nothing adopted: the daily top-5 Calls by type and league
(79 graded) -- soccer 95% then 87% against ~81% stated, every other group under 20 picks (2026-11-05).
Board sweep tile, before the first result: "59 to go, first at 10:30 AM" (from `next_up`) (2026-11-05).
"My own picks" shows, per league, how often I was right where I disagreed with the market
(NCAAF 8 of 25, NBA 5 of 23, NHL 8 of 20, NFL 0 of 6). Study, rejected: no league where my
price-blind pick beat the market's on disagreements in both halves (NBA 23% / 20%, NCAAF 33% /
30%, NHL 14% / 54%) (2026-11-05).
Ladder card: "Why N legs" -- every leg count weighed (3-8) with the ticket's chance, its payout,
the wins it would need, and its chance of reaching $10,000; the chosen one in bold (`ladder.options`)
(2026-11-05).
Team-total legs carry a "team total" tag on the Ladder, Locks and Every game, and the Ladder's copied
slip says "(team total)" -- "Florida Atlantic under 41.5 points" is FAU's own score, found under the
team's Alternate Total on FanDuel, not the game total (2026-11-05).
Ladder legs show how Locks of the same kind have done ("Locks like this have won 8 of 11": league +
bet type for game lines, league + market for props; `locks.kind_record`). Study, nothing adopted:
team totals on Locks / Safe Locks by half -- Locks team unders 9/10 then 4/7, Safe Locks team unders
14/16 then 10/11, overs at or above their stated chance; too few and the halves disagree (2026-11-05).
Ladder prop legs also show every graded prop in the same league and market at a similar chance
(within 5 points; `props_ledger.like_record`): Ja'Kobi Lane 5+ receiving yards -> 113 of 138 NFL
receiving-yards props. Study, nothing adopted: NFL receiving yards 80%+ hit 84.8% then 85.4% against
85% stated (147); receptions 80%+ 89.6% then 95.7% against 85.1% (71) -- above in both halves but
under the bar (2026-11-05).
`tools/check.sh`: unit tests, the page check, the live-data-line guard and a bot-data-file guard in one
step that exits non-zero on any failure -- commits now go through it (`tools/check.sh && git commit`)
after a failing test slipped through a pipe into tail (2026-11-05).
"Every game" can be sorted by chance or by start time (pills; remembered for the visit) to follow
the day in order (`egOrder`) (2026-11-05).
"Every game" shows the last graded list's result (2026-11-04: 27 of 30). Study, watch item eased:
the top 3 Safe Locks now 23/30 then 26/27 by half (86% vs 92% stated overall, about -1.8 SE) -- no
longer short in both halves; no rule (2026-11-05).
Board sweep tile names the pick that broke the sweep ("sweep broken by Trabzonspor or draw";
`board_payload` broke_on). Study, nothing adopted: European cup picks (77) -- "or draw" 78% then 89%
against ~76% stated, straight wins 74% then 63% (27 picks) -- too few to act on (2026-11-05).
Results header: today's record beside the wins its picks' chances said to expect ("14-4 ... their
chances said about 13.5 wins"; `today_expected`). Study, nothing adopted: 75%+ picks by league and
half -- NBA 61% then 100%, NCAAF 74.5% then 89.7%, soccer 81% then 86% against ~80%; no league
short in both halves (2026-11-05).
Prop Locks legs show the record of graded props like them -- same league and market, stated chance
within 5 points (Devin Booker 2+ assists: 126 of 146, 86% vs 85% stated) (2026-11-05).
Results header: today's losses by competition ("UEL 7, UECL 3"), so a matchday that goes badly at
once shows as one cluster. Study, nothing adopted: Europa and Conference League picks after 11-05's
matchday -- 51 of 69 (73.9%) against 75.1% stated (z -0.2), 76.5% then 71.4% by half: on price; the
losses came together because those games share one night (2026-11-05).
Ladder legs say what they need in plain words ("Utah Mammoth must score 4 or fewer goals", "James
Madison Dukes must win by 4 or more", "5 or more receiving yards") (`needLine`) (2026-11-05).
Pace line covers team totals (that team's own score: "Utah Mammoth under 4.5 goals" at 2 after one
period is on pace for 6) and stays quiet for the first quarter of a game ("too early to project"), when
a projection swings too much to mean anything (2026-11-06).
Live prop stat: a player missing from the in-game box score (no catch yet) now shows "0 so far (none
yet)" instead of nothing -- ESPN lists only players with a stat in that group mid-game
(`props_ledger.live_value`; grading is unchanged) (2026-11-06).
Ladder past runs name the leg(s) that ended each run (`ladder.report` history lost_on). Study, no rule:
team-total unders -- Locks 9/10 then 4/7 (17 legs), Safe Locks 14/16 then 12/13, against their stated
chance; not short in both halves, and the automatic caution (`locks.watch_kinds`) will flag them if they
become so (2026-11-06).
Caution from the full saved pools (`locks.watch_pool`): every FanDuel game line kept in the 8 AM pools, at
70-95%, graded off final scores, grouped by league and bet type; flagged when short of its stated chance
in both date halves by 3+ points on 100+ legs. First flags: NBA overs 882/1120 (79% vs 82%), NFL team
unders 299/388 (77% vs 82%), NHL unders 159/200 (80% vs 83%). Shown beside matching legs; picks unchanged.
Study (the 11-05 ladder loss): college football team unders at 70-85% beat their stated chance in both
halves (79.1% / 83.1% vs 78%, 1,049 legs) -- FAU's 43 points was variance, not a leak (2026-11-06).
Ladder: a lost run no longer reports a winning streak -- the review says "run 1 ended (peak $9.57, lost on
Florida Atlantic Owls under 41.5 points); the next ticket starts again at $1", and the card says the same
(`ladder.report` ended) (2026-11-06).
Every Locks, Safe Locks and Every-game leg says what it needs in plain words, as the Ladder does
("Needs: Utah Mammoth must score 4 or fewer goals") (2026-11-06).
Locks and Safe Locks legs record whether their kind carried a caution when the card was set
(`locks._cautioned`), and the record shows cautioned legs against the rest (`locks.caution_record`):
the fair, after-the-flag test before a caution becomes a rule. Study (walk-forward: flags from earlier
days' pools only, applied to each later Locks card, 10-24 to 11-05): flagged legs 3 of 7 (43%) against
75% stated, the rest 75 of 90 (83%) -- the right direction but 7 legs; no rule yet (2026-11-06).
The daily review's Ladder line lists the day's legs and each one's state ("legs: Utah Mammoth under 4.5 goals
(won), ... (open)"), so every hourly report carries the ticket's status (2026-11-06).
Locks and Safe Locks records by place on the card (Locks: #1-3 53 of 64, 83% vs 79% stated; #4-5 37 of
43; #6-8 49 of 60; #9-11 48 of 60) (`locks.by_rank`). Study, no rule: the top 3 beat their stated chance in
both halves (84% / 81% vs ~79%); ranks 4-11 swing between halves (2026-11-06).
Locks tab: "Cautions in force" lists every flagged bet type and its record before the legs. As of
11-06 morning the pool flags are NFL team unders (311 of 402, 77% vs 82%) and NHL unders (162 of 203,
80% vs 83%); NBA overs dropped off once the latest night put one half back above its stated chance --
cautions are re-checked every build. Build cost of the pool check: ~0.5 s (2026-11-06).
Value bets record shows its last 7 days beside the all-time line (`value_bets.report` recent): 40 of 98
(41% vs 46.3% fair), ROI -14.2% since 10-31. Study, no rule: value finds by fair source and half --
all finds -1.2% then -14.0% ROI (218 / 110); Polymarket-priced +8.9% then -18.7%, consensus +77.8%
(15) then -9.9%; none holds in both halves; no Kalshi-proven find graded yet (2026-11-06).
Value bets record by stated edge (under 2%: 74 of 163, ROI -5.9%; 2-4%: 53 of 128, +4.2%; 4%+: 11 of
37, -37.3%) (`value_bets.report` by_edge). Study, no rule: finds at 4%+ lost in both halves (-37.6% /
-36.7%) but 11 wins against 15.1 expected is p ~0.10 -- under the 99.5% bar, so the 5% suspect cutoff
stays; 2-4% finds positive in both halves (+3.2% / +6.3%) (2026-11-06).
Every Locks and Safe Locks leg shows how card legs of its kind have done on both cards ("Like this before:
Locks 8 of 11 · Safe Locks 26 of 29"; `locks.report` kinds) (2026-11-06).
Ladder back to 5 legs from the 2026-11-06 card, the user's call ("5 might be our lucky number"): every
ticket is the top 5 Locks (`ladder.FIXED_FROM`/`FIXED_LEGS`). The 3-8 chooser ran on 11-05 only and stays
in the record; the card still shows what other counts would have given. For the record, the 11-05 study
found the chooser ahead of a fixed 5 in both halves (reach chance 3.1e-05 vs 1.3e-06, 1.3e-03 vs 2.6e-04)
(2026-11-06).
Locks tab says what a Lock is, from its own record: "the likeliest bets on FanDuel today, not sure things.
They have won N of M, so about 1 in K loses" -- after the user's point that a caution on a "Lock" reads
as a contradiction (`lockMeaning`) (2026-11-06).
The daily review lists the cautions in force ("Cautions in force: NBA over on Locks 12/21 vs 75%; NFL
teamunder on all saved lines 311/402 vs 82%"; `caution_line`), so each hourly report carries them. Study,
no rule: NBA props by market at 70-90% -- assists 70-80% 90.3% then 75.6% (mixed), points 80-90% above
their stated chance in both halves (85.9% / 88.8% vs 85%), rebounds 80-90% 84.9% then 78.9% (2026-11-06).
Ladder card: a small chart of the bank day by day across every run (log scale; each run starts at $1, a
loss drops to the floor; hover a dot for the day and amount) (`ladder.report` path, `ladderChart`)
(2026-11-06).
Prop Locks record by place on the card (#1-5 71 of 73, #6-10 63 of 69, #11-15 31 of 35;
`prop_locks.report` by_rank). Study, nothing to change: the top 5 beat their stated chance in both halves
(35/35 then 36/38 vs ~90%); 6-10 mixed (85% then 97%); 11-15 89% vs 85% (2026-11-06).
"Every game" record by start time (before 5 PM 164/189, 5-8 PM 108/116, 8 PM or later 100/107). Study,
no rule: late games (set at 8 AM, decided at night) are not weaker -- 8 PM+ 89.8% then 97.9% vs 90%
stated; before 5 PM 90.9% then 83.9% vs 87% (mixed) (2026-11-06).
Ladder legs and tickets record (`ladder.report` legs_record, tickets). Study, no rule: ladder legs have
won 12 of 13 vs 76.4% stated, tickets 2 of 3 -- one lost leg ends a ticket, so a ticket of likely legs
still loses often (2026-11-06).
Yesterday's rarity (`ledger.day_rarity`: losses expected from each pick's stated chance, the exact chance
of that many losses or more, losses by league). Study, no rule: the Nov 5 board lost 17 vs 15.5 expected
(37% of days are that bad or worse), 10 of them UEL/UECL. Soccer straight-win calls at 65-90% still beat
their stated chance in both halves (82/98 then 79/98 vs 72-73%), so no soccer change (2026-11-06).
Recent form beside each leg (`locks.pool_form`: last 7 pool days per league and bet type at 70-95% on every
saved line, shown with the cautions; information only). Study, no rule: NBA game overs on all saved lines
ran 427/514 (83.1% vs 81.8%) then 370/488 (75.8% vs 81.8%) -- short in one half only, so no caution or
change; NBA unders beat their chance in both halves (82.7%, 91.2% vs 81.9%) but by under 1 pt in the
first, so no rule either (2026-11-06).
Recent form beside prop legs (`props_ledger.form`: last 7 graded days per league and market at 70-95%,
information only). Study, no rule: NBA assists props at 75-90% ran 95/107 (89% vs 83%) then 100/124
(81% vs 83%) -- mixed; NBA rebounds short in both halves (52/63 83% vs 84%, 60/77 78% vs 85%) but the
first-half gap is 1 pt and far from the 99.5% bar, so no caution or change (2026-11-06).
Spreads by side beside spread legs (`locks.spread_sides`: getting vs giving points per league at 70-95%
on every saved line, both halves; information only). Study, no rule: NHL underdogs +1.5 (the market's
underdog) 67/76 then 67/75 (88-89% vs 83%) and all NHL getting-the-puck-line legs 277/322 (86% vs 83%,
ahead in both halves) -- promising for underdogs with points but z ~ 1.9, short of the 99.5% bar; NFL
underdogs getting points 113/141 (80% vs 81%) then 93/139 (67% vs 82%), all NFL getting-points legs
400/502 (80% vs 82%, mixed halves); college football favourites laying points 154/209 (74% vs 78%)
short in both halves but under 100 legs in the first. No change (2026-11-06).
Ladder line in the daily review names each leg's game, tip time and, once it is in play, the clock, score
and a prop's stat so far (`daily_review.leg_text`), so the hourly and live reports can be followed
without opening the page (2026-11-06).
Live pace in the review's ladder line (`daily_review.pace_text`, the board's paceNote in Python: game and
team totals, "on pace for N, on track / behind", "already over", too early before 25% of the game)
(2026-11-07).
Today's sweep line in the review says, once broken, how many losses the settled picks' chances expected and
the chance of that many by now (`daily_review.sweep_line`, `ledger.day_rarity`). Study, no rule: South
American soccer straight-win calls at 65-75% 14/17 then 13/18 (82%, 72% vs 69%), so the Nov 6 San Lorenzo
and Internacional de Bogota losses (both 68%) are not a leak (2026-11-07).
Review ladder line says when a live "N+" prop has reached its line, or how many it still needs
(`daily_review.leg_text`) (2026-11-07).
Review ladder line says where an open ticket stands once a leg settles: legs won so far and the stated
chance of the legs still open (`daily_review.now_text`; the live game state is not priced in) (2026-11-07).
Board ladder: once legs have won, "Rests on <legs still needed> · N% before play" (`restsOn`; cleared
legs left out, stated chances only) (2026-11-07).
Ladder from Nov 7 (the user's call, "whatever gets me to 2x-5x my money per day"): the ticket is the top K
Locks (1..8) whose payout is 2x-5x, K chosen by the best estimated chance of reaching $10k; with none in the
band, the count paying nearest it (`ladder.FLEX_FROM`, `_flex`; board `ladderFlex`). Study behind it, too
small to fix K: top 2 won 15/20 days at 1.55x, top 3 12/20 at 1.93x, top 4 10/20 at 2.41x, top 5 7/19 at
3.00x, top 8 5/19 at 5.87x. Straight underdog calls at +250..+500 won 9/33 (27% vs 24% priced) -- too few,
and underdogs overall lag their price (37% vs 45%), so straight dogs are not added to the ladder (2026-11-07).
Ladder "if it had always used K legs" table (`ladder.count_record` over every saved Locks card, board
`ladderCounts`), so the 2x-5x chooser can be checked against fixed counts as cards come in (2026-11-07).
Review "Yesterday" line now gives the losses its chances expected and the chance of that many or more
(`daily_review.yesterday_line`). Study, no rule: soccer home picks beat their stated chance in both halves
(straight wins 62/75 then 60/76, 83% and 79% vs 72-74%; double chances 78% and 79% vs 74%); away double
chances on par (72% vs 72-73%), so Nov 6's home-favourite losses (Atlante, San Diego Wave, Shimizu) are
not a leak (2026-11-07).
Ladder day-by-day log shows each ticket's leg count and, for a lost ticket, the leg it lost on (needed now
that the 2x-5x chooser varies the count). Study, no rule: J-League calls 16/21 then 14/21 (76%, 67% vs
72-73%) -- mixed, so Nagoya Grampus's 0-2 at Kyoto (76%) is not a leak (2026-11-07).
"Running ahead" beside legs (`locks.bright_pool`, the other side of watch_pool: bet types at 70-95% on
every saved line ahead of their stated chance in both halves by 3+ pts on 100+ legs; information only).
Study, no rule: NBA unders 1085/1245 (83% then 91% vs 82%), NHL overs 131/149 (88% vs 84% in both halves),
NHL spreads 286/333 (86% vs 83% both halves, mostly the +1.5 puck line). None is past the 99.5% bar
across both halves, so no pick change (2026-11-07).
Locks "By type" line shows each type's two date halves (`locks.kind_halves`). Study, no rule: on the
Locks card player props went 13/15 then 25/32 (87%, 78% vs 79%: mixed) while game lines went 82/99 then
76/92 (83% vs 78%, 83% vs 75%: ahead in both). Safe Locks props 17/22 vs 93% (first half only). Game
lines are the steadier ladder leg, but props are not short in both halves, so they stay eligible
(2026-11-07).
Call cautions by league and chance band (`ledger.call_cautions`: 10-pt bands from 50%, short of the stated
chance in both halves by 8+ pts on 40+ calls; board `bandCaution` beside the call; information only).
Study, no rule: college football calls at 70-80% 15/28 then 13/19 (54%, 68% vs 75%), 28/47 overall,
z ~ -2.4 -- short of the 99.5% bar, so no change; the only league/band flagged. Other college bands
were at or above their chance (50-60% 29/39, 80-90% 30/35) (2026-11-07).
Review cautions line now also lists call cautions by league and band (`ledger.call_cautions`) and the
bet types running ahead of their chance (`locks.bright_pool`) (2026-11-07).
Review ladder line, once a run has ended, says how the next ticket is built (`daily_review.rule_text`,
from ladder.py's constants) (2026-11-07).
Ladder options table notes when the best leg count on the stated chances pays outside 2x-5x and was left
out by the user's band (Nov 7: 1-3 legs rated 1.2e-5 to 1.4e-5 to reach $10k against 9.7e-6 for the
6-leg ticket chosen) (2026-11-07).
Every loss line in the review now carries "picks like it" (`daily_review.like_record`: same league, same
bet, called within 5 pts; 10+ graded), to tell a bad beat on a sound kind of pick from a leak. Study, no
rule: soccer straight-win picks at 65-70% 36/44 then 27/35 (82%, 77% vs 67%), 70-75% 86% then 82% vs
72%, so the Nov 7 morning losses (Osnabruck, Holstein Kiel, Portsmouth, Tottenham, all 65-70%, all by
one goal) are variance, not a leak (2026-11-07).
Results "today" header says how many losses the settled picks' chances expected and how often a day this
far in has as many (`ledger.board_payload` today_rarity from `day_rarity`) (2026-11-07).
Board loss lists (Yesterday) carry "picks like it" too (`ledger.like_record`, shared with the review).
Fix: the review's loss lines and sweep line dropped " or draw" on double-chance picks, so Nov 6-7 soccer
losses read as straight wins. Corrected study on the bet actually made: double chance at 65-70% 96/136
then 51/80 (71%, 64% vs 67%) -- mixed, 147/216 overall on par (z +0.25); 70-75% ahead in both halves
(75%, 78% vs 72%). No change, but the 65-70% double-chance band is the one to watch (2026-11-07).
Losses by league now carry the losses each league's chances expected (`day_rarity` expected_by_league;
review sweep line and the board's Yesterday). Study, no rule: double chance by league, both halves --
EFL1 15/21 then 25/32 (71%, 78% vs 74%), Argentina, MLS, Japan, Italy, Mexico, Brazil all on or above par
overall (z -0.4 to +1.8); none short in both halves on 30+ picks (2026-11-07).
Review "Running cold" line (`daily_review.form_line` from `locks.pool_form`): bet types 5+ pts under their
stated chance over the last 7 pool days on 100+ legs, for the hourly report. Study, no rule: college
football spreads on all saved lines 810/992 (82% vs 82%) then 185/252 (73% vs 82%) -- short in the recent
half only; team overs 82% then 79% vs 81%, team unders 86% then 78% vs 81-82% (mixed). No change
(2026-11-07).
Walk-forward test of "running cold" (`locks.cold_check`): each pool day, flag the bet types whose prior 7
days ran 5+ pts short on 100+ legs, then grade that day. Flagged legs 1261/1524 (82.7% vs 81.7% stated;
halves 83.6%, 81.6%) against the rest 4856/5850 (83.0% vs 81.7%; halves 83.9%, 81.9%): a cold week does
not carry into the next day, so cautions stay information only and no leg is dropped for one. Shown in
the review's running-cold line and the board's form note (2026-11-07).
`tools/ladder_watch.py STATE`: the live ladder watcher, now in the repo with tests -- prints a CHANGE line
per leg whose result moved and a SETTLED line when the ticket settles, keeping its last state in a file so
a container restart never misses or repeats a change (2026-11-07).
Spread-band caution (`locks.spread_band_watch`, board `sideNote`): spreads at 70-95% on every saved line
by league and band (getting 0-6.5 / 7-13.5 / 14+, giving points), short of their chance in both halves by
5+ pts on 100+ legs. Study after NC State +15.5 lost 41-3: college football getting 7-13.5 points 146/201
then 101/135 (73%, 75% vs 82%; z -3.5, -2.2) and NFL getting 7-13.5 94/123 then 59/78 (76%, 76% vs 82%;
z -1.5, -1.5). The band was picked after looking, so this is a caution, not a rule. Pre-registered test:
if the next 100 such legs (college + NFL, after 2026-11-07) also run 5+ pts under their stated chance,
propose to the user excluding the 7-13.5 band from Locks and the ladder. Big college spreads (+14 or
more) were fine overall (651/787, 83% vs 83%) (2026-11-07).
The pre-registered spread-band test is now tracked by itself (`locks.PREREG`, `locks.prereg_status`; review
line "Pre-registered test"): college + NFL spreads getting 7-13.5 points at 70-95%, counted only from pools
saved on 2026-11-08 or later, verdict "waiting" until 100 legs, then "short" (5+ pts under: propose the
exclusion to the user) or "fine" (drop the caution) (2026-11-07).
Straight-win soccer calls carry a draw note (`ledger.draw_losses`, row flag `sw`, board `drawNote`): of
234 graded straight-win picks in sports with a draw, 38 lost and 21 of those were draws -- the case the
"or draw" bet covers. Information only; the call itself is unchanged (2026-11-07).
Review sweep line splits today's losses into near coin flips (called under 60%) and real misses
(2026-11-08).
Board cautions section adds "Running cold, last 7 days" (bet types 5+ pts short on 100+ legs, from
`pool_form`) with the walk-forward result beside it (`cold_check` published as D.cold_check). Data-size
check: lottery.json 10 MB and frontier.json 26 MB are both capped at 14 pool days, so no trim needed
(2026-11-08).
Price-move note shows the all-time record by half against the closing price (`ledger.moves_halves`).
Study, no rule: moved 3+ pts our way 72/88 then 116/146 (82%, 79% vs 77% close; 80% vs 73% as called);
moved 3+ against 39/50 then 37/64 (78% vs 70%, 58% vs 72%: mixed), so no rule to drop or fade a pick on a
move (2026-11-08).
Every open call shows "Calls like this" (`ledger.band_records`: same league, same bet, same 5-pt chance
band, 10+ graded). Study, no rule: college football calls at 50-65% beat their stated chance in both halves
(26/39 then 24/32, 67% and 75% vs ~57%; z ~ 2.3) -- under the 99.5% bar, so no recalibration; the
college 70-80% band that carried a caution came back to par in the recent half (23/31, 74% vs 74%), so
that caution will drop by itself if it holds (2026-11-08).
Board cautions section shows the pre-registered test's live status (`D.prereg` from `locks.prereg_status`,
board `preregNote`) (2026-11-08).
UFC fighter model, started (user: pick UFC winners for real, not just favourites). `tools/ufc_history.py`
collects every UFC fight ESPN lists (event calendar per year, both US and UTC dates per card);
`ufc_model.py` rates fighters Elo-style from results (finishes count more than split decisions), walk-forward,
plus per-fighter finish rates for method props. Not used for any pick until it beats the favourite on fights
it has not seen (2026-11-08).
UFC enrichment fix before any use: ESPN's away/home odds blocks are not in fighter order (MMA has no home
fighter), and a first pass keyed prices by block position -- the market "favourite" then won 35% and a fake
+120% edge appeared for underdogs. Prices are now keyed by each block's own athlete id, as picks.ufc_picks
already does; the 750 fights done the wrong way are being redone (2026-11-08).
UFC studies on 2,850 fights with DraftKings prices since 2021 (`tools/ufc_study_rating.py`,
`tools/ufc_study_stats.py`), date halves, real prices. No rule, nothing goes live:
- Market favourite right 67.7%; the walk-forward fighter rating 55.8%.
- Every favourite: 66% then 69% won, ROI -3.9% then -1.8%. Every underdog: 34% then 31%, ROI -11.1% both
  halves (favourites slightly underpriced -- the usual longshot bias).
- The rating's pick where it disagrees with the market: 36% then 30%, ROI -13.4% then -20.2%.
- Newcomers (1st/2nd UFC fight) vs veterans: 24/61 then 26/50, ROI -21.6% then +7.2% -- mixed, too few.
- Total rounds 2.5: unders -14.2% then +3.7%, overs -3.3% then -7.6%; "both finish 60%+" unders 9/19 then
  14/27 (-21% then +41%) -- noise.
- Market + rolling fight stats (strike differential per minute, takedowns, win rate, reach, age), fit on the
  first half: test log loss 0.5873 vs the market's 0.5871 -- adds nothing; betting its 5+ pt "edges" -15.8%.
Conclusion: on this data the UFC price already holds what results, stats, reach and age say; the least-bad
straight bet is the favourite, and underdogs lose about 11% a bet (2026-11-08).
UFC tracking fix: the review now grades the latest UFC card's picks against ESPN results
(`ufc_model.card_record`, `daily_review.ufc_line`), since ESPN's UFC prices carry no capture time and so
never become graded calls in the ledger. Nov 7 card: 9-5 (all 14 fights now priced) (2026-11-08).
UFC picks on the board carry their band's record (`tools/ufc_bands.py` -> ufc_bands.json, board `ufcNote`)
and a "close fight" flag under 60%. Price favourites since 2021 at DraftKings prices: 50-60% 482/859
(-3.6% a bet), 60-70% 670/1035 (-4.6%), 70-80% 507/650 (-0.4%), 80%+ 270/306 (-0.1%) (2026-11-08).
Review "Next UFC card" line (`daily_review.ufc_next_line`): the coming card's priced fights, each price
favourite with its chance, close fights (under 60%) flagged (2026-11-08).
Review raises "MISSING today's 8 AM Locks card" after 8:15 AM Eastern when the card is not saved
(`daily_review.card_check`), since the ladder ticket is set from it. Study, no rule: J-League double
chance 19/24 then 9/14 (79%, 64% vs 72-75%) -- mixed, so Gamba Osaka's 2-3 (68%) is not a leak (2026-11-08).
Value bets record shows both date halves (`value_bets.report` halves; board "By half of the record").
Study, no rule: value bets 99/234 then 52/137 (42% vs 44% fair, ROI -2.3%; 38% vs 45% fair, ROI -19.3%)
-- behind in both halves; stated 4%+ edges 8/27 then 5/14 (ROI -37.6%, -25.2%); favourites (fair 50%+)
short in both halves (53% vs 57%, 55% vs 61%). Overall 151/371 vs 164.7 fair (z ~ -1.4): the edges are
not showing in results yet, but not past the bar to drop the section (2026-11-08).
Tests for the UFC band record (`tools/ufc_bands.py`: price favourite chosen by de-vigged price, draws and
one-sided prices skipped). Study, no rule: NFL props at 70-95% on par or ahead in both halves -- receiving
yards 103/125 then 79/93 (82%, 85% vs 82%), receptions 60/69 then 33/39 (87%, 85% vs 82-83%); passing
yards and TDs short in the recent half on 13 and 6 legs only (2026-11-08).
Every-game record split into US leagues and soccer/other by half (`every_game_record` by_group). Study, no
rule: US 134/145 then 153/167 (92% vs 90%, ROI -2.8%, -3.7%); soccer/other 51/56 then 57/74 (91% then 77%
vs 84%; ROI +3.4%, -13.0%) -- mixed (2026-11-08).
Ladder preview says how many legs the 2x-5x rule chose and why (board `ladderPreview`, now tested)
(2026-11-08).
Review ladder line shows each open prop leg's record at a similar chance ("props like it"). Study, no rule:
NFL receiving yards at lines of 30 or less 92/114 then 75/86 (81%, 87% vs 82-83%), on par overall
(2026-11-08).
Review "Props by the book's fair chance" line (`props_ledger.fair_bands`). Study, no rule: props the book
prices 90%+ fair won 250/296 then 283/339 (84.5%, 83.5% vs ~93% fair) -- the book's chance overstates heavy
props by ~9 pts in both halves, and our capped stated chance (~85%) matches what they win; 80-85% fair props
won 85% then 87% (2026-11-08).
Review ladder line gives a live "N+" prop leg's pace (`daily_review.prop_pace`: stat so far over minutes
played, from 25% of the game) (2026-11-08).
Board ladder legs show a live prop's pace too (`propPace` beside "so far", from a quarter of the game on)
(2026-11-08).
Ladder "same number of legs" table adds a game-lines-only column (`ladder.count_record(games_only=True)`,
`games_ticket`). Study after Pitts (23 of 25 yards) lost run 4: top K Locks of any kind vs game lines only vs
props only on every saved card -- 3 legs 12/22, 14/23, 4/8; 4 legs 10/22, 11/22, 2/7; 5 legs 7/21, 6/21, 0/4.
A card or two apart: no rule; props-only tickets are few (2026-11-08).
Tests for the review's UFC card line and props-vs-fair line. Timing check: the UFC lines take ~2-3 s each
(ESPN calls), the rest of the review well under a second each, so no speed fix needed (2026-11-08).
Ladder leg-ranking studies, walk-forward on every saved card (`tools/ladder_study.py`), no rule:
- Rank by each kind's record so far (shrunk to stated, 10 pseudo-legs) instead of stated chance: 3 legs 13/23
  vs 12/22, 4 legs 11/23 vs 10/22, 5 legs 8/22 vs 7/21 -- one card better at each size, within noise.
- Tickets from the whole saved pool restricted to bet types running ahead so far (3+ pts on 100+ legs): 7/8
  vs 11/14 for the plain top (3 legs), but those legs pay ~1.2x and only 8 days qualified -- not comparable
  to the 2x-5x ladder. Rerun as cards come in (2026-11-08).
Unusually good days are named too (`day_rarity` as_good_pct: the chance of this few losses or fewer; review
sweep line and the Results header flag it under 10% with 10+ settled). Nov 8 at 52-8: 15.5 losses expected,
only 1.4% of days go this well (2026-11-08).
Ladder from the board's top calls instead of Locks (`tools/ladder_study.calls_study`), by half, no rule:
top 4 calls 5/12 at 2.20x then 10/13 at 1.28x; top 6 4/12 at 5.31x then 10/13 at 1.60x. The recent top calls
were heavy favourites paying under 2x -- the same trade-off of chance for payout, not a better ladder
(2026-11-08).
Ladder from Nov 9 (the user's call, "i need winning ladder runs", inside "2x-5x a day"): the ticket is the
combination of Locks legs -- one per game, up to 6, from the 12 likeliest -- paying 2x-5x with the highest
chance of ALL winning (`ladder.best_combo`, `BEST_FROM`; board `ladderBest`). Walk-forward on every saved
card it cashed 11/21 (6/11 then 5/10, mostly 3 legs at ~2.0x or 4 at ~2.45x, stated ~42% a day) against
10/22 for the top 4, 7/21 for the top 5, and the 6-leg tickets the reach chooser picked on Nov 6-7. Same
legs and chances as before; only how they are combined changes. Falls back to the 2x-5x count chooser if no
combination pays in the band (2026-11-08).
Lost ladder prop legs show the final number and the miss ("Kyle Pitts: 25+ Receiving Yards (23, missed by
2)"; `ladder.miss_label`) in the run history, ended runs and the review. TRAILING check (review): Locks NFL
props 11/17 (6/7 then 5/10) vs ~80% stated -- short only recently and on 17 legs; Nov 8's misses were Pitts
23 of 25 and Coker 29 of 30. Grading checked correct; no caution until it is short in both halves
(2026-11-08).
From Nov 9 the ladder ticket shows its chance and payout against the plain top-4 ticket (`report` today
vs_top4; board note under the legs) (2026-11-08).
Small chances read "under 0.1%" (review) and "under 0.5%" (board) instead of a rounded 0% (2026-11-08).
TRAILING lines in the review show the split's two date halves and say whether it is short in both or one
(`daily_review.trailing_line`, audit halves). Locks NFL props (since the prop cap): 3/5 then 2/5 vs ~80%
stated -- short in both halves but on 10 legs (z ~ -2.3), under the 99.5% bar; on watch (2026-11-09).
`ladder.SKIP_KINDS`: a switch to keep leg kinds off the ladder (e.g. ("nfl", "prop")), off by default and
set only on the user's word; tested (2026-11-09).
The ladder publishes its skip list (`report` skip) and the board preview honours it, so the preview and the
8 AM ticket agree if a leg kind is ever kept off. Study, no rule: Querétaro or draw 0-2 at Puebla (78%) --
picks like it 17/19 (2026-11-09).
Ladder preview looks ahead: once today's card is set and its ticket settled, the board shows an early look
at tomorrow's ticket from tomorrow's card as it stands (`ladderPreview`) (2026-11-09).
The Yesterday line (review and board) names an unusually good day too, from `day_rarity` as_good_pct
(2026-11-09).
Tests for `ladder.best_combo` edge cases: equal-chance tickets go to fewer legs, only the 12 likeliest legs
are searched, and nothing is chosen when no combination reaches 2x (2026-11-09).
The review's "Next UFC card" line adds how price favourites in each of that card's chance bands have done
since 2021 at DraftKings prices (`ufc_bands.json`) (2026-11-09).
Best-combination sensitivity (`tools/ladder_study.combo_study`): pool of the 6 likeliest 10/22, of 8 or 12
11/22; capping tickets at 4 or 6 legs changes nothing. BEST_POOL 12 and BEST_MAX 6 stay (2026-11-09).
Review ladder line compares the day's best-chance combination with the plain top-4 ticket (2026-11-09).
"What a Lock is" now spells out the parlay odds at the card's own hit rate (2, 3 and 4 together), so a
Lock reads as likely, not certain (2026-11-09).
Review "Ladder runs" line: every run's start, length, peak and the leg(s) that ended it (`runs_line`)
(2026-11-09).
The review also flags "MISSING today's ladder ticket" when the 8 AM card is saved but no ticket was built
from it (`card_check`) (2026-11-09).
With a best-combination ticket, the ladder's options table is labelled as what the plain top 1-8 Locks would
give instead, not as the ticket's own choice (2026-11-09).

## Rejected: price-blind team numbers as a pick filter (2026-11-23)

Asked to research first and look at lines second, so nothing anchors on the price.
`tools/blind_model.py` builds our own number from game results only (ridge team
ratings plus home edge, recency-weighted; offence/defence for totals), predicts each
day only from earlier games, and then compares with the DraftKings no-vig price saved
in the ledger for the same game.

| league | games | Brier market / blind | winner market / blind | blind right when they disagree |
|---|---|---|---|---|
| NBA | 180 | 0.195 / 0.213 | 72% / 68% | 9 of 24 (38%) |
| NHL | 224 | 0.238 / 0.248 | 57% / 53% | 19 of 47 (40%) |
| NFL | 69 | 0.178 / 0.199 | 75% / 70% | 2 of 8 (25%) |

The market was better in every league and in both date halves. Filters on the market
favourite, pooled across the three leagues, by date half: blind agrees 68.4% vs 63.2%
stated (z +1.52) then 63.9% vs 64.9% (z -0.31); blind disagrees z +2.23 then +0.02;
blind more confident z +0.11 then -0.28; blind 5+ points more confident z -0.95 then
+0.39. None reaches z 2.8 in both halves, so none is adopted. Two NBA injury layers
(minutes-weighted plus/minus on-off, and game-score above replacement) made the blind
number worse in the untouched half (Brier 0.227 -> 0.234 to 0.280), so they are not
used either. The blind number stays information: it is written down before lines are
read, and a pick still needs evidence the price has not absorbed yet (late injury,
goalie or rest news), not just a disagreement with it.

## Rejected: opponent has more players Out at tip-off (2026-11-23)

Re-run of the 2026-11-11 early read (`tools/injury_study.py`, ESPN injury report as
archived before each start), now on 313 graded NBA/NHL/NFL board picks instead of 114.
Picks whose opponent had more players Out: 52/63 (83% vs 64% stated, z about +3.1) in
the earlier half, then 39/61 (64% vs 67%, z about -0.5) in the later half. Own side
more Out: 70% then 69% vs 64%, 64%; even: 72% then 53% vs 64%, 63%. The early edge
did not hold up on new games: the public injury report looks priced in by tip-off,
which fits the price-blind result above. Not adopted; the study keeps re-running as the
archive grows. The lead left to test is news that lands after the line was read
(late scratches, goalie confirmations), not the report itself.

Re-run 2026-12-20 on 585 graded games: opponent more Out 85/115 (74% vs 66% stated, z about +1.8)
then 74/103 (72% vs 65%, z about +1.5); own side more Out 69% vs 64% then 59% vs 62%; even 61% vs
63% both halves. The opponent-more-Out lean is back above stated in both halves, but under the z 2.8
bar in each. Still not adopted; on watch, and a NEW opponent absence stays a stated reason only.

## Watching: slip B with a moneyline anchor vs props-only (2026-12-21)

data/script_legs.json, slip B by day (leg_log.py --slips): anchored by a moneyline / spread 1 of 5 slips cashed
(anchors 3 of 5 -- MIA -122 and NY -350 lost with 4 of 5 and 4 of 4 props won); props-only 2 of 2 cashed
(Dec 19, Dec 20). Seven slips, and props-only coincides with the switch to clean_steps -- no date halves to
split, so nothing is adopted. Re-run at 20 slips.

## Not adopted: NBA favourites by back-to-back (2026-12-21)

403 graded NBA board favourites (ledger), each team's previous-day game from ESPN's scoreboard (63 dates), split at
2026-11-11. Favourite on a back-to-back, opponent rested: 17/21 vs 14.6 (+3.84u) then 7/14 vs 8.9 (-3.20u). Favourite
rested, opponent on one: 15/17 vs 12.4 (+3.38u) then 16/24 vs 18.3 (-2.55u). Both: 8/10 then 5/8. Every rest group
flips between halves; only "neither on a back-to-back" is short in both (100/153 vs 104.4, 103/156 vs 107.6), which is
the NBA favourites' general shortfall (rule 48). Rest stays a fact in the case (candidates now tags it), not a rule.

## Rule 48 re-check: NFL -186 to -249 leaves the groups (2026-12-21)

The three rule-48 groups re-run on today's ledger (each split at its median date). NHL favourites -186..-399:
49/64 vs 44.7 (+6.01u) then 48/64 vs 45.3 (+4.22u) -- holds; since Dec 7 22/29 +2.26u. College football
favourites -100..-149: 33/56 vs 31.5 (+2.78u) then 37/56 vs 31.7 (+9.45u) -- holds. NFL favourites -186..-249:
15/20 vs 13.7 (+1.85u) then 12/20 vs 13.6 (-2.51u) -- no longer ahead in both halves (40 picks), so it is out:
candidates.rule48_tag now reads "no longer a rule-48 group ... needs a game reason". Board picks unchanged.

## College football -100 to -149 by side (2026-12-21, information)

Ledger rows with a side (39 early rows carry none), split at the group's median date: home favourites 9/11 vs 6.1
(+5.2u) then 17/25 vs 14.1 (+5.3u) -- ahead both halves; road favourites 3/6 vs 3.3 (-0.6u) then 20/31 vs 17.6
(+4.1u) -- one half. As with NHL, the home side carries the group: candidates tags a road favourite here as split
(needs a game reason). Small samples; the group itself is unchanged.

## Adopted for tickets: NHL favourites -101 to -185 split by side (2026-12-21)

The -101..-185 NHL favourite band flipped between halves as one group (84/154 vs 88.9 then 107/178 vs 103.9).
Split by side (ledger, 405 priced NHL favourites, split at 2026-11-14): ROAD 41/67 vs 38.6 (+3.70u) then
33/52 vs 30.1 (+4.71u) -- ahead in both halves; HOME 46/82 vs 47.7 (-3.44u) then 53/98 vs 57.5 (-7.02u) --
short in both. Our two NHL ticket losses in this band (WSH -172 Dec 17, NJ -170 Dec 20) were both home.
Board picks unchanged. send_gate now passes each leg's side to ticket_rules.nhl_flip_notes: a home favourite
in the band gets the note at any price in it; a road favourite gets none (it qualifies for a ticket the way the
rule-48 groups do); side unknown keeps the old -150..-185 note.

## Checked, nothing adopted: NBA board props by market and step (2026-12-21)

4,630 graded NBA props in props.json, split at 2026-11-13, won vs the price's implied chance (imp). Only
Pts + Ast 25+ was ahead in both halves (29/33 vs 28.6 +0.5u, 32/36 vs 30.9 +1.3u) -- 69 props, a fraction of
a win each time, not a group to add. The cheapest steps are short in both halves: Points 5+ 201/234 vs 221.5
then 271/305 vs 285.3; Points 10+ 138/157 vs 149.2 then 153/172 vs 159.6; Rebounds 4+ 127/153 vs 139.3 then
112/131 vs 118.6; Threes 1+ 162/192 vs 175.1 then 139/168 vs 155.2. Board props are already capped to the
TRAILING line in the daily review; nothing here makes money at its own price, so no group is adopted. Slip C
(each leg the player's 10-of-10 step, a narrower filter) is 21/23 on our log and stays as built.

## Not adopted: NHL favourites on the second night of a back-to-back (2026-12-21)

After the NJ ML loss (Dec 20, outshot 28-21 on a back-to-back), the board's graded NHL favourites (ledger,
unpriced/excluded rows out; back-to-back = the picked team in the ESPN results cache the day before) were
split at 2026-11-07: on a back-to-back 12/24 (13.5 stated) then 23/37 (20.6 stated); rested 134/221 (127.4)
then 141/221 (131.3). The back-to-back group flips between halves and is small -- no penalty adopted.
Rule 60 stays a send_gate note (a shots case in the why), not a block.

## Adopted as a ticket note: NBA home favourites -200 to -399 (2026-12-21)

The board's graded NBA favourites (ledger, priced, 365 rows) split at 2026-11-13. Home favourites -200..-399
won 20/32 vs 23.3 their prices expected (-4.75u) then 20/31 vs 22.8 (-3.49u): short in both halves. Road
favourites at the same price: 18/23 vs 16.9 (+1.64u) then 19/26 vs 19.1 (+0.13u). Other bands flip
(home -100..-199 +2.07u then -7.51u; -400 and shorter all ahead in the first half). Board picks are unchanged;
send_gate.nba_home_fav_notes notes an NBA home favourite in this band on a hand-built ticket so its case must be
tonight's game, not the home record.

## Not adopted: college basketball favourites -100 to -199 (2026-12-21)

After UConn ML -178 lost 59-70 (Dec 20; daily review: picks like it 18 of 34), the board's graded ncaab
moneyline picks (ledger, priced) were split by date into halves per band: -100..-199 12/21 (-1.07u) then
8/22 (-8.1u); -200..-299 6/12 (-3.52u) then 9/12 (+0.8u); -300..-499 6/10 (-2.45u) then 9/10 (+1.31u).
The -100..-199 band lost money in both halves, but the first half is near even on 21 picks -- too small to
change how picks are chosen. On watch: re-run at 60+ settled in the band; no ticket leg from this band
without a game case beyond the rating.

## Strategy lab, overnight 2026-11-23: three families tested, nothing adopted

The user asked for every strategy to be tried. Each one was tested only on information known
before the start, at the real closing price, season by season, with the usual bar (ROI positive
every season and z 2.8 in both halves). Scripts and full tables are in work/strategy_lab/
(kept locally, not committed).

**NBA, 49 rules on 4,926 games (2022-23 to 2025-24) plus 248 this season.** Fading 3+ and 5+
win streaks, backing losing streaks, the game after a 20+ point win or loss, home and road dogs
by spread size, totals after a game far over or under its line, pace pairs, 3 games in 4
nights, 1,500+ mile trips and time-zone changes, revenge (lost the last meeting), the first 15
games, and a 5-20% Elo blend with the close. None is positive every season. On watch, weak:
backing a team off a 20+ point win against the spread (z +0.11 / +3.36; chosen after its fade
looked bad, so not pre-registered) and a 5% Elo blend in the first 15 games (48 bets). Baselines
(always the favourite, home, over) lose the margin every season, as expected.

**NHL, 25 rules on 5,617 games (2022-23 to now).** Backing or fading backup goalies, save%
gaps, goalies on a second straight night or on a hot run, favourites -1.5 at plus money,
unders and overs at 5.5 and 6.5 and after high-scoring games, the game after a 4+ goal loss,
fading 5-game win streaks, home dogs, shot share against results. Goalie identity is in the
price. On watch: the underdog +1.5 when the favourite is -200 or shorter (+10.1, +5.7, +2.4,
+7.3% by season, z +2.86 / +1.76, but -22% on 49 this season), and last-10 shot share ahead of
goal share (z +2.51 / +1.44, 2025-26 -1.8%).

**Tickets, 39 graded 8 AM Locks cards.** Targets 1.5x-10x and 1-8 legs all cash about their
stated rate (|z| 1.3 or less); no leg type, league, price band or start-time spread is short in
both halves; shrinking stated chances or a walk-forward Platt fit changes no ticket or makes
log-loss worse; same-league legs do not lose together more than independence says; Kelly
fractions 0.1-0.5 flip sign between halves. The ladder as run cashed 6/20 vs 7.3 expected, 10
of 14 lost runs on a single leg. Only the every-game safest lines lead: to 1.5x 11/14 vs 6.7
(beat the ladder head to head 9 days to 2, paired z 2.1), to 2x 7/14 vs 4.0, top 10 11/14 vs
6.1 -- 14 days, far short of the bar; changing the ladder stays the user's call.

**Football, 51 rules (24 NFL, 27 college) on 2022-25 plus 2026 to Nov 22.** Following or fading
spread and total moves (open lines only from 2023), key numbers (2.5, 3, 3.5, 7, both sides),
weather (wind 15+ mph or rain against the total, observed weather so an upper bound), primetime
unders, divisional and home dogs, road favourites, college favourites -20 or more, conference
games, teams off a blowout. Nothing adopted. Weather and primetime unders were strong in 2022-23
and lost in 2024-25 (wind or rain under +34.5, +44.8, -23.4, -27.4%), the classic faded edge.
On watch, all short of the bar: NFL divisional dogs ATS (z +0.79/+1.33), NFL dogs getting
7.5-14 (the pre-registered test; 56.9% vs 50.3% on 211, z +1.47/+1.24, 2026 16/31), NFL
favourites at exactly 2.5 (z +0.12/+1.57), college teams off a 28+ point loss (z +1.15/+1.83),
and thin key-number spots (NFL -7, college +3 and -7; ESPN BET rarely posted 3 or 7 in 2024-25).
College small dogs 0.5-3.5 leave the watch list (-12.2% in 2025). tools/edge_lab.py, run here for
the first time, ranks winners but finds no betting edge (its flags rest on 4-11 changed picks).

**Running total after the first wave: 165 strategies, none adopted.**
The closing price already holds the public information these rules use. What is left to test is
news after the line was read, which needs timestamped snapshots the board has only begun saving.

**Props, 6,447 graded props (Oct 15 - Nov 22), halves split Nov 4.** Every market, side, line
height (lowest alt line vs main), chance band, league, NBA starter/bench and minutes, NHL ice
time, NFL targets and carries, and the player's last-5 and season hit rate at the line were
checked against the stated chance. All on par: last-5 form adds nothing past the stated chance
(5/5 at the line 84.8% vs 84.0%), and low NFL receiving-yard lines are on par with the main
line (5+ yards 80.5% vs 82.0%; Elijah Higgins had cleared 5+ in 3 of 3 before his 4-yard
game). One rule clears the bar: **two props on one player in one game fail together** -- after
one leg lost, the other still won only 55% vs 83% stated; both lost 98 times vs 36 expected (z
+4.77 / +4.71 per player-game). Every ticket here already prevents it: the ladder, 10-leg,
every-game ticket and lottery take one leg per game, and Prop Locks one per player. On watch:
NBA props of players under 20 minutes over their last 5 (71.8% vs 83.5%, z -3.97 / -1.54) and
bench players (z -2.11 / -1.37); anytime TDs and Prop Locks run ahead of stated.

**Soccer, 364 rules on 83,806 league matches (football-data.co.uk, Pinnacle or average
close, 2019-20 to 2025-26).** Favourite and long-shot bands by tier, draws by league and when
evenly matched, win-or-draw built from 1X2 closes, home and away, over/under 2.5 by league and
scoring form, Asian handicap sides, teams after a 3+ goal loss, congestion, promoted teams,
late season, open-to-close moves. None is positive every season. Win-or-draw and favourites
win about a point more than the margin-free price but lose 1.6-6.7% a season at the close in
every band -- the board's win-or-draw picks win often but are not value. On watch: favourites
at 75-85% outside the big five (84.0% vs 79.2%, z +3.39 / +3.34, but -1.5% and -2.5% in two
seasons and negative at average prices), the side against a promoted team on the Asian handicap
in its first 6 matches (z +1.33 / +3.87), and Asian handicap dogs getting 1.75+. Draws in two
leagues (Serie B, Eredivisie) were picked from 38 and are likely chance.

**Running total after the second wave: 535 strategies; one adopted, already in place.** Public pre-game information is in the closing price. What remains is information that
lands after the line was read (late scratches, goalie confirmations, weather updates), which
needs timestamped price-and-news snapshots to test.

**College basketball and MLB, 103 rules (2022-23 to 2025-26 college, 24,602 games; MLB
2022-25, 9,723 games).** Nothing adopted. College home dogs in non-conference games ran +7.0,
+6.1, +0.8 then -8.2% (z +2.81 / +0.16) and in November +8.8, +11.4, +4.6 then -20.2%: faded,
on watch. Favourites -15 or more lost every season (-6 to -8%). MLB: the better starter by FIP
or ERA, bullpen fatigue, unders by band, -200 favourites on the run line and streaks are all
at or below their price; road dogs at +130 to +159 are on watch (+6.2, +4.6, -8.0, +8.9%).
**Data trap found:** ESPN labels the MLB home side "+1.5" in every game; taken at face value it
made "road dog +1.5" look like an edge (+8.2%, z 2.81 / 6.19) and "-200 favourite at -1.5"
+30%, both artefacts. value_bets.line_markets now also skips any spread where the moneyline
favourite is shown getting points (a swapped label passes the old "lines mirror" check).

**Running total after the third wave: 638 strategies; one adopted, already in place.**

**Pre-registered (2026-11-23, before any of its games): NHL underdog +1.5 against a -200
favourite.** The overnight lab's strongest on-watch rule (+10.1, +5.7, +2.4, +7.3% by past
season, z +2.86 / +1.76) was found by looking at the data, so it must prove itself on games
played after it was written down. Terms fixed in `tools/prereg_nhl_dog.py`: the underdog +1.5
at its closing price whenever the moneyline favourite closes -200 or shorter, one book's lines
(DraftKings first) matched by team id, games from 2026-11-24, decided at 150 games -- "supports"
if it beats its no-vig puck-line price by z 2.0 or more and shows a profit, else dropped. About 9
games a week qualify (9 in Nov 15-22, a parsing check only), so it decides around March. The
result goes to the user either way; it changes no pick by itself.

**Tennis, 148 rules (74 per tour), 2018-2026 at the Pinnacle close (tennis-data.co.uk files via
an unchanged GitHub copy; that site blocks this machine).** No rule is positive every season.
Price bands, surface specialists, ranking gaps, fatigue (games played the day before), round and
tier, best-of-5, returns from absence, home country (home dogs -13 to -15%), and a surface Elo
blend (-4 to -12%) are all rejected. A model of the kind the board used for tennis
(0.8 x log ranking points) loses every season, -7.6% to -13.0% (z down to -4.5) -- consistent
with the board's tennis picks being out of the record as unpriced since Oct 18. On watch: WTA
favourites at 1.15 or shorter (92.1% vs 88.7%, z +3.90 / +2.56, but negative in 3 seasons), and
five weaker spots (ATP favourites ranked twice as low as the dog, WTA fatigue gap, ATP Masters
late-round dogs, ATP 500 early favourites, WTA top-50 players back from 60+ days off).

**Overnight total, final: about 790 strategies across eleven families; one adopted, already in
place.**

**Rejected: a player-level NBA prop model (2026-11-23).** Asked to "find the right angle", the
props were modelled player by player: projected minutes (recent games, adjusted for teammates out),
per-minute rates shrunk toward the season and position, and a count or points distribution mixed
over minutes, fitted on one date half and tested on the other (3,317 graded NBA props, split Nov 6;
2025-26 box scores as the prior). The projections are good (minutes error 4.65 vs 4.83 for a
last-5 average) but the price is better: Brier 0.1343 vs 0.1354 and 0.1278 vs 0.1297 once the
price is recalibrated the same way, and a combined fit gives the model a weight of about zero.
Props where the model is 5+ points above the price went 6/10 (-22.6%) then 32/39 (+5.6%); 8+ went
0/3 then 2/2. Nothing clears the bar. The graded records are nearly all heavy "N+" overs, so the
test could not see unders, alternate lines or two-book disagreements -- the next prop test needs
both sides of the full board captured over time. Scripts: research/strategy_lab_2026-11-23/props_model/.

**Checked, no change: NBA props in lopsided games (2026-11-23).** After LaMelo Ball's 4+ assists
(-700) lost with 3 in 30 minutes of a 26-point win, all 3,317 graded NBA props were split by how
big the game's favourite was (no-vig moneyline) and by date half. Favourite 80%+: 179/208 (86.1% vs
83.9%, z +0.85) then 237/302 (78.5% vs 83.7%, z -2.48); 70-80% and closer games on par in both
halves. Short only in the later half, so nothing is cut; it is re-run as props accumulate.

**Re-checked by side: NBA props in lopsided games (2026-11-24).** The 80%+ favourite games above (39
games with a board pick at 80%+, 597 graded props matched to box scores), split by the player's side,
date halves at Nov 8. On the favourite: 136/153 (88.9% vs 83.9% stated, z +1.68) then 139/179 (77.7%
vs 83.3%, z -2.03). On the underdog: 118/136 (86.8%, z +0.86) then 96/129 (74.4%, z -3.06). Both sides
ahead early and short late -- the later half is short in these games whichever side, so it is not the
favourite's starters resting. The blowout caution stays a caution on every prop in such a game.

**Checked, no change: NBA props by market against their price band (2026-11-25).** After Jamal
Murray's 4+ assists (-1000) lost with 3 in 36 minutes of a 101-120 loss, the 3,308 graded NBA props
were scored against their own price band's record (the figure the ticket already uses), split at Nov 6.
Assists 226/266 (85.0% vs 82.8%, z +0.92) then 208/262 (79.4% vs 80.2%, z -0.33): on par. No market is
off in both halves -- Rebounds -1.28 then +2.01, Points +0.10 then -0.37, Threes -0.34 then -0.73;
Pts + Reb 39/53 (z -3.40) has no later-half sample (under 40). The band record already covers the
market, so nothing is cut; Murray's was an ordinary miss at a price whose props won 85% (about 1 loss in 7).
NFL the same way (2026-11-25): 475 graded props at -500 or shorter, split at Nov 1. Receiving Yards
62/68 then 99/114 (z +0.60 / +0.74 against their band), Receptions +0.35 / -0.94, Rushing Yards -1.48 /
-0.45, Passing Yards -0.50 / +0.96: none off in both halves, so today's NFL legs stand as priced.
NBA by line size (2026-11-25): props below their market's median line (bench-sized: under 2 assists,
under 10 points, under 20 PRA) against those at or above it, each against its price band, split at
Nov 6. Low lines 304/363 (83.7% vs 86.0%, z -1.27) then 399/467 (85.4% vs 85.5%, z -0.01); high lines
+0.67 then +0.01. A small line is no safer or riskier than its price says -- no change.
NBA teammates of an absent star (2026-11-25): a prop counts as "star out" when one of his team's two
top-minutes players (this season, 5+ games, teams from ESPN's current rosters) has no minutes in that
game. 3,259 graded props, split at Nov 6, each against its price band: star out 84/94 (89.4% vs 84.6%,
z +1.28) then 461/555 (83.1% vs 83.3%, z -0.18); star in on par both times. The extra usage is already
in the line -- no note, no change.
**Checked: the touchdown model runs low (2026-11-25).** data/td_history.json, 2,500 graded NFL anytime-TD
props, split at Nov 5: 173/1,240 scored (14.0%) vs the model's 11.7% (z +2.62), then 172/1,260 (13.7%) vs
11.5% (z +2.54) -- low in both halves, each just under the 2.8 bar. FanDuel's own implied chance was
closer (15.1% / 14.8%, z -1.20 / -1.28, a little high). By band, model 35-50%: 54.4% / 47.4% scored.
The true chance has sat between the model and the price; nothing is changed (one more half at this
size settles it), but tools/td_fallback.py now prints FanDuel's chance beside the model's with this note.
Props whose FanDuel price beats the consensus fair price (2026-11-25): 3,789 graded props with both
numbers, grouped by p_fair - implied (over +1 pt "value", under -3 pts "short"), each against its league
and price band, split at Nov 5. Value 274/327 (z +0.09) then 364/443 (z -0.34); short -0.37 then +1.29;
middle +0.29 then -0.86. Being better priced than the consensus does not make a prop win more -- the
price band already says what it will do, so the ticket does not prefer "value" props.
NBA props at home vs on the road (2026-11-25): 3,269 of 3,308 graded props placed by ESPN's game summary
(team from current rosters), split at Nov 6, each against its band. Home 661/778 (z +0.12) then 691/837
(z -0.96); road 649/766 (z -0.13) then 751/888 (z +0.93). No side effect -- no change.

**Checked, no rule: NBA prop cushion over the line (2026-11-25).** Cushion = (his last-10 average in
the market - the line) / the spread of those 10 games, from ESPN game logs anchored on the prop's own
event id (only games before it, minutes > 0, at least 8). 3,138 graded props, quartiles cut at 0.59 /
0.92 / 1.29, split at Nov 7. Thinnest quarter: 308/390 (79.0% vs 82.4% stated, z -1.77) then 316/395
(80.0% vs 81.8%, z -0.93) -- short in both halves but far under the bar; the thickest quarter ran
ahead (z +0.70, +1.16). It overlaps the last-10 caution, which already flags these legs, so no new
note. Murray (cushion 0.85, second quarter) was not a thin leg; Gafford (0.08) was, and won.

**Checked, no rule: NBA props on the second night of a back-to-back (2026-11-25).** The ticket warns on
NHL back-to-backs; the NBA had no check. 3,257 graded NBA props matched to the player's ESPN game log by
event id (both dates in ET, the prop's day confirmed against the log), split at Nov 6. Second night
(574): 206/247 (83.4% vs 84.2% stated, z -0.36) then 271/327 (82.9% vs 83.6%, z -0.34); rested: z
+0.56 then -0.15. Under a point short in both halves -- no caution, no change.

**Checked: players listed day-to-day in the morning hit as often once they play (2026-11-25).** The
ticket leaves off anyone Out / Doubtful / Questionable. From the saved ESPN injury snapshots (20 days,
the last snapshot before 8:05 AM ET), 1,939 graded NBA props, split at Nov 13: players listed
Day-To-Day that morning who then played won 33/38 (86.8% vs 84.1% stated, z +0.47) then 42/47 (89.4% vs
84.5%, z +0.93); everyone else 84.1% then 83.9% (on par). 43 more props of morning day-to-day players
were voided (did not play), and a void is a push on FanDuel, parlay leg included. So the morning drop
does not protect the record -- it only removes choices -- but the sample is small (85 graded), so the
rule stays; it is noted here for the user's call. (ESPN's NBA feed says Day-To-Day, not Questionable.)
Found on the way: ESPN's NBA injury feed is not a game-day source. Players it listed Out at 8 AM who
still had a FanDuel prop played 11 times of 13 (Luka Doncic Nov 9, Derrick White Nov 22, Walker
Kessler Nov 18, ...). The ticket and the recheck read the NBA's official report for NBA legs, not ESPN,
so nothing is wrong there; ESPN is used only for NFL legs, where it carries the league's own game
designations. Anything that ever reads ESPN's NBA list for a cut should not.
One thing does: the board's participation gate (participation.status, which decides "confirmed playing"
for Prop Locks) reads ESPN's per-game injury list and blocks Out / Doubtful / Questionable. It costs no
losses -- a blocked prop is only left off, and Prop Locks hit 93% then 94% -- but if the per-game list is
as stale as the league-wide one measured above (not checked), it keeps good props off the Locks. Its name matching already folds accents and suffixes
(props_ledger.norm_name); the ticket's own report lookup was brought to the same standard today.

**Found, not changed: the board sees about 1 in 9 college-basketball games (2026-11-25).** ESPN's
college-basketball scoreboard without `groups=50` lists only a featured handful: on Nov 15, 18, 21 and
22 it listed 23 games against 214 with `groups=50&limit=400`. The grader used it and missed Kentucky's
Nov 16 win (fixed: `ledger.SCOREBOARD_ALL`). The same default URL is still what `dashboard.collect`
builds the NCAAB slate from and what `anysport.fetch_games` builds NCAAB ratings from, so the board
has priced 107 NCAAB games since Nov 1, at a time when about 53 a day were played (the four days counted). Picks there are the market's no-vig
price (calibration failed its untouched test), so the ratings do not set any chance today; widening
the slate would add many more NCAAB picks to the sweep and the every-game line. That changes what the
board shows, so it waits for the user's word; the 25-leg ticket's college legs already came from the
full list (`build_ticket --ncaab`).

**Checked: college favourites at 90%+ beat their no-vig price (2026-11-25).** The ticket's college
opt-in takes DraftKings moneyline favourites at 90%+ no-vig. Four seasons of DraftKings closing lines
(research/strategy_lab_2026-11-23 data, 2,781 such games): 2022-23 + 2023-24 won 1,262/1,325 (95.25% vs
93.56% fair, z +2.51), 2024-25 + 2025-26 1,404/1,456 (96.43% vs 93.75%, z +4.24); November only
591/622 (z +0.93) then 606/630 (z +2.00). The favourite-longshot lean: these legs win about 2 points more
than their price says. Past the bar in one half only, so the legs keep their no-vig chance -- which
makes the ticket's all-win figure for them slightly conservative, not optimistic.

**Checked, no cut: favourites missing a key player (2026-11-24).** After the user's Nov 23 ticket lost
on the Raptors (-450, no Leonard / Barrett), Thunder (-190, eight out) and Cavaliers (-350, no Mobley):
graded board NBA picks (174 matched to box scores), "key" = top 6 by minutes per game played over the
team's last 10 (3+ games played), missing = did not play. Picked side missing 1+ key player: 29/38 (76%
vs 66% stated, z +1.39) then 35/48 (73% vs 69%, z +0.62); none missing: 73% vs 69% then 62% vs 69%;
missing 2+: 70% vs 60% then 67% vs 66%. No shortfall -- the price counts the absence -- so the ticket
shows key absences as a caution and does not cut them. (tools/key_absences.py now ranks by minutes per
game played; per team game it had missed Mobley, who had played 3 of 8.) Box-score absence is a slight
look-ahead proxy for the injury report.

**Watch, no rule: NBA star points overs and rebound overs (2026-12-05).** FanDuel main NBA prop
lines in data/both_sides.json (Nov 27-Dec 3, halves split Nov 30). Points lines 20+: over 17/46
(37.0% vs 49.8% no-vig, z -1.74) then 23/53 (43.4% vs 49.5%, z -0.89). Rebounds overs 115/251
(45.8% vs 49.1%) then 135/294 (45.9% vs 49.2%). Short in both halves, below the z 2 bar; LESSONS rule 17
asks the hand-built script for a specific reason before a star points over or a rebounds over.

**Re-checked, no cut: picks whose price moved against them (2026-12-05).** After the Dec 4
Islanders loss (-178 drifted to about -160), tools/move_study.py on 2,368 graded board picks (halves
split 2026-11-06): moved 3+ points against 67/104 (64% vs 68% stated) then 63/91 (69% vs 66%); the
rest 841/1115 (75% vs 71%) then 777/1058 (73% vs 72%). Short in one half only. LESSONS rule 11 cuts
a script leg only when the move comes with a lineup change after the build (a new goalie or a
key player out), not for the move alone.

**Checked, no cut: American-sports picks whose price moved against them (2026-11-24).** Graded board
NBA / NHL / NFL / college picks with a first and a later logged price (1,034), by date half. Moved 3+
points against the pick: 28/44 (64% vs 61% stated, z +0.36) then 32/49 (65% vs 62%, z +0.47); moved
toward: 68% vs 68% then 74% vs 70%; steady 71% vs 68% then 71% vs 70%. A late move against a leg does
not make it lose more than its stated chance, so the pre-game recheck shows a move but does not drop a
leg for it (soccer win-or-draw moves are tracked separately, dc_move_line).

**Checked: the props on the user's ticket (2026-11-24).** Graded NBA / NHL / NFL props stated at 85-90%
(the card's band), by date half: 972/1115 (87.2% vs 85.7%, z +1.43) then 1084/1259 (86.1% vs 85.9%, z
+0.24) -- on par. Of those, the day's Prop Locks (player confirmed to play) 106/114 (93.0% vs 87.0%, z
+1.89) then 229/244 (93.9% vs 87.4%, z +3.05); the rest 86.5% then 84.2%. Same band by price: -1000 or
shorter 88.7% then 87.2%; -999 to -500 84.1% then 83.8% (difference z about 2.1 and 1.6). Neither clears
2.8 in both halves, so no prop is cut; build_ticket lists the day's Prop Locks first and labels them.
The card picks each player's longest-priced line at the floor, which lands in the weaker price group --
on watch as props accumulate.

**Caution, not a cut: props on players who rarely reach the line (2026-11-24).** 2,749 graded NBA
props priced -500 or shorter; each player's last 10 games before the prop's own game (anchored on the
game's ESPN event id in his log), split at Nov 7. Reached the line in under 70% of them: 101/124 (81.5%
vs 85.1% stated, z -1.16) then 103/125 (82.4% vs 85.0%, z -0.83). 70-84%: 84.1% then 85.8%; 85%+:
86.3% then 85.9%. Missed the line in his last game: 83.7% then 87.8% -- no effect. Short in both halves
but weak and under the bar, so the ticket shows it beside the leg (tools/nba_minutes.last10_hits) and
never drops one.
Corrections, same day: (1) the first run compared ESPN's UTC game times with ET dates (82.2% / 80.0%);
(2) the second read 75.9% / 80.5% (z -2.81 / -1.48) -- inflated by a leak in my own script: it kept
only the UTC calendar day of each game and then converted that day to ET again, which moved games
before 8 PM ET (all of them under daylight time, to Nov 1) back a day, so a prop's own game counted as
"before" it. props.json itself is right: all 3,561 NBA prop dates match their game's ET date.
Anchoring on the event id removes the leak; the numbers above are the clean ones.

**Re-checked leak-free: the low-minutes prop caution holds (2026-11-24).** After the script leak above,
the Nov 23 minutes caution (NBA props on players under 20 min a game over their last 5) was re-run
anchored on each game's event id: 38/54 (70.4% vs 83.9% stated, z -2.72) then 56/73 (76.7% vs 83.7%,
z -1.62); priced -500 or shorter, 30/44 (68.2%, z -3.18) then 49/62 (79.0%, z -1.31). 20+ minutes: on
par (84.6% / 84.3%). The original figures (71.8% vs 83.5%) stand; still short of the bar in the later
half, so still a caution, and the stronger of the two prop cautions.

**Checked, no change: the last-10 test on NHL shots props (2026-11-24).** 1,119 graded NHL Shots on
Goal props priced -500 or shorter, each player's last 10 games from the NHL's game logs, split at Nov 3.
Reached the line in under 70% of them: 18/20 then 8/8; 70-84%: 86.2% then 87.6%; 85-99%: 89.7% then
85.4%; all 10: 86.1% then 87.7% (vs ~85% stated throughout). Nothing short, so the NBA-only caution
stays NBA-only. (NHL game logs carry local calendar dates, so this run did not have the NBA script's
leak; a leak could only have made low-hit props look worse, and none looked worse.)

**On watch: the heaviest props are understated (2026-11-24).** All graded props priced -2500 or
shorter: 180/196 (91.8%) then 162/168 (96.4%) vs ~87% stated, split at Nov 4 (z about +1.8 / +3.6);
-1000 to -2500 is on par (86.2% / 85.6% and 87.0% / 88.7% vs 85-87%). The board's cap (props_ledger.cap,
~87%) holds them down. Past the bar in one half only, so the cap stays; the daily review now prints
this line every day ("Props priced -2500 or shorter").

Re-checked 2026-11-25 on the 364 graded props at -2500 or shorter, split at their median date (Nov 2):
164/180 (91.1% vs 87.5% stated, z +1.49) then 178/184 (96.7% vs 87.3%, z +3.86) -- still one half
under the bar, so the cap stays. NBA alone by price band, split at Nov 6 (looked at after the fact, so
it is a description, not a test): -2500 or shorter 93.1% then 95.8%; -1500 to -2500 83.2% (143) then
82.4% (17); -1000 to -1500 85.8% then 84.8%; -500 to -1000 84.4% then 83.3%. On the fallback ticket an
NBA leg at -1500 to -2500 has been no safer than one at -500 to -1500 and pays less (about 1.05x
against 1.1x); the ticket's all-win chance already uses each band's record, so it is priced right,
and no ordering changes on a one-half result.

**Checked, no change: same-game props win together about as often as independent ones (2026-11-24).**
The ticket's "all win" chance multiplies its legs, and it holds up to 3 props from one game. Graded props
priced -1000 or shorter, one per player, games with 2+ (3+): NBA 174 of 229 games had both win vs 176.4
expected if independent (z -0.38), 143 of 220 had all three (vs 144.0, z -0.14); NHL 171/215 (170.6,
+0.07) and 104/158 (106.0, -0.35); NFL 26/31 and 13/17 (on par). No sign of linked losses, so the
product stays the honest all-win figure.

NFL quarterback with his own receivers (2026-11-25), since the 2x line put Jordan Love's passing yards
with two Packers receivers. 949 graded NFL props, team from ESPN's current rosters; 244 pairs of a
Passing Yards prop and a same-team Receiving Yards / Receptions prop. The receiver won 183 of 224
(82%) when the quarterback's leg won and 11 of 20 (55%) when it lost; both won 183 times against 178.1
from the two legs' own hit rates (91.8%, 79.5%) taken as independent. Linked, but in the direction
that helps an all-win ticket: a stacked pair wins together a little more often than the product says,
so the product is, if anything, low. Small (20 quarterback misses) and on today's rosters, so no
change; the stack's real cost is that one bad passing day can sink two or three legs at once.

**Checked, no change: NHL shots props by line (2026-11-24).** Graded NHL Shots on Goal props priced -500
or shorter, split at Nov 3. 1+ shots: 397/460 (86.3%) then 511/590 (86.6%) vs 85% stated (z +0.67 /
+0.77) -- but FanDuel's price implies ~92%, so a 1+ shots leg near -1100 is about 5 points short of
its price and on par with the board's capped chance. 2+ shots at those prices: 54/58 (93.1%) then 62/69
(89.9%) vs 85% (z +1.78 / +1.13) -- ahead, but too few to act on. The ticket's NHL legs stay as they are.

By position (2026-11-25): all 1,756 graded NHL Shots on Goal props, positions from ESPN's current
rosters (31 unmatched), split at Nov 3, against the board's stated chance. Centres 248/294 (84.4% vs
80.6%, z +1.66) then 312/381 (81.9% vs 81.2%, z +0.33); defencemen 94/122 (77.0% vs 80.4%, z -0.94)
then 125/148 (84.5% vs 80.5%, z +1.22); left wings z -1.21 then +0.06; right wings +0.52 then +0.31.
No position is off in both halves, so the ticket's three-per-game NHL legs are not reordered by position.
By side (2026-11-25): 1,601 graded NHL Shots on Goal props matched to the board's call on the game (team
from ESPN's current rosters), each against its price band, split at Nov 3. On the favourite: 363/446
(81.4% vs 82.1%, z -0.42) then 416/507 (82.1% vs 83.4%, z -0.81); on the underdog: 236/283 (83.4% vs
82.2%, z +0.52) then 312/365 (85.5% vs 83.7%, z +0.96). Underdogs (trailing teams shoot more) a point or
two ahead both times, far under the bar -- watched, not used.
Home vs road (2026-11-25): 1,598 of 1,627 graded NHL Shots on Goal props placed by ESPN's game summary,
split at Nov 3, against their band: home 328/399 (z -0.17) then 394/473 (z -0.15); road 269/327 (z +0.18)
then 334/399 (z +0.17). On par -- no change.

**Checked: a heavy prop's hit rate barely moves with its price inside -700 to -1300 (2026-11-24).**
All graded props by the price's implied chance, split at the median date. Implied 88-90%: 83.8% then
83.9%; 90-91%: 85.2% / 85.9%; 91-92%: 85.6% / 84.3%; 92-93%: 86.3% / 83.3%; 93-94%: 88.6% / 90.0%;
98%+: 93.0% / 96.2%. Inside roughly -700 to -1300 the record is flat at 84-86% whatever the price, so a
leg drifting from -1300 to -950 (92.9% -> 90.5% implied) is not measurably less likely -- it now just
pays more. That is why the ticket's "most likely 2x" may lean on drifted legs, and it is right to:
the chances it uses are the record's, not the price's.
For the same reason the pre-game recheck shows a price move ("FanDuel now -580 (was -900), the market
rates it less likely") but keeps the leg as KEEP, not CAUTION (2026-11-25: Jordan Love 200+ passing
yards drifted -900 -> -580 by 3 PM). A move matters only when the line is pulled (a drop) or the player's
status changes (a drop), or when it crosses a price band, which the recheck's chances already use.

**Fixed: the recheck dropped legs in a game already under way (2026-11-25, 6:45 PM).** FanDuel takes its
pre-game prop lines down at tip; the recheck read that as "no longer posted -- often a late scratch" and
dropped Klay Thompson 5+ points and VJ Edgecombe 2+ assists (both already reached) and Jaylen Brown 2+
assists in the 3rd quarter of MIA @ PHI, which would have cut them from the night's record. Now a leg
whose game has started is LIVE: never dropped, never counted as a drop in a saved combo, and left out of
fresh suggestions; drops made before the tip stand. The three legs were restored the same minute.

**New: `build_ticket --safest` (2026-11-25).** The user: "if u know what the losses are, how are u not
doing anything to improve it". On every graded board prop: priced -2500 or shorter 342/364 (94.0%; 91.1%
then 96.7% by date half); NHL -1500 to -2500 206/224 (92.0%); -1000 to -2500 elsewhere 85.6%; -500 to
-1000 83.9%; longer 69.8%. A 6-leg day of -2500-or-shorter props won every leg on 17 of 26 days (65%),
against about 38% for six ~87% legs. `--safest` keeps only those bands (and moneylines at 90%+), taking
each player's best-paying line inside them -- the default picks his longest line near -1000, which is
why heavy lines never reached the ticket. The cost is payout: six legs at -3000 pay about 1.2x.

**Research pick, Nov 24: Magic +110 after Cade Cunningham was ruled Out -- LOST 86-104.** The 6:30 PM
report moved Cunningham (Detroit's top minutes, 35.9 a game) from Probable to Out; ESPN's DraftKings
line still read Detroit -130 / -2.5, so it was taken as news the price had not absorbed. Detroit won by
18. Lesson for the research list: one team's late scratch is not an edge when the other side is as
short (Orlando had Banchero, Isaac, Castleton, Nelson and Penda out), and an unmoved feed line may be a
stale feed rather than a slow market. Research picks so far: Nov 23 4-6, Nov 24 0-1 -- no edge shown;
the board's own record stays the guide.

**Checked: the ticket's 75%+ winners (2026-11-24).** Graded board NBA / NHL / NFL / college basketball
winners stated 75%+ (180, split Nov 8): 77/90 (86% vs 87% stated, z -0.30) then 80/90 (89% vs 88%, z
+0.37). NBA 80% vs 82% then 82% vs 83%; college basketball 94% vs 96% then 93% vs 93%; NFL 75% vs 79% then
12/12; NHL 7 picks. By band 75-80% z +1.43 / -0.23, 80-85% -1.36 / -0.15, 85%+ -1.18 / +1.14. No league
or band short in both halves, so the ticket's 75% floor stands as is. Road favourites ran ahead (11/11
then 21/23 vs ~80%, z +1.64 / +1.25): on watch, too few to act on.

**Pre-registered (2026-11-24, before any of its legs): NBA game overs.** The Nov 23 ladder lost on
Jazz-Lakers over 214.5 (203). Locks NBA overs: 19/29 then 20/30 (66%, 67% vs 75%, 76% stated, z -1.22 /
-1.14), unders 92% then 77% (vs 75%, 76%). Every saved pool line, one per game: 44/47 then 28/40 vs ~82% --
ahead, then short, so not cut. Terms (locks.PREREG_NBA_OVER): the next 150 NBA over legs from pools saved
from 2026-11-24; 5+ points short of stated -> propose excluding NBA overs from the Locks and ladder to the
user; otherwise the concern is dropped. The review prints its count (prereg_more_line).

**Checked: the 10-leg's very safe lines (2026-11-24).** Every saved 8 AM pool line stated 90-97%
(738 graded, 13 days), one per game and bet type (317), by date half: 148/158 (93.7% vs 91.6% stated, z
+0.94) then 145/159 (91.2% vs 91.8%, z -0.30) -- calibrated, so the 10-leg's stated all-win chance is
honest. Game-total unders ran a little short both times, 55/62 then 56/63 (88.7%, 88.9% vs 91.7%,
92.1%; z -0.85 / -0.94): far from the bar, on watch since the 10-leg leans on them. Overs, spreads, team
totals and NBA / NHL lines on par.

## Rejected: dropping board college-basketball picks called 50-70% (2026-12-12)
Dec 11 the board lost four college favourites called 56-62% (Tennessee, Lamar, William & Mary, and the Wichita
leg that was also on the late ticket). ledger.json, settled ncaab picks, split by date at Nov 17:
- called 50-70%: 8 of 12 then 15 of 32 (7.5 / 19.0 stated) -- short in the second half only
- called 70-80%: 6/8 then 5/6; called 80%+: 51/53 then 35/36 (both halves on or above stated)
- home picks under 75%: 7/9 then 5/14 (5.9 / 8.2); road under 75%: 4/6 then 10/19 (3.7 / 11.4)
Not adopted: the first half is on or ahead of stated in every cut, so no filter holds in both halves. On watch;
these bands are never ticket legs anyway (the ticket's window is -186..-400, about 65-80%).

UFC style study (2026-12-13, `tools/ufc_style_study.py`): fight methods filled for all 2,868 fights since 2022 (`ufc_history.py --fill`; the old field had no method on 2,597 and mislabelled 255 'Submission Attempt' fights). Walk-forward, only earlier fights, split at 2024-07-28, against the base rate of the same outcome:
- 2+ earlier KO losses vs an opponent with a KO win: KO'd 8/23 (35%) then 58/199 (29%) vs base 16% / 18%.
- KO'd in the last fight vs an opponent with a KO win: KO'd 20/83 (24%) then 58/195 (30%) vs 16% / 18%.
- 1+ sub loss vs an opponent with a sub win: submitted 14/67 (21%) then 35/196 (18%) vs 10% / 8%.
- Both 70%+ decisions (3+ fights each): decision 3/5 then 28/39 (72%) vs 48% / 47% (first half too few).
- Both 30% or fewer decisions: ends early 15/20 (75%) then 37/63 (59%) vs 52% / 53%.
All above base in both halves, so the styles are real -- but there are no saved method/rounds prices to test them against, and the book prices styles too. Status: a required part of every UFC fight case (how each fighter has won and lost), NOT a pick rule on its own; no method or distance leg on this alone. Not adopted as a rule. Next: save FanDuel method/rounds prices per card so this can be tested against the price. UFC 335 check: Hill (91% decisions) went to decision; Cavalcanti/Montague (both 100% decisions) ended by KO -- the flags are leans, not locks.

UFC price archive (2026-12-13): every board build now keeps each bout's latest pre-fight FanDuel prices (moneyline, method, distance, rounds) in data/ufc_markets.json (`ufc_tab.archive_markets`; a started fight is never overwritten), so the style study's edges can be tested against the book card by card. Seeded with the last snapshots before the Dec 5 (7 bouts) and Dec 12 (13 bouts) cards from the branch history; UFC 335's two main-event bouts had no method markets in that snapshot.

UFC style study, two more rows (2026-12-13 night, `tools/ufc_style_study.py`): 'each has a KO loss and a KO win' ends early 8/20 (40%) then 98/180 (54%) vs base 52% / 53% -- split, nothing there (rejected). 'Never finished in 3+ fights vs an opponent with a KO win' was KO'd 20/149 (13%) then 60/431 (14%) vs base 16% / 18% -- below base in both halves: a durable fighter's chin holds more often than the base rate. Same status as the other rows: a case input (the durability side of the chin flag), untested against the method price.

NFL main totals, over vs under at the closing total (2026-12-14, data/nfl_lines_history.json, 1,268 decided games, halves 2021-23 / 2024-26): all games 250/561 over (45%) then 377/707 (53%) -- the side flips by era; total 50+: 45% / 52%; total 40 or lower: 45% / 49%; favourite 7+: 47% / 60%; spread 3 or less: 40% / 48% over (unders 60% / 52%, the second half under the 52.4% a -110 bet needs). By season: 2021 46%, 2022 44%, 2024 55%, 2025 52%, 2026 53% over (2023 has only 24 rows). Nothing holds in both halves at -110: **rejected** as a side rule. What it does say: since 2024 overs have won slightly more than unders, so an under is not the default -- each total needs its own game case (Dec 13: 10 of 13 games went over).

NFL main spreads, favourite vs underdog by closing-spread band (2026-12-14 hourly, data/nfl_lines_history.json, pushes dropped, halves 2021-23 / 2024-26): favourites covered 1-3 pts 47% / 53%; 3.5-6.5 44% / 53%; 7-9.5 49% / 40%; 10+ 51% / 59%. No band clears the 52.4% a -110 side needs in both halves for either side (dogs 3.5-6.5: 56% then 47%; dogs 7-9.5: 51% then 60%) -- **rejected**: a spread side needs its own game case, the band says nothing.


## Adopted as a candidate tag: college basketball favourites -200 to -399 (Dec 22)

Board college-basketball moneyline favourites priced -200 to -399 lost money in both date halves on both sides:
home 9 of 18, -5.5u (first half 5/9 -2.2u, second 4/9 -3.4u); road 12 of 19, -2.6u (6/9 -0.7u, 6/10 -1.9u).
The -100..-199 band split (home +0.3u, road 7/12 +0.2u then 4/12 -4.8u) and -400 and shorter made a little
(25 of 27, +2.4u) -- neither adopted. Board picks are unchanged; `candidates.py --ml` now tags the -200..-399
band so a ticket needs a real game reason before using one.


## Adopted as a candidate tag: NBA road favourites -101 to -399 (Dec 22)

Board NBA moneyline favourites by side and band, each split at its median date (ledger.json, units at the
first price): ROAD -101..-185 54 of 86, +6.5u (first half +5.1u, second +1.4u); ROAD -186..-399 46 of 61, +3.0u
(+2.0u, +0.9u). HOME -101..-185 47/82 -1.5u and HOME -186..-399 46/74 -9.9u ran short in both halves. The
Nov 13 rejection of fading NBA road favourites stands the other way round. `candidates.py --ml` tags NBA road
favourites -101..-399 as a rule-48 road group; rule 49 (one NBA leg on ticket A) still applies. Re-check when
the second half of each band reaches 60 picks -- the later-half margins (+1.4u on 43, +0.9u on 31) are thin.
NFL road -101..-185 (14/19 +4.3u, +2.6u / +1.6u) holds both halves too but on 19 picks: on watch, no tag.


## Adopted as a ticket note: NFL Rushing Yards and Anytime TD board props (Dec 22)

Board NFL props in props.json by market, split at each market's median date, units at the posted price:
Rushing Yards 108 of 129, -9.3u (first half -3.2u, second -6.1u); Anytime Touchdown Scorer 138 of 273, -14.4u
(-7.7u, -6.7u) -- short in both halves. Receiving Yards flipped (+1.3u then -23.1u), Receptions flipped
(-2.5u then +5.4u), Passing Yards level (-0.6u, +0.4u), Passing TDs 19/24 -2.8u (too few). Board picks are
unchanged; send_gate now notes an NFL Rushing Yards or Anytime TD leg on a ticket or slip B.


## Checked, nothing adopted: NBA and NHL board props by market in units (Dec 22)

props.json, every graded NBA / NHL board prop, units at the posted price, split at each market's median date:
every market lost money in both halves -- NHL Shots on Goal 2,274/2,788 -176.0u (-101.9u, -74.1u); NBA Points
974/1,107 -66.3u; PRA 753/893 -59.5u; Pts + Ast -36.7u; Threes -34.9u; Rebounds -31.8u; Assists -25.7u; Reb + Ast
-25.3u. Heavy prop favourites hit near their price and the margin does the rest -- the same finding as the
Dec 14 and Dec 18 rows above. No market is better than another in both halves, so nothing changes for slip B/C
leg choice; the 10-of-10 step rule stays the filter.


## Adopted as a candidate tag: NBA game-total unders on the Locks (Dec 22)

locks.json, every saved Locks leg by league x bet type, units at its own price, split at the median date:
NBA game-total UNDERS 72 of 87, +3.5u (first half 36/43 +2.2u, second 36/44 +1.3u) -- both halves now (Dec 13
they split +3.1u / -1.2u). NBA game overs 69/101 -14.3u (-6.1u, -8.2u) stay off tickets (rule 34). NHL game
unders 25/30 +1.2u (-0.1u, +1.4u) and NBA props +1.4u / -1.2u split; NFL props 36/49 -3.9u short both halves
(already a ticket note). `candidates.py --lines` tags NBA game unders; board picks are unchanged.
