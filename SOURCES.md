# Sources - news-image-20261205 (design-alignment round, locked list)

Defence sheet for the locked edition: 36 stories, 9 regions. One line
per story: source URL (or the named source where the research files
carry no URL), the local timestamp, and the anchor type - EVENT (the
thing happened on Saturday 5 December 2026, local time) or FIRST
DISCLOSURE (the first public disclosure fell on Saturday 5 December
2026, local time). Full per-story evidence fields (source_dates,
first_reported, event_location, event_timezone) live in news.json.
No UTC conversions are printed on the page; every printed time is
local to its story.

## Cards (rows of 3, 5, 5) and the index

Scene-repair round: there is no hero tier. Zaporizhzhia (item 1
below) is an ordinary illustrated card in the top row; Farasan
(item 2) is printed in the index - it was the weakest of the old
top row (a CLAIM, limited damage, no casualties) - while its
source defence below is unchanged.

1. Zaporizhzhia - Reuters via WTBX,
   https://wtbx.com/2026/12/05/four-killed-by-russian-attacks-on-ukraine-zelenskiy-says/
   - governor's toll update Sat 15:00 Europe/Kyiv. Anchor: EVENT
   (Saturday strike; both figures are the governor's own - 4 in the
   city, 2 more in Balabyne - printed side by side, never summed,
   and no figure of 12 is used).
2. Farasan - Saudi Press Agency (primary),
   https://www.spa.gov.sa/en/N2743495 - Riyadh, Sat 5 Dec 12:06
   Asia/Riyadh: spokesman Al-Malki on the Houthi ballistic missile
   hitting the Farasan pier, limited material damage, no casualties;
   Reuters/AP framed it as Saturday's sequence, separate from the
   3-4 Dec wave. Anchor: FIRST DISCLOSURE. Chip CLAIM (a coalition
   claim about a contestable event, exactly parallel to Hormuz).
3. Fort Hood - U.S. Army official release,
   https://www.army.mil/article/297291/army_carries_out_lawful_sentence_of_condemned_prisoner_nidal_hasan
   - pronounced dead Sat 13:17 CT (America/Chicago); AP confirmed
   the execution independently. Anchor: EVENT. Chip OFFICIAL (the
   institution's own statement about its own act). No Supreme Court /
   stay details are printed: sources conflict and some details are
   dated 4 Dec.
4. Fujairah - Reuters, on Minister Sonowal's statement Sat 08:56 UAE
   time; research file copy: The Hindu BusinessLine,
   https://www.thehindubusinessline.com/news/indian-flagged-oil-tanker-targeted-in-projectile-attack-near-uaes-fujairah-sonowal/article71781140.ece
   - Anchor: FIRST DISCLOSURE. Chip OFFICIAL (the minister's
   statement is the news).
5. Reko Diq - Associated Press (single chain, re-pulled and
   corrected 6 Dec after the user's research caught a reversed
   headline). AP, Sat 5 Dec, from Balochistan Chief Minister
   Sarfraz Bugti's account: gunmen attacked the Barrick copper-gold
   camp in Chagai early Saturday; 5 killed (4 civilians and 1
   security-force member); 3 militants killed; 14 wounded; more
   than 950 people secured by security forces; about two dozen
   hostages still held, foreign nationals among them (Australia
   confirmed 2 of its citizens among about 30 reportedly taken);
   the Balochistan Liberation Front claimed responsibility.
   CORRECTION: an earlier card read "Forces kill at least 5
   militants" - no source reports 5 militants killed; the 5 dead
   in the AP account are the victims above. The death figures
   printed are Bugti's Saturday figures, attributed on the card;
   later outcomes (all attackers killed, 8 hostages executed)
   are 6 Dec developments and are NOT printed on this 5 Dec page.
   The stat strip prints "two dozen hostages still held"
   (Bugti/AP), not a seized total. First disclosure Geo News Sat
   04:54 PKT (Asia/Karachi); the card anchors on the Saturday
   event as AP reported it. Chip OFFICIAL under the uniform rule
   below (the printed facts are officials' account, attributed on
   the card). See the risk note on the UTC date below.
6. Banjul - Reuters; research file copy:
   https://q1019fm.com/2026/12/04/incumbent-barrow-seeks-third-term-as-gambia-votes-for-president/
   - polling day Sat, polls 08:00-17:00 GMT. Anchor: EVENT. The
   voter figure is printed as "about 1.15 million" (not 1,146,474);
   the stats strip prints it as "1.15m" with the caption "Gambia's
   registered voters" (the "about" hedge lives in the card's
   support line). The 1,773 polling stations figure was verified
   (AP) but is no longer printed, by the user's choice.
7. Beirut - Reuters, dateline BEIRUT Dec 5,
   https://www.reuters.com/world/middle-east/hezbollah-chief-vows-more-protests-against-lebanese-government-2026-12-05/
   - "Qassem said on Saturday" (televised speech launching a
   campaign); the Friday protests are a separate event and are not
   the anchor. Anchor: EVENT.
8. South China Sea - Reuters,
   https://www.reuters.com/world/china/china-says-it-used-water-cannon-against-philippine-vessel-south-china-sea-2026-12-05/
   - Anchor: EVENT as reported by Manila. Chip REPORTED (one
   disputing party's claim, single chain).
9. Woodlands - official remarks transcript; Bernama / Malay Mail;
   research file copy:
   https://malaysiajournal.com/woodlands-settled-rts-link-expected-to-open-by-end-feb-2027-or-slightly-later-says-anwar/
   - Saturday leaders' retreat. Anchor: EVENT. Chip OFFICIAL under
   the uniform rule. The resolved wording is Anwar's oral statement
   only: the joint statement does not mention Woodlands and no
   formal instrument is cited, so the page attributes it to Anwar.
   The Johor Strait coordinate modernisation (old datum to WGS84;
   the agreed boundary itself unchanged) is a separate point and is
   not merged into the card.
10. Asuncion - DINAC official reading Sat 14:00 America/Asuncion via
    Reuters: 4.94 m, up from 4.75 m, above the 3.50 m orange
    threshold. Anchor: EVENT (an official measurement, chip
    OFFICIAL). The cumulative "about 150 affected families" figure
    (accumulated to 3 Dec, and "affected", not a Saturday
    evacuation) was removed from the page and the data entirely.
11. London - Reuters,
    https://www.reuters.com/sports/soccer/chelsea-outclass-liverpool-3-0-lift-gloom-2026-12-05/
    - Anchor: EVENT (match played Saturday). Chip CONFIRMED.
12. Brussels - Reuters, "his spokesperson said on Saturday",
    published Sat 11:24Z; research file copy:
    https://wtbx.com/2026/12/05/belgiums-pm-calls-coalition-budget-talks-for-monday/
    - Anchor: FIRST DISCLOSURE. Chip OFFICIAL (the spokesperson's
    announcement is the news).
13. Doha (MI6) - Reuters; research file copy:
    https://krro.com/2026/12/05/uk-mi6-spy-chief-warns-of-ai-peril-says-conflict-with-russia-not-inexorable/
    - the phrase "potentially catastrophic risks" is Metreweli's
    own wording. Anchor: EVENT (speech delivered). Chip CONFIRMED.
14. Hormuz - Reuters; research file copy:
    https://krro.com/2026/12/05/irans-military-blames-friendly-fire-for-us-f-16-crash-mehr-retracts-claim-iran-downed-jet/
    - Anchor: FIRST DISCLOSURE (the Iranian military's claim was
    made Saturday morning Tehran time; the jet itself fell on
    Friday - the page claims only the claim). Chip CLAIM; the
    headline names the claimant ("Iran's military claims ...").

## Index (numbered 15-36 on the page)

15. Kadena - Kyodo; research file copy:
    https://thesbharat.com/thesbharat9gmail-com/us-military-conducts-parachute-drill-in-okinawa-despite-request-to-cancel/
    - eighth US parachute drill held Saturday. Anchor: EVENT.
16. Monza - Football Italia,
    https://football-italia.net/serie-a-monza-2-0-como-nightmare-week-fabregas/
    - Anchor: EVENT. Chip REPORTED (a single sports outlet is not
    wire confirmation; the validator enforces this).
17. Aachen - Charlemagne Prize board (Karlspreis-Direktorium)
    announcement Saturday, dpa / Suddeutsche, 5 Dec 12:31
    Europe/Berlin; research file copy:
    https://brusselsreporter.com/europe/2026/mark-carney-receive-charlemagne-prize/
    - Anchor: FIRST DISCLOSURE. Chip OFFICIAL.
18. Doha (Araghchi) - Reuters on-stage interview Saturday; research
    file copy:
    https://bahamasspectator.com/irans-araghchi-says-us-war-goals-have-failed-urges-negotiated-solution/
    - Anchor: EVENT (statement delivered). Chip CONFIRMED.
19. Doha (Saudi-Iranian ministers) - Reuters, meeting Saturday.
    Anchor: EVENT. Chip OFFICIAL (an official act by both
    ministries).
20. Doha (Sharaa) - AFP; research file copy:
    https://www.nampa.org/text/23083008 - Anchor: EVENT (remarks
    delivered). Chip CONFIRMED. The label keeps his uncertainty
    ("sets terms"): signing only if a new Israeli government takes
    a reasonable path, with hard conditions on the 1974 agreement
    and Israeli withdrawal from territory entered since Dec 2024
    (recorded in the story's support field in news.json).
21. Rome (encryption) - Reuters headline Saturday ("urges", not
    "orders"); ACN statement Saturday (Reuters, published Sat
    08:57Z); research file copy:
    https://wtbx.com/2026/12/05/italy-urges-firms-to-map-encryption-systems-as-ai-quantum-threats-grow/
    - Anchor: FIRST DISCLOSURE. Chip OFFICIAL.
22. Luxembourg - Reuters; research file copy (law firm note):
    https://www.arendt.com/news-insights/news/new-rules-on-residence-permits-for-third-country-workers-and-repealing-investor-residence-permit/
    - new worker permit law in force Saturday; the investor permit
    stops taking new applications (not "scrapped"). Anchor: EVENT.
    Chip OFFICIAL.
23. Guanare road - Reuters, Saturday. Anchor: EVENT. Chip REPORTED.
    The label restores the implements: stones and bottles hit the
    Machado convoy; no injuries reported.
24. Seoul - Yonhap, on the ministry announcement Saturday; research
    file copy: https://korean-vibe.com/article/179583142146679 -
    Anchor: FIRST DISCLOSURE. Chip OFFICIAL.
25. Mogadishu - Reuters; research file copy:
    https://qncnews.com/2026/12/05/somalia-parliament-joint-session-descends-into-chaos-over-election-law-amendments/
    - joint session Saturday. Anchor: EVENT. Chip REPORTED. The
    label says "row" (a dispute), not "clash".
26. Port Vila - Reuters; research file copy:
    https://fijiglobalnews.com/pacific-tuna-allocation-talks-end-without-agreement-at-wcpfc23/
    - session closed Saturday, allocation still not agreed (no
    "60-member" figure, no "ends without agreement" phrasing).
    Anchor: EVENT. Chip REPORTED.
27. Rottnest Island - ABC News Australia, Australia/Perth: missing
    from 05:50, found 15:30 Saturday - nearly ten hours missing,
    which is time missing / stranded, not the duration of the
    active search. Anchor: EVENT. Chip CONFIRMED.
28. Wairarapa - Electoral Commission NZ via RNZ; research file
    copy: https://kelofm.com/2026/12/04/recount-confirms-labour-as-winner-in-tightly-contested-nz-electorate/
    - recount result Saturday; McAnulty 19,683 votes, margin 71.
    Anchor: EVENT. Chip CONFIRMED (see the chip decisions: both NZ
    recounts carry the same chip).
29. Hamilton East - RNZ: recount result Saturday, final margin 189
    (widened from 173). Anchor: EVENT. Chip CONFIRMED - the stats
    strip caption says "confirmed after recount", and the chip now
    matches it.
30. Santiago - Reuters; primary report The Clinic, published
    Saturday,
    https://www.theclinic.cl/2026/12/05/que-se-vaya-rabat-que-vuelva-poduje-la-particular-manifestacion-de-comites-de-vivienda-frente-a-la-moneda-tras-la-salida-del-ministro/
    - housing committees arrived at La Moneda on Saturday morning;
    a new Saturday action, not a re-report. Anchor: EVENT. Chip
    REPORTED.
31. Chiba - J.League official site,
    https://www.jleague.jp/en/news/article/35540/ - match Saturday.
    Anchor: EVENT. Chip OFFICIAL (official result record).
32. Gimcheon - Yonhap; research file copy:
    https://www.starnewskorea.com/en/sports/2026/12/05/2026120512453649431
    - match Saturday. Anchor: EVENT. Chip CONFIRMED.
33. Yokohama - J.League official site,
    https://www.jleague.jp/en/news/article/35541/ - match Saturday.
    Anchor: EVENT. Chip OFFICIAL.
34. Sagamihara - J.League official site,
    https://www.jleague.jp/en/news/article/35542/ - match
    Saturday. Anchor: EVENT. Chip OFFICIAL.
35. Rome (Meloni) - ANSA / Adnkronos / LaPresse, three post-speech
    wire reports dated 5 Dec: the speech was delivered from the
    Atreju festival stage at Circo Massimo at 18:00 CET Saturday,
    announcing about EUR 2.5 billion in steps to help families with
    high electricity bills (carried in the story's support field in
    news.json; the stats strip instead carries the "65 years since
    the last US military execution" figure for the Hasan story).
    Anchor: EVENT. Chip CONFIRMED (a delivered speech, three wires).
36. Across Europe - UEFA.com official preview of Women's World Cup
    2027 play-off round 2: the eight second legs were played on
    Saturday 5 Dec (Iceland-Portugal, Sweden-Scotland,
    Austria-Switzerland, Norway-Wales, Republic of Ireland-Poland,
    Netherlands-Slovenia, England-Ukraine, Italy-Finland), seven
    finals places plus one inter-confederation play-off place at
    stake. No second-leg scores are printed: UEFA had not reported
    them. Anchor: EVENT. Chip OFFICIAL.

37. Houston - Concacaf official post-match recap: the United
    States defeated Mexico 3-1 in the Concacaf W Championship
    third-place match at Shell Energy Stadium, Houston, on
    Saturday 5 Dec (kick-off 14:00 CT, America/Chicago) -
    Lavelle 9', Ovalle 28' for Mexico, Shores 73', Sanchez
    78'. AP reported the same score the same day; USA Today's
    live blog closed 16:59 ET 5 Dec with the same full-time
    score. Added late (user order, 6 Dec) after the match had
    been a pending candidate while Saturday play was still
    under way. Anchor: EVENT. Chip OFFICIAL (the confederation's
    own published final score).

## Chip rule and the decisions taken this round

Single rule, printed in the page legend:
OFFICIAL = an official statement or act is the news itself, or an
official measurement. CONFIRMED = confirmed by more than one
independent source, or a direct event (a match played, a speech
delivered). REPORTED = a single source chain, not yet confirmed by
others. CLAIM = a disputing party's statement about a contestable
event.

- Uniform treatment for official statements carried by media
  (decided this round, applied to all four): Zaporizhzhia (the
  governor's announced toll figures), Reko Diq (officials' account
  of the attack), Fujairah (the minister's statement) and Woodlands
  (the prime minister's own statement) are all OFFICIAL, because in
  each case the official statement or act is itself the content of
  the news. The validator pins these chips.
- Farasan CONFIRMED -> CLAIM: the pier attack is the coalition's
  claim via SPA about a contestable event, parallel to Hormuz.
- South China Sea CONFIRMED -> REPORTED: one disputing party's
  claim on a single chain.
- Wairarapa OFFICIAL -> CONFIRMED and Hamilton East REPORTED ->
  CONFIRMED: both recounts were confirmed by a judge and reported
  by RNZ/Stuff, so both carry CONFIRMED, consistent with the stats
  caption "confirmed after recount".
- Brussels CONFIRMED -> OFFICIAL: the spokesperson's announcement
  is itself the news.
- Hasan placement (decided this round): the execution story takes
  a card - it is stronger than the weakest card and it gives North
  America an illustrated story; Woodlands stays a card and the
  Wamena slot disappeared with its story (below). Card format stays
  3-5-5 (13 cards).

## Removed from the locked list

- Wamena (was a card) - FAILED re-verification: the three-Hercules
  evacuation was a FRIDAY 4 Dec operation (TNI AU via Astakom:
  Friday 4/12, three C-130 A-1340/A-1336/A-1315, 103 residents to
  Biak). Saturday brought only one aircraft (A-1328) carrying a
  body to Malang plus a follow-up statement by Col. Asri - a
  follow-up announcement of the previous day's event, not a valid
  Saturday anchor. Removed entirely, data and page.
- Doha / Qatar PM urges dialogue, and Doha / Qatar says Hormuz
  disruption delays LNG expansion - removed by editorial decision
  (user instruction). Recorded here as dropped, not counted in the
  36, and not mentioned on the page.
- Also excluded (printed in the footer "Left out:" line): Bitcoin
  (lowest point 4 Dec); SpiceJet (announced 4 Dec); Sydney fire ban
  (4 Dec event); KwaZulu-Natal damage (4 Dec); Monet exhibition
  (running before 5 Dec); Gaza flooding (cumulative since 2 Dec).

## Risk notes

- Reko Diq: the first public disclosure anchor is Geo News at
  04:54 PKT on Saturday 5 December, local Pakistan time. In UTC
  that timestamp falls on Friday, so the story is carried on its
  local date (Asia/Karachi), which is the edition rule; the card's
  support and anchor line print the local time and the disclosure
  wording. A different wire figure of 8 killed is deliberately not
  mixed in; the toll is an early official figure, not a final
  total.
- Hormuz: the claim is anchored to the Iranian military's Saturday
  statement (Tehran time); the jet's fall was Friday. Mehr later
  retracted its earlier claim that Iranian defences downed it; the
  page prints only the friendly-fire claim, labelled CLAIM, and
  "not independently verified" in the support.
- Zaporizhzhia: both numbers are the governor's reported figures
  (4 in the city at 15:00 Saturday; 2 more in Balabyne from the
  Saturday-morning glide-bomb strike). They are never summed, and
  the Reuters roundup total of 12 (which mixes other locations and
  days) is not used.
- Timeline strip: all ten markers are local times of their stories
  (04:54 PKT, 08:00 GMT, 08:56 UAE, 12:06 AST, 12:31 CET, 13:17 CT,
  14:00 Asuncion, 15:00 EET, 15:30 AWST, 18:00 CET), each verified
  in the research files or the verification verdicts; no UTC
  conversion is printed anywhere on the page.
