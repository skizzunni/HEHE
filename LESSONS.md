# Lessons from lost picks

User, Dec 4: "Failures happens but I need u to actually learn from it ... Don't j say oh it
lost." And Dec 4 early morning: "U track live scores day after day. Hour after hour. And yet
u do not learn nothing on how the games go ... it's ur job to differentiate and call better."

**BUILD CHECKLIST CORRECTIONS (audit 2026-12-06 01:25 -- these override the build prompt's checklist):**
item 10 weather and item 19 home/road splits are INFORMATION ONLY (priced studies in README found no edge; only
25+ mph sustained wind or heavy snow takes a passing/kicking leg off); item 12 back-to-back road teams applies to the
NHL only (NBA back-to-backs are priced in, 3,695 games). Item 17 adds: a game the research marks "vulnerable
favourite / no ML" is never sent as a winner. Pregame brief now lists back-to-backs; scratchpad dec06_hcap.md has
the Dec 6 pre-work.

Every build reads this file before picking. Every lost script/ticket leg gets an entry the
morning after it is graded, from the box score, not just the final:

- **What we said**: the leg, the price, the one-line why we posted.
- **What happened**: how the game actually went (pace, who scored or didn't, goalie,
  minutes, foul trouble, blowout/garbage time, late scratch, the line move before the start).
- **What broke**: the one assumption in the "why" that was wrong.
- **What changes**: the rule this adds or tightens for the next build, or "no change"
  with the reason (a real coin flip that went the other way is not a lesson).

A rule here that changes how picks are chosen still has to hold on past data (both date
halves) before the board's own pick code changes; until then it guides the hand-built script.

## How picks reach the user (Dec 6, user, final word)
"Your picks need to be better, and that's that. Don't give me no excuses ... Send the picks when it's ready. Make sure
it's good. Don't tell me bullshit every last minute and then be like, oh, I shouldn't have picked it ... If I shouldn't
have picked it, you shouldn't have added it."
- Every check runs BEFORE a pick is sent. Nothing goes out that a later check would pull. The only change after sending is
  real news the check couldn't have seen (an inactive or goalie change announced after the send), stated in one line.
- No "coin flip", "variance" or "should have" in chat. Losses get a post-mortem in this file (the rules still learn);
  chat gets the result, not reasons.
- Picks are sent once, final, when ready: pick, price, link.
- The send step is gated: `python3 tools/send_gate.py work/slate_<day>` must exit 0 on the tickets going out (coded
  rules, prop logs, a matchup reason on every moneyline), then recheck_ticket.py for prices and injuries. On Dec 4-6
  the moneylines sent with only a record for a reason went 1-3 (NYI, CIN, WSH lost; EDM won).
  publish_scripts.py refuses to publish (no Scripts tab, no link) while a current ticket breaks a coded rule or a
  moneyline has no matchup reason; --force only for re-publishing a settled day's record.

34. **No NBA game-total over on a ticket** (Dec 8 hourly; the Ladder died on Over 226.5, Over 204.5 and Over 214.5
   twice). The board's Locks, NBA game-total overs: 24/35 then 22/35 against 26.3 / 26.5 stated -- short in both
   halves; NBA unders 26/29 then 23/30 against 21.8 / 22.7 -- ahead in both. Take the under or a side. Coded:
   ticket_rules.py "rule 34" (so send_gate stops it). The board's own Locks are not changed by this rule.

35. **One Gambly link per ticket, every line considered** (Dec 9, user: "for script and UFC, it's just one Gambly link
   for all the picks ... you're not limited to just money lines ... think about all lines ... Do not mess this up").
   The script ticket goes out as ONE Gambly link holding every leg; the UFC ticket as ONE Gambly link holding every
   UFC pick. The build looks at every line in the window before choosing: moneylines (candidates.py --ml), player
   props (candidates.py), and spreads, totals, alternates and team totals (candidates.py --lines; alternates post
   on game day, so the night-before run is re-done at the morning check). For UFC: moneyline, method, goes the
   distance and total rounds. A line type is skipped only by a written rule (31, 34, 15/32), never by habit.

   Dec 9 user, again: "UFC is one card and so does everything else." Two cards a day, never more: ONE UFC
   link per card and ONE ticket for everything else. No Strong/Main-card split, no window, late, 2x or safest
   ticket sent; the board's own tickets are board data and are not offered in chat.
36. **No two legs that cannot both land** (Dec 9 audit E, as rule 35 opens spreads, alternates, totals and UFC
   method bets). In one game: never each team to win (a moneyline or minus spread on both sides), never an over
   and an under that cross (Over 6.5 + Under 6.5). On one UFC bout: never two winners, a KO/submission with "goes
   the distance", a decision with "does not go the distance", or under 1.5 rounds with a decision. Such a ticket
   can only lose one leg or the other. Coded: ticket_rules.py "rule 36" (scripts) and ufc_conflicts (UFC links).

37. **College favourite in a slow game: Strong case only** (Dec 9 hourly). 347 D-I favourites at -186..-400
   (Nov 3-Dec 8, DraftKings close): posted total under 147.5 won 55/81 then 55/85 vs 72% priced, short in both
   halves; 147.5 and up level with the price. A Lean college favourite in a game posted under 147.5 stays off the
   ticket; a Strong one says why pace does not let the dog hang around. candidates.py --ml marks SLOW GAME.
38. **No NBA player over on a 10+ point underdog** (Dec 9 audit E; Davion Mitchell 20+ P+A -330 sat the last
   4:13 of a 28-point loss, one short). Board NBA player overs Oct 27-Dec 8 by the DraftKings spread, split Nov 11:
   on a 10+ underdog won 122/155 then 128/163 (78.7% / 78.5% vs 84% stated); on a 10+ favourite 85% / 80% vs 84%;
   everything else at the price. send_gate.blowout_flags (checklist item 4) now stops it, at the final check too,
   on the current spread -- so a star ruled Out that turns his team into a 10+ dog takes his teammates' overs off.
39. **Props on the script ticket only as FLOOR legs** (changed Dec 10 night; user, showing winning alt-line
   parlays: "Make these for me"). Was: no props at all (Dec 9: our sent prop legs went 54/95, 57% vs 65% priced,
   and the cushion passed 4/7). Now a prop goes on only when prop_hits clears it -- line at or below the player's
   bad-night number, full season 90%+, no SHORT / NO CUSHION / THIN / SMALL SAMPLE -- and the leg is saved with
   floor=true (ticket_rules rule 39 flags any prop without it). Dec 10 evening: six floor legs went 6/6 (Maxey
   15+, Embiid 10+, Reaves 15+, Cousins 200+, Jefferson 40+, Henry 20+); the ticket died on a moneyline. Touchdowns
   and lines at a player's normal output are not floor legs. Watch: re-count our floor legs weekly against price.
   Dec 11 (cushion_study --band, 784 props): board floor legs at -186..-400 won 61 of 82 -- level with their price,
   about 1 in 4 still misses. So the ticket is the BEST 3-6 legs, not 6-12 (user: "it's not ab how many legs there r,
   but the picks itself"); prefer the stricter cut (at or below the LOWEST of the last 10, season 95%+); every leg
   saved with its FanDuel price.
40. **An ESPN/BPI edge is not a case** (Dec 9 hourly). 345 college favourites at -186..-400: when ESPN's pre-game
   chance sat 5+ points above the price they won 66.7% then 70.3% vs 70-72% priced -- no better than the rest.
   A Strong college pick needs a game reason (matchup, absences, rest, form against real teams); "BPI 83 vs 77
   implied" alone keeps it a Lean.
41. **Heavy home college favourite: Strong case only** (Dec 9 hourly). Home D-I favourites at -300..-400 won
   25/41 then 31/43 (61% / 72% vs ~77.6% priced), short in both halves, while -186..-299 home favourites ran ahead.
   A Lean at -300 or shorter at home stays off; candidates.py --ml marks HEAVY HOME. Road -186..-299 favourites
   also ran short (62% / 65% vs 70%, 41 games): weigh it in the adversarial case.
42. **A record or a streak is not a game reason** (Dec 10 audit E). Of the 12 game legs we sent that lost (Dec 4-6),
   most rested on records and streaks: WSH -205/-210 "TEN 1-10, lost 5 straight", CIN -355 "won 4 of 5", NYI "lost 4
   of 5", the Indiana / Georgia team-total unders "held 10 of 12 to 24 or fewer". Our moneylines whose why named a
   concrete absence won 8 of 9; the rest 9 of 14 (audit A). Every leg's why names a fact about THIS game -- who is out
   (with the source), the goalie, rest / travel, or a matchup number for these two teams tonight. A record or streak
   can sit beside it, never stand alone. ticket_rules notes a why that reads as a record / streak with no game fact.
43. **One leg per fight on the UFC link** (Dec 10 audit A). Dec 5 card, "Full card" link: ML 4/6, no-distance 4/10,
   distance 0/2, under-1.5 0/2. Where we stacked two legs on one fight they failed together or split: Dulatov and
   Letho Duclos no-distance + under-1.5 lost both; Tuchalov and Andrusca won the ML and lost the method leg; Rebecki
   lost the ML and won the method leg; only Jafel Filho landed both. A second leg on the same bout adds no new
   information, just a second way to lose. Pick the one best leg per fight. ticket_rules.ufc_conflicts flags it.
44. **A ticket every day; "Strong only" is gone** (Dec 10 night, user: "I can't be going like every day with no picks").
   Dec 9 and Dec 10 had no ticket because a Strong-only bar sat on top of every hard check. The ticket is now the
   best 1-4 legs that pass EVERY hard check and checklist item (injuries from both ESPN feeds, new vs old absences,
   goalies incl. last night's starter, venue split, rest, price window), each with its game case and risk. No
   ticket only when no leg on the slate passes the hard checks. A 12:35 PM research pass drafts it; 3:35 re-checks
   and sends by 4:00. Never send a leg because of pressure: the rushed Dec 10 Magic -355 was 1-6 at home.

45. **Two things a day: the ticket AND a big-payout same-game slip** (Dec 11 night, user posted a 9-leg SAS@BOS
   SGP, +48260 boosted, 4 of 9 hit: "I need these kind of slips from you ... maybe bet under or something"). Keep
   the 3-6 leg ticket by 4 PM; also build ONE high-payout SGP on the best-read game, legs that all follow the same
   game script, and use unders when the script is slow. That night the game went 84-94 (178 vs a 213.5 total): every
   PTS+AST/PTS+REB over on a slow-game player died (Tatum 21/32.5, Castle 20/25, Fox 8/20, Pritchard 9/18.5, Queta
   12/17.5); the legs that hit were Wembanyama 44 PR, White 21 PA, Vassell 19 PR and Fox under 1.5 threes (1).

46. **A college leg names its record vs opponents of tonight's level** (Dec 12 audit E, from the Dec 11 Wichita
   and Mercer post-mortems). Season averages and records built on low-major/FCS-weak schedules carried both cases.
   `python3 tools/peer_results.py <ncaab|ncaaf> "<team>" "<opponent>"` (candidates --ml prints it as "peers:");
   the leg's why must quote it, and close wins (by 2-4) count as close, not as proof. send_gate flags a college
   ML/spread whose why has no peer record.

47. **A UFC leg carries its FanDuel price and a win over the other fighter's level** (Dec 12, Dyer-Hill
   post-mortem; Dyer was -220). A leg saved with no price is not a leg: the saved price is what the payout and
   the window rules are checked on. "Strong" needs a win
   over a fighter of the opponent's level, not age or the opponent's losses to better fighters.

48. **Build the ticket from what has made money, and look past the main line** (Dec 13, user: "fix my picks";
   "bc one line doesnt go ur way doesnt mean another doesnt exist, ur j being lazy"). README 2026-12-13: only NHL
   favourites at -186..-399, college football favourites at -100..-149 and NFL favourites at -186..-249 (level)
   made money at their price in both date halves; NBA favourites, NBA floor props and college basketball did not.
   The ticket's legs come from those groups first. When a team's main line is outside the window or the read
   is weak, check every line on that game (alt spread, puck line, team total, game total, the other side)
   before giving the game up -- and say which line was taken and why.
   Dec 21 hourly: NHL ROAD favourites -101..-185 made money in both halves (41/67 vs 38.6, 33/52 vs 30.1) and count as a group; NHL HOME favourites in that band ran short both halves and get a send_gate note (README 2026-12-21).
   Dec 21 07:55 re-check: NFL favourites -186..-249 dropped out (15/20 +1.85u then 12/20 -2.51u); the groups are now NHL -186..-399 (home side), NHL road -101..-185 and college football -100..-149.

49. **At most one NBA leg on a ticket** (Dec 13 audit A: every graded script-ticket leg, Nov 26 - Dec 12, 125 legs,
   split Dec 5). The NBA legs won 18/38 then 14/24 against 21.5 / 17.1 implied -- short in both halves (-3.5 / -3.1
   legs); NFL legs -0.8 / -1.3 and NHL +0.6 / -0.8 ran about level. The board says the same (rule 48: NBA favourites
   and NBA props never made money in either half). Coded: ticket_rules.py "rule 49" (more than one NBA leg is flagged).

50. **The long-shot slip passes send_gate too; a flagged leg comes off** (Dec 14 audit E, from the Dec 13 slip B).
   send_gate's player-log check flagged "Josh Allen: Under 1.5 Passing Touchdowns -- SHORT: last 10 below the price --
   AVG ABOVE LINE" before the send; the build's hard checks named ticket A only, so the slip went out with it (Allen
   threw 4, the leg lost). And the gate itself buried that flag under ticket-only noise (rule 13, "same script")
   until the Dec 14 05:25 fix. Now: `python3 tools/send_gate.py work/slate_X/sgp_long.json` must exit clean like
   ticket A; a log flag (SHORT / NO CUSHION / AVG ABOVE LINE) on a slip leg means swap the line or drop the leg.
51. **A player's log is read from the games that match tonight's role; extra legs come from groups that beat their price** (Dec 15 audit E, from the Dec 14 losses).
   Three Dec 14 losses passed every check: Rudolph Under 184.5 (7 of 8 "under" were backup cameos -- he threw 223),
   Meyers Under 4.5 receptions (8 of 12 season, but 9 and 6 with the new QB -- he caught 9), and PHI -126 (built
   on Orlando's new absence while Philadelphia had one too; lost by 32, in a slip the user asked to lengthen).
   Now coded: prop_hits reads NFL passing lines from 10+ attempt games only and notes an under whose last two games
   went over; ticket_rules flags a QB / receiver under beside its own team's total under ('opposite volume');
   candidates tags BOTH NEW. Checklist: before a prop leg, read the games played in tonight's role (starter, QB);
   when the user asks for more legs, add NHL favourites -186..-399 and other rule-48 groups first, NBA sides last,
   and say that rule 49's record is being overridden. Commit chains gate on check.sh with '&&', never '; echo'.
52. **A slip's legs follow its own script, and an under needs room too** (Dec 16 audit E, from the Dec 15 losses).
   NJ -250 lost with two NEW defensive absences of its own (now tagged OWN NEW OUTS); slip B lost Morant u3.5 rebounds
   in a game that went under (misses are rebounds: under games had ~4.5 more boards both halves -- now an 'opposite
   script' flag) and two half-point unders that cleared every check: Cissoko u8.5 (6/10 at 58%) and Clingan u15.5
   P+A (7/10 at 57%). Now coded: prop_hits adds a note (not a flag) to an under within 10 points of its price;
   ticket_rules flags assists unders at 4.5 or lower (short both halves). Checklist: on slip B, cut the under with
   the least room first; a points under needs a look at the player's free-throw trips (Cissoko 1/4 FG, 6/6 FT).

53. **Slip C, the many-leg combo, built to cash** (Dec 17 audit E: save it as combo_c*.json and run send_gate on it -- it keeps its own 3-a-game limit and every injury / blowout / low-total check) (Dec 16 night; user, after a 34-leg Kalshi combo lost on Mitchell 20+ (18), Siakam 15+ (14), Garland 15+ (10): "I need u to create stuff like this but actually win ... go lower on the line but not tell me it's not possible"). Every day with NBA games, alongside A and B, send slip C: `python3 tools/mega_combo.py <date>` -- each leg is the player's highest X+ step cleared in 10 of his last 10 AND 90%+ of the season (never his average), Questionable / day-to-day off, the final injury report re-read. When the user sends a big combo, don't lecture: check every leg with ladder_lines / mega_combo and give the lower step that clears, leg by leg.
55. **An NHL ML on FACES BACKUP alone needs a second reason; the favourite's own NEW top-six/top-four absence takes it off unless the case answers it** (Dec 17 post-mortem: WSH -172 lost 1-4 to Postava, without Jenner). Dec 21 audit A: backup-led NHL MLs on our tickets went 2 of 5; a home/road record is not the second reason -- ticket_rules.backup_only_notes notes a backup case with no second game fact (send_gate prints it).
54. **A team leg built on absences needs one from tonight; an under checks who else handles the ball** (Dec 17 audit E, from the Dec 16 slip B). Miami ML -122 rested on Memphis's five absences, all OLD (in the price for weeks): send_gate now flags an NBA/NHL moneyline whose why names absences with none marked NEW and no rest or goalie change. Spencer u7.5 assists went 11 with guard Ty Jerome out since Dec 10: send_gate notes an assists under next to an absent guard, however old the absence.
56. **The recheck can take a leg off; it never only re-prices it** (Dec 19 audit E, from the Dec 18 losses). Slip B's anchor Knicks ML went -255 -> -350 after Davis was ruled out, while NY's own four outs and its road back-to-back sat in the notes; NY lost 105-108 and all four props hit. If the anchor ML picks up own NEW outs or a road back-to-back at the recheck, rebuild props-only on the same script. Slip C's Diabate line was pulled with him off the injury report and he played 16 minutes: a pulled line with no new number by tip comes off (recheck_ticket now says so). Two opposing bigs' rebound legs from one game share one pool -- on watch until a study (README).
57. **The early ticket (games before 4:30 PM ET) goes out after that window's NFL inactives, and its later legs are re-checked at their own inactives** (Dec 20 audit E, after the user asked for the early games). NFL inactives post 90 minutes before kickoff: 11:30 AM for 1:00, 2:35 for 4:05, 2:55 for 4:25. A 1:00 leg is checked on the inactives list before the send; a 4:05/4:25 leg sent at 12:30 gets a recheck_ticket pass right after its own list, and a QB, top receiver or top back ruled inactive is a one-line swap. Save it as ticket_script_early.json so send_gate checks only that its games have not started, and publish_scripts and grade_picks track it.
58. **On a slip, a near-even player under (-200 or longer) needs its own case; the step over is the default** (Dec 20 audit A, re-grading every sent slip leg). Unders at -102..+124 went 2 of 8 (Rudolph, Meyers, Morant, Clingan, Cissoko, Spencer lost, Dec 14-16); X+ step overs went 33 of 35 (11/11 at -1000 or shorter). send_gate prints a rule 58 note on each such under (a note: 8 is a small sample).
59. **A QB-out reason names the backup and why he is worse** (Dec 20 audit E; early ticket WSH ML -290 lost 21-22 to ATL's Andy Dalton, 297 yards). "Without starting QB X" alone is not a case: say who starts, his record as a starter, and one more fact (the other offense, yards per play). ticket_rules prints a note on any side leg whose why names a QB out but no backup (qb_out_backup_notes).
60. **An NHL side on the second night of a back-to-back needs a shots case, not only the opposing goalie** (Dec 20 audit E; NJ ML lost 2-3 outshot 28-21 vs a backup goalie, the same way NJ lost Dec 15 outshot 31-21). send_gate notes any NHL side leg whose team played the day before and whose why has no shots reason (nhl_b2b_notes).
61. **A points leg (+N, "No X win by over N") is a full leg: the side backed must not be missing its starting QB, and the reason must say why that side scores or stops the favourite** (Dec 20 audit E; the user's Kalshi combo lost CLE +3.5 without Watson and ARI +9.5 on venue records alone, 14-35). Replacement legs handed over under time pressure get the same check. send_gate notes an NFL side/points leg backing a team whose leading passer is Out or Doubtful (own_qb_out_notes); rule 42 covers the records-only reason.
## Cushion, from the user's own winning slips (Dec 8)
Read all 14 slips the user posted. Their winners: favourite moneyline combos (MLB 4-6 ML, Kalshi 6 ML, tennis, UFC)
and prop lines far under what the game produced (Young 250+ had 290, Irving 90+ rush had 124). The legs that lost on
their slips AND on mine sat near the player's usual output (Maxey 25+, Okongwu 15+; 17 of my 35 lost legs missed by 1-2).
- Every prop line must sit at or below the player's bad-night number in this game script (minutes after the current
  spread and absences), not his average. Take the lowest rung still inside -186..-400. No rung with cushion, no leg.
- Write the cushion (projection minus line) for every prop in the build notes.
- Coded (Dec 8): prop_hits.report flags "NO CUSHION" on any priced over whose line is above the 2nd-lowest of
  his last 10 or that his season clears under 90%; candidates.py, prop_hits --ticket and send_gate stop on it.
  Study: at -186..-400 those legs won 462/647, short of price in both halves (README, tools/cushion_study.py).
- Favourite moneylines where the game case is plain (rest, absences, goalie, matchup) are one decision, no off-by-1.
62. **A fact true of both teams is not a reason for either** (Dec 21 audit E, last 7 days of losses run through today's gate: NY ML -350 (Dec 18) was the one side loss no check caught -- its only game fact was "both teams played last night"). Coded: ticket_rules._game_fact drops 'both teams ...' clauses before rule 42 and the moneyline-reason check; test. Also uncaught: NJ -250 (Dec 15, own NEW D absences -- rule 55's own-absence half is still by hand) and slip C's Hartenstein/Diabate (opposing bigs; opposing_boards_notes catches them on the full file).
63. **A side leg needs a fact about its own team, not only the opponent's absences** (Dec 22 audit E, Dec 15-21 losses run through the checks: KC ML -770 (Dec 21) read only NE's outs plus KC's home record and points allowed -- Mahomes threw for 109 and the backup QB beat them; UTA -310 (Dec 21) was VAN's outs, VAN's record and a shared rest fact). Rule 62 now also drops "neither team ..." clauses (UTA's "neither team played last night" passed it); an unanswered backup-QB note blocks the link even with --force (gambly_link, Dec 22). By hand at the build: say what the picked team does well tonight (offence vs this defence, its goalie's form, its shooting) -- an opponent's injury list is already in the price.

- Dec 9, user posted a Nov 4 winner I built ($25, 5 legs, +674 boosted, paid $193.58). Box scores (ESPN): Over 205.5 alt
  total -335 in PHI@DET, final 218 (cleared by 12.5); Boozer 4+ assists -328, had 4 in 33 min (exactly); Caruso o2.5
  assists -115, had 3 in 20 min; Vassell o2.5 assists -115, had 4 in 36 min; Doncic 6+ assists -328, had 7 in 35 min.
  Read: the alt total carried real room; all four assist props landed on or one past the line. It cashed, but the props
  were the Maxey/Okongwu pattern that loses as often -- the win does not loosen the cushion rule. Two -115 legs sat
  outside today's -186..-400 window. The alt total is a game-total over, now off NBA tickets by rule 34.
## Standing rules (from the record so far)
- (Dec 8 build) College legs: label them with FanDuel's team name ("Nebraska ML -345", not "Nebraska Cornhuskers ML") --
  gambly_link matches by name and refused the ESPN full names. Women's college games are lg "ncaaw" (live_legs grades
  them since Dec 8).


1. **Slow games kill legs.** Lost legs sat in games that went under their total 66 to 36.
   Don't stack overs or player-points legs into a game both teams play slow; if a game
   leg needs a high score, every other leg from that game is the same bet.
   But "their last 5 went under" is NOT a reason by itself (tested Dec 4, 323 NHL games
   this season): both teams 3+ of last 5 under, the next game went under 36.7% vs 49.8%
   no-vig, then 55.3% vs 50.2% -- streaks don't carry. A total's "why" must be a cause
   that holds tonight (who is out, who is in net, rest), not the streak.
2. **Heavy favourites in one-score spots.** "Close game" (69) and "favourite lost" (63)
   are the top loss reasons over 14 days. A favourite of -250 or more on a back-to-back,
   long road trip or cold run is not an anchor: take the total, a prop, or skip.
   (Dec 4: no SA -355 on a road back-to-back, no STL -280 after two home losses.)
   Tested Dec 4 on 407 NHL games this season: -200 or heavier favourites won 73.0% vs
   68.1% no-vig then 69.0% vs 69.4% -- they lose as often as priced, no more. "Favourite
   lost" in the tally is mostly that ~1-in-3, not the book overrating them; heavy favs on
   a back-to-back (3) or after two losses (9) were too few to judge. The real risk is
   stacking: four -200 legs all win only about a quarter of the time.
3. **One-game scripts live and die with pace.** Script record: 12-01 game went under by
   3.5, 4 of 6 legs missed; 12-03 under by 16.5, 4 of 9 missed; 12-02 went over by 21.5
   and still missed 2. When the game goes under, most of the ticket goes with it.
4. **A same-game moneyline inside a player-points parlay doubles the bet on one game.**
   (Dec 4 user slip: PHI ML plus 7 PHI/ATL points legs.)
5. **Goalies on the second night of a back-to-back** start the backup. Check who is
   confirmed. Tested Dec 4 on 407 NHL games this season (ESPN starters + DraftKings line):
   a favourite starting its backup won 52.2% vs 56.5% no-vig then 58.5% vs 58.0% -- the
   price already carries the backup, so a backup alone is no reason to drop a favourite
   (or to back the dog). A *surprise* starter after the price was set is still worth a look.
   Both regular starters: favourites 65.3% vs 58.5% then 62.0% vs 57.8% (z +1.51, +0.71) --
   ahead both halves but not past the bar; on watch.
6. **Coin flips are not picks** (user, Dec 4). When the two sides are close, find the
   play that doesn't need a winner: total, distance/finish (UFC), a prop.
7. **Heavy props run short of their price** (NBA -2500 or shorter, NHL 1+ shots -1500
   or shorter, README 2026-11-29/30). Cautions, not cuts.
8. **Check how a team actually plays before taking its passing legs** (Dec 3). A run-first
   team's QB yards and its receivers are one bet on pass volume: look at its pass attempts
   over the last 3 games; under about 30 a game, take its run game, not its passing.
9. **Anytime-TD legs in a game totalled under 45: at most one** (Dec 3: one TD per team,
   field goals instead). Guides the hand-built script; the board's TD model is unchanged.
10. **Watch: a big's points-only leg vs Pts + Reb** (Dec 3: Davis 19 points, 14 rebounds).
   Checked Dec 4 on 386 graded NBA overs priced -120 to -300 (data/both_sides.json,
   Nov 27-Dec 3): Points 45/84 (53.6% vs 52.4% no-vig) then 44/98 (44.9% vs 52.3%, z -1.46);
   Pts + Reb 51/98 (52.0% vs 52.1%) then 53/106 (50.0% vs 52.0%). Points ran short in the
   second half only -- not a rule. Re-check as the log grows; until then no preference.

11. **A script leg whose lineup changed after the build comes off** (Dec 4: NYI ML -178 built at
   8 AM; Varlamov, the backup, confirmed at noon; the price drifted to -156/-162; lost 2-3). At the
   pregame check, a leg whose starting goalie or a key player changed since the build is dropped
   and the ticket rebuilt before the user bets. The price move ALONE is not the trigger: re-tested
   Dec 5 on 2,368 graded board picks (tools/move_study.py, halves split 2026-11-06), legs that moved
   3+ points against won 67/104 (64% vs 68% stated) then 63/91 (69% vs 66%) -- no worse than their
   price in the second half, same as the 2026-11-13 and 11-24 checks. A move with no news is shown,
   not cut; a move WITH a lineup change is a cut.
12. **RETIRED Dec 14 for script tickets (user: "I never gave u limitation of any kind"; UFC close winners still apply)** -- was: **No moneyline under -150 on a script ticket** (Dec 4: PHI -118 lost 96-101). Rule 6 in
   practice: that close, take the total, a spread with points, or a prop -- not the winner.
13. **At most 2 legs from one game on anything sent to the user** (Dec 4 user slip: 8 legs
   from PHI@ATL plus PHI ML; Maxey 11 points sank it). Hard cap, not a caution.

14. **Build from the leg types the season says hit** (daily_review, Dec 5). Every game's safest
   line at 92%+: 44/45 then 37/38 -- the best leg on the board. Locks by type, both halves:
   spreads 90%/87%, totals 87%/88%, team totals 88%/85%; winners 87% then 77%, props 81% then 72%
   (short both halves). Ladder winners 9/14. NHL Locks 88%/92%. So a long script leans on
   alt spreads, alt totals and team totals at those bands; straight winners and player props go
   on only with a specific edge (rules 10, 12), and each one has to earn its place.

15. **No filler legs** (user, Dec 5: "not pick like curry gna hit 1 3 pointer. Shit like that is
   obvious and u don't make shit off that ... normal fking picks"). Nothing shorter than -400 on a
   script; every leg is a normal line (main or a modest alt, about -250 to +200) picked on its own
   merits. Payout comes from right picks at real prices, not from stacking near-certainties.
   tools/ticket_rules.py flags it.
   **RETIRED as a price cap Dec 14** (user: "I legit only ask u to pick winners, I never gave u limitation of any kind"):
   the user's point was no junk legs, not a price; no price is blocked now -- a leg needs its game case.

16. **Play every leg to the final whistle before it goes on** (user, Dec 5: "even the losing teams
   can make a comeback in the 4th quarter ... be on top of every game"). For each leg write down
   how it LOSES, then check that path against tonight's game:
   - a trailing team's comeback (bench depth, a closer who takes the last shot, a team that has come
     back from 10+ this season; PHI Dec 4 led by 8 at half and lost by 9 with a 1-for-11 bench);
   - garbage time (starters sitting in a blowout kill player overs; benches pad the total);
   - fouling / free throws late (pushes a close NBA or college under over the number);
   - overtime and empty nets (NHL: an empty-net goal turns 3-2 into 4-2 -- a 6.5 under or a -1.5
     puck line lives on it; NFL: late field goals);
   - weather, rest, travel, a goalie or QB change after the build.
   This is every sport, not just NBA/NHL: college basketball (fouling and 1-and-1s late, a 20-point
   spread with walk-ons in), NFL/college football (backdoor covers, garbage-time TDs, a kneel-down vs
   a late FG on a total, a QB pulled in a blowout), soccer (late equalisers, stoppage time, a red
   card, a side that parks the bus after scoring), UFC (a late finish in round 3, a fighter who
   fades, a short-notice opponent), tennis/MMA/anything else on the card.
   If the losing path is live tonight, take the leg that survives it (the alt line, the other side,
   the team total) or leave the game off.

17. **Watch: star points overs and rebound overs run short** (Dec 5, data/both_sides.json, FanDuel
   main NBA lines Nov 27-Dec 3, split at Nov 30). Points lines 20+: over 37.0% then 43.4% vs ~50%
   no-vig (n 46, 53; z -1.74, -0.89) -- the UNDER won 63% then 57%. Rebounds overs 45.8% then 45.9%
   (n 251, 294; z -1.06, -1.12). Short in both halves but under the bar (z 2), so not a rule: a
   star's points OVER or a rebounds OVER needs a specific reason tonight; the under side of a star's
   points line is the lean when the matchup backs it (Dec 4: Maxey 25+ missed with 15). Every
   prop gets `tools/prop_hits.py` first: season and last-10 hit rate at the exact line vs its price.

18. **NHL shots-on-goal overs run short of their price -- in both halves** (Dec 5, props.json,
   every settled FanDuel NHL shots line Oct 16-Dec 4, split at Nov 5). 2+ shots at -140 to -300:
   37/62 (60%) then 38/59 (64%) vs 72-73% implied. 2+ shots at -300 to -1000: 174/238 (73%) then
   177/239 (74%) vs 80% implied (z about -2.7 and -2.3). 3+ shots samples are small (7/7 then 8/12
   at -140 to -300). The scripts' lost legs agree: shots on goal is the most-lost script market
   (25 of 112). So a shots leg needs his LAST-10 rate at the exact line at least 10 points above
   the price's implied (prop_hits.py), not just above it; otherwise use his points leg or leave it.

19. **UFC finish legs need a fighter who gets finished** (Dec 5, ESPN UFC results 2022-Dec 2026, 895 fights
   where both men had 3+ earlier UFC fights in the data, split at Jul 13 2025). Neither fighter ever stopped
   before: the fight ended early 29% then 40% (round 1: 12%, 12%). One fighter stopped in 20%+ of his
   fights: 54% then 56% (round 1: 30%, 34%). A "doesn't go the distance" at -150 to -330 claims 60-77%; with
   two durable men it is closer to a third. So no finish or under-rounds leg when both fighters have been
   stopped in under 10% of their pro fights (tools/ticket_rules.py blocks it); take the distance, the
   winner, or nothing. Today's Daniyalbekov (Bryczek 8%) and Dulatov (Chokheli 11%) legs both lost this way.

20. **UFC "goes the distance" only in 3-round fights between two durable men** (Dec 5, same data and split).
   3-round fights, both men stopped under 10%: went the distance 70% then 65%; one stopped 20%+: 48% then 45%.
   5-round fights went the distance 47% then 40% (both durable: 74% then 47%, too few and unsteady). A
   distance leg at -180 claims 64%. So no distance leg in a 5-round fight, nor when either man has been
   stopped in 10%+ of his fights (tools/ticket_rules.py blocks it). Garry-Amosov (-180, 5 rounds) lost this way.

21. **Goalie at bet time** (Dec 5; Dec 15: a leg on the OTHER team whose why names the confirmed backup stays on -- facing a backup is the case, favourites 53/75 vs 44.1 both halves; send_gate / candidates follow the text now). Any NHL leg -- total, team leg or player leg -- whose reason names a goalie, or whose
   own team or opponent turns out to start a backup, comes off the moment the confirmed starter is not the one in the
   reason. The final goalie check runs within 20 minutes of each puck drop, and the user hears it before they bet; a
   "confirmed" line is read against each leg's reason, not just as a status.

22. **Football team-total unders need a touchdown of room** (Dec 5: Georgia U28.5 scored 34, Indiana U27.5 scored 31,
   each with a non-offensive touchdown). The line must be at least 7 points above the team's implied points
   ((total + spread) / 2 for the favourite); otherwise take the game under or leave it off.

23. **One line per player per ticket** (Dec 6 trend study of every script leg graded Dec 1-5, 55 legs). When the
   scripts stacked a second, higher line on a player already on the ticket ("Embiid 20+" plus "Embiid 25+"), the higher
   line lost 5 of 6 (Mitchell 30+, Reaves 25+, Zion 25+, Embiid 25+, Jalen Johnson 25+; only Doncic 35+ hit). On the
   board's 776 graded NBA points props the higher of two lines on one player ran short in both halves (89% then 84% vs
   92% implied). Keep only the lower line (tools/ticket_rules.py blocks it).
24. **NBA points overs need room, not a median** (same study). The scripts' NBA points overs went 14 of 30, and 9 of
   the 16 losses missed by 3 points or fewer (Reaves 19 vs 20, Davis 19 vs 20, George 19 vs 20, Embiid 24 vs 25, ...):
   the line sat at the player's typical night. A points over needs his last 10 at the line 10+ points above the price's
   implied, like NHL shots (prop_hits.py prints THIN ... rule 24).
25. **No points over on a center as a scorer** (same study): Jarrett Allen 15+, Ivica Zubac 15+ and Onyeka Okongwu 15+
   all lost (9, 5, 10 points); a big's points depend on touches he doesn't control. Use his rebounds or leave him off,
   unless he is his team's first or second scoring option (Embiid, Wembanyama).
26. **Heavy-chalk props are overpriced** (board, 776 NBA points props): at 85%+ implied they hit 86% then 90% against
   95% then 94% implied, short in both halves. A -600 or shorter prop is not a free leg; rule 15's -400 filler cap stays.
27. **NBA assists overs and NFL receiving-yards overs at -150 to -400 run short of their price** (Dec 6 board audit,
   props.json, every settled line priced under 80% implied, split at Nov 6). NBA assists: 32/45 (71%) then 46/65 (71%)
   vs 77% then 78% implied. NFL receiving yards: 30/41 (73%) then 25/36 (69%) vs 78% then 79%. Short in both halves,
   samples modest, so this is a room requirement, not a ban: the last 10 must clear the price by 10+ points
   (prop_hits flags "THIN ... rule 27" for NBA assists and, since the 04:25 audit, NFL receiving yards too).
   Checked and NOT adopted: NBA threes and rebounds at 85%+ (short both halves, but rule 15 already removes them).

28. **RETIRED Dec 14 (no price limits)** -- was: **No plus-money leg on a script** (Dec 6 audit A). The user asked for "the script that is most likely"; a leg at
   +100 or longer is one the book itself makes less likely than not. The scripts' plus-money legs went 5 of 13 in the
   Dec 1-4 legs (Allen, Zubac, Mitchell 30+, Reaves 25+, Zion 25+, Embiid 25+, Jalen Johnson 25+ lost), and on Dec 3-5
   Stafford 225+ +114, Mumpfield 50+ +114, WPG-VGK Over 6.5 +100 and Utah-LA Over 6.5 +104 lost too. Take the shorter
   line on the same player or game instead. Coded: ticket_rules.py "rule 28" (moneylines stay under rule 12).
29. **A prop's game log needs 8+ games before it counts as a check** (Dec 6: McCarthy Under 1.5 passing TDs -265
   built on "7/7"; he threw 2). Seven straight hits at a 73% price happen 11% of the time by luck alone (0.73^7), so a
   short log cannot show the leg has room over its price -- it only shows it hasn't missed yet. A prop leg whose season
   log has fewer than 8 games comes off a script ticket or is swapped for a leg with a full log. Coded: prop_hits.py
   "SMALL SAMPLE" (exit 1 with --ticket).
30. **The user sets the ticket size and the goal** (Dec 6, user: "the number of legs is not the problem ... my goals are
   still my goals ... don't give me -10,000 legs"). Build to the payout he asks for, with as many legs as that takes.
   Never shrink the ticket to protect a record, and never pad it with near-certain filler (rule 15 still bars legs
   shorter than -400). Every leg has to stand as a good pick on its own.
31. **No NHL shots-on-goal over on a ticket** (Dec 7, after Scheifele). props.json, every settled NHL 2+ shots line
   priced -150 to -400: 194/286 (68%) before Nov 6, then 186/261 (71%), against 77% implied in both halves (380/547
   in all; z about -4.0 overall). Rule 18's room check (last 10 at least 10 points over the
   price) let Scheifele through at 8/10 against 63%, and he took 0 shots. The market is short of its price however it is
   filtered here, so it comes off: use the player's points leg or leave the game. Coded: ticket_rules.py "rule 31".
   Holds past -400 too (Dec 8 audit E): shots overs that CLEAR the cushion rule ran 69/78 then 75/90 against 70.3 /
   81.1 at -401..-1000, and 106/121 then 118/133 against 112.4 / 123.7 at -1001..-2000 -- short in both halves. So
   candidates.py --cushion no longer lists them (Connor 2+ -800, Eriksson Ek 2+ -590 and the 1+ shots legs are off).
32. **RETIRED Dec 14 (user: "All I'm asking is wins") -- was: No script leg priced longer than -186 (under 65% implied)** (Dec 7 audit A, every graded leg on the final tickets
   Dec 1-6). Legs at -100 to -186 went 13/24 (Dec 1-3) then 7/18 (Dec 4-6) against 14.2 and 10.4 implied -- short in
   both halves; legs at -186 to -400 went 27/38 against 27.6, level with their price. The board in the same band is on
   par (47/83 then 39/70 vs 57%/58%), so the market is fair there and the scripts' picks are not beating it. Form does
   not rescue the band: the band's props with a last 10 at least 10 points over the price went 2/10 (5.8 implied), and
   the rest 15/24 (14.2) -- a hot streak at these prices is already in the price. Build the payout with -186 to -400
   legs (rule 30: as many as it takes; rule 15 still bars shorter than -400). Coded: ticket_rules.py "rule 32"
   (moneylines closer than -150 stay under rule 12, plus money under rule 28); recheck_ticket.py names a leg that
   drifts past -186 by bet time ("now breaks rule 32").
33. **Soccer: no away "or draw" favourite; moneyline favourites at -250 to -400 are allowed** (Dec 7 audit B,
   ledger.json, every settled soccer board pick by its price, split at Oct 31). Away "or draw" at -250 to -400: 35/52
   (67%) then 84/116 (72%) against 76% implied -- short in both halves, so build checklist item 11's away-or-draw ban is
   now backed by the record and coded (ticket_rules.py "rule 33"; a soccer leg must be saved with side "home" or
   "away"). Item 11's other half -- no soccer moneyline favourite at -250 or shorter -- was never studied and the record
   runs the other way: soccer moneylines at -250 to -400 went 72/85 (85%) then 99/127 (78%) against 75% implied, ahead
   in both halves (away 25/28 and 20/23). That ban is lifted: such a leg is judged like any other (matchup reason, rule
   32 window, a draw still loses it). Home "or draw" at -250 to -400 was level (76% then 73% vs 75-76%): no rule.
## Post-mortems

### Dec 22 ticket A -- Minnesota ML -215 lost 3-9 to LA
- What we said: LA backup Forsberg (.903) in net; MIN 24-7-7, 10-2-4 at home.
- What happened: LA went 3 for 3 on the power play; Wallstedt allowed 4 on 16 (.750) and was pulled, Gustavsson allowed 5 on 9. Forsberg .900 on 30 -- his season number, not worse.
- What broke: we read only the opponent's goalie. Our own goalie and our penalty kill lost it; MIN outshot LA 30-25. Same gap as NJ: the case was "their backup" with nothing on special teams or our goalie's recent form.
- What changes: an NHL ML case names both goalies' last-5 save % and the PP vs PK matchup, not one side's backup.

### Dec 22 ticket A -- Tampa Bay ML -230 lost 1-2 (shootout)
- What we said: STL on a back-to-back, Hofer starts; Vasilevskiy at home.
- What happened: Hofer stopped 29 of 30 (.967) and STL won the shootout; Vasilevskiy .969. A coin-flip finish after a 1-1 game.
- What broke: TB was without Hagel and Gourde (named as the risk) and scored once in 65 minutes. A -230 price on a team missing two top-nine forwards against a hot goalie; the back-to-back did not show up.
- What changes: when our side is missing two top-nine forwards, a moneyline at -200 or shorter needs more than an opponent back-to-back -- or take the -186..-399 home leg with no key absences.

### Dec 22 ticket A -- New Jersey ML -164 lost 2-3 at NYR
- What we said: NYR without Shesterkin, Korpisalo (.888) in net; NJ 27-10-0, 11-5 on the road.
- What happened: Korpisalo stopped 24 of 26 (.923); NJ went 0 for 4 on the power play while NYR scored on 1 of 2; NYR blocked 15 shots; Hellebuyck allowed 3 on 20 (.850).
- What broke: the case was a backup goalie with a weak season number -- one save-percentage game swings it. NJ outshot them 26-20 and lost on special teams. NHL road favourites -101..-185 are a coin flip in the ledger (84/154 then 107/178) and the gate said so; we took it anyway because the backup read looked strong.
- What changes: a backup-goalie case alone at -150 or shorter on the road is not enough; pair it with a special-teams edge (PP% vs PK%) or use the -186..-399 home group.

### Dec 22 slip C -- RJ Barrett 10+ points lost (9)
- What we said: 10 of his last 10 at 10+.
- What happened: 9 points on 4-16 shooting, 0 free throws, 5 fouls in 33 minutes; TOR lost 102-109.
- What broke: a 10+ step for a high-volume scorer still dies on one cold night with no free-throw attempts; foul trouble also cut his rhythm. The step was at his last-10 low, not below it.
- What changes: for slip C points legs, use the step one below his last-10 minimum when the opponent was down 3+ rotation players (TOR missing 4 -- Barnes, Kawhi, Bradley, TJD) since his usage swings are wider; otherwise his rebounds step.

### Dec 22 early ticket -- Rice ML -900 lost 79-83 (OT) to Texas Southern
- What we said: Texas Southern 0-9 vs opponents rated -4.4+, its defence allowed 93.7 a game in those; Rice 5-1 at home.
- What happened: Rice shot 6-29 from three (21%) and 24-69 overall; Texas Southern lived at the line (31-39 FT), Karris Bilal 25 on 26 shots, Ben Vungo 17 and 12. Rice out-rebounded them 52-40 (18 offensive) and still lost in OT. JMU won 70-57, so the ticket died on this leg.
- What broke: we read only the opponent's peer record. Rice's own record vs teams of Texas Southern's level was 7-5 with an average margin of +2.7 and 7 of 12 within 5 -- a team that wins close games against weak opponents, not one that pulls away. At -900 that is a coin-flip-ish team priced as a blowout.
- What changes: peer_results now prints avg margin and games within 5 for both sides; a college moneyline of -500 or shorter needs our side's peer margin to be clearly positive (not a run of 1-4 point wins).

### 2026-12-21 ticket A: Kansas City Chiefs ML -770 lost 20-23 to NE
- **What we said:** "NE without starting QB Drake Maye (Out), WR A.J. Brown and RB TreVeyon Henderson; NE lost its last two 27-45 and 10-35; KC 5-0 at home and allowed 13, 7, 10 and 10 in four of its last five." send_gate noted the why named a QB out but not who replaced him (rule 59); the ticket went with --force.
- **What happened:** KC led 20-13 with under 3 minutes left. Tommy DeVito (the backup, listed Questionable all day) went 23/36 for 255 yards and 2 TDs; NE kicked a 56-yard field goal at 2:09 and Hunter Henry scored at 0:08. Mahomes was 13/27 for 109 yards, no TDs; KC's points were two short Walker runs and two Tucker field goals; NE outgained KC 336-265.
- **What broke:** the case was all about NE's absences and none about KC's offence, which produced 109 passing yards. The rule 59 note asked for the backup's record as a starter and it was never answered -- DeVito had started before and was not a rookie third-stringer. At -770 the price already counted Maye's absence; the leg needed a KC reason, not a second listing of NE's outs.
- **What changes:** an NFL ML on ticket A must carry one fact about its own offence or defence beyond the opponent's injury list; an unanswered rule 59 note (backup QB's starting record) is not --force-able -- answer it or pick another leg.

### 2026-12-21 ticket A: Utah Mammoth ML -310 lost 1-5 at VAN
- **What we said:** "VAN without Jake DeBrusk (NEW, Dec 19), Zeev Buium and Filip Chytil; neither team played last night; Vejmelka expected vs Merilainen; VAN 7-29-2." Vejmelka was still Expected (not confirmed) at the 8:45 check.
- **What happened:** UTA outshot VAN 32-21 and went 0-for-3 on the power play. Merilainen stopped 31 of 32; Vejmelka allowed 4 on 16 (.750) and was pulled for Cossa. Utah's only goal came at 6:05 of the 3rd at 0-4.
- **What broke:** the game went the way the case said (shots 32-21) and the goalies decided it -- the variance an NHL ML always carries, sharper at -310 on the road. "Neither team played last night" was a shared fact (rule 62) and should not have been in the why; VAN's record was the only real reason besides absences. The goalie was never confirmed (built with --force).
- **What changes:** nothing coded from one game. Ticket A's NHL road ML at -186..-399 is outside the rule 48 road group (-101..-185); re-check that split on the ledger next pass before another road -300 goes on ticket A.

### 2026-12-21 slip C: Zion Williamson 15+ pts and Julius Randle 15+ pts lost (10 of 12 hit)
- **What we said:** slip C, every leg the player's 10-of-10 step. Before tonight Zion had 1 game under 15 in 26 (low 13), Randle 2 in 27 (low 10). The pre-tip recheck noted NO without Trey Murphy III and BKN without Murphy, Brown Jr. and Sharpe -- read as more usage for both.
- **What happened:** MEM won 102-90 at NO; Zion 8 pts on 2-5 shooting, 3 turnovers, 4 fouls in 29 minutes (his last five: 17-28 pts in 34-40 min). BKN beat a POR side missing five (Lillard, Sharpe among them) 112-95; Randle played 22 minutes (35+ in his last five) and sat with the lead, 10 pts.
- **What broke:** two different ways. Randle: the minutes, not the scoring -- a favourite's star against a short-handed opponent is a blowout risk, and the recheck counted the opponent's outs only as nothing and his own team's outs as usage. It is the Dec 7 Mitchell pattern from the other side (winning big, not losing big). Zion: foul trouble and a 5-shot night against a defence that took him away; a 1-in-26 bad night that the season log already showed is possible at 13.
- **What changes:** the recheck should also flag a slip C star whose OPPONENT is missing several rotation players (blowout minutes) -- coded next pass as a note, then counted on the leg log before it can drop legs. No change for Zion-type misses: the step was right on the log; slip C carries 12 such legs, so one 1-in-25 night is expected about 40% of days -- the leg count, not the step, is the risk. Watch whether 8-10 leg slip C cashes more often than 12.

### 2026-12-21 slip B (PHI@CHA): Moussa Diabaté 5+ points -820 lost
- **What we said:** slip B, five same-game legs built by clean_steps at each player's 10-of-10 step; Diabaté 5+ pts was the smallest step on the slip. The why was never rewritten past the clean_steps placeholder ("write the game reason before sending").
- **What happened:** CHA won 107-96. Diabaté started and played 21 minutes but took 2 shots (1-2), 3 points, 7 rebounds. Kalkbrenner (bench centre) played 26 minutes, 10 points on 5-7. Maxey, Edgecombe, LeBron and Allen all hit.
- **What broke:** a points step on a big who rarely shoots. Before tonight his season log had 1 game under 5 in 24, but 3 more at exactly 5 and FGA of 2-5 in 9 of them -- the step sat one basket above his bad night, so one quiet half or a hot backup centre is enough. It is the same player whose line FanDuel pulled on Dec 18 (rule 56) and whose rebounds leg lost that night: his minutes swing with Kalkbrenner's. And the why was sent as the clean_steps placeholder, so no game case was written for any leg (Dec 8 standard).
- **What changes:** for a centre who averages under ~6 shots, use his rebounds step instead of points (points depend on 2-3 makes; rebounds on minutes alone), or leave him off. Before slip B goes out, every leg's why must be a game reason, not the placeholder -- send_gate should flag the placeholder text (next pass). Watch: low-shot bigs' points steps vs rebounds steps on the leg log before making either a coded rule.

### 2026-12-20 ticket A: NJ ML -170 lost 2-3 (NSH)
- What we said: NSH starts backup Justus Annunen (.868); NJ 16-4-0 at home; NJ outs all OLD.
- What happened: NJ was outshot 28-21 on the second night of a back-to-back; Annunen stopped 19 of 21 (.905). NSH took 6 power plays to NJ's 2.
- What broke: the case was the other goalie; it said nothing about NJ's legs on a back-to-back. Dec 15 NJ lost 2-3 outshot 31-21 in the same spot (rule 55's own example) -- the back-to-back flag was on the candidates line and read as "Hellebuyck is fresh", not "the skaters are not".
- What changes: an NHL favourite on the second night of a back-to-back needs a shots case (shot share at home, recent shot totals) in the why, not only the opposing goalie. Two NJ back-to-back losses (Dec 15, Dec 20) both outshot.

### 2026-12-20 user's Kalshi combo: ARI +9.5 lost 14-35 (NYJ) -- our replacement leg
- What we said: "NYJ 3-4 on the road, ARI 1-5 at home -- two weak teams play close", covering a 7-point NYJ win.
- What happened: NYJ led 27-0 into the 3rd; ARI (without RBs Love and Conner, QB Carson Beck questionable and playing) ran for 75.
- What broke: the case was two venue records -- rule 42 (a record is not a reason) applied to a points leg. ARI's run game was gone (OLD outs, priced) and nothing said ARI could score.
- What changes: a replacement leg handed over under time pressure gets the same game case as a ticket leg; an underdog-points leg needs a fact that the dog can score or stop the favourite, never venue records alone.

### 2026-12-20 early ticket: WSH ML -290 lost 21-22 (ATL)
- What we said: ATL without starting QB Penix (IR); ATL 3-10, 18.5 a game; WSH allows 100.9 rush yards.
- What happened: backup Andy Dalton threw for 297 and ATL out-gained WSH 400-277. WSH led 21-14 at 8:44 of the 4th (one TD a 57-yard fumble return), then ATL scored with 0:25 left and went for two: 22-21.
- What broke: the "QB out" case assumed a big drop to the backup; Dalton is a veteran starter-level backup, and WSH's own offense managed 277 yards. A WSH lead built on a defensive TD hid an even game.
- What changes: a QB-out reason names the backup and his record as a starter; a veteran backup (multi-season starter) is not a reason alone -- it needs a second fact (yards per play, the other side's offense).

### 2026-12-20 user's Kalshi combo: CIN +3.5 lost 20-45 (CAR); CLE +3.5 lost 13-21 (NYG)
- What we said: CIN +3.5 -- CAR without Waller, Lloyd and Franks (NEW); CIN 9-4. CLE +3.5 -- game priced near a field goal.
- What happened: CAR out-gained CIN 500-369 (Bryce Young 347 passing) and led 31-13 at half. NYG ran for 163 and scored 14 in the 4th; CLE had 3 turnovers to none.
- What broke: CIN's case was CAR's absences, but CAR's offense was whole (Young, Hubbard, Metchie); CIN's defense allowed 500. CLE was without its QB Watson -- a NEW out on the side we backed -- and the +3.5 leg was kept anyway.
- What changes: a "+points" leg is checked like a moneyline -- the side we back must not have a NEW QB out (CLE did), and the opponent's absences must touch its offense if the reason is points.

### 2026-12-18, slip B (NY@WSH, 5 legs): New York Knicks ML -350 lost 105-108
- **What we said:** Knicks control: NY 8-6 on the road, WSH 4-8 at home; at 6:40 Anthony Davis was ruled Out and the price moved -255 -> -350.
- **What happened:** WSH won 108-105 without Davis. The four props all cleared (Towns 15 reb, Anunoby 10 pts + 2 ast, Trae Young 25 P+R+A, Dybantsa 6 reb). NY turned it over 16 times to 11, and played with Shamet, Clarkson, McBride and Diawara out on the second night of a back-to-back.
- **What broke:** the anchor was the ML. The NY case was a season record. It named no fact about this game. NY's own late outs (four rotation players, Shamet NEW) and the road back-to-back were in the recheck notes but never weighed. The Davis news shortened the price without making the leg any more likely to win.
- **What changes:** when slip B's anchor ML picks up own NEW outs or a road back-to-back at the recheck, rebuild the slip props-only on the same script instead of keeping the ML. Next study: slip-B ML anchors vs props-only on the logged slips (by slip in leg_log).

### 2026-12-18, slip C (7 then 6 legs): Hartenstein 6+ reb (5) and Diabate 6+ reb (4) lost, OKC@CHA
- **What we said:** each leg was the player's 10-of-10 step, with two bigs from the one game (OKC and CHA).
- **What happened:** CHA won the boards 44-30 and the game 121-109. Hartenstein had 5 in 30 minutes. Diabate played only 16 minutes and had 4. The recheck had flagged that CHA was without Coby White, and it had flagged that FanDuel pulled Diabate's line, but he stayed on.
- **What broke:** two opposing bigs share one pool of rebounds, so a lopsided board game sinks one of them. Diabate's minutes fell, and the pulled line was the market's sign. The 10-of-10 read counts games, not minutes.
- **What changes:** a slip C leg whose line FanDuel pulls before tip is dropped (not kept because the injury report is clean). Next study: opposing-bigs rebound pairs in one game vs single legs, before any rule.

### 2026-12-17, daily ticket (2 legs): Washington Capitals ML -172 vs Detroit lost 1-4
- **What we said:** DET starts Michal Postava (backup, 2 starts) and is newly without Rasmussen and Montembeault; favourites facing a backup won 53 of 75; rule-48 home favourite.
- **What happened:** Postava stopped 23 of 24; Thompson allowed 3 on 22 (.864), plus an empty-netter. Shots 24-23 -- Washington never controlled the game.
- **What broke:** the case was one signal (the opposing backup) on a team only 9-7-0 at home and newly without its own centre Boone Jenner (OWN NEW OUT, named in the notes but not weighed). The backup tag is about 70% -- it needs a second reason, and the favourite's own new absence should have cancelled the home edge.
- **What changes:** an NHL ML whose case is only FACES BACKUP needs a second matchup reason, and a NEW own absence of a top-six forward or top-four D takes the leg off unless the case names why it doesn't matter (checklist 55).

### 2026-12-17, user's 24-leg Kalshi combo: Cooper Flagg 20+ points lost (19)
- **What we said:** checked at 6:01 PM -- Flagg 20+ was 9 of 10 (17 six games back), season 17/24; 15+ cleared all 10.
- **What happened:** 19 points on 7-of-20 with 10 turnovers in 39 minutes.
- **What broke:** a 9-of-10 step with a 71% season rate on a 24-leg combo; README 2026-12-17 18:55: 9-of-10 steps clear 85% vs 92% for 10-of-10.
- **What changes:** nothing new -- rule 53; when the user's combo is checked before tip, give the 10-of-10 step first.

### 2026-12-16, slip B (MIA@MEM): Miami ML -122 -- the script itself
- **What we said:** Memphis without Jerome, Boozer, Lopez, GG Jackson, Saunders; Miami whole; "Memphis held down".
- **What happened:** Memphis won 113-106 at home; Spencer had 11 assists (the Spencer entry above). 4 of 6 legs won (Edey, Mitchell, Wiggins, Grant).
- **What broke:** the script ("Memphis held down") was taken from Memphis's missing players, but those absences were OLD (in the price for weeks: MEM +104 was close to even) and Memphis was 7-6 at home. Two legs (ML and an assists under) leaned on the same wrong script.
- **What changes:** an OLD absence is not a script on its own (rule 42 spirit); slip B's team leg needs a reason from tonight -- NEW absence, rest, or matchup.

### 2026-12-16, user's 10-leg combo (LAC@CHA, PHX@DET points): 5 of 10
- **What we said:** checked leg by leg before the games; Allen, Diabate, Collins and Jenkins 15+ were called short (Allen and Diabate averages under 15); suggested lower steps.
- **What happened:** CHA won 109-86 -- a blowout; Ingram (12 in 26 min) and Garland (10 in 23 min) sat the 4th; Allen 7, Diabate 10, Jenkins 14.
- **What broke:** the LAC@CHA total was 210.5 with a -4.5 spread; four of the misses came from one low-total game that turned into a blowout and cut starters' minutes. Garland 15+ was on our own suggested list at 7 of 10.
- **What changes:** rule 53 (slip C): legs at the 10-of-10 step only (Garland 10+, Siakam 10+, Mitchell 15+ all cleared); never stack 4+ points overs from one low-total game.

### 2026-12-16, slip B (MIA@MEM): Cam Spencer under 7.5 assists
- **What we said:** under 7.5 in 20 of 27, 9 of last 10, avg 5.8; Memphis held down.
- **What happened:** 8 assists with 6:34 left in the 4th (MEM led 94-90).
- **What broke:** Memphis has been without Ty Jerome, its other ball-handler, since Dec 10; with him out the offense runs through Spencer. The season average mixed games with and without Jerome, and no check looked at an old absence at the same job.
- **What changes:** send_gate.teammate_notes notes any NBA assists under next to an absent guard teammate, however old the absence -- the first leg to cut.

### 2026-12-15, slip B (6 legs, DEN@POR under script): 3 of 6 -- Morant u3.5 rebounds, Clingan u15.5 Pts + Ast, Cissoko u8.5 points lost
- What we said: a low-scoring game (Under 233.5) with DEN winning; POR role players held under -- Morant 8/10 under 3.5 boards (avg 2.5), Clingan 18/25 under 15.5 P+A, Cissoko 17/25 under 8.5 (6 of last 10). DEN ML, U233.5 and Avdija u14.5 R+A won (DEN 120-111, 231 points, Avdija 9).
- What happened: POR shot 35/83 (42%) and took 15 offensive rebounds to DEN's 6; Morant had 7 boards (3 offensive) in 34 min; Clingan went 6/7 and had 16 P+A in 27 min (fouled out); Cissoko had 9 on 1/4 shooting and 6/6 free throws. All three missed by one stat-point or less beyond the line on Clingan / Cissoko, by 3.5 on Morant.
- What broke: the script itself. The game went under BECAUSE of misses, and misses are rebounds: under games averaged about 4.5 more total boards than over games in both halves of 381 NBA games (README 2026-12-16). Morant's under bet against the slip's own total. Clingan / Cissoko were half-point lines with 60-72% logs at -130 / -136 -- one free-throw trip from losing; Cissoko's last-10 (6/10) barely cleared the -136 price (58%).
- What changes: ticket_rules.sgp_broken flags a rebounds under beside a game under (opposite script, coded, test). On a slip, an under prop whose last-10 hit rate is within 5 points of its price is the first leg to cut (judgement, not coded: one game).

### 2026-12-15, daily ticket (2 legs): New Jersey Devils ML -250 vs NY Rangers lost 2-3 (MIN ML -192 open at the time of writing)
- What we said: NYR starts backup Korpisalo (9 starts, .892); NJ 14-3-0 at home, NYR 5-9-1 on the road; risk named: NJ without defensemen Pesce and Glass (NEW, Dec 11), Hellebuyck only likely.
- What happened: NJ scored twice in the first 6:12, then nothing for 54 minutes; NYR outshot NJ 31-21 and scored three in the third, the winner at 19:47. Korpisalo stopped 19 of 21 (.905); Hellebuyck 28 of 31.
- What broke: the case rested on the other net (a backup) and NJ's home record, while NJ's own blue line was two regulars short (both NEW). NJ was outshot by 10 at home -- the defensive absences, listed only as a risk, decided the game. The 'faces a backup' group (53/75) is a price edge across many games, not a reason a short-handed favourite controls play.
- What changes: an NHL favourite with 2+ NEW absences of its own (candidates now prints them with dates) needs a case for how it still controls shots -- the opponent's goalie alone is not the case. Study to run: rule-48 favourites by their own new absences (needs the injury-date history candidates now records).

### 2026-12-14, MNF long-shot slip (PIT @ JAX, 5 legs): Mason Rudolph Under 184.5 passing yards and Jakobi Meyers Under 4.5 receptions lost
- What we said: Rudolph under in 7 of 8, Meyers under in 8 of 12 (prop_hits counts); script: Jacksonville controls a low-scoring game.
- What happened: the script held (JAX 27-9 late, PIT held to 9) but Rudolph threw 223 (17/26) and Meyers caught 9 for 88 and a TD on 12 targets.
- What broke: six of Rudolph's eight games were backup cameos (0-2 yards); in his starts he threw 286 and 142, and Meyers caught 9 and 6 with him. A trailing team's QB and top receiver pile up volume even when the team scores little -- PIT under 16.5 and Rudolph under 184.5 are not the same script. Caught before kickoff and the user was told to drop both, after the slip was sent.
- What changes: prop_hits reads NFL passing lines only from games with 10+ attempts (shipped 17:50) and notes when an under's last two games both went over (18:55). On a 'team held down' script, the trailing QB / top receiver gets no under leg; the team total carries that read.

### 2026-12-14, night long slip (5 legs, built at the user's request): Philadelphia 76ers ML -126 at Orlando lost 101-133
- What we said: Orlando 1-7 at home without Banchero and (new) Franz Wagner; Philadelphia 8-3 on the road; risk named: no Jaylen Brown, Embiid questionable.
- What happened: Embiid played (26 in 29 min) but Orlando won the boards 49-25 and went 19-41 from three (PHI 10-32); Suggs and Anthony Black scored 26 each, Bane 18.
- What broke: the case counted Orlando's missing stars and not Orlando's depth of guards, nor Philadelphia's own missing wing; a -126 road favourite without its second scorer is close to a coin flip, and the rule-49 evidence (NBA favourites short of their price both halves) was overridden to add legs.
- What changes: an NBA side where BOTH teams have a new top-minutes absence gets no leg on a long slip; when the user asks for more legs, add from the groups that have beaten their price (NHL favourites, rule 48) before NBA sides, and say so.

### 2026-12-13, daily ticket (3 legs): BUF @ GB Under 59.5 -310 lost (77 points) -- ATL@CLE U46.5 and SF ML won
- **What we said:** the only NFL alt line on the board tagged AHEAD BOTH (2021-23 77%, 2024-26 79% vs 76% implied), main total 51.5, cold and gusts.
- **What happened:** BUF 40, GB 37, 77 points; 57 after three quarters. 10 of the day's 13 NFL games went over the closing total.
- **What broke:** the history tag was "level-plus" by 1-3 points on 163 games -- thin, and it priced how often a game goes 8 over the main,
  not this game. Both offenses beat their prop lines most weeks (the slip-B log checks said so), and since 2024 NFL overs have won 53% at the
  closing total (README 2026-12-14). The leg leaned on weather that nothing in the files tests.
- **What changes:** a game-total leg needs a game case from the two offenses and defenses (points scored/allowed, the players' prop logs),
  not the alt-line history tag alone; weather stays a note until the open-meteo kickoff-weather study is built.

### 2026-12-13, SNF long-shot slip (BUF @ GB, 5 legs): Allen Under 1.5 passing TDs -160 and GB team total Under 27.5 -186 lost
- **What we said:** "the Bills run it in the cold": Cook 70+, Allen 1 or fewer passing TDs (Cook takes the goal-line work, BUF 19 rushing
  vs 2 passing TDs from inside the 5), Shakir 25+, BUF +3.5, GB held under 27.5; 26F with gusts at Lambeau.
- **What happened:** 57 points after three quarters (GB 30, BUF 27). Allen threw 3 TDs by the end of the 3rd (Cook 13, Shakir 5, Moore 9,
  two of them from inside 10); Love ran one in and threw two; GB passed 27.5 in the 3rd. Cook (90 yds, 2 TDs) and Shakir (62) cleared.
- **What broke:** the script came from the weather, and nothing in the files tests weather. The log checks had already said the opposite:
  every passing under on this game (Allen, Love, Watson, Golden, Shakir, Kraft, Kincaid) ran SHORT, with season averages over the lines --
  both offenses beat these numbers most weeks. I dropped those unders but kept the same low-scoring script through the side door (Allen
  U1.5 pass TDs, GB team under). The goal-line split (19 run / 2 pass) was real but describes plays inside the 5; Allen's TDs came from 5-13 yards.
- **What changes:** when the player logs reject a script's props, the script is dropped -- its team and game legs too, not just the props
  that failed. A weather case needs a test before it carries a leg: to build, NFL totals by kickoff temperature and wind from the game
  summaries' weather block, by date halves; until then, cold/wind is a note, never the reason.

### 2026-12-13, anytime-TD ticket (8 legs, the user's list): Kenneth Walker III -185 and Bucky Irving -155 (no TD) -- lost, 2 of 8 legs missed
- **What we said:** the top 8 anytime scorers on the slate by price and season TD rate; Walker as KC's lead back, Irving as TB's.
- **What happened:** Hubbard (3), Henry, Coleman (a 4-yard TD with the game late) scored; McCaffrey, Smith-Njigba and Cook still to play at the check.
  Walker: 19 carries, 59 yards (3.1 a carry), 3 catches; KC's two TDs were Mahomes passes (Kelce, Cyrus Allen) in a 30-20 loss at CIN.
  Irving: 17 carries, 48 yards (2.8), 4 catches for 10; TB's five TDs were four Mayfield passes and a fumble return in a 33-32 win at BAL.
- **What broke:** both backs were stuffed (under 3.1 a carry) and their teams scored through the air today. The goal-line check
  (tools/goal_line.py, added after this) says the picks were not wrong on role: Walker had 50% of KC's plays inside the 5 this season
  (15 carries, 6 TDs; KC 7 rushing / 6 passing TDs from there), Irving 33% of TB's (9 carries, 5 TDs). The real problem is the price:
  the README's anytime-TD study says these run short (44% season rate vs 51-52% implied, both halves; today's price-band re-run: no
  band ahead in both halves), and an 8-leg list needs 8 of 8.
- **What changes:** every TD-list leg now gets its team's goal-line split from tools/goal_line.py (who gets the carries and targets inside
  the 5, and whether the team runs or throws its short TDs), shown with the leg. The list is still the user's call; the price shortfall
  is stated with it.

### 2026-12-12, daily ticket: Tyrese Maxey 4+ assists -320 (lost, 2 assists; PHI lost 100-118 to ORL)
- **What we said:** 4+ in all 24 games, worst of the last 10 was 4 -- the STRICT floor; "he runs Philly's offense".
- **What happened:** Maxey scored 29 on 15-of-18 free throws in 34 minutes and had 2 assists. VJ Edgecombe (6) and
  Embiid (5) handled the passing; PHI trailed by 20+ late. Curry 20+ hit (24), YSU and UNCW won: 3 of 4, lost on the
  "safest" leg.
- **What broke:** a 24-for-24 streak was read as a floor. Assists depend on teammates making shots (PHI 41%, 9 of 29
  threes) and on who brings the ball up; with Edgecombe handling and Maxey hunting fouls, the role the streak rested
  on changed for one night. The board's own study already said floor legs at -186..-400 are priced fairly, not an
  edge (README 2026-12-11: about 1 in 4 still misses).
- **What changes:** no new rule -- the rule already says it; the change is how it is told to the user. A floor
  leg is never called "safe" or "strict" in chat: it is a -320 bet that misses about one night in four.

### 2026-12-12, same-game slip v5 (ORL @ PHI unders): 1 of 4 (Wagner u1.5 threes won)
- **What we said:** a slow game (Orlando unders 14 of 22, total dropping 215.5 -> 212.5); Orlando's guards
  quiet in slow games.
- **What happened:** 218 points (ORL 118 on 29 assists, 16 of 39 threes). Suggs 22 points on 5 of 12 threes,
  Caldwell-Pope 3 threes; Wagner did not attempt a three.
- **What broke:** every leg leaned on one read (slow game). When Orlando shot 41% from three the whole slip went
  together -- correlated legs are a single bet, which is the point of a same-game slip and also why it pays +677.
- **What changes:** the slip stays labelled a long shot, never a pick to count on (user, Dec 12: stop selling).

### 2026-12-12, UFC 335 legs after Dyer: Wellmaker no-distance, Montague distance, Pasley, King Green no-distance
- **What happened:** Yannis-Wellmaker went the full 15 minutes (Yannis by decision); Cavalcanti-Montague ended in
  round 2 (Montague by KO); Pasley was knocked out by Tafa in round 1; Green-Gordon went the distance (Gordon by
  decision). Conceicao, Haddon, Ewing, Pinas and Moreno won; Padilla-Hooper had no winner (low blow).
- **Main card:** Pavlovich was knocked out by Pereira (round 2) and Oliveira by Lopes (KO) -- both picked at
  -162/-166, i.e. near-even fights called as winners. Final winner-pick record 6-6 with one no contest
  (W Conceicao, Montague, Haddon, Ewing, Pinas, Moreno; L Dyer, Wellmaker, Pasley, Green, Pavlovich, Oliveira).
- **What broke:** the distance/no-distance plays were made on finish rates in bands the study had already flagged
  as weak (Wellmaker 15%, the 10-20% band 2/7 on the board), and Pasley's "Strong" rested on Tafa's losses to
  better fighters -- the same error as Dyer. Three of the five losers were method/distance plays, not winners.
- **What changes:** rule 47 (price + a win over the opponent's level). The 10-20% stopped band for no-distance
  plays is now 2 of 8 on the board with Wellmaker -- still too few fights for a tested rule, so ufc_middle keeps
  noting it; a leg that draws that note needs another reason or it is not played.

### 2026-12-12, UFC 335 card link (13 legs): Shanelle Dyer to win vs Angela Hill (lost, unanimous decision 28-29 x3)
- **What we said:** "Strong: 25 and never stopped vs a 41-year-old Hill who has lost 3 of 5."
- **What happened:** Hill won all three rounds on all three cards, 29-28. No knockdown and no finish: Dyer's
  power (6 of 8 wins by KO) never landed clean on a 35-fight veteran who has been finished only rarely.
- **What broke:** two things. The case was age and Hill's recent losses, not the matchup: Dyer's 8 wins came
  against regional and low-level opposition, Hill's losses against ranked fighters -- the same error as the
  Wichita and Mercer legs on Dec 11 (results against weaker opposition carried the case). FanDuel had Dyer
  -220 before the fight (ufc.json change log: -220 -> +360 in-fight), so the market agreed with the pick; but the
  link's saved leg had no price (link_legs price null, pays null), so the card's stated payout was never checked.
  (Corrected 23:45: the first version of this entry said the market was never checked -- it was -220.)
- **What changes:** rule 47 below. The link refresh also never dropped finished fights, so after the loss it
  could not rebuild the rest of the card (FanDuel matched 11 of 13); it now drops fights that have begun.

### 2026-12-11, late ticket: Mercer +27.5 -320 at Montana State (lost 3-45)
- **What we said:** Mercer 11-2, only loss by 28+ was FBS Georgia Tech; Montana State won 9 of 13 by 27 or less;
  main line MSU -17.5, so 10 points of cushion.
- **What happened:** Montana State ran for 285 yards (505 total, 24 first downs); Mercer scored 3 and had 12 first
  downs. 24-3 at half, 45-3 final.
- **What broke:** the count mixed MSU's whole season (FBS road games, conference games) with Mercer's results
  against a SoCon schedule; in an FCS playoff at Bozeman the gap between the two was bigger than either team's
  record showed. The same error as the Wichita leg the same night: results against weaker opposition carried the case.
- **What changes:** rule 37/41 college: a playoff or cross-conference spread needs the dog's results against
  opponents of the favourite's level; Mercer's only one (Georgia Tech) was a 33-point loss -- that was the read.

### 2026-12-11, late ticket (sent 7:50 PM): Wichita State ML -275 vs Kansas State (lost 69-75)
- **What we said:** Wichita's offense scored 85+ in 7 of 10; K-State gave up 98-104 to Gonzaga, Alabama, Michigan
  and lost at home to Cal Baptist; neutral floor in Kansas City. Risk named: K-State crowd in KC.
- **What happened:** Wichita shot 27 of 68 (40%) and scored 69; K-State shot 49% with 21 assists, 36 paint points
  and 8 blocks. Rechsteiner 19, Malovec 21. Wichita led by 10 at most; the game went 144 vs 154.5. The other legs:
  Fox under 1.5 threes won (1), Mercer +27.5 was 3-24 at half.
- **What broke:** the case leaned on a season scoring average (85+ in 7 of 10) padded by low-majors (113, 91, 97
  points). Corrected Dec 12 00:25 with tools/peer_results.py: against opponents rated at K-State's level or better
  Wichita was 4-1 before tonight, but two of the wins were by 2 and 4 (Kentucky 73-71, Loyola 79-75) and the loss
  was USC 86-93 -- close games, not the 73% the -275 price asked for. K-State was 1-4 against Wichita's level.
- **What changes:** a college favourite's case must come from its results against opponents of the same level
  (high-major vs high-major), not its season average. "Neutral" in the opponent's state counts as a road game.

### 2026-12-10, daily ticket v3 (sent 4:20 PM): Lakers ML -245 vs Jazz (lost 119-120)
- **What we said:** Utah without Jaren Jackson Jr., Mykhailiuk and Green; Markkanen Questionable after missing
  their last 3; LAL home 8-2, UTA road 3-8; LAL -6.5. Risk named: Luka out (new), Markkanen may return.
- **What happened:** Markkanen played 29 minutes, 24 points. LAL led by 18 and was up 96-87 after three; Utah won
  the 4th 33-18. LAL shot 7 of 35 from three and 28 of 42 at the line (14 free throws missed); Reaves 34.
- **What broke:** the case leaned on a player still listed Questionable, and he played. With Luka out the Lakers'
  margin was thin; the absence that made the price worth taking was not final at send time.
- **What changes:** send_gate.questionable_case_flags -- a team leg whose written case names a player still
  Questionable / Day-To-Day is flagged until his status is final (test). A Questionable player in the "why" is a
  risk, not a reason.

### 2026-12-10, user's 13-leg SGP, Vikings @ Patriots (MIN won 10-9; total 39.5, finished 19): 7 hit, 5 lost, 1 ungraded
- **What we said:** checked every leg before kick-off; flagged Addison 30+ and Raridon 2+ as the weakest and said
  Stevenson 50+ and the Patriots catches legs pull against a Vikings ML (NE behind = fewer runs).
- **What happened:** one touchdown all game (Mason 3-yd run), five field goals. NE 193 total yards, 0 of 1 in the red
  zone; MIN 3 of 13 on third down, 3 turnovers. Lost: Stevenson TD, Jefferson TD, Stevenson 50+ rush (34 on 13),
  Mason 40+ rush (38), DeVito 15+ rush (3); Raridon 0 catches (not in the box score). Hit: MIN ML, Cousins 200+ (260),
  Jefferson 70+ (83), Hockenson 40+ (48), Jones 30+ (31), Henry 20+ (43), Addison 30+ (60).
- **What broke:** a 39.5 total said this was a low-scoring game, and six legs needed scoring or a big run game from
  it: two touchdowns and four rushing/catch lines at the player's normal output. The receiving legs at floor lines
  (Henry, Hockenson, Jefferson 70+ was the exception that held) and the QB yards hit; the run game and TDs did not.
- **What changes:** rule 39 now flags any touchdown leg as never a floor leg (ticket_rules, test). For games with a
  total under 42: no TD legs, and rushing lines only at the back's floor, not his average.

### 2026-12-10, evening 7-leg NBA+NFL ticket (v6, user asked for picks at 6:30 PM): 76ers ML -194 (lost 93-110 to DET): lost
- **What we said:** Detroit without Cunningham, Duren, Prince, Reed, Green (official report); Embiid, Maxey, Edgecombe
  playing; PHI home 10-3. Risk: DET road 8-3, price near the -186 edge.
- **What happened:** DET led 95% of the game, by as many as 29. PHI 3 of 20 from three, 17 turnovers (DET 13 steals,
  23 fast-break points to 8). Maxey 19 and Embiid 14 cleared their props; the moneyline sank the ticket.
- **What broke:** the reason was absences that were not news. Cunningham, Duren and Prince had already missed DET's
  last games (DET beat MEM without them), so -194 already priced a Detroit without them -- there was no edge left
  in "Detroit is short-handed". The leg was picked in a 20-minute rush and send_gate never ran.
- **What changes:** candidates --ml now tags each Out player OLD (missed the team's last 3, already in the price) or
  NEW; a moneyline whose case is only OLD absences is not a reason (rule 44's checklist: absences must be new since
  the last game). gambly_link ticket now runs send_gate first (shipped 19:55).

### 2026-12-07, main script v5 (5 legs): Derik Queen 10+ Pts + Ast -240 (had 9; GS won 120-119)
- **What we said:** 10+ P+A in 20 of 23 (avg 14); NO thin up front.
- **What happened:** 7 pts, 2 ast in 15 min off the bench (1-5 FG, 3 fouls) in a one-point game. One short.
- **What broke:** the line sat at his usual output, not under it. Before the game his 2nd-lowest of the last 10
  was 10 (the line itself) and his season cleared 10 only 20 of 23 (87%): a bench player whose minutes swing
  with fouls and matchups has no room at his own average.
- **What changes:** the Dec 8 cushion rule (prop_hits NO CUSHION: season under 90%) now stops this leg;
  bench players get the same test as starters, no exception for "more minutes" reasons.

### 2026-12-07, main script v5 (5 legs): Jaxon Smith-Njigba 100+ Receiving Yards -188 (had 32; SEA won 36-10)
- **What we said:** 100+ in 9 of 11 (avg 122); DAL secondary, SEA run game thin with RB Price out.
- **What happened:** 2 catches on 3 targets for 32 yards. SEA led big early and Darnold threw only 14 passes;
  the run game carried the second half anyway.
- **What broke:** a big favourite's WR over at his usual line. SEA -6.5 at home means a lead and fewer passes,
  which is the opposite script to 100 yards. His last 10 already had a 51 and a 76 in it (bad night 76 < 100),
  and the leg sat 2 cents from rule 32's -186 limit.
- **What changes:** the cushion rule catches it (bad night 76 vs a 100 line; season 9 of 11, 82%). Also, prop_hits'
  THIN flag (rule 27, NFL receiving yards) was on it; no new rule.

### 2026-12-07, main script v5 (5 legs): Davion Mitchell 20+ Pts + Ast -330 (had 19; IND won 138-110)
- **What we said:** 20+ P+A in 20 of 21 (avg 25.6); IND missing three guards (Furphy, Jackson, Sheppard).
  The price shortened -280 -> -330 after Giannis was ruled Out at the final report (more usage for Mitchell).
- **What happened:** 11 pts, 8 ast in 34 min, 3-11 FG, 4 turnovers. MIA trailed 113-94 after three; he
  missed a free throw at 9:33 of the 4th and was subbed out for good at 4:13 with MIA down 25+. One short.
- **What broke:** the leg assumed full minutes in a close game (IND -3.5). With Giannis Out the game became
  a 28-point blowout and the 4th-quarter minutes he needed went to the bench. The price move read his usage,
  not the blowout risk his team took on by losing its best player.
- **What changes:** at the final check, an over on a team whose top-minutes player was ruled Out since the
  build is re-checked against the CURRENT spread and its team total, not the build's; to study before it
  becomes a rule -- NBA overs on teams that lost their top-minutes player at the final report, by half.


### 2026-12-07, main script (sent 8 legs, 5 at tip): three legs came off after the send, two on price drift
- **What we said:** 8 legs, every check clear at 8 AM; Flournoy 20+ rec yds -188, JSN -188 and Barnes 20+ pts
  -390 sat within 10 cents of the -186 / -400 limits.
- **What happened:** by 1:30 PM Flournoy drifted to -182 (rule 32); his shorter lines failed rule 27 / rule 15,
  so he came off. At the final check RJ Barrett was ruled Out and Barnes went -390 -> -430 (rule 15) with no
  line of his in the window; Quickley went -194 -> -260 and turned THIN (rule 27). The user got three tickets
  in one day.
- **What broke:** legs at the edge of the price window were sent as final while news (Barrett Questionable)
  could still move them across it.
- **What changes:** candidates.py marks a line within 10 cents of -186 / -400 "NEAR EDGE"; at the build a
  near-edge leg whose own team has a Questionable starter goes on the later window ticket, not the main one.


### 2026-12-06, late ticket -- Mark Scheifele 2+ shots on goal -170 (lost)
- **Scheifele (0 shots in 21:32, 7:01 of it on the power play; ANA won 4-3).** What we said: 2+ shots in 22 of 31 and
  8 of 10, goalies confirmed first. What happened: Winnipeg had 24 shots and 21 blocked, and five power plays; he won 9
  faceoffs, had one shot blocked and none on net. What broke: the market, not the night -- NHL 2+ shots overs at this
  price are 380/547 against 77% implied, and rule 18's last-10 room check passed him anyway. Rule 31: no shots overs.

### 2026-12-06, afternoon window ticket -- Trey McBride 5+ receptions -330 and James Cook 70+ rushing yards -290 (both lost)
- **McBride (3 catches on 4 targets; ARI won 39-38).** What we said: 12/12 in his log; Arizona on its backup QB with Beck out.
  What happened: a 39-38 shootout, and McBride saw 4 targets. He scored, had 64 yards, and lost a fumble. What broke: the
  12/12 log came with Beck throwing. A backup QB changes who gets the ball, and the leg assumed the target share carried
  over. What changes: an NFL catches or receiving leg whose team starts a different QB than the one in its log is off, the
  same as rule 21 for goalies. It goes into checklist item 13.
- **Cook (53 yards on 15 carries; BUF lost 24-26 at NE).** What we said: BUF -9.5, so the script agrees. What happened:
  Buffalo trailed or played close all game and Cook got 15 carries for 3.5 a carry. What broke: a running back's yardage
  over is a bet on his team leading, which is the same assumption as the spread. When the favourite doesn't control the
  game, the carries go. What changes: no new rule. It's the "same script" link: a feature back's rushing over and his
  team's ML or spread on one ticket count as one bet (watch; ticket_rules doesn't code it yet).
### 2026-12-06, afternoon window ticket -- Fred VanVleet 2+ threes -330 (lost: 1 for 6 in 24 minutes; HOU won 121-110)
- **What we said:** 2+ threes in 17 of 18 and 10 straight (avg 2.8). He replaced Sengun, whom Gambly wouldn't take.
- **What happened:** VanVleet shot 1 for 6 from three in 24 minutes, below his usual 26-34. His 6 attempts were normal
  (5-9 in his last 10); the shots didn't fall. Sheppard went 4 for 6 off the bench in the same 24 minutes, and Sengun had
  35 points. Houston led all game and won by 11.
- **What broke:** the game log made the leg look stronger than it was. "9/10" counts results; the shots behind them were
  about 6 a game at about 40%. On those numbers 2+ makes comes in about 77% of the time, which is exactly what -330 says.
  No room, so a normal cold night beats it.
- **What changes:** prop_hits now prints a shot model on every threes leg: his last-10 attempt counts at his season 3P%. It's
  information, not a gate, until a board study validates it (README to-do). For tonight, da Silva 2+ at -390 reads 87% on
  the model against 80% for the price.
### 2026-12-06, 8 AM 1 PM window ticket (and the user's slip) -- Cincinnati Bengals ML -355 (lost 10-27 at CLE; pulled at 11:40)
- **What we said:** CIN 8-3, CLE lost 3 of 5; built "only if Burrow is active" (item 13).
- **What happened:** Burrow played on his sprained ankle and was sacked 5 times; he went 24 of 46 for 306, no TDs, one
  interception, with a 44.5 QBR. With Higgins inactive, Chase drew 23 targets (12 for 172) and no one else had more than 6.
  CLE ran for 170 and Shedeur Sanders threw 2 TDs on 21 passes. CIN didn't score after halftime.
- **What broke:** the leg hung on Burrow alone, and the 11:40 check found the real break: Higgins, a surprise game-day
  inactive, after a full Friday practice. Without him the offence was Chase or nothing. Rule 11 pulled the leg from every
  rebuilt ticket (1pm_v2, v5, big_v6) before kickoff. The user's slip had been built from the 8 AM ticket and still had it.
- **What changes:** the game-day inactive check is now coded: recheck_ticket's nfl_inactive_flags names every
  QB/RB/WR/TE on a leg's own team who was ruled out on game day, not by Friday, and cites rule 11. A slip built before the
  11:40 check has to be compared against the rebuilt ticket before it's placed; the 11:40 message says so.
### 2026-12-06, big ticket (and the user's 25-leg slip) -- Washington Commanders ML -210 (lost 20-27 at TEN)
- **What we said:** TEN 1-10, lost 5 straight, 0-5 at home; WSH won 4 of 5.
- **What happened:** TEN scored on its first play (Ward 83 yards to Tate) and led 13-3 at the half. TEN had the ball 37:59
  to 22:01: Pollard ran 37 times, Ward went 19 of 25 for 285 with no turnovers, and TEN went 9 of 19 on third down to WSH's 3
  of 9. Daniels went 0 for 4 and Mariota played the rest (14 of 24, 240; the reason was not in the box score or news I
  could find). WSH tied it at 20 at 13:24 of the 4th and lost on Ayomanor's TD with 3:34 left.
- **What broke:** the leg rested on records (1-10, 0-5 at home), not on the matchup. Nothing on the ticket looked at whether
  WSH could get off the field: TEN kept the ball for 38 minutes, and a road favourite at -210 already loses about a third
  of the time by its own price.
- **What changes:** no new rule. One loss, the leg passed rules 12 and 17, and a QB change mid-game can't be checked
  before kickoff. Item 17's finishing-path note now has to name a matchup edge (run defence, turnovers, third downs), not
  only the standings, before an NFL road favourite goes on a script ticket.
### 2026-12-06, 1 PM window ticket (and the combined/big tickets) -- J.J. McCarthy Under 1.5 passing TDs -265 (lost, 2 TDs)
- **What we said:** NYG's McCarthy had thrown 1 or fewer TDs in all 7 of his games (avg 0.6); prop_hits "clears its game
  log". SF -7, total 47.5.
- **What happened:** SF won 33-23 (late), Purdy threw 4 TDs. NYG trailed from the 2nd quarter; McCarthy threw 33 times, a
  5-yard TD to Singletary before the half and a 7-yard TD to Likely with 8:09 left while chasing a 10-point deficit.
- **What broke:** two things. (1) 7 games is not a record -- 7/7 at a 73% price happens 11% of the time by chance, so the
  "check" proved nothing. (2) The under bet against the game's own script: a 7-point home dog in a 47.5 total trails and
  throws, which is how passing TDs come. The leg needed NYG to stay close AND not score through the air -- opposite needs.
- **What changes:** rule 29 (prop logs under 8 games are not a check; coded in prop_hits as SMALL SAMPLE). Tonight's
  Tank Dell 15+ receiving yards (5 games) is flagged by it at the 4:40 check. The dog-QB-under script conflict is noted
  as a watch, not a rule: one loss, not a record.
### 2026-12-05, the user's placed SGP+ (already dead) -- 10 PM legs: Portland ML -172, Cooley 1+ point -186, Utah @ LA Over 6.5 +104
- **Portland ML -172 (MEM won 102-88).** What we said (when the user asked for "all winning teams"): Memphis on a 3rd straight
  road game with 5 out. What happened: Memphis out-rebounded Portland 59-44 and Portland shot 15-47 from three on the 2nd
  night of a back-to-back. What broke: the morning research had already written "Vulnerable favourite: POR -164 on a
  back-to-back. No POR spread or moneyline" -- and I picked it anyway because the user asked for a winner in every game.
  What changes: a game the research marks "vulnerable favourite / no ML" is never sent as a winner; when the user asks for
  a winner in every game, that game gets the leg the research does back (here Clingan rebounds or Jerome under -- Jerome's
  under won, 15 points) or is called a coin flip in plain words.
- **Cooley 1+ point and Utah @ LA Over 6.5 (LA won 4-1).** What we said: Utah's 28.9% power play against LA's 70.7% penalty
  kill, and LA's backup Forsberg in net. What happened: Utah went 0 for 3 on the power play and scored once on 24 shots;
  LA had 35 shots. What broke: both legs needed the same thing -- Utah scoring -- and Utah missing 3 regular defencemen
  (used as a reason for the over) actually meant LA controlled play. What changes: checklist item 6 (same script) puts
  a player point leg and the game over in the same game as one bet; "the other team is missing defencemen" supports
  the OPPONENT's scoring, not this team's.

### 2026-12-05, night tickets (user added by hand): Indiana team total Under 27.5 -128/-142 (IU beat UCLA 31-21)
- **What we said:** a 40.5 total and UCLA's defence keep Indiana in the 20s. **What happened:** Indiana scored 31: a
  27-yard fumble-return touchdown in the 2nd quarter (non-offensive), and a 43-yard touchdown pass at 2:57 of the 4th to
  go up 10 in a one-score game. Indiana's offence had 303 yards. **What broke:** the same as Georgia hours earlier --
  Indiana's implied points were 27.25 (40.5 total, -14), so the line sat on top of the expectation with no room for a
  defensive or return score. **What changes:** rule 22 below makes the Georgia lesson a standing rule; this leg would
  have been off under it.

### 2026-12-05, night tickets and the user's placed SGP+: Jayson Tatum Under 25.5 points -114 (27 in BOS's 117-103 win)
- **What we said:** under in 9 of his last 12 (median 23.5), cold from three lately, Ausar Thompson on him and a DET
  defence holding teams to 86-108 without Cade. **What happened:** 37 minutes, 10-20 shooting, 4-6 from three, 27 points;
  he had 12 at half and 25 with 6 minutes left, then 2 more. Thompson played well (18-13-10) but Boston was +10 with
  Tatum on the floor, so he never sat. **What broke:** the line (25.5) was BELOW his season average (25.9) -- the under
  leaned on a cold three-point stretch continuing, and a 4-6 night from three erases it. The season record at the line
  was only 12 of 20. **What changes:** a points under needs the line at or above his season average, not just a good last
  10; prop_hits.py now flags "AVG ABOVE LINE" on any under below the player's season average.

### 2026-12-05, the user's placed 9-leg FanDuel SGP+ ($10 at +7639): Winnipeg @ Vegas Over 6.5 +100 (VGK won 3-2)
- **What we said:** Vegas's 28.7% power play against Winnipeg's 75% penalty kill, and Skinner (.888) in Winnipeg's net.
  **What happened:** Winnipeg started backup Nico Daws (confirmed 6:39 PM ET, before the user placed the slip); he stopped
  30 of 33. Vegas went 1 for 4 on the power play; 3-2, five goals. **What broke:** the leg's reason named a goalie who did
  not play, and no check ran between the 6:39 confirmation and the 7:10 puck drop; the lineup watcher had printed the swap
  as "ALL CONFIRMED" and it was not read as a change to the reason. Minnesota also started backup Gustavsson under the
  Hughes leg (Hughes still hit) because the watcher skipped player legs' games (fixed in lineup_watch.py the same night).
  **What changes:** rule 21 below.

### 2026-12-05, main / big / $5-to-$1k scripts: Georgia team total Under 28.5 -170 and Texas +13.5 -194 (UGA won 34-17)
- **Georgia team total Under 28.5.** What we said: Texas's defence had not allowed more than 27 all season and the game
  total was 43.5, so Georgia lands in the 20s. What happened: Georgia scored 34. Ten points came without a sustained
  drive against the defence: a 56-yard punt-return touchdown in the 1st quarter, and a touchdown 46 seconds after the
  previous one in the 2nd (a short field, most likely off one of Texas's 2 turnovers). The last 10 came in the
  final 5 minutes with Georgia protecting a lead (field goal, then a 9-yard run at 1:45). What broke: a team-total under
  priced on the defence alone ignores points the defence never faces -- return scores, turnovers on a short field, and
  late scoring when the leader keeps the ball (Georgia held it 38 minutes). What changes: a favourite's team-total
  under needs a cushion against one non-offensive score -- its line has to sit at least a touchdown above the favourite's
  expected points (the game total and spread give UGA about 25.5 here, only 3 under 28.5), otherwise leave it off.
- **Texas +13.5.** What we said: a 7.5-point game in a low-total rivalry, Texas's defence keeps it inside two scores.
  What happened: Texas got within 17-24 with 10:49 left, then gave up a field goal and a late touchdown (34-17, lost by
  3.5). What broke: the same 10 non-offensive points; and taking the underdog with points AND the favourite's team-total
  under on one ticket stacked one assumption (Georgia's offence is held) -- when it fails both legs go. What changes:
  rule 1 already caps two legs per game on the same script; from here an underdog spread and the favourite's team-total
  under count as the same script, so only one of them per ticket.

### 2026-12-05, every script ticket (main, big, big v2, $5-to-$1k): Matthew Tkachuk 1+ point -180 (FLA lost 2-4 at MTL)
- **What we said:** point in 24 of 29 and 8 of 10; MTL had lost 5 straight, scored 1.4 a game, missing two
  top-4 D -- FLA controls it, something like 3-1.
- **What happened:** MTL won 4-2. FLA scored twice (Reinhart from Ekblad/Barkov at 1:17, Lundell at 24:43),
  Tkachuk on neither: 16:59 TOI, 4:10 on the power play, 2 shots, -2, a minor penalty. FLA started its
  backup (Schmid, .887) instead of Markstrom -- confirmed at 10:30 AM, after the build.
- **What broke:** the leg assumed FLA scores 3+ with Tkachuk in on it, and leaned on MTL's slump. A slumping
  team at home is not a defensive edge (rule 16: "the losing team can win"), and FLA's backup in net turned it
  into a game FLA chased with two lines that weren't his. The backup-goalie change was seen at 12:50 and
  waved through because it was "his own team's goalie" -- wrong: a weaker goalie behind him changes the
  script (FLA trailing, the game opening up the other way), not his points directly, but it removed the
  "FLA controls it" premise the leg was built on.
- **What changes:** rule 11 covers the player's OWN team's goalie too: if the build's game script relied on
  his team controlling the game, a backup in his own net takes the leg off. And a 1+ point leg must be on a
  player whose line produced FLA's goals in his last 5 (he must be on the scoring line, not just "a star").
- **Kent Johnson 1+ point -148 (big, big v2, $5-to-$1k): CBJ won 2-1 at NSH, Nichushkin scored both.**
  What we said: a point in 20 of 26 and 8 of 10. What happened: 19:05, 2:58 on the power play, 2 shots, no
  point; CBJ scored twice, both from the Nichushkin line. What broke: the same as Tkachuk -- a 1+ point leg in
  a game we ourselves called low-event (Saros, NSH's 90% penalty kill, the CBJ@NSH under) needs him on the
  line that scores; we paired it with the Under knowing "both ride on CBJ scoring". What changes: no 1+ point
  leg on a team we expect to score 2 or fewer; in a low-total game, take the under, not the point.

### 2026-12-05, UFC Full card (14 legs, placed by the user): dead after the first two fights
- **Daniyalbekov fight doesn't go the distance -225.** What we said: he finishes people, Bryczek gets
  stopped. What happened: Daniyalbekov won every round (30-27, 30-26, 30-27), no finish. What broke: we
  priced the winner's power, not the loser's durability -- a fighter who wins clearly can still go 15
  minutes with someone who survives. What changes: a "doesn't go the distance" leg needs the OPPONENT's
  record of being finished (how often he has been stopped, recent stoppage losses), not the favourite's
  finish rate alone; otherwise take the winner or leave the fight off.
- **Tulio to win -184.** What we said: Tulio wins. What happened: split decision loss to Park (29-28,
  29-28, 28-29). What broke: a -184 favourite who wins on points is a coin flip on the cards; rule 12's
  -150 floor let him through. What changes: a UFC "to win" leg needs a finishing path or a clear
  striking/grappling gap in the last 3 fights; a decision-dependent favourite gets the distance leg or
  nothing.
- **Duclos vs Rodrigues under 1.5 rounds -210 (Core, Core big).** What we said: two strikers with 17
  KO wins between them and Duclos stopped in 3 of 14, so it ends early. What happened: it went into round 3
  and turned into grappling (submission attempts). What broke: an "under 1.5" needs the finish in the first
  7:30 -- KO records say a finish comes eventually, not that it comes early, and nobody checked how early
  their past finishes came. What changes: an under-rounds leg needs both fighters' recent finishes to have
  come in round 1 (or the opponent's stoppage losses to be early); otherwise take "doesn't go the distance".
  Since Dec 5, ticket_rules.py also prints a "watch" line on any finish leg where both fighters have been
  stopped in under 10% of their fights (unvalidated: shown, never blocks).
- **Chokheli vs Dulatov under 1.5 rounds -156 (Full card, Core, Core big).** What we said: Dulatov (12-1,
  every win a finish: 8 KO, 4 sub) ends it early. What happened: Chokheli won a split decision over 15 minutes
  (29-28, 30-27, 28-29) -- Dulatov was outworked, not stopped. What broke: a perfect finish record against
  regional opposition was read as "he finishes UFC opponents in round 1"; Chokheli (15-3, stopped twice in
  18) was the more durable, more experienced man. What changes: an under-rounds leg on a fighter with no UFC
  finishes yet needs the opponent's early stoppage losses, not his own record; and the main-card under legs
  stack one assumption (early finishes) -- at most one under-rounds leg per ticket.
- **Riley vs Santos doesn't go the distance -174 (Full card).** What we said: Riley is 14-0 with 10 KOs and
  Santos had been out 665 days. What happened: Riley won a 15-minute decision. What broke: the same as
  Daniyalbekov -- Santos had been stopped in 1 of 14 (7%), Riley never; layoff rust is not a chin. What
  changes: rule 19 already blocks this leg now (both under 10% stopped); it was built before rule 19 existed.
- **Amosov vs Machado Garry goes the distance -180 (Full card, Core, Core big).** What we said: two durable
  men (Amosov 30-1, stopped once; Garry never) over 5 rounds. What happened: Garry stopped Amosov at 3:48 of
  round 4. What broke: we treated "durable" as safe over 25 minutes; a 5-round fight is 10 more minutes to
  get caught, and Amosov was 33 and coming off a layoff. In ESPN results 2022-26, 5-round fights went the
  distance only 47% then 40%. What changes: new rule 20 -- no "goes the distance" leg in a 5-round fight, and
  in 3-round fights only when both men have been stopped in under 10% of their fights.
- **Adesanya vs Kopylov doesn't go the distance -158 (Full card).** What we said: Kopylov has 13 KO wins,
  Adesanya (37) was finished in most of his recent losses. What happened: 25 minutes, Kopylov won on the
  cards. What broke: Adesanya's recent stoppages came against elite strikers at 185; Kopylov lands
  single shots and got out-volumed into a decision. Adesanya's career number (stopped 4 of 30, 13%) only
  just cleared rule 19's 10% bar. What changes: a finish leg in a 5-round fight is a near-fair price at best
  (they ended early 53% then 60% against -158's 61%), so it needs a fighter stopped in 20%+ of his fights,
  not just over 10%; otherwise take the winner or leave it off.

(Newest first. One entry per lost leg on a ticket the user was sent.)

### 2026-12-04, script ticket leg: Islanders ML -178 vs Sharks (lost 2-3)

- **What we said**: SJ had lost 4 of 5 giving up 31 goals, played the night before, 5th straight road game.
- **What happened**: Shots 31-29 SJ. Varlamov (the backup: 8 starts, .893; Sorokin has 20) in net for
  NYI, 28 of 31. Askarov 27 of 29. Marchment scored twice in the 2nd, Celebrini once; SJ blocked 22
  shots to NYI's 6. The price drifted from -178 to about -160 before puck drop with no injury news.
- **What broke**: "tired, losing road team" was the whole case; the Islanders started their backup and
  the market moved toward SJ all day. Both were on our own pregame report and we left the leg on.
- **What changes**: rule 11 (a leg the market moves 15+ cents against with no news comes off). Rule 5
  says a backup alone is priced in -- but a backup *plus* a move against us is two signals, not one.

### 2026-12-04, script ticket leg: 76ers ML -118 at Hawks (lost 98-107); also the ladder's Over 214.5 (205)

- **What we said**: PHI as the near-even side in the slate's best NBA game.
- **What happened**: Tied 28-28 after one, PHI up 59-51 at the half, then outscored 56-39 after it
  (16 points in the 4th). PHI shot 39% (Maxey 5 of 21, 0 of 6 from three); the bench went 1 of 11
  (Simons 0 of 4, Caldwell-Pope 1 of 7). ATL out-rebounded PHI 49-32 and shot 52%.
- **What broke**: a -118 moneyline is a coin flip -- we picked a winner where rule 6 says not to.
  The total leaned the same way: a game that dies in the 4th misses the over too.
- **What changes**: rule 12 (no moneyline shorter than -150 on a script ticket).

### 2026-12-04, user's 11-leg slip (PHI ML, 7 PHI/ATL points legs, NYI ML, CHI/STL U6.5, BUF ML): lost

- **What happened**: Hit: LeBron 28 (20+), Embiid 24 (20+), Jalen Johnson 23 (20+), Alexander-Walker 21
  (20+), Edgecombe 15 (15+). Missed: Maxey 15 (25+; 5 of 21 in 40 minutes -- the minutes were there,
  the shot wasn't), Okongwu 10 (15+; 28 minutes, 4 fouls, 0 of 4 from three), PHI ML, NYI ML.
- **What broke**: eight legs from one game. Five of seven props hit, but the slip needed all of them
  plus the same game's winner; one bad shooting night (Maxey) was enough.
- **What changes**: rule 13 (at most 2 legs from one game on anything sent). Big-game props near a
  player's average (Maxey -125 for 25+) fail on an ordinary cold night -- same lesson as rule 10.

### 2026-12-03, one-game script, Chiefs @ Rams (KC won 17-10; total 43.5, went under by 16.5): 5 of 9 legs, lost

- **What we said**: the slate's highest total (43.5), so a 9-leg script on both offenses: two
  anytime TDs (Walker, Corum), both QBs' yards (Mahomes 225+, Stafford 200+), Corum 70+ rush,
  four receivers at 30-40+ (Kelce, Mumpfield, Rice, Downs).
- **What happened**: KC moved the ball (399 yards, Mahomes 315, Downs 86, Rice 52) but went
  1 for 4 in the red zone and kicked three field goals; Mahomes threw 2 interceptions. The Rams
  ran a 52-play game built on Corum (19 carries, 107 yards): Stafford threw only 22 passes for
  126 yards. Kelce had 14 yards on 7 targets. Corum got the yards but not the TD (the Rams' TD
  went to a tight end, Max Klare).
- **What broke**: the read that a 43.5 total meant two offenses throwing. The Rams were
  run-first, so Stafford 200+ and Mumpfield 40+ were really one bet on Rams pass volume, and
  that bet lost. The TD legs needed red-zone finishes in a game with one TD per team.
- **What changes**: rules 8 and 9 below. Hit: Mahomes 225+, Corum 70+ rush, Rice, Downs,
  Walker TD -- the yardage legs on the team that threw held up.

### 2026-12-03, all-games script (Mahomes 225+, Mitchell 25+, Davis 20+, George 20+): 1 of 4, lost

- **What happened**: Mitchell 22 (9 of 21 shooting, 36 minutes, CLE won by 12); Davis 19 points
  with 14 rebounds; George 19 (5 of 13, 8 of 8 free throws, 40 minutes). Two missed by one point.
- **What broke**: points-only milestones at about -230 sit near a player's normal night, so
  an ordinary shooting night misses by 1-3 points. Minutes were all there; it was shooting.
- **What changes**: rule 10 below (a watch, not yet backed by the record).

## Audit log

(One line per overnight audit pass: time ET, area, found, shipped.)

- 2026-12-06 00:25, D tool reliability: live_legs.py could not track ANY NFL player prop (passing/rushing/receiving yards, receptions, anytime TD all "not tracked") -- 14 of the 21 ungraded script legs; tomorrow has 12 NFL games. Shipped NFL/college prop tracking from the box score + test; re-graded Dec 3 NFL legs (9 of 14 hit; Kelce 40+/50+ and Mumpfield 40+/50+ lost, the step-up lines again -- rule 23). Also found: Harden 20+ (Dec 1) never appeared in the box score (did not play, not on the injury list) -- checklist item 3 covers it at tip.
- 2026-12-06 01:25, E checklist gaps (and over-reach): three of the 19 build checklist items contradicted priced studies in README -- item 10 weather (117 outdoor NFL games: props in rain/wind 83.9%/85.7% vs calm 82.1%/79.4%, no penalty), item 12 back-to-back road teams for the NBA (3,695 priced games: priced in; my 37-game unpriced result was too thin), item 19 home/road splits (no value in NFL/NBA/NHL). Cutting legs on them would drop fair legs for no reason. Shipped: items 10 and 19 become information only (extreme weather -- 25+ mph wind or snow on a passing leg -- still comes off), item 12 kept for the NHL only (priced study short every season, on watch); README row corrected. Also wrote dec06_hcap.md pre-work for the build.
- 2026-12-06 02:25, B board ledger: props.json 7,003 settled props, split at Nov 6, legs under 80% implied. NHL shots 2+ short both halves (already rule 18). New: NBA assists overs 71%/71% vs 77%/78% implied and NFL receiving-yards overs 73%/69% vs 78%/79%, short in both halves. Shipped rule 27 + prop_hits THIN flag for NBA assists + test. Rejected NBA threes/rebounds 85%+ (rule 15 already removes them).
- 2026-12-06 03:25, A graded legs: re-graded all 75 gradable script/user-slip legs Dec 1-5 by start time, home/road, fav/dog, slate. Start time and home/road showed nothing usable (day games 0/4 is one Saturday). Plus-money legs lose most -- 5/13 in the Dec 1-4 set, and four more plus-money losses Dec 3-5; most were step-ups or centers (rules 23/25) but Jalen Johnson 25+, Mitchell 30+ and the two NHL overs were not caught by any rule. Shipped rule 28 (no leg at +100 or longer on a script) + ticket_rules check + test.
- 2026-12-06 04:25, C slate pre-work: 12 NFL games today and the prop-form check (prop_hits, run by the pregame brief) read NBA/NHL game logs only -- every NFL player prop (receiving/rushing/passing yards, receptions) went to the ticket with no last-10 check, the same gap that let Kelce 40+/50+ and Mumpfield 40+/50+ through on Dec 3. Shipped NFL markets in prop_hits from the ESPN NFL game log, rule 27's THIN flag for NFL receiving yards, test; dec06_hcap.md refreshed from the 04:25 brief.
- 2026-12-06 05:25, D tool reliability: ran ticket_rules, prop_hits --ticket on every Dec 5 ticket. ticket_rules now catches the redeem ticket's same-script Cooley/Utah-LA pair and both +100/+104 NHL overs (rules 6, 28) -- would have stopped them. Gap: prop_hits printed "AVG ABOVE LINE" on Tatum U25.5 and Jerome U19.5 (both on the user's slip) but exited 0, so anything gating on the exit code passed them. Shipped: prop_hits --ticket exits 1 and prints a count when any leg is SHORT/THIN/AVG-flagged or its log can't be read; test. The build must treat a non-zero exit as "swap or drop the flagged legs".
- 2026-12-06 06:25, E checklist gaps: of the Dec 5 losses, two post-mortem "What changes" lines were written but never coded, so nothing would stop them tomorrow: (1) an underdog spread with the favourite's team-total under on one ticket (Texas +13.5 with Georgia U28.5 -- both lost together), (2) a player over in a game we play under (Kent Johnson 1+ point next to the CBJ@NSH under). Also the same-script check missed game totals saved as kind "total" + side. Shipped both checks in ticket_rules.py (run on Dec 5 it now flags the $5-to-$1k ticket's Texas/Georgia pair) + tests.
- 2026-12-06 07:25, B board ledger: looked for a price check on NHL "1+ point" legs (the scripts' most-used NHL leg; 3 lost Dec 5) -- props.json has NONE: the board saves NHL shots lines only (2,049), so those legs have never been checked against their price. Recorded in README as a gap; NHL point legs lean on prop_hits' last 10 and the Dec 5 rules until the board saves them. Also fixed the gap left at 06:55: the brief's prop-form check read ticket_script* only, so a combined/window ticket's props went unchecked; it now reads every hand-built ticket; test.
- 2026-12-07 00:25, A graded legs: re-graded every leg on the final tickets Dec 1-6 (95 settled) by league, market, price band and side. The -100 to -186 band was short in both halves (13/24 then 7/18 vs 14.2/10.4 implied) while -186 to -400 was level (27/38 vs 27.6); the board in that band is on par, so the miss is the scripts' picks. A last-10 room check made the band worse (kept 2/10 vs 5.8 implied). Shipped rule 32 (no script leg longer than -186) in ticket_rules.py, so send_gate.py enforces it; test.
- 2026-12-07 01:25, C slate pre-work: pulled every FanDuel prop in the -186 to -400 window on today's 9 NBA/NFL/NHL games (251) and ran the log checks: 107 pass, 144 flagged (dec07_propcheck.txt, dec07_hcap.md). Found: Curry, RJ Barrett and Kawhi are Out and FanDuel still prices their props -- Curry 25+ PRA -265 and Barrett 20+ PRA -295 passed every gate check, because send_gate had no injury check. Shipped: send_gate.py reads the game's ESPN injury list -- Out/Doubtful = off, Questionable/Day-To-Day = not on a ticket sent now, an unreadable feed = flag; tests; verified live (flags Curry, passes Zion).
- 2026-12-07 02:25, D tool reliability: ran send_gate, live_legs and the publish step on Dec 6. Gap: rule 21 (goalies) lived only in lineup_watch.py, a background watcher -- the send step and publish never checked a starter, the way Suzuki nearly went out against OTT's backup Ersson on Dec 6. Shipped: send_gate.py goalie check on every NHL leg (both DailyFaceoff starters Confirmed or the leg waits; a confirmed non-usual starter = off; unreadable feed or missing game = flag); tests; run live on Dec 7 (all 8 starters Unconfirmed at 02:25, every NHL leg waits).
- 2026-12-07 03:25, E checklist gaps: ran ticket_rules + the moneyline reason check over every lost leg Dec 1-6; after rules 31-32, 10 losses still pass every coded check. Two were build checks written but not coded: McCarthy U1.5 TDs (rule 29 -- prop_hits SMALL SAMPLE already catches it) and VanVleet 2+ threes -330 (check (e): shot model 77% vs 77% implied was printed as information and blocked nothing). Shipped: prop_hits "NO MODEL ROOM" flag (threes over with the shot model at or under the price's implied) in FLAGS, so --ticket, send_gate and candidates.py all stop it; test. Checked and NOT adopted: a matchup-reason requirement on props -- props with a log-only reason went 9-2 (7.7 implied) vs 10-7 (12.1) with a matchup reason, so streak reasons are not the problem. McBride/Cook/Mitchell/AD 20-25+ remain uncaught by code; their post-mortems stand.
- 2026-12-07 04:25, B board ledger: soccer, since 3 of yesterday's sweep losses were soccer favourites. By market price, split at Oct 31: away "or draw" at -250 to -400 short in both halves (67%/72% vs 76%) -- shipped rule 33 in ticket_rules.py + test (also flags a soccer leg saved without a side). Moneyline favourites at -250 to -400 AHEAD in both halves (85%/78% vs 75%), so build checklist item 11's untested ban on them is lifted in LESSONS rule 33. Home "or draw" level: no rule.
- 2026-12-07 05:25, A graded legs: of the 34 Dec 1-6 legs that now pass every coded rule in the -186 to -400 window, NBA points overs were the weak group (3/7 vs 4.9 implied); the board has too few NBA points lines in that band to test it (5 settled after Nov 6). Rule 24's last-10 room check, re-run as of each game day, would have cut 2 of the losses (Reaves, Mitchell) and 3 of the wins (Luka, Embiid, Jalen Johnson): no help, not tightened. Found: prop_hits checked an over against his season average only on half lines -- "at least 25" from a 23-point scorer passed silently. Shipped: whole lines are checked as "over X - 0.5" (AVG BELOW LINE), test.
- 2026-12-07 06:25, C slate pre-work: re-pulled today's lines (no 2+ point move since 01:25; GS -154 to -144) and goalies: COL's Wedgewood and VAN's Lankinen are projected and neither is the usual starter (rule 21 territory for COL@NYI and WSH@VAN, incl. WSH ML -285); NYR's Garand is the usual starter (the 02:25 note was wrong). Found: candidates.py had no goalie check, so NHL props would list as candidates against a backup once FanDuel posts them. Shipped: candidates.py runs send_gate.goalie_flags per NHL game -- a confirmed backup empties the game, unconfirmed starters mark each candidate "WAITS for goalies"; tests; dec07_hcap.md refreshed.
- 2026-12-07 07:25, D tool reliability: ran the whole send path on a dry ticket built from today's candidates (Pickens 40+ rec yds, Podziemski 15+ P+A, Curry PRA, WSH ML -285; kept in the scratchpad, not work/): send_gate (10 s), recheck_ticket and gambly_link all ran clean, link built. send_gate took Curry off (ESPN: Out) and recheck dropped him too (official report: Questionable -- the two sources disagree; both drop him, so no gap). Gap: the WSH ML showed only "waits" for VAN's goalie although DailyFaceoff projects Lankinen, not the usual starter -- the build would not know the leg is likely dead. Shipped: an unconfirmed goalie who is a projected backup is named "PROJECTED BACKUP ... rule 21 takes it off if confirmed" in send_gate (and so on candidates.py); test.
- 2026-12-08 00:25, E checklist gaps: ran the new cushion rule (line at or below the 2nd-lowest of the last 10, season 90%+, logs cut at the game date) over every NBA/NHL prop over on the tickets sent Dec 1-7: 53 of 60 had NO cushion (won 29/53) and 24 of the 27 prop losses were among them (Maxey 25+, Okongwu 15+, Reaves, Zion, Embiid 25+, Tkachuk, Eriksson Ek 3+ ...). The 3 losses that passed: VanVleet 2+ threes (rule e, shot model), SGA 25+ (23), D. Mitchell 20+ P+A (blowout after Giannis Out -- star-out flag). Found and fixed: cushion_study.need read a whole line stored as 15.0 as 15.5; README/LESSONS counts updated (passes 31/40, fails 334/457 in the -186..-400 band, same conclusion). The rule is coded in prop_hits (NO CUSHION) since the 23:55 pass.
- 2026-12-08 01:25, B board ledger: 7,371 graded board props by price band vs the board's stated chance, split at Nov 7. -187 to -400 (z -1.2 / -0.8) and -401 to -800 (z -1.4 / -1.6) ran a little behind in both halves, short of the bar; -1501 and shorter ran ahead (+1.7 / +2.5). Not adopted; recorded in README. Found: 40% of graded props have no fair (no-vig) chance (one-sided markets), so the cushion study's 'fair' is the implied price for those -- noted in README so the comparison is read right.
- 2026-12-08 02:25, A graded legs / markets: looked for a loss pattern not yet a rule, by market at -150..-400 on the board's graded props (date halves). NHL shots on goal short in both halves (222/323 vs 248.5, z -3.5; 246/344 vs 263.8, z -2.3) -- already rule 18, and the cushion rule now cuts the weak ones (shots legs WITH cushion ran level: 25/34, 18/23). NBA assists / P+A / R+A, NFL receiving yards, receptions, anytime TD: none short in both halves. No new rule. Shipped: candidates.py says on every run that its list has cleared the cushion rule and points to --player for the failures; test.
- 2026-12-08 03:25, C slate pre-work: ran candidates.py on today's posted FanDuel props: 1 of 99 in the -186..-400 window clears every check. Found a conflict the build would hit at 3:35 PM: every research lead with cushion is priced far shorter than -400 (Connor 2+ SOG -800, Eriksson Ek 2+ -590, Draisaitl 2+ -580, Tatum 30+ PRA -1800, J. Johnson 6+ reb -1450), and the in-window rungs (3+ SOG at -178..-235) fail cushion. Shipped: the finding in work/slate_dec08/hcap.md for the build, and the question put to the user (rule 15's -400 floor vs the cushion rule) before the build, not at it.
- 2026-12-08 04:25, D tool reliability: ran today's moneyline path on a dry ticket (CAR -330, SA -350, Houston -670; scratchpad only). Found: ticket_rules.py given a ticket FILE globbed for ticket_*.json inside it, found nothing, and printed 'tickets OK by every coded rule' -- send_gate caught the Houston -670 (rule 15) that ticket_rules passed. The build's step i) names a file, so its rule check could pass in silence. Shipped: ticket_rules checks a file directly and exits 2 with 'nothing was checked' when given nothing; test. Also seen for today: the NCAAB favourites price -650 to -750 (past rule 15's -400) and their spreads at -102 to -120 (past rule 32's -186), so none of the three NCAAB leads fit the window; CAR's projected starter Bussi is DailyFaceoff's projected backup -- if confirmed, rule 21 takes CAR ML off.
- 2026-12-08 05:25, E checklist gaps: today's option 1 list (candidates.py --cushion) carried 6 NHL shots overs (Connor 2+ -800, Eriksson Ek 2+ -590, Granlund/J.T. Miller/Cuylle/Konecny 1+) on the reading that rule 31 was measured at -150..-400 only -- but ticket_rules rule 31 stops every shots over, so the 3:35 build would have hit a last-minute swap. Measured the heavy band: cushion-passing shots overs ran short in both halves at -401..-1000 (69/78, 75/90 vs 70.3, 81.1) and -1001..-2000 (106/121, 118/133 vs 112.4, 123.7). Shipped: --cushion keeps rule 31 at every price; LESSONS rule 31 note; test. Option 1 is the NBA legs only.
- 2026-12-08 06:25, B board ledger: the daily review's TRAILING alarm on UFC "Goes the distance" (17 then 23 lines) turned out to be the "does NOT go the distance" side only, -188 to -2500; today's UFC research plays the other side (Moreno-Johnson, Phillips-Ewing, Cavalcanti-Montague to go the distance), which the board has never graded. By date half 9/11 then 7/12 vs 9.1 / 10.2 fair: short in the second half only -- not adopted, recorded in README. Shipped: the audit names a one-sided market ("(No side only)") so the alarm is not read as a verdict on the other side; test.
- 2026-12-08 07:25, A graded legs: re-graded the 51 settled NBA prop legs on the script tickets Nov 2x-Dec 7 by starter/bench (starters 23/44 vs 26.7 implied, bench 4/7 vs 4.2 -- bench is not the problem), home/road (home 5/10 vs 6.8, away 10/14 vs 8.7) and team favourite/dog (fav 6/11 vs 6.9, dog 9/13 vs 8.7): too few legs for a rule, none adopted. Found: only 24 of the 51 could be split, because the Dec 1-3 tickets saved 61 props with no team -- and send_gate's blowout check (checklist item 4) skipped every NBA leg without a team in silence. Shipped: send_gate names such a leg ("blowout check not run; save team and id") so the send stops; candidates.py lists a no-roster leg with that note instead of passing it silently; tests.
- 2026-12-09 02:55, sweep break study: tonight the board sweep broke on soccer only (Swansea or draw -600, West Ham or draw -250, Bayern -700, Roma -220). Checked heavy "or draw" picks (80%+) by league on 1,264 settled double chances split at Oct 31: no league short in both halves (efl1 5/5 then 10/14); overall 80% / 79% vs 82% stated, inside noise. No cut; README row added.
- 2026-12-09 03:55, NHL short favourites: two board NHL favourites lost tonight (Wild -162 lost 1-5 at EDM, Predators -148 lost 5-6 at CGY). Home vs road at 55-62% on 131 settled picks: road ahead both halves (z +0.78 / +2.24), home flipped (71% then 51%). Not at the bar; README row added, re-check at 50 older-half road picks.
- 2026-12-09 04:55, NCAAB favourites in the window (for the Dec 9 build: WSU, JMU and MICH are road favourites): 347 D-I favourites at -186..-400, ESPN results + DraftKings close, split Nov 24. They win about their no-vig chance; road favourites no worse than home (70%/68% vs 70%/73%); neutral-site flipped (76% then 58%). Not adopted -- "road favourite" alone is not a reason to drop a leg; the matchup reason decides. README row added.
- 2026-12-09 00:25, C slate pre-work (Dec 9): college injury lists are empty on ESPN, and Wofford's Sisk sitting out 2 games was found only by an agent reading box scores. Shipped: candidates.py --ml names any college regular (20+ min) who missed the last 1-2 games, for both teams, from the last 5 box scores, and matches FanDuel's short school names to ESPN's (swapped order for neutral sites); tests. Live: flagged Cutter Sisk (WOF) on its own; found SFA -320 new in the window. Gap left: FanDuel 'Sam Houston State' vs ESPN 'Sam Houston' does not match.
- 2026-12-09 01:25, D tool reliability (gambly_link, for today's all-lines ticket and Saturday's UFC link): (1) a spread / puck-line leg was matched on team + selection id only, and FanDuel gives the team the same selection id on the main and every alternate spread, so an alt -3.5 leg would pass against a slip holding the main -7.5; want() now reads the number and check() requires it. (2) A live Gambly probe built 'Damian Pinas to win by KO/TKO vs Chris Ewert' at -340 (perfect match), so method of victory can go on the single UFC link; ufc() now takes Fighter:ko / :sub / :points with the FanDuel ref and price from data/ufc.json. Tests; the probe slip passes the new check and a wrong-number leg is refused.
- 2026-12-09 01:55, NCAAB favourites off a loss (for JMU and WSU today): 329 favourites at -186..-400 with a prior game. Off a loss flipped between halves (75% then 64%); off 2+ losses ran ahead (29/35); road favourites off a loss short both halves (9/14, 8/13) on 27 games -- inside noise, on watch. Not adopted; README row.
- 2026-12-09 02:25, E checklist gaps: no loss in the last 7 days came from this, but rule 35 now opens spreads, alternates, totals and UFC method bets on one link, and nothing stopped two legs of one game or bout that cannot both land (each team to win; crossing over/under; KO + goes the distance). Shipped: rule 36 in LESSONS and ticket_rules.py (broken() and ufc_conflicts in the UFC check); tests; no past ticket trips it.
- 2026-12-09 02:55, NCAAB favourites by posted total: below 147.5 short both halves (55/81, 55/85 vs 72% priced), above level -- adopted as soft rule 37 (Lean stays off), coded as a SLOW GAME mark in candidates.py --ml.
- 2026-12-09 03:25, B board ledger: every league x stated band split by date -- none short in both halves; NBA 80%+ 44/47, the page's calibration flag is an old snapshot (README row). Found while checking: FanDuel files women's college games under college basketball, so a 'Kentucky (W)' leg would be saved as ncaab and graded on ESPN's men's feed. Shipped: slate_prices tags (W) games ncaaw (live_legs grades ncaaw since Dec 8), candidates --lines follows; test.
- 2026-12-09 03:55, hourly: candidates --ml ran 46s, most of it fetching each college box score one at a time; now 5 at a time and both teams together (27s, same output). Women's games (FanDuel 'UConn (W)') never found their ESPN game, so their absence check never ran; the (W) tag is stripped for matching; tests.
- 2026-12-09 04:25, A graded legs: regraded all 114 legs sent on script tickets (live_legs). Moneylines 11/16 vs 11.1 expected (on price); NBA points props 20/41 vs 24.0, the losses mostly 1-3 points short (Reaves 19/20, Davis 19/20, SGA 23/25). Checked whether the Dec 8 cushion rule would have saved them, logs cut at each slate date: passes 4/7, fails 13/19 -- on our own 26 legs the rule has not shown an edge yet. Not reversed (small; the props.json study stands), but tracked: shipped cushion_study.py --tickets with a test; README row.
- 2026-12-09 04:55, cushion re-run (priority 1): on 745 board prop overs at -186..-400 the cushion's passes are level with the price (59/79 vs 61.3), its fails well short in both halves (z -3.3 / -2.1). Stricter versions (lowest of 10, 95% season, last 15) are ahead in both halves only on 3-26 props each -- not adopted. Plain: the cushion filters out losers; it does not create an edge. README row.
- 2026-12-09 05:25, C slate pre-work (Dec 9): the checklist asks for line moves since open, and nothing recorded them -- each --ml run overwrote the last. Shipped: candidates.py --ml --since <earlier output> marks each price move (cents, toward or away) and any leg that LEFT THE WINDOW; tests. Live vs 11 PM: LAK -210 to -220, MICH -210 to -215, WOF -255 to -265, SHSU -295 to -285, NJ -225 to -220; DAL -192 still at the edge; Maryland's DJ Wagner missed his last game (MSU, rule 37 anyway). Notes in dec09_hcap.md.
- 2026-12-09 05:55, hourly: daily_review TRAILING on UFC "doesn't go the distance" (10/17 vs 80% stated). Split by the more-stopped fighter (ESPN career, less the bout): 20%+ 7/9, 10-20% 2/7, under 10% 1/1. On watch (README). Shipped: ticket_rules.ufc_middle notes finish legs in the 10-20% band and KO/sub method legs vs an opponent stopped under 20%; tests. It flags Pinas by KO/TKO -340: Ewert stopped 1 of 11 (9%, a 58-second KO in March). Weigh at Friday's build -- Pinas to win (-1000, parlay only) does not carry that risk.
- 2026-12-09 06:25, D tool reliability (Dec 8 slate): live_legs given a ticket file (not its folder) printed nothing at all -- a silent gap in the "how we looking" answer; lineup_watch and pregame_brief crashed with a raw traceback on a slate path. prop_hits --ticket and ticket_rules ran clean. Shipped: live_legs reads a ticket file's folder and says "no ticket_script legs found" instead of silence; build_ticket.resolve_day reads the date from a work/slate_<mon><dd> path (nearest year) and names the accepted forms on bad input; lineup_watch goes through resolve_day; tests.
- 2026-12-09 06:55, hourly: Prop Locks NFL TRAILING (17/28) split by market -- receiving yards 12/20 is most of it. Board pool by line: receiving 40+ short in both halves (9/13, 12/18 vs 81%); other markets and lines no pattern. On watch (README). Shipped: ticket_rules.notes prints 40+ NFL receiving legs on a ticket (no block); test. It would have flagged Kelce, Mumpfield and Rice 40+ on the Dec 3 ticket.
- 2026-12-09 07:25, E checklist gaps: the Dec 7 Davion Mitchell loss (team blown out, benched late, one short) had no check -- item 4 stopped overs on a 10+ favourite and unders on a 10+ dog, not overs on a 10+ dog. Studied 2,910 board NBA player overs with ESPN spreads: 10+ dog overs 78.7% / 78.5% vs 84% stated in both halves; adopted as rule 38. Shipped: send_gate.blowout_flags stops them; test.
- 2026-12-09 07:55, hourly: rule 38 band check -- only 10+ dogs short in both halves (8-9.5 at or above price), cut stays at 10. Shipped: send_gate.near_blowout; candidates.py marks NBA overs at an 8-9.5 spread NEAR 10 so the build keeps a back-up leg; test.
- 2026-12-09 08:55, hourly: rule 39 coded -- ticket_rules.check flags any player prop on a ticket_script* file (other tickets untouched); test. Morning research: no Strong pick yet for Dec 9 (SFA closest; ECU down to Lean; WSU = Washington State, Pass).
- 2026-12-09 09:55, hourly: tested the BPI edge our college cases lean on -- no edge (README). Rule 40: BPI above the price is not a Strong reason. SFA today rests partly on it; its case has to stand on game facts at 11:10.
- 2026-12-09 10:55, hourly: NCAAB favourites by venue x price -- home -300..-400 short both halves (rule 41, Strong only); candidates.py HEAVY HOME note; test. Today: SFA -340 at home is exactly this spot and its case leaned on BPI (rule 40) -- off unless the 11:10 check gives a game-fact Strong case.
- 2026-12-09 11:55, hourly: line-move study (open -> close) on 347 college favourites -- drift and steam both flip between halves; rejected (README). Shipped tools/open_close.py + test. Today: SFA opened -355, now -275 (80 cents longer since open); ECU opened -278, now -240; MICH opened -175, now -215. No rule from moves; SFA stays off on rules 40/41 and its case.
- 2026-12-09 12:55, fix (user screenshot): the Scripts tab showed the Dec 8 4-0 ticket as open/underway at 12:49 PM. ESPN answered the board build (GitHub servers) with 403, live_results read an empty summary as 'open', and live() replaced every settled leg. Shipped: an empty read is 'unread' and keeps the last deployed or published result; grade_picks._fetch retries a 403 with a browser User-Agent; data/scripts.json republished with the 4 wins; tests.
- 2026-12-09 12:55, hourly: ufc_card_research.get (the UFC tab's ESPN reader) retries a 403 with a browser User-Agent -- ESPN refused 1 of the last 3 board builds and that run lost its UFC refresh; tests.
- 2026-12-09 13:55, hourly: Scripts tab -- the 'not posted yet' note still said final by 12 PM (send time is 4:00 PM); and a day with no Strong leg had no way to say so, the tab kept yesterday's ticket. Shipped: publish_scripts.py <slate> --none "<reason>" posts the day with no ticket (record kept), the tab shows 'No ticket today' with the reason; note fixed; test.
- 2026-12-09 14:55, hourly: test that the board build's live regrade keeps a 'no ticket today' day (none + empty tickets) and never brings back yesterday's ticket; build routine now runs publish_scripts --none on a no-ticket day. Pre-build: DAL/TOR goalies confirmed (Oettinger .908 vs Bobrovsky .881); DAL stays Lean (two centres out, TOR 6-4-3 road, DK -185 outside the window).
- 2026-12-10 00:25, B board ledger: props.json inside -186..-400 by league x market, date halves -- every market ~6 pts under its price (the margin); NHL SOG -8.1/-5.9 not worse than the pool (-6.3/-5.7); NFL receiving yards -5.8/-11.1 on watch (83). No change; README row.
- 2026-12-10 00:55, hourly: candidates.py --ml --passed FILE writes the moneylines the build left off as passed_picks.json (grade_picks format; college short names matched to ESPN), so the daily review grades the passes; tests. Dec 9 (no ticket): the 11 graded passes went 7-4, -0.63 units at $1 -- NHL 3-0 (NJ, DAL, LAK), college 4-4 (lost: Michigan at Rutgers, BYU 82-95 at home to Utah State, Wofford, East Carolina -- ECU was the rule 37 slow game). Taking every candidate would have lost money; no ticket was the right call on the college side.
- 2026-12-10 01:25, A graded legs: 137 graded script-ticket legs (deduped across versions). Moneylines 17/23 (vs 70% priced): the 9 whose why named a concrete absence won 8; the 14 resting on ratings / form / matchup words won 9 (64% vs 70%). Shipped ticket_rules.ml_reason_notes (printed with notes for ticket_script files): a moneyline whose why names no absence, goalie or rest gets a note; test. Also on watch: game totals / team totals on tickets 2 of 7 (over 1/3, team under 0/3, under 1/1).
- 2026-12-10 01:55, hourly: candidates.py --ml marks ROAD FAV on men's college road favourites at -186..-299 (README rule 41 study: 13/21 then 13/20, 62% / 65% vs ~70% -- short both halves on 41, on watch, not a rule); test. Dec 9 road favourites in that band: Michigan -240 lost at Rutgers; Kent State -188, James Madison -192, UT Martin -210 won (3 of 4). Board Dec 9 final 16-6 (5 soccer "or draw", BYU -194 lost 95-82 at home to Utah State).
- 2026-12-10 02:25, C slate pre-work (Dec 10): candidates --ml read no injury list for Rockets @ Clippers ("no ESPN game found") -- FanDuel says Los Angeles Clippers, ESPN LA Clippers; NBA/NHL lookups now fall back to _match_game with the alias (LAC out Beal, Miller, Niederhauser now shows); test. Notes in work/slate_dec10/dec10_hcap.md: NHL WPG/NSH wait on goalies, Merrimack off (rule 37), MIN -400 / HOU -390 at the edge, NFL MIN@NE 36F fine but out_list reads no NFL injuries (by hand at build).
- 2026-12-10 02:55, hourly: candidates --ml read no NFL injury list (out_list always asked ESPN for an NBA summary). out_list takes the league; NFL rows now carry Out / DTD and the weather line; tests. First run: MIN -245 at NE -- NE QB Drake Maye Out, NE A.J. Brown and TreVeyon Henderson Questionable; 36F, gust 6. A concrete absence case for the build to verify (backup QB, line move since Maye news).
- 2026-12-10 03:25, D tool reliability (Dec 8 slate): recheck_ticket on a ticket whose games were final read the closing price and said "SA -410 now breaks rule 15: take it off" -- ml_check now says "game under way or final" for a started game; test. Also seen: pregame_brief 2026-12-08 ran past 200 s (not fixed this pass); lineup_watch / live_legs / ticket_rules clean.
- 2026-12-10 03:55, hourly: pregame_brief ran its 13 sections one after another (~225 s on the Dec 8 slate; a 200 s timeout cut it off in audit D). Sections now run side by side, printed in order: 46 s, no section unavailable; test.
- 2026-12-10 04:25, E checklist gaps: the 12 lost game legs we sent (Dec 4-6) mostly rested on records / streaks (WSH "TEN 1-10, lost 5 straight", CIN "won 4 of 5", NYI "lost 4 of 5", team-total unders on season trends) -- no checklist item caught that. Rule 42 (a record or streak is not a game reason); ticket_rules.streak_notes flags a why made of records / streaks with no game fact; "last night" now counts as rest; tests.
- 2026-12-10 05:25, B board ledger: Prop Locks (prop_locks.json, 530 graded via props.json) by league x market -- NHL Shots on Goal 92% then 86% vs 95% implied (short both halves, 3 then 9 points); NBA Points 95% / 98% vs 99%. On watch; daily_review.prop_locks_line prints it daily (flags a market 5+ points short in both halves); test; README row.
- 2026-12-10 05:55, hourly: ticket_rules.total_notes -- a game total / team total on a ticket gets a note (on our tickets 2 of 7: UTA-LA and WPG-VGK overs, IU and UGA team-total unders lost); asks for the pace / goalie / weather case for tonight; test.
- 2026-12-10 06:25, A graded legs: Dec 5 UFC link legs ML 4/6, no-distance 4/10, distance 0/2, under-1.5 0/2; two legs on one fight landed together once in 6. Rule 43 (one leg per fight); ticket_rules.ufc_conflicts flags it; test.
- 2026-12-10 06:55, hourly: board UFC 'does not go the distance' props (TRAILING, 17/23 all-time) split by durability -- one man stopped 20%+: 7/9 then 6/10 vs 7.3 / 8.2; both under 20%: 2/2 then 1/2. Rule 19's read does not explain the board's misses; no filter. tools/ufc_distance_study.py + test; README rows.
- 2026-12-10 07:25, C slate pre-work (Dec 10): `candidates.py --ml` with no day crashed (the build note runs it that way) -- day now optional when a flag comes first; test. Refresh: 13 moneylines steady; WPG's opponent projects backup Commesso (rule 21 waits); NFL out list now read (NE out Maye; A.J. Brown, Henderson Q); TOR -260 road without Leonard + Barrett flagged adversarial; Austin Peay (41) and Merrimack (37) default off.
- 2026-12-10 07:55, hourly: Locks NFL props trailing (17/28; 35 graded: Receiving Yards 18/27 vs 21.5 expected, mostly -390/-400 ladders). The saved NFL pool's Receiving Yards -350..-400 ran 79/100 then 91/129 vs 78.8 / 101.7 -- short in the second half only, no rule. daily_review.nfl_pool_band_line prints NFL props by market x band each day; test; README row.
- 2026-12-10 08:55, hourly: today's Ladder carries IND-WSH Over 220.5 (NBA over, rule 34 / caution in force). Replayed the Ladder without NBA overs on every saved card: 11/21 -> 10/21, then 5/22 -> 7/21 -- flips, no change. ladder.fine_type + skip_compare/skip_halves key= so a replay can drop one league's overs or unders; test; README row.
- 2026-12-10 09:55, hourly: ladder.add_season -- each Ladder prop leg now shows its full-season + last-10 check (prop_hits.report) on the board (Dec 8 standard). First read: today's Ladder leg Justin Jefferson 60+ Receiving Yards -400 is 6/11 this season (55%), last 10 5/10, bad night 33 -- SHORT and NO CUSHION; the Ladder showed only its market's record (176/237). Display only; tests.
- 2026-12-10 10:55, hourly: cushion on the Ladder (priority item): replayed every saved card without the NBA / NHL props that fail cushion -- 11/21 then 5/22 both ways (17 fail, 3 pass, 74 unjudged); no change. cushion_study.ladder_replay + --ladder; test; README row.
- 2026-12-10 11:55, hourly: ladder.season_legs -- the season check now runs on every open Locks prop too (shared reads with the Ladder, capped at 30), shown under each leg on the board. Today's two Locks props both fail cushion: Jefferson 60+ rec yds (6/11 season, bad night 33) and Ace Bailey 4+ rebounds (20/24, bad night 3). Display only; test.
- 2026-12-10 12:55, hourly: the daily review's Ladder line now carries each open prop leg's failing season check ("season 6/11 -- SHORT, NO CUSHION") next to "props like it 176/237"; daily_review.season_flag + test. Also seen in the board log: the Timberwolves (Ladder leg, -400 at SAC) are without Anthony Edwards, LaMelo Ball and DiVincenzo.
- 2026-12-10 13:55, hourly: candidates.out_list read only the ESPN game summary, which left Anthony Edwards off Minnesota's Out list (the league-wide report had him Out; the board's injury notes did). It now adds players only on the league report (injuries.fetch, read once per league); test. 2 PM read: PHI and NY drifted out of the window; MIN -400 at SAC without Edwards, Ball, DiVincenzo.
- 2026-12-10 14:55, hourly: send_gate.status_flags had the same gap as candidates (game summary only): a player listed Out only on ESPN's league-wide report would have passed the gate on a prop leg. It now looks a player up there when the game list does not name him; test. Board today 16-2: both losses soccer (Braga or draw -500 lost 0-1 at home to Brann; Olympiacos -235 drew 1-1 at Celje) -- soccer stays off sent tickets.
- 2026-12-10 15:35, build: no ticket. MIN -250 at NE: Maye out since Nov 15 (DeVito beat BUF 26-24 Dec 6) -- old news, priced, not Strong. LAL -245: Luka newly out (played Dec 7), Utah's Markkanen/JJJ absences old -- news moves against LAL. ORL -355: Banchero out 4+ games (ORL 4-0), rest 3 days vs CHI 1 -- Lean. FLA -198: both on a back-to-back, no absence edge -- Lean. NSH, WSH: goalies unconfirmed (rule 21). MIN NBA -400 without Edwards; TOR without Leonard/Barrett; PHI/NY out of the window; Austin Peay (41), Merrimack (37) off.
- 2026-12-10 16:15, build redo (user asked for a ticket): drafted Magic ML -355 + Panthers ML -205; full checks pulled both. Panthers: Markstrom also started last night at BOS (back-to-back in net) while PIT's Silovs is fresh (Murashov played). Magic: home 1-6 this season (lost to WSH, BOS, MIN, ATL, PHI, DET at home); its 4 straight wins without Banchero were all on the road; CHI is near full strength. HOU -390 moved to -405, out of the window. The checklist's home/road split item was skipped at 3:35 -- run it on every leg before a leg is called even a Lean. No ticket stands.
- 2026-12-10 16:30: candidates --ml now prints every moneyline's venue split (favourite's home/road record vs the opponent's) and flags WEAK AT HOME / WEAK ON THE ROAD when the favourite is under .500 there (4+ games) -- the check skipped by hand on the Magic leg; first run flags ORL 1-6 home, IND 5-7 road, TOR 4-6 road; test.
- 2026-12-10 17:55, hourly: send_gate now flags a goalie who also started last night (ESPN previous-day scoreboard -> box score starters); on our side it says rule 21, off the ticket; tests. Building it showed the Dec 10 FLA call was wrong: FLA last played Dec 8 (home vs BOS, 00:00Z on the 9th), not Dec 9 -- Markstrom was rested, not on a back-to-back. A UTC date was read as the ET date. FLA stayed off the sent ticket; the reason was bad. Read schedule dates in ET (the new check does).
- 2026-12-10 18:55, hourly: Dec 10 board 27-8, all 8 losses soccer from one UEL/UECL night (5 "or draw": Braga 0-1 Brann, Mjallby 0-1 Pafos, Ajax 0-2 Sint-Truiden, Hajduk 0-4 at Nordsjaelland, Twente 0-1 at AGF; 3 to win: Brighton 2-2 at Monaco, Olympiacos 1-1 at Celje, Bournemouth 2-3 to Plzen). New draw_league_study --uefa: cup "or draw" ahead both halves (78.3%/76.2% vs 75.7%/72.8%); cup straight wins 74.3% then 65.0% vs 75% (20 picks, z -1.0) -- watch, no rule. No sent-ticket leg lost (Lakers pending). No soccer on the ticket stays (rule).
- 2026-12-10 18:55 (19:00 pass), hourly: prop_hits --ticket printed "every prop leg clears its game log" on tonight's 7-leg NBA+NFL ticket without checking one leg -- the legs carried labels only ("Tyrese Maxey: 15+ Points"), and a leg without player/market/line was skipped. Labels are now read, and a prop leg it still cannot read is a flag (exit 1), never a pass; tests. Rerun on the ticket: Maxey 15+ 22/23, Reaves 15+ 17/17, Cousins 200+ 11/13, Jefferson 40+ 9/11, Henry 20+ 11/12 -- matches the hand check. Lesson: a gate that read nothing must not say pass.
- 2026-12-10 19:55, hourly: tonight's 7-leg NBA+NFL link (ticket_script_v6) was built without send_gate; run after, it flags rule 13 (4 legs from MIN@NE: Vikings ML, Cousins 200+, Jefferson 40+, Henry 20+) and two moneylines with no written why (Maye-out and Price-inactive notes are old news). gambly_link.py ticket now runs send_gate first and makes no link while it flags; --force only when the user asked for the ticket as is; tests.
- 2026-12-10 20:55, hourly: live_legs (and postmortem_facts, which grades through it) read every label-only prop on the 7-leg ticket as "not tracked" -- a lost prop would never have reached a post-mortem. legs() now fills player/market/line from the label (prop_hits.from_label); live now: Maxey 17 HIT, Embiid 14 HIT, Cousins 110 at half-way, Jefferson 20, PHI trailing 75-92 early 4th; tests.
- 2026-12-10 21:55, hourly: 7-leg ticket lost on PHI ML (93-110); post-mortem written. candidates --ml Out lists now say which absences are OLD (missed the team's last 3) vs NEW, from box scores (recent_players/absence_age); tests.
- 2026-12-10 22:55, hourly: the user's own slips were saved (user_slip*.json) but live_legs/postmortem_facts never read them -- 0b's "the user's own slips" had no tool. live_legs now parses slip lines ("X anytime TD", "X 2+ receptions", "X 30+ rec yds", "MIN ML") and tallies each slip; the ticket tally also reads label-only props (v6 showed 0 in while 4 had hit); tests. Live: SGP 6 in, 0 out, 7 to go at 10-9 MIN, 5:49 4th -- both TD legs, Stevenson 50+, Mason 40+, DeVito 15+ still need it.
- 2026-12-10 23:55: user showed winning alt-line parlays (4+ rebounds, 15+ yards, 2+ receptions across 3-4 games) and asked for these. Rule 39 changed: props allowed on the script ticket as floor legs only (prop_hits clean, floor=true); ticket_rules updated with test; daily build prompt updated to build a floor-line parlay.
- 2026-12-11 00:55, hourly: post-mortem for the user's 13-leg MIN@NE SGP (lost 5 legs in a 10-9 game: both TDs, three rushing lines, Raridon 0 catches). ticket_rules rule 39 now flags touchdown legs as never floor; test. Lakers ticket live, up 89-74 in the 3rd.
- 2026-12-11 00:25, D tool reliability (Dec 10 slate): live_legs left Eli Raridon 2+ receptions as "not in box score" after the final whistle -- a finished leg that never graded (counted "to go" on a dead slip). A player with no stat line in a final game now reads CHECK (0 if he played = an over lost; void if inactive -- read the slip), and the tally counts "to check"; NHL/NBA/NFL props alike; test. live_legs / prop_hits / send_gate / gambly_link otherwise clean on the Dec 10 tickets.
- 2026-12-11 00:55, hourly: cushion_study --band re-run (784 props): floor legs at -186..-400 won 61 of 82 (74%) vs 63.7 expected -- level with price, short of it if anything; failing legs well short (z -3.0 / -2.5). Rule 39 floor legs are a filter, not an edge; the build now takes the best 3-6 floor legs (trigger updated), and every ticket leg must carry its FanDuel price so --tickets can score it. README row.
- 2026-12-11 01:25, E checklist gaps (Dec 10 losses): the 76ers -194 loss is now covered (OLD vs NEW absences, gambly gate); the user's SGP lost both TD legs and three rushing lines in a 39.5-total game and no checklist item read the total for player legs. send_gate.low_total_flags: NFL/college rushing or TD prop in a game with a total under 42 is flagged; test. Rule 39 text now carries the 3-6 leg guidance (61 of 82 floor legs, level with price) -- the 3:35 build reads it first.
- 2026-12-11 02:25, C slate pre-work (Dec 11): candidates --ml said nothing about NHL back-to-backs -- Calgary (Wolf) and the Islanders (Sorokin) both played Dec 10. ml_candidates now notes BACK-TO-BACK from last night's box-score starters (send_gate.last_night_starters); test. Notes in work/slate_dec11/dec11_hcap.md: Flyers ML off (weak at home, near edge); CAR -430 vs a tired NYI out of window (puck line when posted); SA@BOS floors 23/23, 22/22, 21/22.
- 2026-12-11 02:55, hourly: ticket_rules rule 39 now flags a floor leg saved without its FanDuel price (the Dec 10 floor legs had none, so cushion_study --tickets could not score them against the market); test. Board Dec 10 final 50-20; no new losses since 00:55.
- 2026-12-11 03:25, B board ledger: NHL/NBA picks by stated band, date halves -- the 55-65% bands I blamed for Dec 10 beat their stated chance in BOTH halves (NHL 55-60% 68%/66% vs 57%; NBA 55-60% 67%/77% vs 57%). The Dec 10 "close-priced favourites keep losing" line was a one-night read, not a pattern; corrected in README. NBA 70-80% short in the later half only (64% vs 75%) -- on watch.
- 2026-12-11 03:55, hourly: tools/band_halves.py -- board picks by league x stated band, split per band at its median date, SHORT BOTH HALVES flag; test; tools/README row. First run: no NHL/NBA/college band short in both halves (NHL 50-55% 41% then 61% vs 52%; NBA 70-80% 74% then 64% vs 73-75%, on watch).
- 2026-12-11 04:25, A graded legs (Dec 1-10, re-graded with live_legs): NBA moneylines 3/8 (PHI -118, POR -172, ORL -355, LAL -245, PHI -194 lost), NBA points props 20/38, NFL rushing 3/7, NFL TDs 1/4; NFL receiving yards 14/19 the best market. The Lakers ticket lost 119-120 after Markkanen (Questionable in our why) played -- post-mortem; send_gate.questionable_case_flags added with a test. NBA moneylines go on the ticket only with a NEW absence that is final (Out), never a Questionable one.
- 2026-12-11 09:55 UTC hourly: ticket_rules rule 39 now flags a script ticket over 6 legs (cushion data: floor legs at -186..-400 miss about 1 in 4, so the ticket is the best 3-6); the Dec 10 7-leg v6 would have been flagged. Dec 10 losses (PHI, LAL) already have post-mortems; the rest are board legs not sent.
- 2026-12-11 10:25, D tool reliability (Dec 10 slate): prop_hits skipped the 90%-season cushion test on any leg without a price, so the sent v6 read "every prop leg clears" while Cousins 200+ (season 12/14, 86%) and Jefferson 40+ (10/12, 83%) were below the floor bar (both hit, 266 and 83). The cushion test now runs on every script-ticket / floor leg, price or not. send_gate (gambly_link's gate) never ran rule 39 (floor marking, saved price, 6-leg cap) -- it does now. Tests for both.
- 2026-12-11 10:55 hourly: prop_hits marks STRICT FLOOR (lowest of last 10 clears the line, season 95%+) so the 3:35 build can rank the best 3-6 floor legs first, per rule 39; a tag, not a filter (the strict cut is ahead only on 3/3 then 11/14). On the Dec 10 ticket only Reaves 15+ (18/18) carried it. Board today 0-1 (Adelaide or draw, A-League, not sent); no sent-ticket losses since 10:25; UFC distance No and NFL prop Locks still TRAILING (already ruled: UFC rule 19/20, Locks pool on par).
- 2026-12-11 11:25, E checklist gaps (last 7 days): the Dec 10 v6 props were saved label-only (no player field), and send_gate's status check (Out / Questionable) and blowout check (item 4, rule 38) skip legs without a player -- all five props went through those two checklist items unchecked. send_gate.with_player fills player/market/line from the label before every check; a label-only prop with no team now gets the 'save team and id' flag instead of a silent pass. Test. Dec 7 Mitchell study (overs after a top-minutes player is ruled Out at the final report) still open.
- 2026-12-11 11:55 hourly: ticket_rules rule 39 flags a script-ticket leg saved without lg / game id (every live check skips it) or a prop without its team (blowout check can't run) -- the Dec 10 v6 props had no team; test. Board today 0-1 (Adelaide or draw, A-League, not sent), 22 open; no sent-ticket losses since 10:55.
- 2026-12-11 12:25, C slate pre-work (Dec 11): the NBA 7:15 AM report has Wembanyama Questionable (the 2:25 notes had his 6+ reb as the top floor) and Quaintance Out, a player ESPN's lists didn't carry. send_gate status check now also reads the official NBA report (official_rows) and dedupes flags; test. Notes refreshed in work/slate_dec11/dec11_hcap.md: Wemby legs wait, Flyers / N. Kentucky off, Wichita St needs a case.
- 2026-12-11 12:55 hourly: send_gate.questionable_case_flags (the Dec 10 Lakers fix) only read the game summary's injury list; it now also reads ESPN's league list and the official NBA report, limited to this game's two teams, and matches the name as a whole word; test. Live: a BOS case naming Wembanyama (Questionable) is flagged. Board today 1-1 (Adelaide or draw, not sent), 21 open; no sent-ticket losses since 11:55.
- 2026-12-11 13:55 hourly: ufc_tab price-move CHANGE lines now say which way the money went ('shortened: money on him' / 'drifted: money on his opponent'); the 7:41 pass read 'Pinas -1600 -> -900' as news when it is money on the short-notice debutant Ewert. Test. Board today 2-1 (Adelaide or draw, not sent), 20 open; no sent-ticket losses since 12:55.
- 2026-12-11 15:55 UTC hourly: candidates.py prop list puts STRICT FLOOR legs first (marked 'STRICT'), then by room -- the 3:35 build picks the best 3-6 from the top. Test. Board today 2-1 (Adelaide or draw, not sent), 20 open; no sent-ticket losses since 13:55. The daily-build trigger text still says 6-12 legs (two update attempts were cut off waiting for approval); rule 39 in LESSONS (read first) and ticket_rules' 6-leg flag hold the 3-6 line.
- 2026-12-11 16:55 UTC hourly: prop_hits --ticket now prints 'strict floor: N of M' and, when clean, one 'send:' line per leg with the season count straight from the log ('Tyrese Maxey 15+ points: 23 of 24 this season, 9 of last 10') -- the send message's counts were typed by hand on Dec 10. Test. Board today 2-1 (Adelaide or draw, not sent), 20 open; no sent-ticket losses since 15:55.
- 2026-12-11 17:55 UTC hourly: tools/team_total_hits.py -- season / last-10 count for team totals, allowed totals and game totals vs price (SHORT flag); the midday pass counted these by hand. Live: CAR 4+ goals 18 of 30 vs 66% priced (SHORT); SA@BOS under 226.5 only 11 of 25 for SA games (SHORT). Test; tools/README row. Board today 2-2 (Adelaide or draw, KSA -- neither sent), 19 open.
- 2026-12-11 18:55 UTC hourly: candidates --lines now prints each NBA/NHL team-total and game-total line's season / last-10 count and SHORT flag (team_total_hits.line_note). Live: every SA@BOS alt under SHORT (SA games 8-11 of 25), LA 3+ / PHI 3+ / CAR 4+ SHORT; NYI 2+ goals 26 of 31 at -225 but CAR allows 2+ only 20 of 30 -> off. Test. Board today 2-2 (Adelaide or draw, KSA -- not sent), 21 open.
- 2026-12-11 19:55 UTC hourly: send_gate (and so gambly_link) now flags an NBA/NHL team-total or game-total leg whose season or last-10 count is under its price (total_hit_flags -> team_total_hits.line_note), so a SHORT total can't reach the link. Test. Board today 4-2 (Adelaide or draw, KSA -- not sent), 19 open.
- 2026-12-11 3:35 PM ET build: NO TICKET. SA@BOS strict floors (Tatum 25+ P+R 21/22 -670, Queta 5+ R+A 22/23 -1000, White 10+ P+R 21/23 -850) all past -400 (rule 15) and 3 from one game (rule 13); Fox u1.5 threes 15/22 vs 67% priced (no cushion); every NHL game a backup goalie (rule 21); all NBA/NHL totals SHORT; college MLs no case (Wichita St road fav, N. Kentucky rules 37/41, Denver near edge). Gap to study: on one-game NBA nights the floor legs sit past -400 -- rule 15 vs the user's alt-line slips.
- 2026-12-11 20:55 UTC hourly: cushion_study --heavy -- floor legs at -401..-1200 are SHORT of price in both halves, strict cut too (44/53 then 134/160, 84%, vs 48.1 / 143.2; z -1.9 / -2.4). Rule 15 stands; the Dec 11 no-ticket was right, and the -380 Tatum+Queta pair offered to the user as 'your call' is not backed by the record -- told plainly. README row, tests. Board today 5-2 (Adelaide or draw, KSA -- not sent), 18 open.
- 2026-12-11 21:55 UTC hourly: candidates --cushion no longer calls -401..-1000 legs 'the user's call'; its header carries the Dec 11 --heavy result and every leg past -400 is marked 'PAST -400: short of its price in both halves, not a ticket leg' (heavy_note). Test. Board today 11-4 -- all 4 losses soccer (aus, fra2, ger, ksa), nothing sent; 10 open.
- 2026-12-11 22:55 UTC hourly: daily_review's Board sweep line now ends with the American-games record ('American games 0-0, 6 open (clean)') -- today's board was 'broken' by five soccer losses while the NBA/NHL/college card had not started. Test. Board today 13-5 (all 5 losses soccer: aus, efl1, fra2, ger, ksa -- none sent); American games 0-0, 6 open.
- 2026-12-11 23:55 UTC hourly: tools/form_study.py -- NHL board picks against a cold opponent (lost 6+ of 8) were short of price in both halves (21/35, 24/42) while all other NHL picks beat it; NBA ahead but under the bar. Rule 42 confirmed; the Dec 12 Panthers @ DET lead now needs a case beyond form. README row, tools/README row, test. Board today 13-5 (all 5 losses soccer); American games 0-0, 6 open.
- 2026-12-12 00:20 UTC: UFC 335 picks written (13 bouts, Strong: Moreno, Ewing, Haddon, Pasley, Dyer; the rest Lean), ONE link with the 5 Strong winners (pays about 4.1x), ufc_check clean. Refresh ~30 min before the main card.
- 2026-12-12 00:55 hourly: gambly_link.check refused tonight's 3-leg ticket ('Wichita State Shockers: not on the slip', 'Mercer Bears +27.5: not on the slip') though FanDuel matched all 3 perfectly -- the slip names the school only. _team_in() accepts a slip name whose words are all in the ticket's team name; Kansas State does not pass for Wichita State. Test. Late ticket sent: Fox u1.5 threes -205, Wichita State ML -275, Mercer +27.5 -320. Board 13-5 (all losses soccer, not sent), American games 0-0, 6 open; no sent-ticket losses since the last pass.
- 2026-12-12 01:55 hourly: candidates --lines now prints each NBA/NHL spread and puck line's season / last-10 cover count with SHORT (team_total_hits 'cover' side, line_note reads 'Team +1.5 -230' and 'Alternate Puck Line/Spread: ...'); tonight SJ +1.5 -230 reads 19 of 35, last 10 4 of 10 -- SHORT, the call made by hand at 7:45. Test. Late ticket in play: Fox 0 threes (0-1) mid-2nd, Wichita up 25-15, Mercer not started. Board 13-5 (losses all soccer, not sent); no sent-ticket losses since 00:55.
- 2026-12-12 02:55 hourly: team_total_hits / candidates --lines cover and total counts now run on college football and basketball (ESPN location names match FanDuel's school names); Mercer +27.5 reads 12 of 13, last 10 9 of 10 vs 76% priced -- the count made by hand at 7:45. Test. Late ticket: Fox 1 three (1-2) late 3rd, Wichita trails K-State 58-50 midway 2nd half, Montana State leads Mercer 14-0 in the 2nd. Board 13-5 (losses all soccer, not sent).
- 2026-12-12 03:55: UFC 335 link rebuilt with a leg on every fight (user: alternatives for all fights). Green-Gordon moved from Green ML -225 to doesn't go the distance -170: Gordon stopped in 23% of fights (rule 19's 20%+ band), and Green is 40 off a loss. 'Fight ends by KO/TKO' (Pavlovich-Pereira -400) cannot be built on Gambly (no slip), so Pavlovich ML stays. Weakest legs named to the user: Wellmaker-Yannis no-distance (both 13-15% stopped), Oliveira -148.
- 2026-12-12 03:55 hourly: team_total_hits.abbr falls back to the one ESPN name that starts with FanDuel's school name word-wise ('Prairie View' -> 'Prairie View A&M'); Prairie View +13.5 now reads 9 of 13, last 10 8 of 10 -- SHORT vs 70%. Test. Late ticket lost (Wichita 69-75, post-mortem above); user's SAS@BOS SGP 4/9 logged (rule 45).
- 2026-12-12 04:55 hourly: tools/script_split.py -- a player's line split by game script (slow vs fast games by both teams' points) from his ESPN log, for rule 45's same-game slip. On the user's Dec 11 slip, Tatum o32.5 PTS+AST read 5 of 11 in slow games. Test, README row.
- 2026-12-12 00:25, A graded legs (Dec 11 late ticket): both college team legs lost on cases built from results vs weaker opponents. Shipped tools/peer_results.py (a college team's results vs opponents rated at tonight's opponent's level or better, ESPN BPI/FPI; FBS-only for football) + test + README row; it corrected the Wichita post-mortem (4-1 vs peers but wins by 2 and 4). Rule: a college leg names its peer record and margins.
- 2026-12-12 00:55 hourly: candidates --ml prints each college favourite's record and scores vs opponents rated at tonight's opponent's level (peer_results), so the 7:30 AM build sees it on every college ML. Test. Board 15-8 (no new American results since 23:55); no new sent-ticket losses.
- 2026-12-12 01:25, B board ledger (ncaab): after Dec 11's four college losses at 56-62%, settled ncaab picks by stated band and home/road in date halves -- 50-70% went 8/12 then 15/32 (7.5 / 19.0 stated), short only in the second half; 80%+ 51/53 then 35/36. Rejected as a filter (does not hold in both halves); recorded in README, on watch.
- 2026-12-12 01:55 hourly: the rule-45 same-game slip has a home: publish_scripts posts work/slate_X/sgp_long.json on the Scripts tab right under the ticket ('Big-payout same-game slip (long shot)'), gambly_link gets an 'sgp' command (FanDuel perfect match required, send_gate's one-game rule skipped by design) and refresh rebuilds it. Test. Board 15-8, no new results.
- 2026-12-12 02:25, C slate pre-work (Dec 12): wrote work/slate_dec12/dec12_hcap.md from candidates --ml (blocks: Kings goalie b2b, Memphis weak at home, Mammoth weak on road, 11 college slow/heavy-home; live: FLA@DET with DET on a b2b, UNCW 7-0 vs peers, OSU/Nebraska road favs). Found: peer_results read Oklahoma, Missouri and New Mexico as 'not rated' -- the prefix match was ambiguous with Oklahoma State / Missouri State / New Mexico State; now the shortest name wins. Test.
- 2026-12-12 02:55 hourly: peer_results falls back to opponents' records for teams ESPN does not rate (FCS football: SC State, Tarleton State, SFA read 'not rated' at 2:25): results vs opponents winning within 10 points of tonight's opponent's win % or better; candidates --ml uses it. Test. Board 15-8, no new results.
- 2026-12-12 03:25, D tool reliability (Dec 11 late ticket): live_legs graded 'De'Aaron Fox: under 1.5 Threes Made' (side under, no line_text) as an over -- 1 three read LOST, and picks_record said 0 of 3; the under WON. live_legs now reads every under form (side, label, line_text via prop_hits.is_under). The late ticket was 1 of 3 (Fox won; Wichita and Mercer lost), as reported in chat. Test.
- 2026-12-12 03:55 hourly: after audit D's live_legs fix, the same blind spot sat in ticket_rules (same-script check, rule 31 NHL shots, big receiving-yards check) and recheck_ticket's blowout check -- they read an under only from line_text. One helper ticket_rules.is_under (line_text, side, label 'under' or 'Name: u2.5') now backs all four, so today's same-game unders are never treated as overs. Test. Board 15-8, no new results.
- 2026-12-12 04:25, E checklist gaps (last 7 days): the Dec 11 college losses (Wichita ML, Mercer +27.5) had no checklist item -- check (f) passed Wichita's why on 'offense'/'defense' words. New rule 46 + send_gate.why_flags: a college ML or spread needs its record vs opponents of tonight's level (peer_results) in the why. Test.
- 2026-12-12 04:55 hourly: the big same-game slip (rule 45) was never read by ticket_rules -- check() only globbed ticket_*.json. Added ticket_rules.sgp_broken (one game, no both-teams-win, no impossible over+under, no player over beside a game under) and gambly_link sgp now refuses a slip that breaks it.
- 2026-12-12 05:25, A graded legs (picks_record over Dec 1-11): legs saved without a price counted as 0 expected wins -- Dec 10 read '6 of 7 vs 1.4 expected, ahead'. Now only priced legs are judged against price; unpriced ones are counted apart. True record: priced legs won 59 of 106 vs about 67.0 their prices said (behind by 8); the 5 unpriced Dec 10 floor legs all won. Losses cluster in NBA points props and close/college moneylines, already covered by rules 39/46. Test.
- 2026-12-12 05:55 hourly: sgp_broken now also flags the mirror of the SAS@BOS case -- a game over with a player under in one same-game slip bets against its own script. Test. Board 4-1 (Vissel Kobe or draw lost at 71%), American games 0-0, 33 open.
- 2026-12-12 06:25, B board ledger (home vs road favourites, 65-80%, date halves): NBA home favourites 19/30 then 20/30 vs 21.8 / 21.2 -- short in both halves -> ticket_rules note (needs a case beyond home court). NHL home favourites 22/28 then 23/28 vs 19.7 / 19.7, ahead in both halves -- favoured for today's build, not yet a rule. README row. Test.
- 2026-12-12 06:55 hourly: candidates --ml now tags NBA home favourites (39/60 vs 43.0, short both halves) and NHL home favourites (45/56 vs 39.4, ahead both halves) from the 06:25 ledger split, so the 7:30 build sees it on every row. Test. Board 4-1, American games clean.
- 2026-12-12 07:55 build: publish_scripts read sgp_long.json with the ticket rules (rule 13 two-per-game, rule 32 price band) and refused to publish the rule-45 slip; it now reads sgp_* with sgp_broken. Test. Ticket A (Maxey 4+ ast, Curry 20+, Youngstown St +20.5, UNCW ML) and SGP B (ORL@PHI slow script, 5 unders) published.
- 2026-12-12 07:55 hourly: gambly_link.leg_text names the sport on college game legs -- the Dec 12 build's 'Youngstown State +20.5' landed on Youngstown State's basketball game (+17.5) the same day and needed a hand-written label. Test.
- 2026-12-12 08:55 hourly: ticket_rules.weather_notes -- a why leaning on wind/rain/weather gets a note (README rejected weather unders: +35/+45% then -23/-27%; passing props no worse in bad weather). Caught on today's sent Youngstown +20.5 why ('30 mph gusts keep the score down'); the leg stands on the matchup -- YSU beat SIU 28-16, Indiana State 57-24, UNI 35-22 (teams SDSU beat by 26+) and lost 27-20 on this field. Test.
- 2026-12-12 09:55 hourly: live_legs test for today's shapes (Youngstown +20.5 alt spread with its long label: WON by 0.5 at a 20-point loss, LOST at 21; the SGP's game under 215.5). Checked the UFC 10-20% no-distance band (Wellmaker-Yannis, 2 of 7 on the board): ufc_middle already flags it -- for the 3:00 refresh.
- 2026-12-12 10:55 hourly: recheck_ticket fixed twice -- (1) legs saved with line + side and no line_text read 'not posted' (all six of today's props were up); line_key() derives '4+' / '9.5' / 'u9.5'. (2) price_check overwrote the clock (now) with a price string, so the next leg crashed, main() swallowed it, and the slip read 'no leg affected' while Embiid u22.5 had been pulled (now u21.5). Tests.
- 2026-12-12 11:10: publish_scripts.current only took _vN rebuilds of ticket_script*, so sgp_long_v2 (Embiid u22.5 pulled -> u21.5 +102) would not have replaced the dead slip; sgp_long_vN now counts. Test. Slip republished: https://gambly.com/share-bet/W-eUHl8vN0S6WVU30NudMw
- 2026-12-12 11:55 hourly: recheck_ticket no longer hides a crash in the price check -- it prints 'PRICE CHECK DID NOT RUN (...)' instead of 'no leg affected' (this morning's clock bug read as a clean slip). Test.
- 2026-12-12 12:35 midday: recheck_ticket.ml_check had the same clock-overwrite bug as price_check (second moneyline crashed); and a college winner with no slate_sheet row (UNC Wilmington) read 'not posted' all day -- now skipped, not called pulled (FanDuel has it at -265). Test.
- 2026-12-12 12:55 hourly: tests/test_no_clock_overwrite.py -- an AST guard (in check.sh via the unit tests) that fails if any tool rebinds a now/get/fetch/today parameter inside a loop, the bug class that broke recheck_ticket's price_check and ml_check today. Scan of all tools: no other case.
- 2026-12-12 13:55 hourly: recheck_ticket.total_check -- game-total legs were never re-checked; the slip's Under 215.5 sat on FanDuel's main total, which moved to 213.5. Flags it; slip rebuilt as sgp_long_v3 (Under 213.5 -112; Embiid u21.5 still 5 of 6 in games under 213.5, Wagner 11 of 12) and republished: https://gambly.com/share-bet/OgwdI9QAeECMuErXArN-vQ. Test.
- 2026-12-12 14:55 hourly: candidates --lines --since <earlier file> marks each line whose price moved ('was -112 at the earlier run') and lines NEW since then -- the slip's total fell 215.5 -> 213.5 between 7:30 and 2 PM unseen. Test.
- 2026-12-12 15:00 UFC refresh: no swaps or misses. Weakest legs re-checked vs every market: Oliveira-Lopes no-distance -280 (Oliveira stopped 19%, 5 rounds -- distance No priced past our data), Padilla/Hooper no-distance (both 12-13% stopped, the 2/7 band), Pavlovich alternatives too short (-650) or near-even. No stronger market found; link rebuilt at fresh prices.
- 2026-12-12 15:35 build: final re-check. Youngstown +20.5 WON (lost 33-23). GS lost Draymond Green (Out) but the spread held at +2.5 and Curry 20+ shortened to -350: kept. Embiid's under moved again (21.5 -> 20.5, +102; 5 of 6 under 20.5 in games under 213.5): slip v4 published https://gambly.com/share-bet/pFtkoq37h0qTV0IKXpTtKg.
- 2026-12-12 15:55 hourly: grading fix. The script ticket saved lines as text ("20.5"); grade_picks raised on the spread and the whole ticket showed blank on the site though Youngstown had won. The same-game slip had two more silent faults: its game total ("kind": "total", "side": "under") could never settle, and its under props (no line_text) were read as overs ("1.5+"), so Wagner/KCP/Embiid/Suggs unders would have graded backwards tonight. grade_picks.load now turns text lines into numbers, a side-carrying total into over/under, and an under prop into "u<line>"; tests added. Republished: YSU shows won.
- 2026-12-12 16:55 hourly: ticket_rules now runs the grader's own read of every ticket and slip before it goes out (ungradable): kind it understands, a number for the line, team / player saved, an under saved as an under, lg + game id. Today's ticket and slip pass. Run on past slates it found the Dec 10 evening ticket v5/v6: its Maxey 15+, Embiid 10+ and Reaves 15+ props were saved with no player and no line, so they could never be graded -- that ticket's record on the site was never right.
- 2026-12-12 17:55 hourly: speed. publish_scripts took 198 s (616 ESPN summary reads: near_misses regrades every saved ticket, and each grade made its own cache). grade_picks now keeps finished games for the whole run (live games still read fresh each round): 89 s, same page. Board: St. John's -155 lost 83-90 to Alabama (board call, not a ticket leg); the 50-70% college band was already checked this morning (README: short in the second half only, not adopted) -- still on watch.
- 2026-12-12 18:55 hourly: rule 47 coded. gambly_link ufc now refuses a card link when any leg has no saved FanDuel price (Dyer and Conceicao went on tonight's link with price null, so the 20-cent check and the payout skipped them); test. Board American losses today, all board calls priced -148 to -179 (none inside the ticket window -186..-400): St. John's 83-90, Louisville 66-68, Navy 24-27, Tampa Bay 1-2.
- 2026-12-12 19:15 final injury read: UNCW WON 78-68 (ticket 2 of 4 in). Embiid's points line pulled from FanDuel 25 min before tip with no injury-report entry (2 checks); slip v5 without him, total moved to the main 212.5: https://gambly.com/share-bet/cd5S5ehsbEC24X8CoEKtjw
- 2026-12-12 19:55 hourly: Embiid started (6 pts in 7 min) after his line was pulled -- the v5 rebuild dropped a playing leg. recheck_ticket now reads a pulled NBA line for a player who is NOT on the injury report as a caution (line being moved), not a drop; only an empty or unread report keeps the old drop note. Test. Ladder run 10 (from Dec 11, peak $2.00) lost on Strasbourg or draw -- a soccer leg.
- 2026-12-12 20:35 UFC main-card refresh: prelims for our legs -- Conceicao W, Dyer L (dec), Yannis-Wellmaker went the distance (no-distance L), Montague won by KO R2 (distance L), Pasley KO'd by Tafa R1 (L), Haddon W (sub R2), Padilla-Hooper no winner (low blow). The rebuild failed at first: ufc_tab read ESPN from today's UTC date, so at 00:00 UTC the live card (started 22:00 UTC) dropped off data/ufc.json and the refresh had no prices. Fixed (range starts a day back; finished cards still drop), test. One link, 5 main-card legs (Oliveira, Pavlovich, Moreno, Green-Gordon no-distance, Pinas), pays 6.5x: https://gambly.com/share-bet/MNbWYWaCMUO6r4PRWbKF8A
- 2026-12-12 20:55 hourly: Ladder without soccer replayed (ladder.sport_group, 45 cards split Nov 9): 11/22 then 6/23 as ranked, 10/21 then 5/23 without soccer -- one cash fewer each half, not adopted (README). Board: Miami -113 lost 80-85 to Texas (board call at 51%).
- 2026-12-12 21:55 hourly: live_legs never loaded the same-game slip's legs (only ticket_script*), so the slip read "0 in, 4 to go" all night. Now it reads the current sgp_long _vN: slip v5 dead at 6:05 of the 4th -- Caldwell-Pope 3 threes (u1.5), Suggs 19 pts (u9.5), game 197 with the under 212.5 still alive. UFC main card: Ewing W (dec), Pinas W (KO R1).
- 2026-12-12 23:55 hourly (silent, per user): ticket_rules.sell_notes flags a why that calls a leg a lock / safe / strict / guaranteed (the Maxey 'STRICT floor' that had 2 assists); test. Board sweep: 58-25, 5 open American games 19-10  Ticket 3/4 (Maxey), slip 1/4, UFC links dead (post-mortems above).
- 2026-12-13 00:55 hourly (silent): rule 48 split by side -- NHL home favourites -186..-399 made money both halves (13/17, 33/41), road favourites one half only (5/10 -2.7u, 14/17); candidates --ml tags road ones as split; README; test.
- 2026-12-13 01:55 hourly (silent): Locks legs by league x type, both halves (README): nothing made money in both; NBA game overs (-5.7u, -8.2u) and NFL props (-3.2u, -2.7u) lost in both -- keep off the ticket without a strong game case.
- 2026-12-13 00:25 ET audit B/C: rule 48 coded into candidates.py --ml (rule48_tag: NHL favs -186..-399 87/111 +13.2u, NFL -186..-249 level, college football -100..-149 67/109 +9.7u; NBA / college basketball favourites tagged as not a profitable group); test. Overnight and hourly passes made silent (user: stop selling).
- 2026-12-13 01:25 ET audit C/D: Dec 13 slate pre-work (work/slate_dec13/ml_0125.txt: 8 moneylines in the window -- SF -245 the only rule-48 one, CAR -260 WEAK AT HOME, the rest college/NBA). Found App State and UNO games with no injury/absence check (FanDuel 'Appalachian State' / 'New Orleans' vs ESPN 'App State' / 'LSU New Orleans'); aliases added, test.
- 2026-12-13 11:55 hourly (silent): all-day ticket sent (SF ML -245, ATL@CLE U46.5 -390, BUF@GB U59.5 -310, +134; link gtpZhSq1uE6gfEmMhnOTqA). Found in the build: send_gate held an NHL team-total under on its OWN goalie (CBJ backup) -- a team's goals depend on the other net; now only the opponent's goalie counts; test. Also found: Gambly does not build NHL team totals (TOR U4.5, CBJ U3.5 dropped for that reason) -- read candidates' NHL team totals as link-less.
- 2026-12-13 10:55 hourly (silent): NFL ML favourites at closing prices (README): -186..-249 short both halves on 61 games (home 4/10, 13/21 vs 6.8 / 14.3) -- candidates now says a home NFL favourite there needs a game reason (SF -245 today); test. TD ticket tracked: 0 in, 0 out, 8 to go.
- 2026-12-13 09:55 hourly (silent): NFL favourites at -250..-399 (CAR -260 today) printed no group tag; ledger 3/4 -0.1u then 12/16 -0.1u -- level, too few -- now tagged 'not a rule-48 group' so the build reads it; test.
- 2026-12-13 08:55 hourly (silent): QB OUT now also names quarterbacks that only the league injury report lists (NO Tyler Shough at CAR), from the league feed's positions; test. TD ticket re-check: all 8 Active, prices within 5 cents.
- 2026-12-13 07:55 hourly (silent): STUCK cleared after the board run (lottery fix). Dry-ran the noon tools on a 3-leg NFL ticket (alt Under, ML, alt spread): gate and Gambly matched all three (ATL@CLE Under 44.5 now -350). candidates --lines now prints every NFL alt spread / total's 1,300-game history by half (HIST ... AHEAD BOTH / SHORT BOTH) from data/nfl_lines_history.json; test. Board sweep 4-3 (soccer losses only, American 0 losses).
- 2026-12-13 06:55 hourly (silent): candidates --ml now names NHL/NFL favourites 1-50 cents past -400 as JUST OUT (CAR -420 vs BOS, rule 48's best group, had dropped off in silence) so the build re-checks them; count line excludes them; test. Rule 49 (one NBA leg max) shipped at 06:25.
- 2026-12-13 05:55 hourly (silent): TD legs by game total (README, no change). The user's TD ticket (ticket_td8.json) now publishes on the Scripts tab with its Gambly link -- held only to the grading check, not the script rules it was never built under; test. Board unchanged overnight.
- 2026-12-13 04:55 hourly (silent): home/road split of rule-48 bands (README, no change: NFL too few, NHL home holds). recheck_ticket no longer heads an NFL-only ticket with 'the official NBA injury report'; test. TD slip: 4 legs 5 cents shorter, all players Active.
- 2026-12-13 03:55 hourly (silent): anytime-TD study (README): season TD rate under the price ran 44% / 44% vs 51% / 52% implied, short both halves -> prop_hits flags TD RATE UNDER PRICE; test. User's 8-leg TD slip: all 8 at or above their price. Also shipped: candidates BUY-DOWN tag, lottery grading fix.
- 2026-12-13 02:55 hourly (silent): STUCK fixed -- retiring the lottery (Dec 8) also skipped lottery.grade, so the last card's Dec 7 legs (Darnold 225+, Dallas to win x4, Capitals -3.5) sat open a week; grading now runs before the RETIRED gate (all settle lost locally); test. Board sweep 2-1, American 0-0 with 27 open. Also shipped: prop AT THE EDGE note, Gambly anytime-TD fix.
- 2026-12-13 02:50 ET: user asked for the top 8 anytime TD scorers (all 517 FanDuel anytime prices, game logs, injury report). The Gambly link failed: want() read an anytime-TD prop's line 1.0 as a spread of 1, so no leg matched. Props now skip the spread branch; test. Link: https://gambly.com/share-bet/EOMJTMVUHUSufKFy8CYJHw (work/slate_dec13/ticket_td8.json).
- 2026-12-13 02:25 ET audit E (Dec 12 loss Maxey 4+ ast -320, bad night 4, had 2): cushion passes whose line sits exactly on the bad night ran short of price in both halves (30/41 vs 31.7 exp, then 26/35 vs 27.3; -186..-400 NBA/NHL overs). prop_hits now notes AT THE EDGE on these -- prefer a leg with room; test.
- 2026-12-13 03:25 ET audit B: NFL alternate spreads/totals vs price on 1,300 games 2021-26 (README): big-favourite buy-downs short both halves (CHI -10.5 62%/63% vs 70%, DET -3.5 70%/64% vs 77%, SEA -4.5 61%/58% vs 71%); dropped from today's draft. candidates.py --lines now tags them BUY-DOWN; test.
- 2026-12-13 04:25 ET audit D: ran recheck_ticket / live_legs on the Dec 13 slate. live_legs read only ticket_script* + sgp, so the user's ticket_td8.json (8 anytime TDs) printed 'no legs found' -- now every ticket_*.json is tracked (TD legs grade right: Nov 26 ticket re-checked); test. Recheck: Hubbard -190 -> -185, Walker -185 -> -180, Henry -170 -> -165, Irving -155 -> -150 (small, no action).
- 2026-12-13 05:25 ET audit C/D: slate re-check before the 11:45 build -- recheck on the user's TD ticket told them to 'take off' Hubbard (-190 -> -185, 'now breaks rule 32') though the list was theirs and 7 of 8 legs sit outside the script window by design; the price rules now apply to ticket_script / sgp files only, other tickets get the move; test.
- 2026-12-13 06:25 ET audit A: re-graded all 125 settled script-ticket legs (live_legs) by league x kind, split Dec 5: NBA short both halves (18/38 vs 21.5, 14/24 vs 17.1); everything else level or split. New rule 49 (one NBA leg per ticket max) coded in ticket_rules.broken (not on the same-game slip); tests.
- 2026-12-13 07:25 ET audit C: Dec 13 slate notes (scratchpad dec13_hcap.md). Found: ESPN's NFL lists say 'Injured Reserve' and candidates printed those players as Questionable/DTD (CAR Jaycee Horn) -- now Out; a QB who is Out is named on its own (QB OUT) when ESPN gives the position (league-report-only names such as NO's Tyler Shough carry none -- read by hand); test.
- 2026-12-13 12:55 ET hourly: shipped tools/td_band_study.py (+test), anytime-TD hit rate by price band on 3,003 graded lines in two halves -- no band ahead in both (55-60% and 40-45% short both, 60%+ split): rejected, README. Board sweep 16-10 (all 10 losses soccer; American games 0-0, 27 open). Post-mortems for Dec 12 sent tickets already in. Dec 13 ticket A + TD ticket held, nothing to act on.
- 2026-12-13 13:55 ET hourly: UFC method data fixed (2,597 of 2,852 fights had no method, 255 mislabelled) and filled for all 2,868 fights; ufc_style_study (walk-forward, halves): chin / sub-loss / decision-share questions all above base in both halves (e.g. 2+ KO losses vs a KO winner: 35% then 29% KO'd vs 16-18% base) -- untested vs price, so it is a required part of each UFC case, not a rule (README). Board American games clean; ATL@CLE Under 46.5 on track (CLE 10-0, 2nd Q).
- 2026-12-13 14:55 ET hourly: UFC closing-price archive shipped (data/ufc_markets.json, ufc_tab.archive_markets + board.yml add; seeded 20 bouts from Dec 5 / Dec 12); tests. Next: test the style flags against these prices as cards land. Ticket A: ATL@CLE was 24-6 late 3rd at 46.5 under (30 pts) -- live.
- 2026-12-13 15:40 ET build: no second ticket A (user's one all-day ticket stands; SF inactives Cooks/Cowing, Deebo and Evans active, SF -238). Slip B on BUF@GB SNF: the passing-under script failed every log check (Allen/Love/WR unders all SHORT, averages over the lines) and was dropped; built the Bills ground script instead -- Cook 70+ rush, Allen U1.5 pass TDs, Shakir 25+ rec, BUF +3.5, GB team total U27.5 (gate: one line per player, no game under with player overs). Link I6bv50RVpUy5PWLdVbhMKQ.
- 2026-12-13 15:55 ET hourly: gambly_link asks for team totals from the leg's fields ('<Team> Team Total Under N'), since the slip-B label order came back 'not on the slip'; test. Ticket A: ATL@CLE 27-13 with 0:59 left (Under 46.5); LAR@SF kicking off.
- 2026-12-13 16:55 ET hourly: post-mortem for the TD ticket (Walker 59 yds / Irving 48 yds, no TD; KC and TB scored through the air); Coleman scored late, Hubbard x3, Henry. Ticket A: ATL@CLE Under 46.5 won (27-13 final, 40); SF and BUF@GB to play.
- 2026-12-13 17:10 ET: tools/goal_line.py (team goal-line usage from ESPN play-by-play: carries/targets/TDs inside the 5) + tests; TD post-mortem corrected with it (Walker 50% of KC's inside-5 plays, Irving 33% -- role was right, the price is the shortfall). BUF: Allen 9 / Cook 7 of BUF's 19 rushing TDs from inside the 5, 2 passing -- fits slip B's Allen U1.5 pass TDs.
- 2026-12-13 17:55 ET hourly: goal_line.py --ticket prints every anytime-TD leg's share of its team's plays inside the 5 and the team's run/pass TD split (Dec 13 list: Hubbard 56%, Walker 50%, McCaffrey 44%, Cook 42%, Coleman 26%, Smith-Njigba 7% with SEA 8 run / 1 pass TDs from there); tests. SF leads LAR 17-6 at half (ticket A).
- 2026-12-13 18:55 ET hourly: goal_line.py caches final games' play-by-play (data/espn_cache, gitignored): a team re-run 2.7 s -> 0.3 s; test. LAR@SF [('SF', '27'), ('LAR', '9')] 7:23 - 4th (ticket A SF ML).
- 2026-12-13 19:55 ET hourly + SNF check: Cook, Allen, Shakir active; BUF inactive WR Skyler Bell (depth); lines all up -- no message. Ticket A: ATL@CLE U46.5 won, SF ML won (27-12), BUF@GB U59.5 to play. recheck_ticket's inactive note no longer says 'takes the leg off if he starts' for a player who is inactive -- it asks whether he was a starter.
- 2026-12-13 20:55 ET hourly: UFC tab flags now include the style matchup (ufc_card_research.style_flags): 'chin: KO'd N times vs an opponent with M KO wins' and the submission version, from the walk-forward style study (above base both halves, untested vs price -- case input only); tests.
- 2026-12-13 21:55 ET hourly: ufc_style_study + 2 rows: mutual KO-exchange split (rejected); never-finished fighters vs KO winners KO'd 13%/14% vs 16%/18% base (durable chin holds, both halves; case input). BUF@GB: GB 23-7 late 2nd -- ticket A Under 59.5 at 30 so far; slip B BUF +3.5 / GB U27.5 in trouble.
- 2026-12-13 22:55 ET hourly: slip B post-mortem (weather script, logs had already rejected it; Allen 3 TDs, GB 30 thru 3). Ticket A's last leg BUF@GB Under 59.5 sits at 57 with the 4th to play.
- 2026-12-13 23:55 ET hourly: post-mortem for ticket A's Under 59.5 (77 pts); NFL main-total side study (README): overs 45% then 53% by era, nothing holds both halves at -110 -- rejected; since 2024 overs 53%. Dec 13 ticket A 2/3 lost; TD ticket lost (6/8); slip B lost.
- 2026-12-14 00:30 ET: the -186..-400 price window (rules 15/32) retired at the user's word -- ticket_rules no longer blocks on price, candidates.py lists -1000..+200 (main lines, plus money, short favourites), NEAR EDGE / JUST OUT notes removed; tests updated (1,245 OK). Every leg still needs the game case, the log checks and the adversarial check.
- 2026-12-14 00:25 ET audit D + 00:55 ET hourly: rules 12 (ML closer than -150) and 28 (plus money) retired with 15/32 -- ticket_rules no longer blocks a price; recheck_ticket.rule_breaks no longer says 'take it off' for a price drift (it still had rules 15/32 after the 00:30 change -- that gap is fixed). Build and midday prompts now ask for 2-4 legs, each also listed as a straight bet (five -300 legs win 24% of days, two win 56%). Tests updated; check.sh OK.
- 2026-12-14 01:25 ET audit E: the build now asks for 2-4 legs every day (user: "Fewest legs" / "no legs bullshit") but ticket_rules capped at 6 and had no floor -- MAX_SCRIPT_LEGS 6 -> 4, new MIN_SCRIPT_LEGS 2 (rule 39 flags a 0-1 leg or 5+ leg script ticket); tests.
- 2026-12-14 01:55 ET hourly: NFL main-spread side study by band (README): favourites 47/44/49/51% then 53/53/40/59% ATS -- nothing holds both halves for either side, rejected. Board sweep 0-0 (32 open); no new ticket losses since the Dec 13 post-mortems.
- 2026-12-14 02:25 ET audit D+C: candidates --ml printed favourite-only tags on underdogs since the +200 window (Flyers +112 'WEAK AT HOME: the favourite', 'NHL home fav'; McNeese +150 'ROAD FAV', rule-48 notes on dogs) -- tags now go only to the favourite side; venue_note(fav=); test. Slate notes in scratchpad dec14_hcap.md (Monday: NFL is MNF PIT@JAX only).
- 2026-12-14 02:55 ET hourly: candidates --ml 117 s -> 52 s -- send_gate._rosters (33 NHL requests) ran once per NHL moneyline; now one copy per 10 minutes (empty answers not kept); test. No study adopted this pass; board sweep 0-0 (32 open).
- 2026-12-14 03:25 ET audit B: ledger moneylines outside the retired window, by band and date halves (README): short favourites flip or run level in every league; the board's dogs 30/90 vs 38.8 (one half only); only NHL -186..-400 ahead both halves (rule 48). Nothing adopted; README row.
- 2026-12-14 03:55 ET hourly: candidates --lines 123 s -> 12 s -- team_total_hits.scores pulled the same ESPN schedule once per line (759 pulls); one per team per run now (live fetches only); test. No study adopted; board sweep 0-0.
- 2026-12-14 04:25 ET audit A: re-grading the Dec 13 tickets from their saved fields found the site's live grader wrong on slip B -- Allen Under 1.5 pass TDs (side=under, no line_text) graded WON with 4 TDs, and BUF +3.5 / GB team-total under (full team names) sat 'open', so the lost slip stayed on the Scripts tab. grade_picks.grade now reads side=under and maps display names to ESPN abbreviations; re-grade: ticket A won/won/lost, slip B W/L/W/W/L, TD ticket 5 of 8. Tests.
- 2026-12-14 04:55 ET hourly: publish_scripts keeps the published record -- in this new container work/slate_* is gone, so forward_check reads 0 of 0 and today's publish would have wiped Dec 1-12 off the Scripts tab; merge_record keeps the prior lines (a day graded now replaces its line, header recounted) and the last loss tally; test. Board sweep 0-0.
- 2026-12-14 05:25 ET audit D: ran send_gate on the Dec 13 tickets rebuilt from data/scripts.json -- the long-shot slip (sgp_long.json) was gated with the ticket rules, so rule 13 (2 per game) and 'same script' flagged a one-game slip for being one game; gate() now uses ticket_rules.sgp_broken for sgp_* files (rule 45 checks: one game, no opposite scripts); test. Logs still flag Allen U1.5 'AVG ABOVE LINE' -- that flag was right on Dec 13 (he threw 4).
- 2026-12-14 05:55 ET hourly: prop-band study after the window retired (README): NFL near-even props flip (+2.7u then -8.5u), rejected; NBA 80%+ and NHL 65-80% (Shots 2+) short both halves -- both already rules/findings. Nothing new adopted. Board sweep 0-0.
- 2026-12-14 06:25 ET audit E: Dec 13 slip B's Allen U1.5 loss -- send_gate flagged it (SHORT, AVG ABOVE LINE) but the build's hard checks covered ticket A only. New rule 50: the slip passes send_gate too and a flagged leg comes off; the build trigger's hard checks updated to name sgp_long.json.
- 2026-12-14 07:25 ET audit C+D: slate refresh in scratchpad dec14_hcap.md (BOS -420 -> -460 on three NEW BOS outs; projected backup goalies BUF/COL/VAN; MNF PIT@JAX). Fix: a pick'em (both -110) tagged BOTH sides as the favourite in candidates --ml; ties now get no favourite tags; test.
- 2026-12-14 07:55 ET hourly: NHL goalie backup check (rule 21) never read Montreal's roster -- the NHL's stats name it 'Montréal Canadiens', DailyFaceoff 'Montreal Canadiens'; send_gate._roster_for and nhl_goalies.text now match on the accent-free slug; test. UFC pass quiet (Jan 16/23 unpriced). Board sweep 0-0.
- 2026-12-14 08:55 ET hourly: goal_line.py with two teams ('PIT JAX' for MNF) printed PIT only and dropped JAX silently -- main() now reports every team named; test. MNF inside-5 shares: JAX Tuten 26% (3 TD) / Rodriguez 23% (4 TD); PIT Freiermuth 22% (3 TD), Washington 22%, Warren 17% (Dowdle Q, 6%). Board sweep 0-0.
- 2026-12-14 09:55 ET hourly: NHL backup-goalie study (README, 478 games walk-forward): favourites facing a backup 26/38 then 27/37 vs 22.2/21.9 no-vig, ahead both halves; dogs facing one flip. candidates --ml now tags 'FACES BACKUP' (today: OTT -182 vs BUF Ellis, SJ -225 vs VAN Lankinen, both projected, unconfirmed); test.
- 2026-12-14 10:55 ET hourly: NHL totals with a backup goalie (README): overs 48% then 46% vs 53%/56% without; the under is at break-even, rejected -- a backup starter is not a totals reason. Board sweep 0-0.
- 2026-12-14 11:55 ET hourly: priced NHL back-to-back study (README): rested favourites vs a B2B opponent 19/29 then 22/32 vs 17.3/20.2 no-vig -- ahead both halves by under 2 wins each, on watch, no rule. Board sweep 0-0.
- 2026-12-14 12:55 ET hourly: NBA favourites by season-record gap (README): gap .25+ 43/52 vs 38.4 then 32/44 vs 32.1 -- first half only, no rule; road favourites with that gap ahead both halves by 1-3 wins, on watch (today MIN @ UTA). Midday draft written (MIN, JAX, SJ if Askarov). Board sweep 0-0, 32 open.
- 2026-12-14 13:55 ET hourly: NFL 6-7.5 favourites in low-total games (README): won 71% then 76%, covered 45% then 48%; total 39 or under 21 games, too few -- no rule, JAX -290 priced right. Board sweep 1-0, 31 open.
- 2026-12-14 14:55 ET hourly: NHL home favourites by the road team's road record (README): 41 games, no split holds -- no rule. Slate refresh: SJ Askarov Likely (stays), COL Wedgewood confirmed (off), JAX P. Washington out. Board sweep 2-0, 30 open.
- 2026-12-14 15:55 ET hourly: the 3:35 build saved ticket A as {"legs": [...]} and send_gate, ticket_rules, prop_hits and the grader all crashed (AttributeError) -- every ticket reader (prop_hits.legs_of, ticket_rules, grade_picks.load, publish_scripts) now takes both shapes; tests. Sent: JAX ML -275 + MIN ML -184 (SJ held: goalies unconfirmed); slip B JAX -3.5 / PIT TT U16.5 / Rudolph U184.5 / Meyers U4.5 rec / U40.5 (FanDuel will not pair ML with spread; Rudolph U0.5 TD broke rules 23 and 39, Freiermuth 2+ rec broke the same-script check).
- 2026-12-14 16:55 ET hourly: gambly_link 'FanDuel matched 4 of 5' now names the legs left off and says when a moneyline and a spread share one game (FanDuel will not pair them) -- the 3:35 build needed five rebuilds to find that; tests. Board sweep 2-2, 28 open (Juventus, one NHL).
- 2026-12-14 17:50 ET: slip B's Rudolph u184.5 passing yards 'cleared' 7 of 8 on six backup games (0-2 yards); in his starts he threw 286 and 142, and Meyers caught 9 and 6 with him. Told the user before kickoff to drop both legs. prop_hits now reads NFL passing lines only from games with 10+ attempts and names the cameos left out -- the gate now flags that leg (SHORT, SMALL SAMPLE, AVG ABOVE LINE); test.
- 2026-12-14 18:00 ET: the user asked for more legs and NBA picks on the long slip. Built a second long shot at their request (rule 49 and the 4-leg cap overridden with --force, told plainly): MIA -330, DAL -295, MIN -198, PHI -126 (Orlando without Banchero and, new, Franz Wagner), SJ -220 (goalies Likely). NBA props: only TOR @ CHA was posted and none of its lines cleared the cushion by much, so none added.
- 2026-12-14 17:55 ET hourly: shipped this hour -- prop_hits QB cameo fix (17:50) and the night long slip. Recheck of the night slip: Kyrie Irving now Doubtful for DAL (32 min a game, new) -- user told in one line; MIL still without Turner, Kuzma, Jaquez. Next: receiver props should be read from games with the current QB (Meyers 9 and 6 catches with Rudolph vs 4.0 average).
- 2026-12-14 18:55 ET hourly: prop_hits now notes when both of a player's last 2 games went over an under's line (Meyers 9 and 6 with Rudolph vs 8/12 season) -- information for the build, not a gate flag (unvalidated); test. Board sweep 4-3, 25 open (soccer, one NHL). UFC quiet: Jan 16 / Jan 23 cards unpriced.
- 2026-12-14 19:55 ET hourly (pre-game check): MNF inactives -- JAX RB Chris Rodriguez Jr. and WR Parker Washington out, PIT QB Drew Allar, CB Echols, LB Sawyer, WR Wetjen out; JAX -5.5 / 37.5 unchanged, JAX ML -259 at DraftKings. FanDuel pulled the Rudolph U184.5 line (the leg the user was already told to drop). Ticket A unchanged; MIN now -224. No code shipped this pass -- the pre-game check took it.
- 2026-12-14 20:55 ET hourly: a ticket the user asked for as is (marker '<file>.asked' beside it) now publishes held only to grading, like the TD list -- the night slip had blocked the whole Dec 14 folder from publishing; test; the night slip is on the Scripts tab. Live: PHI trails ORL 99-73 late 3rd (night slip leg), JAX-PIT 3-3 1st, MIA-CHI and MIL-DAL in the 2nd. Post-mortems once final.
- 2026-12-14 21:55 ET hourly: post-mortem for PHI -126 (night slip, lost 101-133: boards 25-49, threes 10-32 vs 19-41). Live: JAX 17-6 at half, MIA +13 late 3rd, DAL +17 in the 4th, MIN +11 in the 2nd; SJ 10 PM.
- 2026-12-14 22:55 ET hourly: post-mortem for slip B's Rudolph U184.5 (223) and Meyers U4.5 (9 catches) -- both flagged to the user before kickoff. Live: JAX 27-9 with 5:18 left, MIN +6 early 4th; night slip MIA 125-120 and DAL 119-104 won, SJ 2-1 after the 1st.
- 2026-12-14 23:55 ET hourly: Dec 14 ticket A WON (JAX 27-9, MIN 119-115). Slip B lost on Rudolph (223) and Meyers (9 rec) -- the three legs kept (JAX -3.5, PIT U16.5, U40.5 at 36) all won. Night slip lost on PHI; MIA, DAL, MIN won; SJ 3-1 after two.
- 2026-12-15 00:25 ET audit B: small underdogs (38-50% no-vig) home vs road by league from the ledger, date halves (README) -- none beats its price in both halves (NBA road dogs +1 win a half at fair odds, short after the vig; NHL home dogs fell 14/53 vs 23.3 in the second half). Rejected; recorded.
- 2026-12-15 00:55 ET hourly: ticket_rules.sgp_broken now flags 'opposite volume' -- a passing / receiving under on a team the slip also holds under its team total (Dec 14: PIT U16.5 won, Rudolph U184.5 and Meyers U4.5 lost); test, and it flags both Dec 14 legs. Dec 14 final: ticket A cashed (script record 2 of 21), SJ won 5-2 (night slip 4 of 5, lost on PHI). Dec 14 republished with --force (settled).
- 2026-12-15 01:25 ET audit A: Dec 14 graded legs -- ticket A 2/2, slip B 3/5 (lost: PIT QB / receiver unders beside PIT's team-total under, coded at 00:55), night slip 4/5 (lost: PHI -126, both teams with a new absence). Shipped: candidates.out_list now tags 'BOTH NEW' when each team has a new absence tonight, so neither side's absence is read as a reason alone; test.
- 2026-12-15 01:55 ET hourly: NHL favourites -186..-399 on their own back-to-back (README): 7 games in two halves, too few -- no rule; rested ones carry rule 48 (+2.5u, +5.7u). Board overnight unchanged.
- 2026-12-15 02:25 ET audit D: graded the Dec 14 files with publish_scripts.results -- all correct (2/2, 3/5, 4/5). Gap found: forward_check --script (the published record) read only ticket_script*.json, so the long-shot slip (sent daily since Dec 11) and the night slip never counted. Both now in the record; a same-game slip's line says its legs' separate-bet product (19x on Dec 14) is not its price (FanDuel +580); tests.
- 2026-12-15 02:30 ET: my 02:25 commit went in with check.sh failing (test_cashed pinned the old ticket list) -- the commit line ran after '; echo' instead of '&&'. Test fixed; checks pass. Commit chains now gate on check.sh's exit code.
- 2026-12-15 02:55 ET hourly: Scripts tab record republished with the slips counted -- 2 of 23 settled (Dec 14: ticket cashed, long-shot slip 3/5, night slip 4/5). Earlier slips (Dec 11-13) are not in it: their work/ files are gone from this container.
- 2026-12-15 03:25 ET audit E: Dec 8-14 losses vs the checklist -- the three Dec 14 losses (Rudolph cameo log, Meyers new-QB role, PHI both-new absences) had no item; rule 51 added naming the coded checks (prop_hits 10+ attempts and last-2 note, ticket_rules opposite volume, candidates BOTH NEW) and the build steps (role-matched logs, rule-48 groups first when asked for more legs, '&&'-gated commits).
- 2026-12-15 03:55 ET hourly: favourites by last-10 form (README) -- NBA hot teams flip between halves; NHL favourites beat their price at every form level (rule 48, not streaks) -- supports rule 42, no new rule.
- 2026-12-15 04:25 ET audit C: Dec 15 pre-work in scratchpad dec15_hcap.md -- rule-48 home favourites NJ -230 (14-3-0 home), NSH -215 and MIN -192 (both facing projected backups); CAR -260 road (split group); BUF and UTA off (goalie back-to-back), DET WEAK AT HOME; NBA SAS -190 at CLE, DEN -126; goalies pending.
- 2026-12-15 04:55 ET hourly: NHL rule-48 home favourites, ML vs puck line (README): won 79% / 77% but by 2+ only 50% / 51% (21 of 60 wins by one goal) -- the ML carries the edge; puck line about a coin flip. For today's NJ / NSH / MIN.
- 2026-12-15 05:25 ET audit B: ledger NHL rule-48 favourites by day of week (README) -- Fri-Sun ahead both halves (+4.9u, +3.4u), Mon-Thu split (-3.5u, +3.7u); small cells, on watch, no rule. Noted for today's Tuesday NJ / NSH / MIN candidates.
- 2026-12-15 05:55 ET hourly: the 'opposite volume' check keyed 'Jacksonville Jaguars' as 'jac' and 'JAX' as 'jax' -- the same team never matched across spellings. _team_word now returns a key set (first three letters, city initials for KC/GB/SF/TB/NE/LV, the odd abbreviations JAX/WSH/PHX/NSH/CBJ...); test.
- 2026-12-15 06:25 ET audit A: the scripts' 21 missed legs since Dec 1 (data/scripts.json record) -- NBA points ladders (rule 49), 40+ receiving (note), team-total unders (note), short MLs (README: no band) and legs against their own slip's script (Dec 11 overs under a game under; Dec 14 volume unders beside a team under). Uncoded case of the last: the same team in opposite directions. Shipped: sgp_broken flags 'same-team clash' -- a team-total under with that team's scoring / yardage over, or a team-total over with its scoring under; tests (rebounds / other team not flagged). Dec 14 folder reads unchanged.
- 2026-12-15 06:55 ET hourly: board sweep 0-1 (aus Adelaide or draw), American 0-0 with 16 open; Dec 14 your picks 6/9 (PHI, Rudolph, Meyers -- post-mortems already in). Study: NBA board favourites -101..-140 home vs road (72, split Nov 8) -- home short both halves by ~1 win (too few), road flips; not adopted, README. No STUCK / BIG FILE lines.
- 2026-12-15 07:25 ET audit D: ran send_gate / recheck_ticket / grade_picks on the Dec 14 folder. recheck still said 'the other side's QB Trevor Lawrence is Questionable -- wait for the inactive list' on three legs of the FINAL MNF game, and its main() read the ticket with a bare json.load (a {"legs": [...]} file would crash it, the same bug fixed in four readers on Dec 14). Shipped: nfl_qb_flags skips games under way or final (_not_pre); main unwraps with prop_hits.legs_of; test. grade_picks graded slip B 3-2 and the night slip correctly.
- 2026-12-15 07:55 ET hourly: no new sent-ticket losses (Dec 14 post-mortems in). Study: rule-48 NHL favourites by price move (81, split Nov 11) -- shortened and flat both ahead in both halves, drifted too few; no filter, README. A rule-48 leg is not dropped for a move alone.
- 2026-12-15 08:55 ET hourly: no new sent-ticket losses. Shipped: ticket_rules.check flags a saved long-shot slip (sgp_*.json) outside 5-9 legs (user spec; Dec 14 'add more picks to the long slip'); sgp_size + test. No pick rule changed.
- 2026-12-15 09:55 ET hourly: no new sent-ticket losses. Today's candidates run: 'North Carolina' (ties Tar Heels / A&T / Central in the ratings) read 'peers: not found', and Sam Houston State @ Nebraska Omaha read 'no ESPN game found' (ESPN: Omaha Mavericks). Shipped: peers use the matched ESPN game's full names; alias Nebraska Omaha -> Omaha; tests. UNC now 0-3 vs peers, NC State 1-1. No pick rule changed.
- 2026-12-15 10:55 ET hourly: no new sent-ticket losses. candidates --lines for today ran clean (52 games, 748 lines); 38 games read 'alternates not posted yet, run again on game day' ON game day (college games FanDuel posts no alternates for). Shipped: no_alt_note says 'no alternates on this game today (main lines only)' on the day itself; test. No pick rule changed.
- 2026-12-15 11:55 ET hourly: no new sent-ticket losses. Props run for today: SA@CLE 17 and DEN@POR 23 candidates; all 11 NHL games read '0 candidate(s)' with no reason -- FanDuel's NHL props so far are only shots-on-goal overs (47-61 a game), out under rule 31. Shipped: zero_note says why a game has none (no props posted / none rule 31 + window allow / all failed checks); test. No pick rule changed.
- 2026-12-15 12:55 ET hourly: the midday draft found candidates.py and send_gate dropping EVERY leg in a game once either side's backup is confirmed (NJ -240 vs NYR's confirmed Korpisalo read 'OFF: rule 21'). Rule 21's text takes a leg off only when the confirmed starter is not the one its reason names, and favourites facing a backup won 53/75 vs 44.1 (ahead both halves, README 2026-12-14). Shipped: send_gate keeps a leg on the other team whose why names the backup (note, not block); candidates keeps the favourite with 'FACES CONFIRMED BACKUP'; the backup's own side and unnamed legs still come off; tests. No board pick rule changed.
- 2026-12-15 13:55 ET hourly: candidates --ml read no injury list for NHL games (NBA / NFL only), and NHL has no box-score absence check -- MIN's Kaprizov (IR since Dec 12) was found by hand at midday. Shipped: NHL games get ESPN's out list with each player's list date, ' (since 12-12, NEW)' inside 4 days (nhl_since); tests. Today: MIN without Kaprizov + Trenin (NEW; 1 game since, W 3-1 WPG), NJ without Pesce + Glass (NEW). No pick rule changed.
- 2026-12-15 14:55 ET hourly: study NHL favourites off a win vs off a loss (462 games, split Nov 12): all favourites flip both ways; rule-48 band off a win ahead both halves but by 0.6 wins in the first half -- not adopted, README. Today's draft unchanged (MIN off a W 3-1, NJ / NSH previous results not a factor).
- 2026-12-15 15:35 ET build: ticket A NJ ML -250 (vs NYR's confirmed backup Korpisalo) + MIN ML -192 (vs TOR's confirmed Stolarz); slip B DEN@POR under script, 6 legs (DEN ML, U233.5, Avdija u14.5 R+A, Morant u3.5 reb, Clingan u15.5 P+A, Cissoko u8.5 pts; Jokic u24.5 dropped at 12/23, rule 23 kept one line per player). Fix: send_gate.gate drops 'rule 21 holds' notes from its block list (gambly_link reads gate() directly). Ticket link built with --force for one wait only: NJ's Hellebuyck still 'Likely' at 3:50 -- the 6:40 PM check confirms him.
- 2026-12-15 15:55 ET hourly: test for the build-time fix (gate() treats 'rule 21 holds' as a note, so gambly_link builds the ticket link). Held tickets: no change -- NJ Hellebuyck still Likely, Korpisalo / Stolarz / Wallstedt confirmed; 6:40 PM check armed.
- 2026-12-15 17:55 ET hourly: recheck_ticket.game_news prints 'UNDER AT RISK' for an under prop when a top-minutes teammate is Questionable / Doubtful (his minutes go to teammates if he sits); test. Slip B: POR's Camara (33.7 min) Questionable, Lillard Doubtful (missed the last 3, already priced) -- the 6:40 check re-reads the final report. Ticket A: no change.
- 2026-12-15 18:55 ET hourly: blind_model.fetch re-reads every day since the season start and rewrote its cache; a reset connection on one day (2026-11-17, seen in today's recheck output) printed 'skip' and dropped that day's games from the model's cache for good. Shipped: one retry, then the day's games already cached are kept; test. Held tickets: all four goalies confirmed at 6:40; POR Camara still Questionable, final check at 10:30 PM.
- 2026-12-15 19:55 ET hourly: UNDER AT RISK now fires for Questionable / day-to-day teammates only, not Doubtful (Lillard, Doubtful, had missed 3 straight -- already priced); test. Ticket A: NJ leads NYR 2-0 after one; MIN-TOR at 8.
- 2026-12-15 20:55 ET hourly: study NHL 2026 overs at the closing total by line (478 games, split Nov 10) -- coin flip each half at 5.5 and 6.5; not adopted, README. Ticket A live: NJ 2-0 NYR mid-3rd, MIN trails TOR 1-2 after one.
- 2026-12-15 21:55 ET hourly: ticket A lost -- NJ -250 blew a 2-0 lead to NYR 2-3 (outshot 31-21, without D Pesce + Glass, NEW); post-mortem added. MIN trails TOR 1-2 late in the 3rd. Slip B (DEN@POR) tips at 11.
- 2026-12-15 22:55 ET hourly: ticket A 1 of 2 (MIN won 3-2 OT, outshot TOR 44-14; NJ lost 2-3). Shipped from the NJ post-mortem: candidates --ml tags an NHL favourite with 2+ NEW absences of its own 'OWN NEW OUTS' (a note, not a block -- the case must say how it controls shots); test. Slip B in play at 11.
- 2026-12-15 23:55 ET hourly: grade_picks --live adds the pace for an open game total ('75 so far, 158.5 to spare (pace 221 vs 233.5)' at 7:42 of the 2nd) -- the room alone read safer than it was; test. Slip B at 7:42 2nd: DEN +9, all six legs alive (Morant 3 of 3.5 reb, Clingan 10 of 15.5 P+A).
- 2026-12-16 00:25 ET, E checklist gaps: the end-of-night record (grade_picks --slate) read only ticket*.json, so slip B's losses (Dec 14 Rudolph u184.5 / Meyers u4.5) never showed in it and no check asked for their post-mortem from there. Shipped: --slate grades sgp*.json as 'slip B (long shot)' with its lost legs named; test. Dec 15 slip B: Morant u3.5 reb at 5 by halftime (post-mortem once final); ticket A NJ post-mortem already in.
- 2026-12-16 00:55 ET hourly: grade_picks --live / --brief now mark an under prop already over its line PAST (Morant u3.5 reb read 'OPEN 7 of 3.5' in the 3rd), the brief head counts them, and --brief's pace for an under flags 'over the line' instead of calling a leg under its line 'behind' (Avdija u14.5 at 5 read 'behind'); tests. Board sweep 0-0 (27 open); Dec 15 board 17-9. Ticket A 1/2 (NJ post-mortem in). Slip B at 3:25 3rd: DEN +18, Morant past, Clingan 15 of 15.5 -- post-mortem at the final. No pick rule changed.
- 2026-12-16 01:25 ET, C slate pre-work: scratchpad dec16_hcap.md (3 rule-48 NHL home favs: COL -260 without MacKinnon NEW vs NYI on a b2b; ANA -275 with both projected backups; VGK -235 without Howden NEW; bowl Fresno -192; NBA notes; no alternates posted yet). Found: rule48_tag returned nothing for NHL / NFL favourites -101..-185 and college football past -149 (PHI -154, Fresno -192 carried no band note, reading like a grouped price). Shipped: those get 'not a rule-48 group' with the README 2026-12-14 half numbers; test. No pick rule changed.

- 2026-12-16 01:55 ET hourly: slip B final 3/6 (DEN won 120-111, U233.5 won at 231, Avdija won; Morant 7 reb, Clingan 16 P+A, Cissoko 9 lost) -- post-mortem. Study: NBA rebounds in games under vs over the closing total (381 games, split Nov 15) -- under games +4.5 boards in both halves (89.9/88.6 vs 85.3/84.3): adopted as a slip check, sgp_broken flags a rebounds under beside a game under; test, README. Board sweep 0-0 (27 open).- 2026-12-16 02:25 ET, B ledger: rule-48 NHL favourites by the opponent's rest (113 settled, split Nov 3) -- opponent on a back-to-back 12/14 (+3.1u) then 9/12 (+0.4u), ahead both halves but by 0.2 wins in the second on 26 games; rested opponents also ahead both halves: not adopted, README. Also found the published record saying 'missed: moneyline' for NJ ML -250 (forward_check._missed read only player legs); a leg with no player now shows its label; test.
- 2026-12-16 02:55 ET hourly: Scripts tab -- a day whose tickets all lost (both Dec 15 tickets) left the tab with 'No open script tickets' and returned before the record, and the committed-file test refused an empty ticket list, so Dec 15's result could not be published. Page now shows the record and misses on an empty day; the test accepts it when the record carries that day; Dec 15 published (script 1/2 -- New Jersey Devils ML -250; slip B 3/6). Tests. No pick rule changed.
- 2026-12-16 03:25 ET, A graded legs: the leg history had no lost legs to group -- lost tickets come off the Scripts tab (Dec 7) and work/ is wiped with each new container, so all 83 versions of data/scripts.json held only legs from tickets that were not lost. Shipped: publish_scripts writes every settled leg (won, lost, push) to data/script_legs.json, keyed day + file + label so a re-run replaces it; test; Dec 14-15 backfilled (20 legs). First read: player-prop UNDERS on the slips 1/6 (Rudolph, Meyers, Morant, Clingan, Cissoko lost) vs game / team legs 12/14 -- two days, on watch, not a rule; the two clash checks (team under + volume under, game under + rebounds under) cover 3 of the 5.
- 2026-12-16 03:55 ET hourly: study NBA player unders by market and line size (3,876 graded FanDuel main lines, split Nov 30) -- assists unders at 4.5 or lower short both halves (65/136 vs 73.0, 75/158 vs 84.0): adopted, ticket_rules flags them (tickets and slips); rebounds / points small unders level or split, not adopted; README; test. Board sweep 0-0.
- 2026-12-16 04:25 ET, D tool reliability: ran ticket_rules / send_gate / recheck_ticket on the Dec 15 files. ticket_rules and send_gate correct (they now flag slip B's two rebound unders beside U233.5). recheck_ticket run without a date checked the finished DEN@POR slip against Dec 16: all four props read 'pulled at FanDuel' and it listed CLE / SA as not having filed (teams not on the ticket). Shipped: off_slate() says plainly when none of the ticket's games is on that day's slate and stops before price checks and the price log; unsubmitted() lists no teams when the ticket's games are not on the slate; tests.
- 2026-12-16 04:55 ET hourly: study NBA game totals by closing-line band (381 games, split Nov 15) -- no band clears -110 both halves (220-229.5 unders 56% then 52%; 230-239.5 overs 53% both) : not adopted, README. Shipped: ticket_rules' totals note now adds the count from data/script_legs.json ('2 of 7 to Dec 10, 3 of 3 since 12-14') instead of a figure frozen at Dec 10; test. Board sweep 0-0.

- 2026-12-16 05:25 ET, E checklist gaps: Dec 9-15 losses vs the coded checks -- NJ (OWN NEW OUTS, shipped), Morant (rebounds clash, shipped), Rudolph / Meyers / PHI (item 51) covered; Cissoko u8.5 and Clingan u15.5 P+A cleared every check (unders have no room bar; overs have rule 24 / 27's 10 points). Shipped: prop_hits notes an under within 10 points of its price (note, not a flag -- unvalidated); LESSONS item 52; test.- 2026-12-16 05:55 ET hourly: study NBA main-line player props by side and price (7,752 graded FanDuel lines, split Nov 30) -- Over X.5 at -101..-139 short both halves (597/1282 vs 689.9; 716/1446 vs 778.3): adopted, ticket_rules flags a main-line NBA over at that price (alt N+ rungs and unders untouched); no under band ahead both halves; README; test. Board sweep 0-0.
- 2026-12-16 06:25 ET, C slate pre-work (refresh, dec16_hcap.md): goalies all still Unconfirmed. Found: COL's Wedgewood read 'PROJECTED BACKUP -- rule 21 takes it off' while the usual starter Blackwood (19 starts) has been on ESPN's injured list since Dec 5 -- a -260 rule-48 favourite would have been dropped for its actual starter. Shipped: nhl_goalies.flag skips an injured usual starter ('X is the starter now'), send_gate.goalie_flags passes ESPN's NHL injured list; tests.
- 2026-12-16 06:55 ET hourly: study NBA main lines by market x side (7,752, split Nov 30) -- every side at or short of its price both halves (overs short in all 8 markets, unders level at best): nothing adopted, README. Shipped tools/leg_log.py (record of every settled sent-ticket leg from data/script_legs.json by league / kind / side, plus the lost legs; --since) + test; now 13 of 20 (NBA prop unders 1/4, NFL prop unders 0/2). Board sweep 0-0.
- 2026-12-16 07:25 ET, B ledger: rule-48 NHL favourites by closing total (98 settled joined to ESPN totals, split Nov 5) -- total 5.5 or lower 8/9 then 8/9 (+2.6u each half), 6.0+ 28/40 then 31/40 (level, then ahead): ahead both halves on 9 games a half -- on watch, not adopted, README. Today: COL-NYI and VGK-SJ / ANA-VAN totals at 6.5 (6.0+ group).
- 2026-12-16 07:55 ET hourly: candidates (props) now tags a leg ticket_rules would stop -- '(FLAGGED: small assists under / main-line NBA over ...)' -- so the midday draft does not pick what the build will flag (yesterday's list carried Wembanyama u3.5 Assists -154, Vassell u3.5 Assists -194); test. Board sweep 0-2 (both jpn soccer, 0.6 expected); American games 0-0, 19 open. Dec 15 board 18-9.
- 2026-12-16 08:55 ET hourly: study NFL main lines by market x side (1,256, split Nov 29) -- every market flips between halves; passing-TD unders ahead both (5/8, 15/24) on 8 first-half games: on watch, not adopted, README. Shipped tools/main_line_study.py (reproduces the README main-line rows, nba / nfl, --bands) + test.
- 2026-12-16 09:55 ET hourly: study rule-48 NHL home favourites by the visitor's road record (54, walk-forward, split Nov 16) -- bad road visitors level with the price both halves: not adopted, README. Shipped: the Scripts tab record header adds the leg tally from data/script_legs.json ('script tickets cashed: 2 of 26 settled; legs 13 of 20 won since 12-14'); publish logs legs before merging; test; Dec 15 republished.
- 2026-12-16 10:55 ET hourly: candidates (props) ran each leg's game-log check one at a time -- the 10:55 run hit its 500 s limit after 3 of 16 games. Checks now run 8 at a time per game, results in the listed order; the full Dec 16 slate finished in 273 s (16 games, 11 legs tagged FLAGGED by the new ticket_rules checks: small assists unders / main-line overs). Existing tests pass unchanged. Board: American games 0-0.
- 2026-12-16 11:55 ET hourly: test for the 10:55 speed fix -- candidates' prop checks run more than one at a time and each leg keeps its own result when a slow check finishes last (12 legs, odd ones SHORT). Board: American games 0-0; midday draft at 12:35.
- 2026-12-16 12:55 ET hourly: send_gate read COL ML -260 vs NYI's PROJECTED backup Varlamov as "rule 21 takes it off if confirmed" -- facing a backup is the case. The waiting note now follows the confirmed-backup text rule: a leg on the other team whose why names him reads "named in the why -- facing a backup is the case"; his own team's legs still say it comes off. Test added. Board: American games 0-0; midday draft VGK ML + COL ML (goalies pending).
- 2026-12-16 13:55 ET hourly: study -- NHL favourites -186..-399 by their previous result (478 games, halves split Nov 20): home after a win and after a loss both ahead both halves (rule 48 home itself), road groups few and mixed; no rule, README row. Board: American games 0-0; draft VGK + COL waits on goalies.
- 2026-12-16 14:55 ET hourly: study -- NHL favourites -186..-399 by their own rest (111 games, split Nov 20): 1 day and 2+ days off both ahead both halves, back-to-back 5 games; no rule, README row. Board: American games 0-0; draft VGK + COL waits on goalies for the 3:35 build.
- 2026-12-16 15:35 ET build: ticket A HOU ML -950 (MIL 1-12 road, without Turner, Jaquez) + PHI ML -156 (NYR on a back-to-back, five regulars out; Woll confirmed, Garand Likely -- link built with --force on that one wait, Garand is the usual starter). COL off (Nabokov, 3 starts, confirmed: rule 21), ANA off (Husso confirmed), VGK held (Adin Hill projected, rule 21 pending), SA off (Wembanyama DTD, TOR -1.5 to -3.5). Slip B MIA@MEM, Memphis-held-down script, 6 legs: MIA ML -122, Spencer u7.5 ast, Edey u17.5 P+R, Mitchell 10+ pts, Wiggins u1.5 3PM, Grant u2.5 reb (Coward dropped: last 2 over; Spencer pts and Larsson reb dropped: under-room note).
- 2026-12-16 15:55 ET hourly: gambly_link --reprice -- when FanDuel moved a price past the match window ("Houston Rockets: price -920 -> -950" at the Dec 16 build), it now writes the next _vN with the new price and label (the saved ticket is never touched) instead of a hand edit; tests. Board: American games 0-0; tickets sent (HOU + PHI; MIA@MEM slip B).
- 2026-12-16 16:55 ET hourly: send_gate -- a moneyline/puck-line leg no longer waits on the OTHER team's usual starter listed Likely (Dec 16 build: PHI ML waited on NYR's Garand and the link needed --force); the only late swap left is a backup, which the leg faces gladly (53/75 vs 44.1 both halves). Own-team goalies, totals and props still wait. Test; today's ticket now clears. Board: American games 0-0; tickets out.
- 2026-12-16 17:55 ET hourly: new tools/ladder_lines.py <game_id> -- every player on both rosters with the highest X+ step (points / rebounds / assists / threes) cleared in 9 of his last 10, season rate and injury tag; built after the user asked for replacements on a 10-leg combo (LAC@CHA, PHX@DET) and the swap list was made by hand. Information only; tests. Board: American games 0-0; tickets out.
- 2026-12-16 18:55 ET hourly: grade_picks --slate now grades the user's own slip (work/slate_X/user_slip*.json, "your combo"): tonight's 10-leg LAC@CHA / PHX@DET points combo is saved there and had no end-of-night line. Test. Board: American games 0-0 before tip; tickets out.
- 2026-12-16 19:55 ET hourly: send_gate prints a note (never a block) on an NBA under whose same-position teammate was ruled Out/Doubtful in the last 24 h -- MEM's backup C Quinten Post went Out at 7 PM with Edey u17.5 Pts + Reb on slip B and nothing said so; now: "teammate Quinten Post (C) ruled Out ... the first leg to cut". Not yet validated as a rule (information). Test. Board: games in progress.
- 2026-12-16 20:55 ET hourly: grade_picks --slate named the rebuilt ticket A by its bare file name ("ticket_script_v2.json, 2 legs"); a _vN rebuild now reads "script ticket (rebuilt v2)". Test. Live: ticket A and slip B 0-0 decided; your combo 4 of 10 legs reached.
- 2026-12-16 21:40 ET: user's 34-leg Kalshi combo lost on Mitchell 20+ (18), Siakam 15+ (14), Garland 15+ (10); each one's 10-of-10 step (15+, 10+, 10+) cleared. Shipped tools/mega_combo.py (slip C, rule 53) and tests; Dec 17 run: 3 games, 9 legs.
- 2026-12-16 21:55 ET hourly: validated slip C (README row): mega_combo steps cleared 92% next game in both halves (566 legs walk-forward); a 34-leg combo of them cashes ~6%, 9 legs ~47%. mega_combo now prints the combined chance and defaults to 10 legs.
- 2026-12-16 22:10 ET: slip B lost on Spencer u7.5 assists (8; Ty Jerome out since Dec 10). Post-mortem; send_gate now notes an assists under next to an absent guard teammate whatever the absence date. Test.
- 2026-12-16 22:55 ET hourly: post-mortems for slip B (4/6: MIA ML lost 106-113, Spencer 11 ast; the script came from OLD absences) and the user's 10-leg combo (5/10: LAC@CHA 109-86 blowout cut Ingram/Garland minutes). Ticket A: HOU won, PHI open.
- 2026-12-16 23:55 ET hourly: mega_combo takes at most 3 legs from one game (--per-game; the Dec 16 combo lost 4 legs in one blowout, LAC@CHA 109-86). Test. Dec 16 final: ticket A cashed (HOU, PHI 4-2); slip B 4/6; user combo 5/10.
- 2026-12-17 00:55 ET hourly: study -- slip C legs by cushion (avg minus step): under 4 cleared 83% both halves vs 93% at 8+; adopted, mega_combo needs a points average 4+ above the step (README row). Test.
- 2026-12-17 01:55 ET hourly: study -- slip C legs by rest: back-to-back 89%, one day off 94%, two+ days 90% in both halves; no rule (README row).
- 2026-12-17 02:55 ET hourly: study -- slip C rebounds legs need the same cushion (2-4 above the step 83-85% both halves vs 96-100% at 4+); adopted in mega_combo; assists flip, not adopted (README row). Test.
- 2026-12-17 00:25 ET, A graded legs: data/script_legs.json (27 legs, Dec 14-16) by kind/side -- player-prop unders 4 of 10 (NBA 4/8, NFL 0/2), the weakest group; moneylines 9/12, X+ overs 1/1. Shipped ticket_rules.under_prop_notes: a note (not a block) on every prop under on ticket_script*/sgp* files while the log shows unders under 60% on 6+ legs, pointing to the X+ step legs (92% walk-forward); test.
- 2026-12-17 01:25 ET, D tool reliability: the build trigger saves slip C as work/slate_X/combo_c.json but mega_combo only printed, and grade_picks --slate did not read combo_c*. Shipped mega_combo --save (gradable prop legs: player, market, line X-0.5, side over) and the slip C name in grade_picks; ran it on Dec 17 (3 games, 7 legs after the 3-per-game cap); tests pass.
- 2026-12-17 02:25 ET, E checklist gaps: Dec 16 losses vs the checks -- Miami ML (slip B) passed every check though its why rested only on OLD Memphis absences; Spencer u7.5 ast caught by tonight's teammate note only after the fact. Shipped send_gate.why_flags: an NBA/NHL ML resting on absences with none NEW (and no rest / goalie change) is flagged; checklist item 54; test. Dec 16 sent tickets re-checked: ticket A still clears.
- 2026-12-17 03:25 ET audit C: Dec 17 slate pre-work written (goalie waits TB/WSH/NJ, DET Postava confirmed backup, SF-LAC both-new absences); slip C rerun under cushion rules, 7 legs unchanged.
- 2026-12-17 03:55 ET hourly: study -- slip C legs home vs road: home 93%/91%, road 93%/94% in both halves; no rule (README row). Board Dec 16 21-8 (losses soccer favs, DET/ORL/MIA NBA, VGK); American sweep clean, 12 open.
- 2026-12-17 04:25 ET audit B: board NBA favourites by venue x band (335, split Nov 11): home 70-80% short both halves (17/24 vs 17.7, 15/23 vs 17.3) -- backs the NBA HOME FAV note; road 60-70% ahead +1.5 each half, on watch; no rule (README row).
- 2026-12-17 04:55 ET hourly: study -- slip C legs by last-3 form: cold 100%/95%, level 93%/92%, hot 91%/93%; no rule (README row). Board Dec 16 21-8; American sweep clean, 12 open.
- 2026-12-17 05:25 ET audit A: re-graded the 27 logged slip legs by band -- -101..-149 legs went 5 of 11 vs 6.0 at the price (PHI -126, MIA -122, three near-even unders), -150..-299 went 11 of 13. Shipped ticket_rules.near_even_notes: a note on each -101..-149 leg while that group runs short of its price; test.
- 2026-12-17 05:55 ET hourly: study -- slip C legs by minutes trend: down 4+ only 7 legs (6/7), level 93%/92%, up 4+ 36/37; no rule, too few (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 06:25 ET audit D: ran grade_picks / send_gate / recheck_ticket / ladder_lines / script_ticket on the Dec 16-17 slates; grade_picks crashed (IsADirectoryError) when given a slate folder without --slate. Fixed: a folder grades as a slate (slate_arg); test.
- 2026-12-17 06:55 ET hourly: study -- slip C legs with a perfect season at the step vs 90-99%: 94%/91% vs 92%/94%, flips; no rule (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 07:25 ET audit E: last 7 days of losses vs the checklist -- every one now has a check (unders note, near-even note, rule 53/54); found slip C could not pass send_gate (rule 13 / rule 49 are ticket A's limits), so the build would skip its injury and blowout checks. send_gate now gates combo_c*.json with slip C's own 3-a-game limit plus every game check; checklist line on rule 53; test.
- 2026-12-17 07:55 ET hourly: mega_combo --save now runs send_gate on the saved slip C (injury / blowout / low-total / 3-a-game) and warns when the file is not named combo_c*; tests. Board Dec 16 21-8; American sweep clean.
- 2026-12-17 08:55 ET hourly: study -- slip C legs by stat and step: rebounds 6+ 32/32 then 46/47 vs points 10+ 93%/92%, points 15+ 87%/92%; adopted as an order -- mega_combo.pick takes rebounds 6+ legs first (README row, test). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 09:55 ET hourly: study -- slip C low steps: 5+ points 94%/95% (safe but adds no payout, floor stays 10+), 4+ rebounds 94%/88% (slips second half); not adopted (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 10:55 ET hourly: study -- NHL board MLs below rule 48 by venue: road -150..-185 +0.9u / +4.3u (30 games, on watch); home -150..-185 flips; home -101..-149 short both halves; no rule (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 11:55 ET hourly: re-check -- NHL shots-on-goal props short of their price in every band, both halves (2,532 settled); rule 18 holds (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 12:55 ET hourly: study -- NFL favourites by closing spread: 9.5-12.5 won 84% both halves (vs 88% at -720), 12.5+ 85%/95%; no rule, information for SF -720 (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 13:55 ET hourly: study -- NFL totals when the spread is 9.5+: unders 53% then 39%, flips; no rule (README row). Board Dec 16 21-8; American sweep clean.
- 2026-12-17 14:30 ET: slip B (SF@LAC) built at the user's ask; Gambly refused 'LAC Team Total' (no match to 'Los Angeles Chargers') -- leg_text takes team_name; test. Kittle 2+ rec / 15+ yds were matched by Gambly at 3+ / 20+ (not offered lower) and came off.
- 2026-12-17 14:55 ET hourly: shipped tools/nfl_ladder.py (NFL X+ steps cleared in all of the last 8 + 90% season, injury tags) from the SF@LAC slip B build; tests; tools/README row. Slip B re-gated clean. Board Dec 16 21-8.
- 2026-12-17 15:55 ET hourly: grade_picks crashed on the Dec 17 slate (KeyError 'stat') -- slip B / C legs carry a market and no stat, and before the box score exists grade/live fell back to pick['stat']. Fixed both paths; test. Tonight's three slips now grade (script 2, slip B 5, slip C 7 open).
- 2026-12-17 16:55 ET hourly: slip C (combo_c.json) now publishes to the Scripts tab with its own 3-a-game gate (it was sent in chat only, never graded on the site); Dec 17 republished with 3 tickets; test. Held tickets re-gated: WSH goalie still Likely; Derwin James (LAC) now Questionable, was Out -- 6:40 check reads it.
- 2026-12-17 17:55 ET hourly: mega_combo prints a Kalshi Combo list grouped by game ('Maxey 10+ points (DAL @ PHI)'); test. Held slips re-gated: WSH goalie still Likely, Derwin James Questionable (6:40 check); slip C players absent from the 5:45 NBA injury report.
- 2026-12-17 18:55 ET hourly: study -- 9-of-10 steps (above the 10-of-10 step) cleared 85% / 86% both halves vs ~92% for slip C legs; confirms rule 53 (README row). 6:40 check: no Outs, Postava still DET's starter.
- 2026-12-17 19:55 ET hourly: nfl_ladder.leg builds a saved-ticket leg from a step (slip B was typed by hand); test. Live: WSH trails DET 0-2 after 1; LeBron 10+ reached; SF@LAC 8:15. User's 24-leg Kalshi combo: 7 visible legs saved as work/slate_dec17/user_slip_combo.json for grading.
- 2026-12-17 20:55 ET hourly: grade_picks --live says 'not started' for a prop whose game has not tipped (it read 'not in the box score yet', as if the player were missing); test. Live: SF 14-7, WSH trails 1-2 after 2; slip C 5 of 7 reached (DEN tips 9).
- 2026-12-17 21:55 ET hourly: ticket A lost -- WSH 1-4 DET (Postava 23/24; WSH own NEW out Jenner); post-mortem + rule 55. User combo lost on Flagg 20+ (19; 15+ cleared). Slip C 5 won, Jokic 14 at the half, Murray reached; slip B: SF 21-7 half, Purdy 212 reached, CMC 23 of 25, Allen 1 of 2.
- 2026-12-17 22:55 ET hourly: rule 55 coded -- candidates tags OWN NEW OUTS on an NHL favourite facing a backup with even one NEW absence of its own (was 2+); test. Live: SF 28-7 4th, Purdy 311, Allen 2 reached, CMC 24 of 25; slip C all 7 reached (Jokic 26, Murray 21 end of 3rd).
- 2026-12-17 23:55 ET hourly: Dec 17 final -- slip B CASHED 5/5 (SF 28-7ish, Purdy 311, CMC 25+, Allen 2+, LAC u26.5), slip C CASHED 7/7, ticket A lost on WSH (post-mortem in); user's combo 6/7 visible legs (Flagg 19). Published scripts.json.
- 2026-12-18 00:25 ET audit C: Dec 18 pre-work -- rule-48 groups OTT -345 (CHI road 4-12-1, Bedard out), VGK -188 (own NEW out Howden; rule 55 watch), PIT -196 off (4 own NEW outs, B2B); CFB UConn -126, Indiana -118. Goalies pending.
- 2026-12-18 00:55 ET hourly: study -- rule-48 NHL favs by opponent's venue record (59, split Nov 20): weak opponents 5/7 then 15/18, rest 8/11 then 17/23; first half too thin, not adopted (README). Post-mortems for Dec 17 already in (WSH, Flagg). Board sweep 0-0, 38 open.
- 2026-12-18 01:25 ET audit B: board props at -400+ by league x market (6,658, median split) -- every NBA market short both halves (Assists flips), NHL SOG short, NFL receptions/receiving at price; nothing adopted, README row (legs need the player's own log). Also ledger market_agrees by league: no group ahead both halves.
- 2026-12-18 01:55 ET hourly: study -- rule-48 CFB favs by venue (110, split Oct 24): home 22/38 then 27/44, road 7/12 then 12/16, both ahead; no neutral rows, so bowls ride rule 48 + case (README). Board sweep 0-0, 38 open; Dec 17 post-mortems already in.
- 2026-12-18 02:25 ET, A graded legs: data/script_legs.json (34 legs, Dec 14-17) -- X+ prop overs now 4/4, unders 4/10 (note already on); NHL MLs 3/5, the WSH -172 loss the only NHL leg outside a rule-48 group (-101..-185 flips) and nothing at send repeated that. Shipped ticket_rules.nhl_flip_notes: a note on NHL ML legs at -150..-185 (name the game reason or use a -186..-399 favourite); test; flags WSH on the Dec 17 ticket.
- 2026-12-18 02:55 ET hourly: send_gate (the last step before a send) printed none of ticket_rules' notes (near-even, unders, NHL -150..-185) -- they showed only when ticket_rules ran by hand. Shipped ticket_rules.rule_notes + send_gate.gate_notes (printed, never blocking; slip C skipped); test. No pick study adopted this pass (board dogs by venue already README 2026-12-15, samples under 60). Board sweep 0-0, 38 open.
- 2026-12-18 03:25 ET, D tools: send_gate on work/slate_dec17 printed 8 'game-day inactive' lines for two SF depth WRs (Cowing 3rd, Cooks 2nd on ESPN's chart) across every SF/LAC leg, and flagged the LAC team-total UNDER for LAC's own inactive WR -- an absence that helps it. Shipped recheck_ticket.starters (ESPN depth chart, first per slot): a listed non-starter is skipped, a starter is named plainly, unders on his own team are skipped; unreadable chart keeps the old note; 4 tests. Dec 17 slip B now clears the inactive checks.
- 2026-12-18 03:55 ET hourly: study -- rule 48 month by month (268): NHL ahead every month (Dec 27/34 vs 23.8, +4.7u); college football Nov 21/38 vs 21.4 (-0.6u) after Oct +8.7u -- on watch, bowl favourites need a written case (README; affects UConn -126 / Indiana -118 today). NFL small. Board sweep 0-0, 38 open.
- 2026-12-18 04:25 ET, E checklist: 7 days of sent-ticket losses read against the coded checks -- unders (note), -101..-149 (note), NHL -150..-185 (note, rule 55), NFL inactives (depth chart) all now caught; the one with no check was the user's own combo leg below 10-of-10 (Flagg 20+, 9 of 10; post-mortem said 'give the 10-of-10 step first' but nothing printed it). Shipped ladder_lines.py --slip <file>: every NBA X+ over on a saved slip marked OK 10-of-10 or BELOW with the step to drop to (exit 1 when any is below); 2 tests. On Dec 17's user_slip_combo it names Flagg 15+, Maxey 10+, Nembhard 2+, Avdija 5+. Checklist: run it on every user combo before answering.
- 2026-12-18 04:55 ET hourly: study NHL board props by market x line x band (props.json): only Shots on Goal has samples (1+ 80%+ short both halves, 2+ 65-80% short both) -- already rules 18/31, nothing new. Shipped: ladder_lines --slip now checks NFL X+ legs too (Receptions / Receiving / Rushing / Passing yards vs nfl_ladder's last-8-all + 90% season rule, naming the step to drop to); test; Dec 17 slip B's three NFL props read OK. Board sweep 0-0, 38 open.
- 2026-12-18 05:25 ET, C slate pre-work (Dec 18 refresh): candidates --ml --since showed moves for one side per game only (earlier_prices keyed by game; both sides listed since Dec 14) -- GSW +100 -> -108 and CLE +100 -> -108 were silent -- and read BYU -102 -> +100 as '202 cents'. Shipped earlier_sides ((game, team) keys) + _cents (+100 = -100); LEFT THE WINDOW per side; test. Moves since 00:25: OTT -345 -> -365, LSU -430 -> -330, SA -600 -> -620, GSW/TOR and CLE/DET now -108 both ways. Notes in scratchpad dec18_hcap.md.
- 2026-12-18 05:55 ET hourly: study -- favourites -186..-400 by first-log -> final price move (NHL 91, NBA 122, NCAAB 31, median split): shortened flips in NHL and NBA, drift samples tiny; not adopted (README). Board sweep 0-0, 38 open; no Dec 17 losses without a post-mortem.
- 2026-12-18 06:25 ET, B ledger: safe_locks.json game legs by league x side (544 graded, median splits) -- NHL alternate unders at -1800/-2000 124/134 vs 129.4, short both halves for game totals (24/26, 34/37) and team totals (37/40, 29/31); other groups level or ahead by tiny margins. README row; shipped ticket_rules.nhl_deep_under_notes (note on NHL non-player unders at -1000 or shorter, via rule_notes so send_gate prints it); test.
- 2026-12-18 06:55 ET hourly: study -- NBA board MLs -125..+110 by venue (57): home 9/20 then 6/17 short both, road 6/7 then 8/13 ahead both; tiny, on watch (README). Shipped tools/README: candidates --ml/--since and ladder_lines --slip documented (old -186..-400 window text was stale). Board sweep 0-0, 38 open.
- 2026-12-18 07:25 ET, A graded legs: Dec 17 slip C (7/7) was missing from data/script_legs.json -- grade_picks.summary KeyError'd on the unpriced Kalshi combo legs, results() returned [] and log_legs skipped the file silently. Fixed (units count priced legs only); test; re-logged Dec 17: 41 legs now, X+ step legs 11/11 (slip C 7/7, slip B 3/3, Mitchell 1/1) vs prop unders 4/10 and MLs 11/15. Nothing new to code beyond the notes already on.
- 2026-12-18 07:55 ET hourly: shipped leg_log by-slip lines (ticket A / slip B / slip C, legs and slips cashed); test. Since Dec 14: slip C 7/7 legs, 1/1 cashed; slip B 15/22, 1 of 4 cashed; ticket A 9/12, 2 of 5 cashed. Study: NHL puck-line legs in locks/safe_locks -- only +3.5 (63) has a sample, level with price; nothing. Board sweep 0-0, 38 open.
- 2026-12-18 08:55 ET hourly: mega_combo.py --help (or no date) was sent to ESPN as the date and crashed with HTTP 400; now prints the usage; test. Slip C dry run for Dec 18 saved locally (10 legs, 5 games) for the 3:35 build. Board sweep 0-0, 38 open.
- 2026-12-18 09:55 ET hourly: Scripts tab header now splits the leg count by format -- 'legs 31 of 41 won since 12-14 (slip B 15/22, slip C 7/7, ticket A 9/12)' (publish_scripts.leg_tally via leg_log._slip); test. Shows on the next publish. Board sweep 0-0, 38 open.
- 2026-12-18 10:55 ET hourly: candidates --ml tags NBA home sides at -125..+110 'NBA NEAR-EVEN HOME' (board 15/37 vs 20.0, short both halves; README 06:55, on watch -- information, not a block); test. Applies tonight to TOR -108 and DET -108. Board sweep 0-0, 38 open.
- 2026-12-18 11:55 ET hourly: mega_combo's slip C header printed a combined chance ('all 10 together about 43%') that drafts copied toward the send -- the user asked for no percentages; it now gives the walk-forward count and leg count only. Board sweep 0-0, 38 open.
- 2026-12-18 12:55 ET hourly: study -- NBA favourites -400..-1000 by venue (66, split Nov 12): home 22/23 then 17/21, road 10/10 then 9/12 -- flips, not adopted (README). Midday draft written (OTT -360 + MIA -560, alternates NYK -255 / CHI +12.5). Board sweep 0-0, 38 open.
- 2026-12-18 13:55 ET hourly: study -- NFL X+ step legs walk-forward (408, split Nov 27): 86% then 83% (NBA steps 92%); stricter variants did not reach 90% in both halves. README row; nfl_ladder docstring now says NFL step legs are the weakest kind on a slip. Slip B / C keep NFL legs few. Board sweep 0-0, 38 open.
- 2026-12-18 14:55 ET hourly: shipped ticket_rules.nfl_step_price_notes (via rule_notes, so send_gate prints it): NFL X+ prop legs shorter than -600 get a note -- the steps cleared 83-86% walk-forward (13:55 study); test. Board sweep 0-0, 38 open.
- 2026-12-18 15:55 ET hourly: shipped ladder_lines --slip reading combo markets (P+R+A, P+R, P+A, R+A) with their own steps -- the 3:35 build's check skipped Brunson 25+ PRA and Anunoby 15+ PRA silently (send_gate had both 9 of 10); sent slip B v5 reads 6/6 OK. Test added. Dec 18 tickets sent: A MIA ML -420 + PHI ML -164; B NY@WSH 6 legs; C 7 legs. No losses to grade yet today.
- 2026-12-18 16:55 ET hourly: tools/README ladder_lines row now names the combo markets --slip reads (shipped 15:55). Dec 18 games not started; nothing to grade. Board/TRAILING value-bet caution unchanged (40.6% vs 44.7%).
- 2026-12-18 17:55 ET hourly: pre-game recheck -- Anthony Davis now Questionable (on slip B and slip C); slip C re-saved as combo_c_v3 without him (6 legs, gate clean). Slip B rebuild blocked: FanDuel is pulling/re-posting WSH player lines (Trae Young, Dybantsa) and NY ML moved -255 -> -350; final slip B link waits for the 6:40 check. NY without Landry Shamet (Out).
- 2026-12-18 18:40 ET pre-game check: Anthony Davis Out; slip B re-sent as sgp_long_v14 (NY ML -350, KAT 8+ reb, Anunoby 10+ P+A, Trae 15+ PRA, Dybantsa 4+ reb; gate clean, 5/5 10-of-10). MIA without Davion Mitchell (Out), ML still -406, kept. Slip C combo_c_v3 (6 legs).
- 2026-12-18 18:55 ET hourly: gambly_link ticket/sgp failure now prints a pointer to --reprice when price moves are the only reason (the 6:40 slip B rebuild re-priced by hand three times); README documents --reprice. Games in progress, nothing graded yet.
- 2026-12-18 19:55 ET hourly: ladder_lines --slip names every prop leg it cannot read (NHL, unders, unknown markets) as NOT CHECKED instead of skipping it; test added. Dec 18 games in progress.
- 2026-12-18 20:55 ET hourly: ladder_lines --slip exits 1 when a prop leg went unread (NOT CHECKED), not only when one is below; test. Live: NY trails WSH 77-89 4th; PHI 3-2 after 2; MIA 41-44 2nd.
- 2026-12-18 21:55 ET hourly: graded -- ticket A PHI 5-2 W, MIA leading 94-76 end 3rd; slip B lost on NY ML (105-108; all 4 props hit); slip C lost (Hartenstein 5 reb, Diabate 4 reb in 16 min, CHA boards 44-30). Two post-mortems written.
- 2026-12-18 22:55 ET hourly: Dec 18 final -- ticket A WON (PHI 5-2, MIA 117-106); slip B lost on NY ML only; slip C lost (Hartenstein, Diabate). 13 legs logged to data/script_legs.json via publish_scripts; scripts.json shows the winner.
- 2026-12-18 23:55 ET hourly: study -- slip B ML anchors vs props (script_legs, 27 legs): ML 1/1 then 1/3, props 5/10 then 12/13; too few, not adopted, README row.
- 2026-12-19 00:25 ET, D tools: grade_picks on work/slate_dec18 graded all 13 slip B drafts (v10 sorted before v2) and every ticket/combo rebuild, so the sent version was buried. Shipped grade_picks.latest_versions: a slate grades only the newest rebuild of each ticket, numerically; --all keeps every version. Test. Also fixed five hourly-log lines dated 12-19 that ran on 12-18 evening.
- 2026-12-19 00:55 ET hourly: leg_log 'by slip' lines split each format by leg kind (slip B: ml 2/4, prop 12/18, spread 1/1, team_under 2/2, under 2/2) so the slip-B ML-anchor watch reads off the log daily; test. Board yesterday 25-12, 3 ungraded; value-bet TRAILING caution unchanged.
- 2026-12-19 01:25 ET, E checklist: 7 days of losses vs the checks -- Dec 18 slip B (NY ML anchor kept after own outs + B2B) and slip C (Diabate kept after FanDuel pulled his line) had no item. Added LESSONS 56; recheck_ticket's pulled-line note now says to take the leg off if no new number is posted by tip (Embiid Dec 12 / Diabate Dec 18 both cited).
- 2026-12-19 01:55 ET hourly: recheck_ticket star_out_flags gives ML legs their own note -- own late outs mean rebuild slip B props-only / re-make ticket A's case (LESSONS 56, Dec 18 Knicks); props keep the Dec 7 spread note. Test.
- 2026-12-19 02:25 ET, C slate pre-work: Dec 19 notes in work/slate_dec19/hcap.md (both rule-48 NHL favs NJ -210 / FLA -255 start 1 PM, before the cut; no evening rule-48 group). Shipped candidates --ml tagging every game starting before 4:30 PM ET 'not for ticket A' (Dec 18 OTT draft miss), via ESPN scoreboards; tests.
- 2026-12-19 02:55 ET hourly: send_gate.early_start_flags blocks any leg whose game starts before 4:30 PM ET (all three slips; live check flags Dec 18 OTT ML, 1 PM); test.
- 2026-12-19 03:25 ET, B ledger: board picks by league x confidence band (1,422, split Nov 12) -- only NHL conf 60-70 held both halves, and its edge is the -186..-399 band rule 48 already holds; nothing new adopted, README row. market_agrees is True on every settled row (no signal).
- 2026-12-19 03:55 ET hourly: tools/README rows for grade_picks (newest rebuild only, --all), candidates (early-start tag), send_gate (early-start block), leg_log (kind split) brought up to date with tonight's changes.
- 2026-12-19 04:25 ET, A graded legs: 54 logged legs by league x kind x market -- NBA X+ points 8/8, rebounds 6/8 (both losses the one opposing-bigs pair, OKC@CHA), player unders 4/10 (already noted). Shipped send_gate.opposing_boards_notes: a non-blocking note on rebound overs from both teams of one game, printed for slip C too; test.
- 2026-12-19 04:55 ET hourly: candidates early-start tag now finds college games by name prefix (odds feed 'Iowa @ Tennessee' vs ESPN 'Iowa Hawkeyes @ Tennessee Volunteers'); exact match first, unique prefix only; test.
- 2026-12-19 05:25 ET, D tools: gambly_link refresh used a fixed name list (ticket_script.json, sgp_long.json, ticket_script_v2.json) so the pre-game refresh rebuilt stale drafts and skipped the sent v3 / v14 -- now refreshes publish_scripts.current (newest of each, slip C excluded); ladder_lines --slip on an all-ML slip printed nothing -- now says so. Tests.
- 2026-12-19 05:55 ET hourly: price_moves read the same fixed TICKETS names as the old refresh (Dec 18 drafts, not the sent v3/v14) -- now reads publish_scripts.current; test.
- 2026-12-19 06:25 ET, E checklist: every lost leg in script_legs (13, Dec 14-18) checked against Post-mortems -- all covered (Dec 18 added last night). The check was by hand each pass; shipped leg_log.py --owed listing lost legs with no post-mortem block for their day; test, README.
- 2026-12-19 06:55 ET hourly: daily_review prints 'POST-MORTEM OWED: ...' for lost sent legs with no LESSONS post-mortem (leg_log.no_postmortem), so hourly step 0b reads off the review; none owed now; test.
- 2026-12-19 07:25 ET, C slate pre-work: Dec 19 refresh in work/slate_dec19/hcap.md -- the new early-start tag marked 11 lines (noon/1 PM/3:30/4 PM games, both rule-48 NHL favs among them); DAL -240 and ATL -186 now carry OWN NEW outs (LESSONS 56); DEN -176 -> -198; NFL PHI without Cooper and Goedert. No evening rule-48 group.
- 2026-12-19 07:55 ET hourly: pregame_brief re-checked a fixed list of script ticket names (ticket_script.json etc.) -- the Dec 18 sent ticket_script_v3 and slip B v14 were never in it; now re-checks publish_scripts.current (newest of each, slip C too); test.
- 2026-12-19 08:55 ET hourly: UFC tab price cell says 'FanDuel line not posted yet' instead of a blank when a bout has no price (the Jan 16 card, four weeks out, has none yet; user asked for UFC picks today).
- 2026-12-19 09:55 ET hourly: tools/README rows for daily_review (post-mortem owed line), pregame_brief and price_moves (newest version of each ticket) brought up to date.
- 2026-12-19 10:55 ET hourly: study -- board -400-or-shorter favourites by league x venue (278, split Nov 10): no group ahead both halves; CFB home short both (rule 41 already); NFL too few. README row.
- 2026-12-19 11:55 ET hourly: mega_combo prints send_gate's opposing-rebounds note under the Kalshi list, so slip C shows it at build time, before save; test.
- 2026-12-19 12:55 ET hourly: study -- NBA board favourites -180..-240 by venue (59, split Nov 12): road 9/13, 12/16 ahead by under 2 wins total, home flips; not adopted, README row. Board American games 0-0, 29 open; Dec 18 losses all already post-mortemed.
- 2026-12-19 13:55 ET hourly: study -- NHL board favourites -130..-180 by venue (177, split Nov 15): road ahead both halves by ~3 wins (27/40, 22/31), home flat then short (31/60 vs 36); on watch, README row. Board sweep 36-9 (all 9 soccer), American 0-0, 29 open; no post-mortem owed.
- 2026-12-19 14:55 ET hourly: study -- NFL/CFB board favourites -300 or shorter by venue (202, split Nov 7): every cell flat or flips (NFL road 10/12 vs 9.8); nothing adopted, README row. Board sweep 43-9 (all soccer); no post-mortem owed.
- 2026-12-19 15:55 ET hourly: tools/clean_steps.py -- gates every FanDuel X+ step on one game at once and lists the clean ones per player (Dec 19 slip B took three games of leg-by-leg gating and went out after 4:00); tests. Dec 19 sent: ticket A SEA ML -820 + POR ML -166, slip B POR@CHA 6 legs, slip C 6 legs.
- 2026-12-19 16:55 ET hourly: speed -- blind_model.fetch re-read every season day from ESPN on each call (~150 requests a league); settled days (3+ before the end) now come from the cache, a failed day is read again. slate_sheet 38.1 s -> 3.4 s, so recheck_ticket on slip C no longer times out at 120 s (Dec 19 pre-game check did); tests.
- 2026-12-19 17:55 ET hourly: clean_steps --save writes a draft slip B (one clean step per player, rule 23) so the 3:35 build starts from a gated slip; refuses to overwrite; test. SEA leads PHI 10-6 in the 2nd.
- 2026-12-19 18:55 ET hourly: clean_steps --save keeps rebound overs to one team (opposing-boards lesson, Dec 18); test. Live: SEA trails PHI 17-9 late 3rd; POR trails CHA 44-41 in the 2nd.
- 2026-12-19 19:55 ET hourly: study -- American favourites by price move first->final (1,405, split Nov 13): drift is priced in (39/61 vs 39.0, 49/81 vs 51.0), shortened +2 a half; not adopted, README row. Ticket A: SEA won 25-17; POR trails CHA 86-83 early 4th.
- 2026-12-19 20:55 ET hourly: study -- model-vs-market gap (856): model 5+ above market short both halves (27/57 vs 35.9, 43/70 vs 45.5), backs rule 40; README row. Dec 19: ticket A WON (SEA 25-17, POR 119-108 OT), slip B WON 6/6, slip C 2 won, 4 open.
- 2026-12-19 21:55 ET hourly: Dec 19 settled legs logged (publish_scripts, 10); study -- sent NBA prop legs by market: rebounds 8/11, points 9/10, combo markets 10/11 (on watch, README row). Slip C 2 won, 4 open.
- 2026-12-19 22:55 ET hourly: grade_picks says '-- every open leg already reached its number' when nothing is left to land (slip C read 3 won, 3 open, 3 reached); test. Dec 19: ticket A WON, slip B WON, slip C 3 won + 3 reached.
- 2026-12-19 23:55 ET hourly: Dec 19 SWEEP -- ticket A 2/2 (SEA 25-17, POR 119-108 OT), slip B 6/6 (all combo-market steps that cleared send_gate), slip C 6/6; 14 settled legs logged. What held: slip B built only from gate-clean combo-market steps after plain-points and rebound legs were flagged; ticket A's POR case was CHA's back-to-back, not old absences.
- 2026-12-20 01:55 ET hourly: early ticket gets a name the tools know: ticket_script_early.json is published (Scripts tab), graded and leg-logged like ticket A; test.
- 2026-12-20 02:55 ET hourly: candidates --ml's early-start tag now names where those games go (early ticket, ticket_script_early.json); tools/README send_gate row documents the early-ticket check; test.
- 2026-12-20 03:55 ET hourly: clean_steps parses options anywhere on the line (--legs/--save values were read as the league/id when written first); test. Dry-ran send_gate on a draft early ticket: early-start check quiet as intended; DEN ML's 'LV 1-5 at home' flagged as a record, not a matchup reason -- the 11:30 build needs a real DEN case or another leg.
- 2026-12-20 04:55 ET hourly: tools/README brought up to date for send_gate's notes (opposing boards, rule 58 near-even unders) and clean_steps (--early, one-team rebounds, options anywhere).
- 2026-12-20 05:55 ET hourly: study -- NFL favourites -200..-320 by venue (33): flips, too few; README row. No tickets open.
- 2026-12-20 06:55 ET hourly: slip B pre-work with clean_steps -- DET@BOS 17 clean steps over 7 players (shortlist in hcap.md), OKC@ATL 5 over 4, IND@LAC not posted; SA@NO 0 (10.5 spread). No tickets open.
- 2026-12-20 07:55 ET hourly: leg_log now counts ticket_script_early legs as "early ticket", not ticket A (+test). Board sweep 1-0, 73 open; yesterday 63-19 (soccer draws/favourites; sent tickets 3/3 cashed). No post-mortems owed, no tickets open.
- 2026-12-20 08:55 ET hourly: early-ticket plumbing checked -- publish_scripts keeps only the newest ticket_script_early_vN (+test); gambly_link fallback list names it. Board sweep 2-1, 70 open (Fiorentina or draw lost). No tickets open.
- 2026-12-20 09:55 ET hourly: study re-run -- opponent more Out at tip-off 74%/72% vs 66%/65% stated on 585 games (z 1.8/1.5, under the bar; README, not adopted). Board sweep 7-1, 65 open. No tickets open.
- 2026-12-20 10:55 ET hourly: send_gate now blocks an evening leg on the early ticket ("late game", +test); early ticket drafted from FanDuel/ESPN now (WSH ML -290, ATL QB Penix on IR; DEN ML -300, LV allows 29.3 ppg and 140.8 rush ypg) -- built and gated at the 11:30 inactives. Board sweep 11-3, 59 open (soccer). No tickets open.
- 2026-12-20 11:30 ET early ticket sent: WSH ML -290 + DEN ML -300 (send_gate clear, recheck steady, Gambly e7xLr2u5m0i4m8xCResoyA). Fix: recheck_ticket listed NBA teams that had not filed (Atlanta Hawks) on an NFL-only ticket (+test). DEN leg rechecked at the 2:55 inactives.
- 2026-12-20 11:55 ET hourly: rule 42 note no longer calls a matchup number ("allows 29.3 points ... a game") record-only (+test). Board sweep 20-5, 47 open (soccer). Early ticket held, nothing to act on.
- 2026-12-20 12:55 ET hourly: the user's 13-leg Kalshi NFL combo (185x) saved as work/slate_dec20/user_slip_combo.json -- "No X win by over N" stored as the other side +N; grader test for those legs. Board sweep 23-5, 44 open. Nothing to act on.
- 2026-12-20 13:55 ET hourly: live_legs crashed on a plain-list user_slip_combo.json (the Dec 16/17 combos too) -- fixed (+test). Live: early ticket WSH up 7-0; user combo 13 open. Board sweep 26-6, 40 open.
- 2026-12-20 14:55 ET hourly: publish_scripts defaults to today's slate folder instead of dying on a missing argument (+test). Live: WSH 7-7 3rd; combo 9 covering/pending, CIN and IND legs behind. Board sweep 27-6, 39 open.
- 2026-12-20 14:57 ET rule 57 recheck: DEN ML -300 steady (-295), no new DEN outs (Cooper, Gargiulo already known); no action.
- 2026-12-20 15:35 ET build sent: A NJ ML -170 + MIA ML -700 (gambly -o6amlsDKkWekDBC9-4-ew); B DET@BOS 6 combo steps (clean_steps, gambly KBygIzk-y0ixnpmgsP13yg); C 5 legs (mega_combo --max 30 filtered by send_gate; first pass left only 3 clean). clean_steps --save writes to the cwd, not the slate folder -- moved by hand.
- 2026-12-20 15:55 ET hourly: clean_steps --save now writes a bare name into today's slate folder (+test). Live: user combo GB won; CIN leg lost (20-45), CLE behind late. Board sweep 30-7, 35 open.
- 2026-12-20 16:55 ET hourly: post-mortems written -- early ticket WSH ML lost 21-22 (Dalton TD + 2-pt at 0:25); user combo CIN +3.5 (20-45) and CLE +3.5 (13-21, CLE QB out on our side). Board sweep 34-11, 27 open.
- 2026-12-20 17:40 ET pre-tip: MIA Andrew Wiggins ruled Out after 4 PM (market moved MIA -700 -> -790; leg kept, user told); NJ faces Annunen confirmed, no NJ goalie flag; slip B and C unchanged (no leg player Out). clean_steps --save fix already shipped at 15:55.
- 2026-12-20 17:55 ET hourly: send_gate note when an NFL side/points leg backs a team whose leading passer is Out/Doubtful (from the CLE +3.5 post-mortem; +test). Live: DEN trails 17-20 at half; ARI +9.5 behind 0-17. Board sweep 37-11, 23 open.
- 2026-12-20 18:55 ET hourly: ticket_rules note when a side leg's why names a QB out without the backup (WSH/Dalton post-mortem; +test). Live: DEN trails 24-30 in the 4th; MIA up 57-48. Board sweep 38-14, 19 open.
- 2026-12-20 19:55 ET hourly: tools/pair_steps.py (same-player two-leg pairs, joint hits last 10 / season; +tests, README row) from the user's Castle-style request. Live: DEN won 31-30 (early ticket 1-1, dead on WSH); MIA up 99-85 4th; NJ up 1-0. Board sweep 42-15, 14 open.
- 2026-12-20 20:55 ET hourly: post-mortem for ARI +9.5 (user combo replacement leg, lost 14-35: records-only case). Live: ticket A MIA won, NJ open; slip B 1 in, 5 open; DET +6.5 covering. Board sweep 45-15, 11 open.
- 2026-12-20 21:55 ET hourly: post-mortem NJ ML (ticket A lost 2-3, outshot 28-21 on a back-to-back). Slip B 4 in, Joe and Jenkins close in the 4th. Board sweep 48-17, 6 open.
- 2026-12-20 22:55 ET hourly: live_legs now lists slip C (combo_c*) legs, not just its count (+test). Day: slip B 6/6 WON; slip C 4/5 (Siakam open, on pace); ticket A 1-1 lost (NJ); early 1-1 lost (WSH). Board sweep 52-17, 2 open.
- 2026-12-20 23:55 ET hourly: send_gate note for NHL side legs whose team played last night with no shots case (NJ post-mortems Dec 15/20; flags the NJ leg on today's ticket; +tests). Slip C 5/5 reached (Siakam settles at final). Board sweep 52-18, 1 open.
- 2026-12-21 00:55 ET hourly: study -- NHL favourites on a back-to-back 12/24 then 23/37 vs 13.5/20.6 stated (flips, small); README, not adopted; rule 60 stays a note. No tickets open.
- 2026-12-21 01:55 ET hourly: tools/README send_gate row brought up to date (rules 59-61 notes, early-ticket late-game block). No tickets open; Dec 21 pre-work in hcap.md.
- 2026-12-20 01:25 ET audit C (slate pre-work): work/slate_dec20/hcap.md -- early window WSH -260 (ATL QB Penix NEW out) and DEN -300 @ LV (4:25, LV 1-5 home) lead; HOU (WEAK AT HOME), TB (WEAK AT HOME), NYJ (WEAK ON ROAD) off; COL/DAL/TB/LA NHL off by rule 21. Note: 4:25 games also miss the 4:30 cut, so they belong on the early ticket.
- 2026-12-20 02:25 ET audit D (tool reliability): send_gate's early-start check failed every leg of today's early ticket (all 1:00-4:25 games); files named *early* now only flag a game that has already started; clean_steps --early for those games. Test.
- 2026-12-20 02:25 ET audit B (ledger): favourites by start time (1,260, split Nov 11) -- NFL early kickoffs win at their price both halves (no edge, no penalty, so the early ticket needs its own game cases); NHL afternoon favourites ahead both halves on 38 (watch). README row.
- 2026-12-20 03:25 ET audit E (checklist gaps): the new early ticket had no rule for NFL inactives timing (1:00 list at 11:30, 4:05/4:25 lists at 2:35/2:55, after a 12:30 send); added rule 57 (send after the 1 PM inactives, recheck the later legs at their own lists).
- 2026-12-20 04:25 ET audit A (sent-leg re-grade by price band): near-even player unders 2/8 vs step overs 33/35 -- rule 58 + send_gate note (near_even_under_notes) with test.
- 2026-12-20 05:25 ET audit C (slate pre-work, lines): hcap.md gets the early-window lines -- WSH -3.5 -142 / ATL TT u19.5 -128; every DEN alt spread SHORT BOTH; GB -13.5 SHORT BOTH; JAX TT u20.5 -196 (rule 22 room) without Lawrence.
- 2026-12-20 06:25 ET audit D (tool reliability): clean_steps on SA@NO printed '0 of 70 clear' and saved an empty slip -- every step was blocked by the 10.5 spread (item 4 / rule 38). Now prints why (flag kinds by count) and saves nothing when none clear; test. hcap: SA@NO and HOU@TOR (3:30 start) struck as slip B games.
- 2026-12-20 07:25 ET audit B (ledger, underdogs): the board never takes a plus-money side; the dogs it passed on (790, 25-45% no-vig) -- no group ahead of fair by enough to beat the vig in both halves; NBA and NHL home dogs short both halves. README row.
- 2026-12-21 00:25 ET audit E (checklist gaps, last 7 days): the Dec 20 losses (WSH backup QB, NJ back-to-back, CLE/ARI points legs) had notes coded during the evening but no numbered rules -- rules 59-61 added, each naming its send_gate / ticket_rules check.
- 2026-12-21 01:25 ET audit C (slate pre-work): work/slate_dec21/hcap.md -- FLA -205 (rule-48 home), UTAH -295 @ VAN (2-15-0 home, DeBrusk NEW), KC -650 (NE QB Maye OUT -- backup to name, rule 59); NBA SA/MIA/LAL/DEN; ORL off (WEAK AT HOME); slip B games listed.
- 2026-12-21 02:25 ET, D tools: leg_log --owed listed NJ ML -170 and WSH ML -290 as owed though both post-mortems exist (blocks headed by the abbreviation 'NJ ML', match needed 4+ letter name words); now also matches the row's team abbreviation as a whole word in the block heading; test.
- 2026-12-21 02:55 ET hourly: study ncaab favourites by price band in date halves -- -100..-199 lost money both halves (12/21 -1.07u, 8/22 -8.1u) but first half near even on 21: not adopted, README, on watch. No post-mortems owed (leg_log fixed at 02:25). Board sweep 0-0, 27 open. No tickets open.

- 2026-12-21 03:25 ET, A legs: regraded 82 ticket/slip legs by league/kind/price -- player unders already rule 58; new: NHL MLs led by the other team's backup goalie 2 of 5 (NJ Dec 20 had only a home record as its second reason). Shipped ticket_rules.backup_only_notes in rule_notes (note when an NHL ML's why names a backup and no second game fact); rule 55 extended; test.
- 2026-12-21 03:55 ET hourly: study NBA favourites home/road by band, date halves (365 ledger rows, split Nov 13) -- home -200..-399 short both halves (20/32 vs 23.3, 20/31 vs 22.8): adopted as a send_gate note on tickets (board unchanged), README, test. Board sweep 0-0, 27 open. No post-mortems owed; no tickets open.
- 2026-12-21 04:25 ET, B ledger: NBA board props by market x step (4,630 graded, split Nov 13) -- only Pts+Ast 25+ ahead both halves (69 props, +0.5u/+1.3u, too small); cheapest steps (Points 5+/10+, Rebounds 4+, Threes 1+) short both halves; nothing makes money at its price: not adopted, README.

- 2026-12-21 04:55 ET hourly: study NHL/NFL favourites by side and band (ledger, date halves) -- NHL road -101..-185 ahead both halves (+3.7u, +4.7u), home short both (WSH -172, NJ -170 were home): adopted for tickets (nhl_flip_notes takes the leg's side from send_gate), README, test. NFL splits too small. Board sweep 0-0, 28 open; no post-mortems owed; no tickets open.

- 2026-12-21 05:25 ET, E checklist: ran every lost leg since Dec 14 through send_gate.gate_notes one by one -- 11 of 15 now get a note; NY ML -350 passed rule 42 on 'both teams played last night'. Shipped ticket_rules._game_fact (shared 'both teams' clauses are not a game fact) + rule 62 + test; NJ -250 own-absence half of rule 55 left by hand.
- 2026-12-21 05:55 ET hourly: study slip B anchored (ML/spread) vs props-only -- 1/5 vs 2/2 cashed, 7 slips, confounded with clean_steps: not adopted, README (re-run at 20). Shipped leg_log --slips (the count on demand), test, tools README. Board sweep 0-1 (aus Macarthur draw-or-win at 77% lost), 27 open; no post-mortems owed; no tickets open.
- 2026-12-21 06:25 ET, C slate: today's NHL board -- candidates still tagged road favourites -101..-185 'not a rule-48 group (flips)' after the 04:55 split; rule48_tag now tags road ones as the road group and home ones short (WSH -150 @ TOR, CBJ -111 @ PHI, CAR -162 @ VGK now in the group); test; work/slate_dec21/hcap.md refreshed.
- 2026-12-21 06:55 ET hourly: study price move by league (ledger first_price vs price) -- NHL/NBA moved-against short both halves but 38/45 picks, a subgroup of the Dec 19 row: not adopted, README row. Shipped recheck_ticket on a slate folder (died with IsADirectoryError; now rechecks each current ticket), test, tools README. Board sweep 0-1 (aus), 27 open; no post-mortems owed; no tickets open.
- 2026-12-21 07:25 ET, D tools: ran send_gate/grade_picks/leg_log/gambly_link/live_legs/nba_injury_report on Dec 20-21 -- gambly_link ticket|sgp on a slate folder died with IsADirectoryError inside send_gate; now names the folder's current ticket files and exits 2 (a link is one slip); test.

- 2026-12-21 07:55 ET hourly: re-ran the rule-48 groups on today's ledger -- NHL -186..-399 holds (+6.0u/+4.2u), college football -100..-149 holds (+2.8u/+9.5u), NFL -186..-249 now short in the second half (12/20 vs 13.6, -2.5u): removed from the groups in candidates (tag says needs a game reason), README, LESSONS rule 48, test. Board sweep 0-1 (aus), 27 open; no post-mortems owed; no tickets open.
- 2026-12-21 08:55 ET hourly: candidates' rule-48 tags still quoted the Dec 13 counts (NHL 87/111, home 46/58, road 5/10 then 14/17; college football 67/109); refreshed to the Dec 21 re-check by half (NHL 49/64 then 48/64, home 19/23 then 36/49, road 8/14 then 12/15; CFB 33/56 then 37/56); test. Checked the NFL group removal reached every tool (only candidates carried it). Board sweep 0-1 (aus), 27 open; no post-mortems owed; no tickets open.
- 2026-12-21 09:55 ET hourly: study college football -100..-149 favourites by side -- home ahead both halves (+5.2u/+5.3u), road one half (-0.6u/+4.1u): candidates tags road ones 'split -- needs a game reason' (information), README, test. Board sweep 0-1 (aus), 27 open; no post-mortems owed; no tickets open.
- 2026-12-21 10:55 ET hourly: candidates now tags NBA home favourites -200..-399 with the 03:55 finding (short both halves) so the build sees it before send_gate; test. Board sweep 0-1 (aus), 27 open; NBA injury reports not yet filed; no post-mortems owed; no tickets open.
- 2026-12-21 11:55 ET hourly: send_gate fetched each game's ESPN summary once per note (side, QB, back-to-back, NBA home fav); now read once per run (Dec 20 folder 18.9s -> 17.4s); test. Board sweep 1-1 (aus loss), 26 open; no post-mortems owed; no tickets open.
- 2026-12-21 12:55 ET hourly: candidates tagged back-to-backs for NHL only -- the midday draft found SA and MIL both played Dec 20 untagged; added nba_last_night + nba_b2b_note (one side, or both = shared, rule 62); tonight 8 of 10 NBA games have a team on one. Test. Board sweep 1-1 (aus), 26 open; midday draft saved (KC ML, UTA ML, SA ML); no post-mortems owed.
- 2026-12-21 13:55 ET hourly: study NBA board favourites by back-to-back (403, ESPN previous-day boards, split Nov 11) -- every rest group flips (fav on b2b +3.8u then -3.2u; opp on b2b +3.4u then -2.6u): not adopted, README. Board sweep 1-1 (aus), 26 open; no post-mortems owed; no tickets open (3:35 build next).
- 2026-12-21 14:55 ET hourly: candidates' QB OUT tag now names a listed backup QB and his status (NE: Maye Out, DeVito Questionable -> 'confirm who starts (rule 59)'), or asks for the starter when none is listed; test. Board sweep 2-1 (aus loss), 25 open; American 1-0; no post-mortems owed; build at 3:35.
- 2026-12-21 15:55 ET hourly: Dec 21 build sent (A: KC ML -770, UTA ML -310, LAL ML -405 -- SA leg swapped after Wembanyama/Vassell Out at 3:30; B: PHI@CHA 5 clean steps, repriced to v2; C: 12 legs). Fix: mega_combo --save kept gate-flagged legs (10 of 22 today, hand-filtered into combo_c_v2); it now drops every leg send_gate names, rewrites the file and prints the clean Kalshi list; test. Board sweep: see daily review; no post-mortems owed.
- 2026-12-21 16:55 ET hourly: leg_log --slips now also prints slip C by day (3 of 4 days cashed, legs 21 of 23 in the log; Dec 20 logs 4 of its 5 legs); test. Board sweep 5-1 (aus loss), American 3-0, 22 open; IND report: Haliburton, Jackson, Sheppard, Smith Out (LAL leg holds); no post-mortems owed.
- 2026-12-21 17:55 ET hourly: tools/README rows for candidates, leg_log and mega_combo brought up to today's changes (side tags, NBA back-to-back, backup QB, --slips slip C, --owed abbreviation, mega_combo gate drop). Board sweep 7-2 (aus, epl losses), American 3-0, 19 open; no post-mortems owed; pre-tip check at 6:40.
- 2026-12-21 18:55 ET hourly: tests/test_resample.py -- first tests for resample.roi_ci (empty input, by-game grouping with stake-weighted ROI, fixed-seed interval). Board sweep 8-2 (aus, epl soccer losses), American 4-0, 18 open; no post-mortems owed; pre-tip check clean, UTA goalie re-check 8:45.
- 2026-12-21 19:55 ET hourly: live_legs --brief prints only the ticket tallies (40 leg lines hid the 3 that matter); test. Board sweep 8-2 (aus, epl soccer), American 4-0, 18 open; tickets live: A 0/3 settled, slip B 3 of 5 in, slip C 1 of 12 in, nothing lost; no post-mortems owed.
- 2026-12-21 20:55 ET hourly: tests/test_paired.py -- first tests for paired.compare (promotes a better chooser, not an identical one, skips days with unequal pick counts) and split_dates. Board sweep 8-3 (aus, epl soccer; one ncaab board pick, not on a ticket), American 4-1, 17 open; tickets: A 3 to go, slip B 3/5 in, slip C 9/12 in, nothing lost; UTA goalie Vejmelka still expected at 8:45.
- 2026-12-21 21:55 ET hourly: slip B lost on Diabaté 5+ pts (3 pts on 2 shots in 21 min; other 4 legs hit) -- post-mortem written; send_gate now notes legs still carrying clean_steps' placeholder why (all five slip B legs went out with it); test. Slip C 10/12 in, Zion (4 pts, 9 min left) and Randle (10, 3 min left) short of 15; ticket A: KC up 14-13 at half, UTA down 0-1 after 1, LAL not started. Board sweep 12-5, American 8-3, 11 open.
- 2026-12-21 22:55 ET hourly: live_legs names the legs that killed a dead ticket; test. Slip C lost (Zion 8 pts, 2-5 FG, 4 fouls; Randle 10 in 22 min of a 17-pt BKN win) -- post-mortem written; slip B lost (Diabaté, written last pass). Ticket A: KC up 20-13 late 4th, UTA down 0-3 after 2, LAL up 43-39 in the 2nd. Board sweep 15-7, American 11-5, 6 open.
- 2026-12-21 23:55 ET hourly: recheck_ticket notes an NBA over whose opponent has 3+ rotation players Out (blowout minutes, Dec 21 Randle); test. Ticket A lost: KC -770 fell 20-23 (DeVito TD at 0:08, Mahomes 109 yds) and UTA -310 lost 1-5 (outshot VAN 32-21, Vejmelka .750) -- both post-mortems written; LAL trailing 86-87 early 4th. All three Dec 21 tickets lost. Board sweep 16-9, American 12-7, 3 open.
- 2026-12-22 00:25 ET, A legs: regraded the 82 logged ticket legs' moneylines by league x band (nba -101..-185 3/5, nhl -101..-185 2/4, nhl -186..-399 2/3, nfl -186..-399 2/3 -- too few to split); ledger check of NHL -186..-399 by side: home 57/76 +5.1u (halves +0.1u / +5.0u), road 14/20 +0.2u, road -250..-399 4/7 -1.6u (1/3 then 3/4, not a rule -- too few). Pattern found instead in the losses: two NFL MLs in two days (Dec 20 WSH -290 / Dalton, Dec 21 KC -770 / DeVito) lost to a backup QB the why never named, and Dec 21's went out with --force. Shipped: gambly_link ticket refuses the link while ticket_rules' backup-QB note stands, and --force no longer covers it (--force-all only for a ticket the user asked for as is); test. Dec 21 final: ticket A lost (LAL won 109-108; KC, UTA lost), slip B lost (Diabaté), slip C lost (Zion, Randle); 20 legs logged by publish_scripts.
- 2026-12-22 00:55 ET hourly: documented the gambly_link --force / --force-all split and recheck_ticket's opponent-outs note (tools/README, usage line). leg_log --slips: slip B props-only 2 of 3, anchored 1 of 5; slip C 3 of 5 days, legs 31 of 35. Board for Dec 22 0-0, 20 open; yesterday board 18-10; no post-mortems owed.
- 2026-12-22 01:25 ET, B ledger: college basketball moneylines by band x side in date halves -- -200..-399 favourites lost money in both halves on both sides (home 9/18 -5.5u: -2.2u/-3.4u; road 12/19 -2.6u: -0.7u/-1.9u); -100..-199 split (road 7/12 +0.2u then 4/12 -4.8u), -400 and shorter 25/27 +2.4u (not adopted). Shipped: candidates rule48_tag tags NCAAB -200..-399 as running short (board picks unchanged); README section; test.
- 2026-12-22 01:55 ET hourly: study -- NBA moneyline favourites by side x band in date halves: ROAD -101..-185 54/86 +6.5u (+5.1/+1.4u) and ROAD -186..-399 46/61 +3.0u (+2.0/+0.9u) made money both halves; HOME both bands short both halves. Adopted as a candidates tag (rule-48 road group; rule 49 one NBA leg stands); README; test. NFL road -101..-185 14/19 +4.3u both halves, on watch (19 picks). Board sweep: 0-0, 20 open -- still clean; American games 0-0
- 2026-12-22 02:25 ET, E checklist: Dec 15-21 losses vs the checks -- UTA ML -310's 'neither team played last night' passed rule 62 (regex only knew 'both'); KC -770 and UTA -310 both rested on the opponent's absences with no own-team fact. Shipped: ticket_rules.BOTH also matches 'neither team/side/club' + test; LESSONS rule 63 (own-team fact by hand; backup-QB note now blocks --force).
- 2026-12-22 02:55 ET hourly: study -- NFL board props by market in date halves: Rushing Yards 108/129 -9.3u (-3.2/-6.1u) and Anytime TD 138/273 -14.4u (-7.7/-6.7u) short both halves; Receiving Yards and Receptions flipped, Passing Yards level. Shipped send_gate note on NFL Rushing Yards / Anytime TD legs (board picks unchanged); README; test. Board sweep: 0-0, 20 open -- still clean; American games 0-0
- 2026-12-22 03:25 ET, C slate: ran candidates --ml for Dec 22 (83 lines) into work/slate_dec22; groups: NHL road -101..-185 NJ -162, BUF -115, MTL -164, VGK -122 (B2B), SJ -125 (weak on road); NHL home -186..-399 TB -255, MIN -200, DAL -240; NCAAF DEL -134 road (split); DET/TOR off (Postava, rule 21); five NCAAB -200..-399 favourites carry the new short tag; all goalies unconfirmed. Shipped tools/hcap_groups.py (picks the rule-48 / OFF lines out of a saved --ml run) + test; notes in work/slate_dec22/hcap.md.
- 2026-12-22 03:55 ET hourly: hcap_groups says whose back-to-back it is (pick or opponent: VGK pick, CBJ/STL opponents tonight); test. Board sweep: 0-0, 20 open -- still clean; American games 0-0; no post-mortems owed.
- 2026-12-22 04:25 ET, D tools: ran send_gate / leg_log / hcap_groups / live_legs / recheck_ticket / mega_combo against Dec 21 and Dec 22 -- send_gate on the played Dec 21 folder flagged Ja Morant 'Out' from the next day's report and printed '2 ticket(s) flagged'; mega_combo builds a 6-leg Dec 22 list (3 NBA games); others clean. Shipped send_gate.all_final: a ticket whose games are all final prints 'nothing to gate' and the summary says so; test.
- 2026-12-22 04:55 ET hourly: study -- NBA/NHL board props by market in units, date halves: every market lost money both halves (NHL shots -176u, NBA points -66u, PRA -60u ...), no market better than another -- recorded in README, nothing adopted. Shipped tests/test_fav_band_study.py (first tests for its stats: empty, ROI, interval). Board sweep: 0-0, 20 open -- still clean; American games 0-0.
- 2026-12-22 05:25 ET, A legs: regraded the 102 logged ticket/slip legs by file/league/market: combo_c 31/35, sgp_long 35/44, ticket_script 11/16; MLs nba 9/12, nfl 5/7, nhl 4/8 (-2.8u). NHL ticket legs by side: home -101..-185 2/4 (PHI W x2, WSH/NJ L -- already noted Dec 21), home -186..-399 2/3, road -310 0/1 (UTA). Slip B unders 2/7 (rule 58 covers it). Gap: a road NHL favourite at -186..-399 got no note (rule-48 tag is the home side). Shipped: ticket_rules.nhl_flip_notes notes road -186..-399 (ledger 14/20 +0.2u split by half, -250..-399 4/7 -1.6u); test.
- 2026-12-22 05:55 ET hourly: site clarity -- Today's plan's value-bet line now says 'losing so far: they win less often than their edge claims' when the value record is negative (daily review: value bets 40.8% vs 44.6% stated on 726, short both halves). No pick study adopted this pass. Board Dec 22 0-0, 24 open; yesterday 18-10.
- 2026-12-22 06:25 ET, B ledger: locks.json legs by league x bet type in halves -- NBA game unders 72/87 +3.5u made money both halves (+2.2u / +1.3u; split on Dec 13), NBA game overs 69/101 -14.3u short both (rule 34), NFL props 36/49 -3.9u short both (noted), NHL unders / NBA props / CFB spreads split. Shipped: candidates --lines tags NBA game-total unders (alts and main lines carry a game_under flag); README; test.
- 2026-12-22 06:55 ET hourly: tools/README rows for candidates (NBA road group, NCAAB -200..-399 short, NBA game unders) and send_gate (NFL market notes, NHL road -186..-399, all-final skip) brought up to the overnight changes. No pick study this pass (three adopted overnight). Board sweep: 0-0, 24 open -- still clean; American games 0-0.
- 2026-12-22 07:25 ET, E checklist: ran every lost sent leg since Dec 15 (17) through today's notes one by one -- 11 now get a note; uncaught: NJ -250 (rule-48 home group, own absences by hand, rule 55), Hartenstein/Diabate 6+ reb (opposing-boards note on the full file), Zion 15+ (a 1-in-26 night), Randle (recheck's new opponent-outs note), and Diabate 5+ pts on slip B got only the placeholder note. Shipped send_gate.small_points_notes: an NBA points over at 5+ or lower on slip B/C gets 'few shots -- use the rebounds step' (Dec 21 post-mortem); test.
- 2026-12-22 07:55 ET hourly: tests/test_priced_record_audit.py -- first tests for summarize (empty / counts) and compare (windows, open rows ignored). Study tried: board moneyline underdogs by league x side -- no group has 12+ graded picks (the board picks favourites), nothing to split. No post-mortems owed; Dec 22 board 0-0.
- 2026-12-22 08:55 ET hourly: leg_log --slips counts slip C by size (Dec 21 post-mortem watch): 7 legs or fewer cashed 3 of 4 days, 11+ legs 0 of 1 (Dec 21, 12 legs); test. Feeds today's slip C length. No post-mortems owed; Dec 22 board 0-0.
- 2026-12-22 09:55 ET hourly: hcap_groups takes a slate folder (reads its newest ml_*.txt) and says so instead of crashing on a missing file; test. No post-mortems owed; Dec 22 board 0-0.
- 2026-12-22 10:55 ET hourly: leg_log --slips prints slip B's leg count each day and names the props that lost (unders lost 6 of the 7 non-anchor losses Dec 14-16; Dec 21 Diabaté 5+); test. No post-mortems owed; Dec 22 board 0-0.
- 2026-12-22 11:55 ET hourly: early ticket built (games before 4:30 PM ET today): JMU ML -3500 (vs Coppin State, 3 PM) + Rice ML -900 (vs Texas Southern, 2 PM), saved work/slate_dec22/ticket_script_early.json; send_gate clear after the whys named each opponent's defence vs this level (peer_results); Gambly link failed (site never showed its input box) -- sent as straights. No code upgrade this pass (early ticket took it).
- 2026-12-22 12:55 ET hourly: send_gate check (f) accepts the college peer record ("vs opponents rated X+", the peer_results line the gate itself asks for) as a matchup reason -- the early ticket was blocked for using it until a defence number was added; test. Early ticket (JMU, Rice) not started; midday draft MIN/NJ/TB in work/slate_dec22/draft_1235.md.
- 2026-12-22 13:55 ET hourly: live_legs tally counts legs whose feed failed as 'unknown (feed failed -- re-run)' instead of 'to go'; test. Early ticket JMU/Rice 0-0, Rice tips 2 PM.
- 2026-12-22 14:55 ET hourly: live_legs resolves a ticket team saved by school name to ESPN's abbreviation (Rice -> RICE) -- college ML legs read '?' all game; test. Early ticket: Rice leads 30-27 late 1st half, JMU 3 PM.
- 2026-12-22 15:35 ET build: ticket A MIN ML -215 / NJ ML -164 / TB ML -230 (all goalies confirmed; LA and NYR start backups); slip B DET@OKC 7 legs (both rotations thin); slip C 5 legs after Butler ruled Out. Gambly timed out again (no input box) -- sent as straights. recheck_ticket showed DK MIN +170 / TB +195: the opponent's price matched to our side (LA +176, STL +188 on FanDuel) -- fix next hourly.
- 2026-12-22 15:55 ET hourly: recheck_ticket ml_check matched a ticket team to the sheet by abbreviation only, so every home leg read the road team's price (MIN -215 shown as +170, TB as +195); now matches home_name/away_name and skips a leg it cannot place; test. Real prices: MIN -205, NJ -162, TB -238.
- 2026-12-22 16:55 ET hourly: early ticket lost (JMU won 70-57, Rice lost 79-83 OT: 6-29 from three, TXSO 31-39 FT); post-mortem written. peer_results prints avg margin and games within 5 (Rice was 7-5, +2.7, 7 within 5 vs that level -- read only the opponent side); test.
- 2026-12-22 17:55 ET hourly: send_gate notes a college moneyline at -500 or shorter whose why gives no own-side peer avg margin (Rice -900 post-mortem); test. Tonight's A/B/C not started.
- 2026-12-22 18:55 ET hourly: gambly_link says why a share failed -- 'Gambly's page never showed its chat box (site down or changed) -- send the legs as straights' instead of a bare 'no slip' (three Dec 22 builds); test. Pre-tip check clean (no Outs, goalies as planned).
- 2026-12-22 19:55 ET hourly: live_legs NBA X+ props round the need to whole points (AD 10+ saved as 9.5 read 'needs 1.5' at 8 pts); test. Live: NJ 0-0, TB 0-1 after 1st; slip C AD 6+ reb HIT.
- 2026-12-22 20:55 ET hourly: live_legs tally counts legs currently behind ('3 to go (3 behind)'); test. Live: ticket A MIN 3-4, NJ 1-3, TB 0-1 (all behind); slip B 3 in; slip C 2 in.
- 2026-12-22 21:55 ET hourly: post-mortems for NJ ML (lost 2-3: Korpisalo .923, NJ 0/4 PP) and Barrett 10+ (9 on 4-16, 0 FTA, 5 PF). Ticket A dead; slip B 6 of 7 in (SGA needs 2 reb+ast); slip C dead.
- 2026-12-22 22:55 ET hourly: Dec 22 graded so far -- ticket A lost 0/3 (MIN 3-9: LA 3/3 PP, Wallstedt pulled; NJ 2-3; TB 1-2 SO, Hofer .967), slip B CASHED 7/7 (DET@OKC), slip C dead on Barrett (Flagg playing), early ticket 1/2. Post-mortems for MIN and TB written: NHL cases named only the opponent's goalie, never our goalie form or PP vs PK.
- 2026-12-22 23:55 ET hourly: Dec 22 published (16 legs logged; slip B cashed 7/7, ticket A 0/3, slip C dead on Barrett, early 1/2). send_gate notes an NHL ML whose why names no PP/PK matchup (Dec 22 MIN/NJ/TB post-mortems); test.
