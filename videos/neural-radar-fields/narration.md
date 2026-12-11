# Voice-over script

Read at a relaxed pace; timings are approximate starts in the rendered video.

**1 · Why the bed (0:00)**
Ice-flow models that project sea-level rise all start from one hidden surface: the bed, the rock beneath
kilometres of ice. A radar sounder sees the bed directly beneath the aircraft — one line of bed per flight
line, with gaps of kilometres in between. A swath radar instead maps a strip kilometres wide in a single pass.
The hard part is knowing which direction each echo came from.

**2 · The array (0:30)**
Echoes that travel the same distance arrive at the same time, so one antenna can't tell left from right. With
many antennas it can: a wave arriving at angle θ reaches each antenna a little later than the last. That extra
path, d sin θ, becomes a phase step from one antenna to the next, and the pattern of phases — the steering
vector a(θ) — is the array's fingerprint of a direction.

**3 · Today's pipeline (1:00)**
In every range bin, a beamformer like MUSIC or MVDR scans all directions at once and turns the echoes into
an image, with time running down and direction across. The bed is the bright arc: nearest at nadir, farther
off to each side. A tracker then threads a surface through that image, line after line. Off nadir the echo
fades, but an estimator and tracker return some direction regardless. Where the bed is weak, the tracked
surface follows artifacts, and nothing flags it.

**4 · The ghost (1:25)**
Real arrays aren't perfect. Alternate elements see the echo slightly differently, so the error alternates
along the array: plus, minus, plus, minus. With a perfect array, one echo gives one peak. With the
alternating error, every echo grows a copy exactly λ over 4d away in sin θ, with power |tanh(z/2)|². At
White Island, the ghost of the bright ice-surface echo lands right on the bed, and MUSIC and MVDR, built with the
production steering vectors, carry the ghost too. Lesson one: check the array on the nadir echo before doing
tomography.

**5 · A neural field of the bed (2:00)**
So rather than estimate a direction in every bin, we describe the whole bed as a function. Bed height is the
2-D nadir pick plus a network of Fourier features, introduced coarse to fine so the broad shape settles before
the roughness. The network maps every map position to bed height and reflectivity. A physical model — geometry,
refraction at the ice surface, the array as the data actually see it, englacial layers, the surface echo and
its tail, and noise — renders that bed, line by line, into the covariance each range bin should hold. We compare
that model with the measured snapshots and maximise their likelihood, with a curvature penalty. The gradients flow back
through the physics into the network: the bed is learned, not tracked.

**6 · Uncertainty from one pass (2:45)**
How well does one pass know its error? Run the fit three times from different seeds. Near nadir, where the
echo is strong, they agree to a metre or two. Their median is the bed; their spread is its uncertainty. The
predicted error follows the energy the bed returns, as SNR to the minus one-half, like the Cramér–Rao bound.
On the 2014 swath it falls from 16 metres, where the echo is 20 dB under the noise, to about 2 metres. Where
the echo is gone, conditional realisations keep the bed's roughness, and their spread is the error bar.

**7 · Does it work? (3:05)**
On synthetic frames with a known bed, the field lands within 0.3 to 0.5 metres of the truth wherever the
modelled echo is above the noise, and it reports where that is. Against a 2019 line crossing the 2014
Greenland swath, its RMS error is 2.4 metres, against 5.6 for MUSIC and 13 for MVDR. Beyond 15 degrees, MUSIC's
bed sits 32 to 75 metres too high and MVDR's 45 to 163, so the trough walls in their maps are artifacts. Two
passes five days apart, flown in opposite directions, agree within 10 metres at 90 to 96 percent of points out
to 20 degrees, and relief repeats across track down to 155-metre wavelengths, against 349 metres for MUSIC
and MVDR. One caveat: repeatability is not accuracy, because a bias both passes share cancels out of their difference.

**8 · Takeaways (3:35)**
Fit the bed, not a direction per bin. One pass gives its own error bar, and independent data confirm it
within 25 degrees of nadir. Check the array on the nadir echo first. And where trackers and the field disagree
off nadir, the tracked bed is following array artifacts or the surface echo. Next: englacial structure in 3-D.
