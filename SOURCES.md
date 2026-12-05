# Sources - news-image-20261205

One named source per story, as printed on the page. Every story is
anchored to Saturday 5 December 2026 in the local time of the event
location, either by the event itself or by its first public disclosure
that day; the per-story evidence fields (source_dates, first_reported,
event_location, event_timezone) live in news.json.

Hero + cards (rows of 3, 5, 5):
1. Zaporizhzhia - Reuters (hero credit shortened to the wire name).
2. Reko Diq, Pakistan - Associated Press; headline attributes the toll
   to officials and says "at least 5", an early figure, not a final
   total. The rescued figure is deliberately not used in the stats
   strip; the strip instead carries "about 24" hostages, attributed
   to officials.
3. Farasan pier / decisive response - Reuters, reporting the Saudi-led
   coalition claim via SPA; the pier claim is attributed to the
   coalition on the page.
4. Fujairah / MT Desh Viraat - Reuters, on Minister Sonowal's Saturday
   statement.
5. Beirut / Qassem speech - Reuters, Beirut dateline, Dec 5.
6. Banjul / Gambia vote - Reuters. The 1,773 polling stations figure
   appears only in the stats strip, not in the card text.
7. South China Sea - Reuters; attribution on the page reads
   "Philippines says" / "Manila says".
8. Wamena evacuation - Antara. The card support attributes the
   capacity figures to Col. Pnb Asri Efendi Rangkuti, Asops
   Kaskodau III, speaking to Antara in Wamena on Saturday: 100-120
   passengers per Hercules flight, depending on passenger weight,
   falling to 90-100 if most passengers are adults. The figures are
   NOT attributed to the TNI Commander.
9. Woodlands / Johor Strait - official transcript / remarks from
   the Saturday leaders' retreat, with reporting by Bernama and
   Malay Mail (not Reuters). The resolved wording is Anwar's oral
   statement only: he said the Woodlands issue had been resolved
   to both sides' satisfaction, but the official joint statement
   does not mention Woodlands and no formal instrument is cited,
   so the page attributes the claim to Anwar and does not present
   a formal settlement. Separately, Johor Strait boundary coordinates were
   only modernised from an old datum to WGS84; the agreed boundary
   itself is unchanged and other maritime issues remain open. The
   two points are not merged on the page.
10. Asuncion / Paraguay River - DINAC official reading (Saturday
    14:00 local), via Reuters: 4.94 m, up from 4.75 m that morning,
    above the 3.50 m orange threshold. An earlier cumulative figure
    of about 150 affected families (accumulated to 3 December, and
    "affected" in the primary source, not a Saturday evacuation) was
    removed from the page and the data entirely.
11. London / Chelsea-Liverpool - Reuters.
12. Brussels / De Wever budget talks - Reuters, on the spokesperson's
    Saturday announcement.
13. Doha / MI6 chief - Reuters; the phrase "potentially catastrophic
    risks" is Metreweli's own wording (card in this revision).
14. Hormuz / F-16 claim - Reuters; carried as a card in this
    revision, chip CLAIM, wording "Iran claims" kept in the headline.

Index:
15. Doha / Qatar PM - Reuters, Doha Forum opening speech.
16. Doha / Araghchi - Reuters, on-stage interview.
17. Doha / Saudi-Iranian ministers - Reuters.
18. Doha / Sharaa - AFP. The label keeps his uncertainty ("might
    sign"), the condition (only if a new Israeli government takes a
    reasonable path) and the deal type AFP reported (a security
    deal). His further hard conditions - on the 1974 agreement and
    Israeli withdrawal from territory entered since December 2024 -
    are recorded in the story's support field in news.json. The
    remark is not presented as a firm promise.
19. Doha / Qatar LNG - Reuters, on Kaabi's remarks.
20. Rome / encryption mapping - Reuters; the label uses Reuters' own
    verb "urges".
21. Luxembourg permits - Reuters; the investor permit stops taking
    new applications (not "scrapped").
22. Guanare / Machado convoy - Reuters; "no injuries reported",
    chip REPORTED with the marker shown in the index.
23. Seoul / Korea-Mercosur - Yonhap, on the ministry announcement.
24. Mogadishu / joint session - Reuters, chip REPORTED in the index.
25. Port Vila / tuna commission - Reuters; session closed Saturday,
    allocation still not agreed, chip REPORTED in the index.
26. Rottnest Island - ABC News Australia, Australia/Perth time.
    The source qualifies the duration as nearly / almost ten hours:
    missing from 05:50, found at 15:30. The page says "missing for
    nearly 10 hours"; that span is time missing / stranded, not the
    duration of the active search operation, and the stats strip no
    longer claims a 10-hour search.
27. Wairarapa recount - Electoral Commission NZ, via RNZ; margin 71
    (carried in the stats strip only, not repeated in the index
    label).
28. Hamilton East recount - RNZ; final margin 189 (stats strip only),
    chip REPORTED in the index.
29. Santiago / La Moneda rally - Reuters; Saturday morning protest
    only, chip REPORTED in the index.
30. Chiba / JEF United-Kashima - J.League official site.
31. Gimcheon / Gimcheon-Pohang - Yonhap.
32. Yokohama / Yokohama FC-Hachinohe - J.League official site.
33. Sagamihara / Sagamihara-Gunma - J.League official site.
34. Kadena drill - Kyodo (index in this revision).
35. Monza / Monza-Como - Football Italia (index in this revision).
    Chip downgraded from CONFIRMED to REPORTED: a single sports
    outlet is not wire confirmation, and the index line carries the
    [REPORTED] marker.
36. Aachen / Charlemagne Prize - Charlemagne Prize board
    announcement, via Reuters (index in this revision, as the
    lowest-hard-news ceremonial item).
37. Rome / Meloni Atreju speech - ANSA, Adnkronos and LaPresse,
    three post-speech wire reports dated 5 December 2026. Anchor:
    PM Giorgia Meloni delivered the speech from the Atreju
    festival stage at Circo Massimo, Rome, at 18:00 CET on
    Saturday; in it she announced the government is preparing
    about €2.5 billion in steps to help families with high
    electricity bills (carried in the story's support field in
    news.json). Index in this revision.
38. UEFA Women's World Cup 2027 play-offs - UEFA.com, official
    preview of play-off round 2. Anchor: the matches themselves
    on Saturday 5 December - eight second legs (Iceland-Portugal,
    Sweden-Scotland, Austria-Switzerland, Norway-Wales, Republic
    of Ireland-Poland, Netherlands-Slovenia, England-Ukraine,
    Italy-Finland), with seven finals places plus one
    inter-confederation play-off place at stake. No second-leg
    scores are printed: UEFA had not reported them. Index in
    this revision.

## Risk notes

- Reko Diq (story 2): the first public disclosure anchor is Geo News at
  04:54 PKT on Saturday 5 December, local Pakistan time. In UTC that
  timestamp falls on Friday, so the story is carried on its local date
  (Asia/Karachi), which is the edition rule. A different wire figure
  of 8 killed is deliberately not mixed in.
- Zaporizhzhia (story 1): both numbers are the governor's own reported
  figures - 4 killed in the city (announced at 15:00 Saturday, Ukraine
  time) and 2 more in Balabyne from the Saturday morning glide-bomb
  strike. They are printed side by side, never summed into a combined
  total, and no figure of 12 is used anywhere.
- Remaining risks: several index items rest on a single wire chain
  (marked REPORTED in the index where they are not direct fact);
  the Hormuz F-16 item is an unverified CLAIM and is labelled as
  such on its card; the Woodlands item depends on one leader's oral
  remark with no joint-statement corroboration, as noted above.
