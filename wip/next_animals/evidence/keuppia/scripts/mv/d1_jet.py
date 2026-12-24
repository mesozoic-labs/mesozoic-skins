"""Jets, medusoid strokes, speeds."""
from common import C, M, NF, S

HUF = "Abdopus aculeatus, mantle length 24 to 43 mm, 11.3 to 62.3 g, filmed in the wild and in aquaria"
M("jet_speed_abdopus", "speed of backward jetting, mean and standard deviation", [45.3, 19.4], "cm/s", HUF + "; 62 clips of 10 animals", "huffard2006", "Results, Jetting", "measured", "body lengths and video frames, no flow correction")
M("jet_speed_abdopus_bl", "the same in body lengths per second (body length = the two most distant points of the stretched animal)", [1.73, 0.80], "BL/s", HUF + "; 62 clips of 10 animals", "huffard2006", "Results, Jetting", "measured")
M("jet_speed_abdopus_max", "fastest jet", [70.1, 3.29], "cm/s, BL/s", HUF, "huffard2006", "Results, Jetting", "measured", note="the two maxima need not be the same clip")
M("headfirst_speed_abdopus", "speed of head-first swimming (funnel bent back under the body), mean and SD", [10.8, 6.4], "cm/s", HUF + "; 45 clips of 9 animals", "huffard2006", "Results, Swimming", "measured", note="1.27 +/- 0.32 BL/s, maximum 3.06 BL/s and 20.2 cm/s")
M("crawl_speed_abdopus", "speed of crawling, mean and SD", [7.3, 2.1], "cm/s", HUF + "; 86 clips", "huffard2006", "Results, Crawling", "measured", note="0.62 +/- 0.01 BL/s, 1.54 +/- 0.03 mantle lengths/s; maximum 21.3 cm/s, 1.94 BL/s, 4.31 ML/s")
M("biped_speed_abdopus", "speed of walking on two arms, mean and SD", [13.1, 11.5], "cm/s", HUF + "; 23 clips", "huffard2006", "Results, Bipedal", "measured", note="1.34 +/- 0.19 BL/s, maximum 2.25 BL/s and 19.0 cm/s")

KAZ = "Octopus vulgaris, one female of 180 g, arm swimming (medusoid), three cameras, arms and eye digitised in 3D every 0.02 s"
M("medusoid_total", "duration of the one filmed arm-swimming movement", 1.32, "s", KAZ, "kazakidi2015", "p. 1181, Fig. 3", "measured", note="the clip starts with the arms already partly open")
M("medusoid_open", "end of the opening (recovery) stroke", 0.66, "s", KAZ, "kazakidi2015", "p. 1181, Fig. 3b", "measured")
M("medusoid_close", "duration of the closing (power) stroke", 0.44, "s", KAZ, "kazakidi2015", "p. 1181, Fig. 3b", "measured", note="0.66 to 1.10 s")
M("medusoid_ratio_2015", "duration of recovery stroke : power stroke", 1.5, "ratio", KAZ, "kazakidi2015", "p. 1181", "measured", note="see conflicts: 2.5 +/- 0.5 in the longer series")
M("medusoid_ratio_series", "duration of recovery stroke : power stroke", [2.5, 0.5], "ratio, mean and SD", "two wild Abdopus aculeatus and five captive Octopus vulgaris", "sfakiotakis2013", "ICRA 2013, section on octopus videos", "measured")
M("medusoid_speed_min", "lowest speed of the body, arms wide open", 14, "mm/s", KAZ, "kazakidi2015", "p. 1181", "measured")
M("medusoid_speed_max", "highest speed of the body, at the end of the closing stroke", 250, "mm/s", KAZ, "kazakidi2015", "p. 1181", "measured")
M("medusoid_sink", "sinking speed while the arms open", 51, "mm/s", KAZ, "kazakidi2015", "p. 1181", "measured", note="the animal is heavier than water: useful for the weight in water, see sinking_estimate")
M("medusoid_accel", "highest acceleration in the closing stroke", 1300, "mm/s2", KAZ, "kazakidi2015", "p. 1181, Fig. 3c", "measured")
M("medusoid_way", "way covered in the 1.32 s", 125, "mm", KAZ, "kazakidi2015", "Fig. 3a", "estimated", "read off the plotted path by eye", "mostly in the power stroke")
M("medusoid_arm_length", "mean distance along the arm from the eye to the tip (7 arms): start, wide open, longest, end", [[0.0, 107], [0.3, 167], [0.7, 167], [0.94, 195], [1.36, 163]], "s, mm", KAZ, "kazakidi2015", "Fig. 5", "estimated", "read off the plotted curve by eye, +/- 5 mm", "part of the early growth is arms becoming visible and unrolling, not stretching")
S("medusoid", "In the opening stroke the arms go from trailing to almost perpendicular to the direction of travel, the web spreads between them and the tips curl outward and back like hooks; in the closing stroke the bases close first and the tips last, and at the end the arms are nearly straight and parallel", "ten frames 100 ms apart with the digitised arm lines, looked at", "kazakidi2015 Fig. 2 and Fig. 6; the same heart-shaped outline in Abdopus aculeatus, sfakiotakis2012 Fig. 1", "measured")
S("medusoid", "All eight arms open and close together in arm swimming", "video frames of Abdopus aculeatus and Octopus vulgaris", "sfakiotakis2012, sfakiotakis2013", "measured")

TK = "Sepioteuthis lessoniana (a loliginid squid), tethered, escape jets, 23 C"
M("squid_escape_contract", "largest contraction of the mantle diameter in an escape jet, share of the resting diameter", [-28, 2.4], "%, mean and SD", TK + ", 60 to 100 mm dorsal mantle length", "thompson_kier2001", "Table 1 and Fig. 4", "measured")
M("squid_escape_hyper", "widening of the mantle above rest just before the escape jet", [8.8, 3.8], "%, mean and SD", TK + ", 60 to 100 mm dorsal mantle length", "thompson_kier2001", "Table 1 and Fig. 4", "measured")
M("squid_escape_rate", "highest rate of contraction", [3.8, 0.55], "circumference lengths/s, mean and SD", TK + ", 60 to 100 mm dorsal mantle length", "thompson_kier2001", "Table 1", "measured")
M("squid_escape_small", "contraction and hyperinflation at 26 to 40 mm mantle length", [-31, 8.6], "%", TK, "thompson_kier2001", "Table 1", "measured", note="11 to 25 mm: -32 and +11; hatchlings -40 and +18")
M("squid_breath_trace", "mantle diameter in quiet breathing between two jets", [5.5, -7.5], "%, widest and narrowest", TK + ", one animal of 65 mm mantle length", "thompson_kier2001", "Fig. 3B", "estimated", "read off the plotted trace", "period about 0.25 to 0.3 s")
M("squid_escape_time", "time from the widest to the narrowest mantle in an escape jet, and back to rest", [0.085, 0.08], "s", TK + ", one animal of 65 mm mantle length", "thompson_kier2001", "Fig. 3B", "estimated", "read off the plotted trace")

GA = "Sepia officinalis, juveniles of 30 to 45 mm mantle length, 15 C, swimming freely away from a stimulus"
M("cuttle_contract_time", "duration of the contraction of the mantle", [0.44, 0.10], "s, mean and SD", GA, "gladman_askew2022", "Results, in vivo", "measured")
M("cuttle_refill_time", "duration of refilling", [0.39, 0.07], "s, mean and SD", GA, "gladman_askew2022", "Results, in vivo", "measured")
M("cuttle_contract_share", "share of the cycle in which the mantle contracts", [51.8, 8.5], "%, mean and SD", GA, "gladman_askew2022", "Results, in vivo", "measured")
M("cuttle_jet_rate", "jets per second", [1.39, 0.23], "1/s, mean and SD (range 0.70 to 2.92)", GA, "gladman_askew2022", "Results, in vivo", "measured")
M("cuttle_strain", "change of the mantle circumference from widest to narrowest", [0.19, 0.04], "share, mean and SD", GA, "gladman_askew2022", "Results, in vivo", "measured", note="range printed as 0.09 to 0.31 in the Results and 0.15 to 0.31 in the Discussion, see conflicts")
M("cuttle_best_rate", "contraction rate at which the isolated mantle muscle gave the most power", [1.4, 0.8], "1/s: juveniles at 15 C, adults at 11 C", "Sepia officinalis, muscle strips", "gladman_askew2022", "Results", "measured", note="so bigger and cooler animals jet more slowly")

BA = "Lolliguncula brevis (a finned squid) in a water tunnel"
M("lolli_jet_rate", "mantle contractions per second in steady swimming", [1.6, 2.2], "1/s, lowest and highest class mean (SD 0.2 and 0.5)", BA + ", 3 to 8.9 cm mantle length", "bartol2001", "Results, Mantle", "measured", note="does not depend on speed; 1 to 2.9 cm animals: 2.4 at 3 cm/s to 4.1 at 18 cm/s")
M("lolli_mantle_change_large", "change of the mantle diameter in a jet, peak to peak, 7 to 8.9 cm mantle length", "0.004 x + 0.17", "cm, x = speed in cm/s", BA, "bartol2001", "Fig. 4 regressions", "measured", note="5 to 6.9 cm: 0.003 x + 0.14; 3 to 4.9 cm: 0.002 x + 0.10")
M("lolli_mantle_change_share", "the same as a share of the mean diameter in steady cruise", 0.07, "share of the diameter, peak to peak", BA + ", one of 4.4 cm at 6 cm/s and one of 7.3 cm at 9 cm/s", "bartol2001", "Fig. 3 and Fig. 5A", "estimated", "read off the plotted traces: 1.53 to 1.645 cm and 2.36 to 2.55 cm")
M("lolli_speed_pulse", "swing of the speed in each jet around the 6 cm/s of the flow", [2.75, -2.5], "cm/s", BA + ", 4.4 cm at 6 cm/s, tail-first", "bartol2001", "Fig. 3", "estimated", "read off the plotted trace", "so about +/- 40 % of the mean speed")
M("lolli_accel_pulse", "acceleration in each jet, highest and lowest", [30, -22], "cm/s2", BA + ", 4.4 cm at 6 cm/s, tail-first", "bartol2001", "Fig. 3", "estimated", "read off the plotted trace")
M("lolli_pitch", "angle of the mantle and of the arms above the horizontal through several jets", [[6, 10], [18, 27]], "degrees, mantle range and arms range", BA + ", 4.4 cm at 6 cm/s, tail-first", "bartol2001", "Fig. 3", "estimated", "read off the plotted traces")
M("lolli_funnel_open", "diameter of the funnel mouth, closed and widest", [0.07, 0.52], "cm", BA + ", 7.3 cm at 9 cm/s, tail-first", "bartol2001", "Fig. 5A", "estimated", "read off the plotted trace", "widest early in the contraction")

YO = "Lolliguncula brevis, juveniles and adults, free escape jets"
M("lolli_escape_speed", "mean speed in an escape jet", [[4.16, 1.84], [8.82, 2.88]], "mantle lengths/s, adults and juveniles, mean and SD", YO, "york2020", "Results and Table 1", "measured")
M("lolli_funnel_angle", "angle of the funnel to the horizontal in escape jets", [[20.84, 8.09], [14.86, 2.72], [76.34, 13.64]], "degrees: adults, juveniles, paralarvae, mean and SD", YO, "york2020", "p. 4 and Table 1", "measured")
M("lolli_escape_mantle_short", "mantle diameter through one short escape jet: before, widest, narrowest, refilled", [1.72, 1.78, 1.22, 1.74], "cm at 0, 0.03, 0.13 and 0.25 s", YO + ", example A", "york2020", "Fig. 5A", "estimated", "read off the plotted curve", "contraction shaded from 0.035 to 0.11 s; -31 % of the widest diameter")
M("lolli_escape_mantle_long", "mantle diameter through one long escape jet: before, widest, narrowest, refilled", [2.17, 2.35, 1.86, 2.17], "cm at 0.01, 0.045, 0.15 and 0.30 s", YO + ", example B", "york2020", "Fig. 5B", "estimated", "read off the plotted curve", "contraction shaded from 0.045 to 0.14 s; -21 % of the widest diameter")
M("lolli_escape_speed_peak_late", "time by which the fastest moment follows the end of the contraction", [0.045, 0.06], "s, examples A and B", YO, "york2020", "Fig. 5", "estimated", "read off the plotted curves: 73 cm/s at 0.155 s and 58 cm/s at 0.20 s", "smoothed curves; the peak lies in the early refilling")
M("lolli_escape_fin", "sideways travel of the fin tip at the start of the jet, and folded", [[1.95, 0.8], [2.2, 1.25]], "cm, examples A and B", YO, "york2020", "Fig. 5", "estimated", "read off the plotted curves", "one flap at the start of the contraction, then the fins lie against the mantle")

M("funnel_widest_phase", "moment at which the funnel is widest", [0.25, 0.40], "share of the contraction of the mantle", "Doryteuthis opalescens and Sepioteuthis lessoniana", "choi2026", "Results, Fig. 2", "measured", note="the funnel springs back while the mantle is still contracting")

S("jet form", "In fast backward jetting a small octopus is fully elongated, with straight arms held tightly together and smooth skin; other forms are a V of arms, arms spread to the sides, and curled arms (slower, four cases)", "62 clips; Fig. 1A and 2A looked at", "huffard2006", "measured")
S("jet form", "Octopus vulgaris, O. californicus and Enteroctopus dofleini jet with the arms spread to the sides", "stated with citations (Wells 1990, Norman 2000)", "huffard2006, Discussion", "measured")
S("jet cost", "Jetting soon leads to an oxygen debt and stops the hearts, so octopuses jet for short distances only", "stated with citations (Wells et al. 1987)", "huffard2006; abstract of wells1987", "measured")
S("jet order", "In a squid the collar closes first, then the front edge of the mantle contracts, 17 ms later the rest of the mantle; the head is drawn back into the mantle within 34 ms and stays there until the end of the jet; then the front edge flares out and the fins unfold and undulate", "high-speed video, tethered animals", "thompson_kier2001, Results", "measured")
S("jet and refilling", "Refilling takes longer than the contraction in steady swimming of a finned squid (P = 0.0002)", "water tunnel", "bartol2001", "measured")
C("ratio of the slow opening to the fast closing in arm swimming", "2.5 +/- 0.5 (seven animals, sfakiotakis2013)", "1.5 (one sequence of one 180 g Octopus vulgaris, kazakidi2015)", "2.5 for a full stroke", "the single 2015 clip begins with the arms already partly open, so its opening stroke is cut short; 2.5 comes from seven animals")
C("range of the mantle strain of juvenile cuttlefish", "0.09 to 0.31 (Results)", "0.15 to 0.31 (Discussion of the same paper)", "the mean 0.19 +/- 0.04", "both places agree on the mean")
C("speed of multi-armed walking in Abdopus aculeatus", "0.68 +/- 0.15 cm/s (printed)", "0.80 +/- 0.16 BL/s with a maximum of 10.6 cm/s (same sentence)", "6.8 cm/s", "0.8 body lengths/s of an animal of about 8 to 10 cm is 6 to 8 cm/s, so the printed 0.68 has lost its decimal place; the factor 10 is my reading, not an erratum")
