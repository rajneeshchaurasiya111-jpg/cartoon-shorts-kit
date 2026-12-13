# Rick's Clips: what works, what doesn't, and a spec to make shorts in this style

Study date: 2026-11-18. Channel: Ricks Clips (@RicksClips3000), 196,000 subscribers.
Sample: the **31 newest shorts**, 7 Oct to 17 Nov 2026. These are every short in the current 3D-explainer format; the 122 older shorts are a different comedy-skit format.
Together the 31 have **299.9M views and 7.10M likes**.

**Labels used on every claim**

- **[measured]**: a number computed by a script from the downloaded files.
- **[seen]**: what I saw in the frame sheets.
- **[inferred]**: my reasoning from the above. Treat it as a hypothesis.

Small groups (n < 5) are flagged. Nothing here proves cause; 30 shorts from one channel is a small sample.

---

## 1. One-page summary: the 10 rules that matter most, ranked by evidence

The ranking has two parts.

- **Rules 1-5 separate his hits from his flops.** Each has a measured difference between groups.
- **Rules 6-10 are constants.** He does them the same way in every short, hits and flops alike, so they are the price of entry, not the reason a short wins.

The two parts combine into one finding: **production is the floor; the premise decides the ceiling.**

| # | Rule | Evidence | Label |
|---|---|---|---|
| 1 | **Tell a true story about a real person who did one strange-looking physical thing, and hide why.** For example: "He put a bronze ball in a dragon's mouth…", "He poured cooking oil into the sea…". | Non-fiction shorts: median **9.9M** views (n=24). Fiction or hypothetical: median **3.9M** (n=6). His 4 lowest shorts include 2 science-explainer questions (0.15M, 0.33M) and 1 fantasy (0.57M). | measured |
| 2 | **Hold the answer back. Pivot on "You see," then reveal the reason near the end, and stop on the payoff word.** | "You see" appears in **10 of the top 10** but only 5 of the bottom 10. Shorts with it: median 10.1M (n=20); without it: 5.7M (n=10). The last spoken word lands a median **0.64 s** before the end, with no outro or call to action. | measured; seen |
| 3 | **Open with the act, not a question.** The first sentence is a third-person action ("He…/They…/A man…") or a flat surprising fact. Never "How do X work?" or "You just…". | Opens with "he did": median 9.8M (n=16). "If you…": 9.7M (n=6). Fact claim: 8.6M (n=6). **Second-person or question opening: 0.24M (n=2, both flops).** | measured; n=2 is small, so treat the question rule as strong but not proven |
| 4 | **Run 55-66 s.** | 48-66 s: median **9.9M** (n=20). 47 s or shorter: 6.8M (n=7). Over 66 s: 1.0M (n=3). From 19 Oct he moved from a median of 45 s to 63 s, and the median rose from 6.8M to 9.9M. | measured. The length change came at the same time as better visuals, so the cause is mixed (inferred). |
| 5 | **Title = a concrete object or group plus a mystery verb.** "The Ancient Jar That Warned an Empire", "Why Sailors Carried Storm Oil", "The Job Nobody Wants in Japan". Avoid textbook titles ("The Science Behind…", "How X Actually Works") and vague ones ("This Tree Hates You", "Every Memory Has a Price"). | "The X That Y": median 10.8M (n=8). "Why X": 9.9M (n=6). "How X": 6.2M (n=4). "The Science Behind X": 0.15M (n=1). "Every X": 0.57M (n=1). | measured; small groups |
| 6 | **Talk at about 3.7 words a second, from frame 0, with no dead air.** | 3.71 w/s (IQR 3.60-3.81). Speech starts at **0.00 s in 31 of 31**. Median 221 words. Rank correlation with views: -0.31, close to none. | measured |
| 7 | **Change the framing about every 2 s.** Most changes are glides, whips or 6-8-frame dissolves; hard cuts are rare. | 24.3 framing changes a minute (IQR 21.6-26.7). Median framing 2.1 s, longest 5.8 s. Same in hits and flops (24.6 vs 24.3). | measured (`tools/cuts.py`) |
| 8 | **Give every beat its own lit place.** 5-13 distinct settings per short. The light follows the story: day for the setup, sunset or storm for the turn, night or a warm interior for the explanation. | The Jar has about 13 settings (throne room, balcony, city gate, hillside at sunset, camp, moonlit field, cell, city wall, desert palace, inside the jar, mountain, cross-section). Storm Oil goes from a day deck to a night storm, then a warm galley for the explanation. | seen |
| 9 | **Flat 2D cartoon characters inside a painted, lit 3D world.** The characters have white bean heads, black ink outlines and stick limbs, and their deadpan faces are flat-lit. The world has ink edges, depth of field, fog, bloom on lamps, sun and moon, and no pure black. | Every frame across the 31 sheets. | seen |
| 10 | **One-word captions and a loud, flat mix.** White bold captions with a black outline, centred at about 70% of the screen height. Master to -14 LUFS, loudness range about 2.3 LU, true peak about -2 dBTP. | LUFS median -14.1 (all 31 between -16.1 and -14.0). LRA 2.3. True peak -2.1. | measured; seen (every sheet) |

**The one-sentence version:** a short like this wins on **what it is about and how the first sentence and title frame it**. The look and the pace only have to clear his bar, and he clears it the same way every time.

The copies confirm it (§6.2):

- **Copies of his stories got nothing.** Re-uploads and remakes of his stories got 0-1,922 views [measured].
- **Original stories in his look broke out.** The two hits among the copies (10.2M and 6.3M) were original stories built in his look and story shape [measured]. **Copy the look and the story shape, never the story.**

---

## 2. The channel at a glance

| Measure (31 shorts) | Median | Middle half (IQR) | Range | Source |
|---|---|---|---|---|
| Views | 9.58M | n/a | 0.15M - 35.1M |  |
| Length | 59.6 s | 47.2-64.6 | 31.0-77.9 | measured |
| Words | 221 | 165-239 | 114-300 | measured (YouTube auto-captions, word-timed) |
| Words per second | 3.71 | 3.60-3.81 | 3.31-4.11 | measured |
| Words in the first 3 s | 12 | 11-13 | 8-15 | measured |
| Framing changes per minute | 24.3 | 21.6-26.7 | 17.9-32.4 | measured (`tools/cuts.py`) |
| Median framing length | 2.1 s | 1.85-2.4 | 1.5-3.0 | measured |
| Longest framing | 5.8 s | 4.7-7.1 | 2.8-14.7 | measured |
| Integrated loudness | -14.1 LUFS | -15.0 to -14.0 | -16.1 to -14.0 | measured (ffmpeg ebur128) |
| Loudness range | 2.3 LU | 1.8-2.5 | 1.6-3.5 | measured |
| True peak | -2.1 dBFS | -2.7 to -2.0 | -3.6 to -1.3 | measured |
| Brightness (HSV V, 0-255) | 152 | 134-168 | 85-183 | measured (1 frame per second, 90x160) |
| Saturation (HSV S, 0-255) | 109 | 100-125 | 70-158 | measured |
| Colourfulness (Hasler-Süsstrunk) | 66 | 53-71 | 38-83 | measured |
| Likes per view | 2.30% | 1.91-2.75 | 1.45-3.83 | measured |
| Comments per 1,000 views | 0.08 | 0.05-0.15 | 0.04-0.61 | measured |
| Gap from last word to end | 0.64 s | 0.53-0.94 | 0.34-1.21 | measured |
| Speech start | 0.00 s in all 31 | | | measured |

Notes on method:

- **Framing changes.** ffmpeg's scene detector found almost none (0-3 a minute), because most of his transitions are dissolves and fast camera moves, not hard cuts. `tools/cuts.py` compares tiny frames 0.2 s apart. I checked it against a hand count on *The Ancient Jar*: 28 detected against about 31 counted at 2 frames a second, with 22 matched within 0.45 s. So read "framing changes" as **new framings: cuts, dissolves and whips together**, give or take 10-20% [measured].
- **Auto-caption word errors.** Auto-captions mishear some words. *Railroads* opens "He sawed gaps…" on the burned-in caption, but the auto-caption reads "He saw gaps…" [seen].
- **The last word is often missing from the captions.** The auto-captions drop the final word in several shorts, but the burned-in caption shows it is spoken: "invented.", "opposite.", "deck.", "customers." [seen].


---

## 3. Hits against flops (top 10 against bottom 10)

The ranking excludes *Why Samurai Feared The Flying Thunder*. It was uploaded on 17 Nov and is 1 day old, at 0.92M views. Including it would bias the bottom group. That leaves 30 shorts ranked.

**Top 10:** The Ancient Jar That Warned an Empire 35.1M · Why Perfect Railroads Don't Work 30.2M · The Job Nobody Wants in Japan 18.8M · Why Sailors Carried Storm Oil 16.8M · Your Brain's Secret Idea Zone 16.5M · The Window That Breaks Japan's Gambling Law 16.1M · What the Grave Bell Really Meant 13.8M · This Shape Saved Roller Coasters 12.4M · The Pink Prison Cell Experiment 11.4M · The Burglar Who Only Moved Furniture 10.2M.

**Bottom 10:** How Mine Salting Worked 6.7M · How a Mirror Rigged a Horse Race 5.7M · Why Drivers Started Filming The Road 4.8M · Would You Upload Your Brain? 4.0M · The Town Built Around a Button 3.8M · This Knight Found the Ultimate Loophole 1.7M · This Tree Hates You 1.0M · Every Memory Has a Price 0.57M · How Painkillers Actually Work 0.33M · The Science Behind Slot Machines 0.15M.

### 3.1 What does NOT differ (production is constant) [measured]

| Medians | Top 10 | Bottom 10 |
|---|---|---|
| Length (s) | 61.9 | 61.7 |
| Words per second | 3.71 | 3.80 |
| Framing changes per minute | 24.6 | 24.3 |
| Median framing length (s) | 2.10 | 1.88 |
| LUFS | -14.1 | -14.1 |
| Brightness | 155 | 152 |
| Saturation | 118 | 120 |
| Colourfulness | 68 | 67 |
| Motion (mean frame difference) | 20.7 | 21.3 |
| Words in the first 3 s | 12 | 12 |
| Likes per view | 2.24% | 2.58% |
| Age (days) | 26 | 27 |

Rank correlations of each measure with views are all between -0.36 and +0.11, except comments per view (-0.58: **flops get more comments per view, not fewer**) [measured].

- **Likes per view are the same in both groups.** People who did watch a flop liked it as much as people who watched a hit. *Inferred:* flops don't lose because the short is bad. They lose earlier, when people decide whether to watch at all. YouTube's swipe-away rate in the first seconds is the likely lever: topic, first sentence and title.
- **The length tie is misleading.** Both groups have the same median length, but three of the bottom four short flops run 31-41 s. Rule 4 comes from the bins, not from this table.

### 3.2 What DOES differ

1. **Topic** [measured]

   | Topic | n | Median views |
   |---|---|---|
   | odd law or society (Japan × 2) | 2 | 17.5M |
   | real invention or trick (jar, railroad, oil, grave bell, coaster, cart, cannonballs) | 7 | 13.8M |
   | mind or science | 8 | 9.7M, but ranging 0.15-16.5M |
   | crime or scam | 6 | 6.7M |
   | legend or paradox | 2 | 5.7M |
   | hypothetical or fiction | 4 | 3.9M |
   | nature danger | 1 | 1.0M |

   - Every "real invention or trick" short got at least **9.2M**.
   - Mind/science works when told as a story about a person (Idea Zone 16.5M: "If you fall asleep holding two steel balls…"). It fails when told as a textbook explanation (Painkillers 0.33M, Slot Machines 0.15M).
2. **The first sentence** [measured]
   - Hits: "He put a bronze ball in a dragon's mouth and told the emperor if this ever falls out, run." · "They buried a man alive with a bell tied to his finger." · "Gambling is illegal in Japan."
   - Flops: "How do painkillers know where the pain is?" · "You just watched two jackpot symbols land…" · "If you ever sit under this tree, it can kill you." · "He sold his happiest memory to a stranger behind a counter." (that last one is fiction).
   - The working pattern is a concrete physical act with a specific object (ball, bell, oil, pink paint, 1 inch) that sounds wrong or stupid, often followed by people laughing at it ("The whole court burst out laughing", "The whole betting room is laughing at him").
   - First-sentence length is the same (median 12.5 against 13.5 words), so **content, not length** [measured].
3. **The "You see" pivot**: present in 10 of 10 hits and 5 of 10 flops [measured].
   - It sits either right after the hook, as backstory (*Railroads* 4% in, *Jar* 11%), or late, for the reveal (*Job* 84%, *Burglar* 87%).
4. **Fiction.** Made-up worlds (*Memory*, *Button*, *Upload*, *Teleportation*, *Knight*) get a median of 3.9M against 9.9M for true stories [measured]. *Inferred:* the payoff of a true story is "this really happened", and fiction can't pay that out.
5. **Length bins**: 55-66 s wins; ≤47 s and >66 s lose (rule 4) [measured]. The 78-s short (*Memory*, 0.57M) is both his longest and fiction.
6. **The first frame** [seen]
   - Hits: all 10 open on a character performing the act with the key object in frame: the ball and dragon jar, a saw on the rails with a train coming, the oil pot over the rail, a man with a bell in the grave.
   - Flops: *Slot Machines* opens on a machine with no person. *Painkillers* opens on a person in a kitchen with no stakes in frame.

### 3.3 What doesn't explain it (checked)

- **Upload day or age.** Top and bottom groups are the same age (26 against 27 days) [measured].
- **Visual quality.** Brightness, colour and motion medians match (table above) [measured]. Contact sheets of the flops show the same craft: *Painkillers* has a rendered body-as-house world, and *Memory* has neon city nights [seen].
  - One visual difference that is *seen, not measured*: *Painkillers* stays in one pink corridor for about 20 s, and *Slot Machines* stays in one casino. The top hits change settings 5-13 times. So the number of distinct settings may matter, but n is tiny [inferred].

---

## 4. The look, in detail [seen]

- **Characters**
  - Flat 2D cartoon figures: a white bean or round head; thick black outline; dot or line eyes; flat colour clothes; thin stick arms and legs.
  - Each character is identified by one accessory: chef's hat, striped cap, bowler, crown, bandana.
  - Faces are always the same white and never shaded. Bodies sit in the 3D scene and cast contact shadows.
  - 2-5 characters per short, and the same character keeps the same design all the way through.
- **Backgrounds**
  - Full 3D environments with real perspective and painted textures: wood planks, rock strata, gravel, carpet patterns, brick. Black ink lines on the geometry edges.
  - Each setting is specific to the story and period: a Chinese throne room, a desert canyon railroad, an 18th-century ship deck, a pachinko hall, a pink cell.
  - Props fill the scene: crowds, flags, signage, lamps.
  - The newer shorts (from about 19 Oct) have richer interiors than the first ones. Compare *Teleportation* (7 Oct) with *Dashcam* (8 Nov).
- **Lighting**
  - A strong key light plus a coloured ambient. Backlit sunsets with sun rays and lavender clouds; moonlit blue nights; warm lamp-lit interiors.
  - Bloom on light sources (moon, lamp, sun, lightbulb), and no pure black anywhere.
  - Light changes with the story beat (*Jar*: palace day → sunset hill → moonlit night → bright mechanical close-up; *Storm Oil*: day → storm night → warm galley for the explanation).
- **Camera**
  - Moves are constant: low angles near character height, wide lenses, push-ins, top-down reveals (*Railroads* @8 s), and one-point-perspective corridors (pachinko hall, red carpet).
  - New framing about every 2 s; whips and dissolves between places.
  - The camera often moves *inside* the object of the story (inside the jar's mechanism, *Jar* @49-55 s).
- **Depth of field**: background blur on close and medium shots; a blurred foreground prop now and then; wide shots sharp. Fog in the far distance takes the sky colour.
- **Colour**: saturated and bright. Median saturation 109/255, brightness 152/255 [measured].
  - Dark scenes stay blue or violet, not grey: *Grave Bell* night, *Storm Oil*.
  - Each short has 2-3 dominant palettes, one per act.
- **Text on screen**
  - Captions: the current spoken word (sometimes two), white bold sans with a black outline, centred at about 70% of the height.
  - Story text is painted into the world, never floating: "CAREER DEVELOPMENT ROOM", "STORM OIL", "ALL ABOARD!", the "S. HOLT 1840-1894" gravestone, "GRAND OPENING".
  - No logos, no watermark, no title card.
- **Inserts**: flat 2D props in close-up for clocks, stopwatches, cheques, letters and receipts (*Job* @10 s, *Pink* @20 s).
- **Sound**
  - One calm narrator in every short.
  - A music bed that swells at reveals: auto-captions mark "[music]" in 26 of 31 transcripts [measured].
  - Loud and flat: -14 LUFS, LRA 2.3 [measured].
  - Spot effects are used. I did not measure how many.
- **Ending**
  - The last spoken word *is* the payoff ("…the biggest earthquake the empire had ever seen was right underneath them.").
  - The last picture shows the payoff happening (an explosion, the wave hitting the pirates).
  - It holds about 0.6 s and stops. No outro, no call to action, no "follow for more" [measured].
  - It is **not** a seamless loop: the last line does not run into the first [seen].

---

## 5. The recipe

1. **Topic.** A true historical, legal or scientific fact you can stage as one person doing one strange physical thing for a hidden reason.
   - Best groups: odd laws, old inventions and engineering tricks, scams and heists. The reason must be explainable in one mechanism ("the metal expands", "the oil flattens the wave", "one click short").
   - Avoid fiction, "what if" and body or biology explainers.
   - Check that Rick's Clips has not done it.
2. **Hook (0-3 s, about 12 words).** Speech starts at frame 0.
   - Sentence 1 is "[He/They/A man] [did concrete strange act with a specific object]". Optionally add a ticking threat ("…an army is marching straight for his fort").
   - Sentence 2 is the mockery or doubt ("The whole court burst out laughing.").
   - Frame 0 shows the character mid-act with the object and the threat in frame.
3. **Script (55-66 s, 200-240 words at 3.7 w/s).**
   1. Hook act.
   2. Doubt or mockery.
   3. "You see," and the stakes or backstory in 1-2 sentences.
   4. Escalation: the rival or authority wins at first, time passes ("Weeks later…").
   5. The turn.
   6. The reveal of the mechanism, often after a second "You see" at 65-85%.
   7. The payoff image, with the last word as the punchline.

   Use short sentences. Put dialogue in quotes in the narrator's voice. Use 1-5 specific numbers (39 feet, 82 holes, 1 inch) [measured].
4. **Shot list.**
   - 25-30 framings for 60 s, each about 2 s (1.5-3 s), the longest ≤ 6 s.
   - 5-13 distinct settings, each lit for its story beat.
   - Every framing is tied to a word in the voice-over. Use glides and 6-8-frame dissolves; hard cuts only on big jumps.
5. **Lighting and backgrounds.**
   - Act 1: day or interior warm. Act 2: sunset, backlit, violet shadows. Act 3 (explanation): night blue or a warm lamp interior.
   - Real 3D sets with painted textures and ink edges. Depth of field on close shots. Fog equals the horizon colour. No pure black.
6. **Sound.**
   - One narrator, -14 LUFS integrated, LRA ≤ 3, true peak about -2 dBTP.
   - A music bed under the voice, swelling at the reveal. A few SFX on exact words.
7. **Title.**
   - "The [Old Object] That [Surprising Verb] [Big Thing]" or "Why [Group] [Did Odd Thing]". 4-7 words, no question mark.
   - No "Science Behind", "Actually Work", "This X Hates You".
8. **Thumbnail frame.** Shorts show frame 0 in the feed, so frame 0 *is* the thumbnail: the character mid-act, the key object large, the threat or setting readable, and the first caption word visible [seen].

---

## 6. What does NOT work

### 6.1 His own flops [measured]

| Short | Views | Why (evidence) |
|---|---|---|
| The Science Behind Slot Machines | 0.15M | Textbook title. Second-person opening ("You just watched…"). 31 s long. One location (casino). The first frame has no character [seen]. |
| How Painkillers Actually Work | 0.33M | Question opening. 34.5 s long. A metaphor world (the body as a house) instead of a real event. The same pink corridor for about 20 s [seen]. |
| Every Memory Has a Price | 0.57M | Fiction (a made-up memory economy). 78 s long, the longest short. A dark palette [seen]. |
| This Tree Hates You | 1.03M | "If you…" warning. A nature fact with no act or person, no reveal mechanism. 68 s long. Loudness -16.1 LUFS, the quietest of all 31. |
| This Knight Found the Ultimate Loophole | 1.69M | A legend, not a documented event. 40.7 s long. |
| The Town Built Around a Button | 3.84M | Fiction. Opens with a static setup ("There's a button…"), not an act. |
| Would You Upload Your Brain? | 3.97M | Hypothetical question title. "If you" opening. |

### 6.2 The copies

I measured 35 shorts from eight channels copying this style, with the same tools. Every one of them started between 26 Oct and 13 Nov 2026.

- **Copying the story gets nothing.** Re-uploads and remakes of his stories got 0-1,922 views. The originals got 0.57M-9.86M. [measured]
- **The only breakouts are original stories built the same way.** Two channels had one hit each (10.2M and 6.3M), both new stories in this look. [measured]
- **The edit isn't the gap.** The same-look group matches him on framing rate and loudness. One matched or beat him on most of these numbers and still had a median of 1,455 views. [measured]
- **Where copies look worse, it's the world and the light.** Plain shapes with no texture, one flat light, empty skies, one reused set. [seen]
- **No fixed identity.** Characters change every short, so there is nothing to recognise in the next one. [seen]

| Medians, same-look copies (21 shorts) | Copies | Rick |
|---|---|---|
| Words per second | 3.31 | 3.71 |
| Framing changes per minute | 27.6 | 24.3 |
| Median framing (s) | 1.8 | 2.1 |
| LUFS | -14.1 | -14.1 |
| Saturation | 116 | 109 |
| Words in the first 3 s | 11 | 12 |

**Not determinable:** retention, impressions and swipe-away rates.

---

## 7. Spec a Claude skill can follow (numbers, not adjectives)

Targets are the measured median, with the allowed range in brackets (the IQR of his 31 shorts unless marked).

### 7.1 Concept gate (reject the idea if it fails)
- `true_event = yes`: a documented real event, law, invention or experiment. Keep the source link in the project notes.
- `act`: one physical action by a named or unnamed person with a specific object, sayable in ≤ 20 words.
- `mechanism`: the hidden reason, explainable in ≤ 2 sentences without jargon.
- `payoff_image`: a single visual where the hidden reason pays off (a wave drops on the pirates, the rail kicks sideways, the ball drops).
- `not_done_by_reference = yes`: check his uploads.
- Reject fiction, "what if", second-person "you" premises, and body or biology explainers.

### 7.2 Script
- Length: **60 s** [55-66]. Words: **225** [200-245]. Pace: **3.7 words/s** [3.6-3.8].
- Speech starts at **0.00 s**. Total internal pauses over 0.25 s: < 1 s.
- Sentence 1: ≤ 20 words, third-person past tense, contains the act plus the object. Words in the first 3 s: **12** [11-13].
- Must contain "You see," once or twice: after the hook (at 3-15% of the words) and/or before the reveal (at 64-90%).
- Beats (% of runtime):

  | Beat | % of runtime |
  |---|---|
  | hook | 0-5 |
  | doubt or mockery | 5-12 |
  | stakes | 12-30 |
  | escalation | 30-60 |
  | turn | 60-70 |
  | reveal | 70-92 |
  | payoff line | 92-99 |

- Numbers: 1-5 concrete figures.
- Ending: the last word is the payoff noun or verb. Then **0.6 s** [0.5-0.95] of picture after the last word. No call to action.

### 7.3 Title
- 4-7 words, Title Case, no question mark, no emoji.
- Pattern A: "The [Object] That [Verb] [Thing]". Pattern B: "Why [Group] [Past-tense verb] [Odd Object]".
- Banned: "Science Behind", "Actually Work", "Hates You", "Every …", "Would You".

### 7.4 Picture
- **Output**: 1080x1920, 30 fps. His uploads were downloaded at 480x854 for this study, so his master resolution was not measured.
- **Framings**: one every **2.1 s** [1.85-2.4]. That is about **24 changes per minute** [21.6-26.7] and 25-30 per 60 s. Longest hold ≤ **6 s**.
- **Transitions**: glides of 18-40 frames, a 6-8-frame dissolve on place changes, and hard cuts only on big jumps.
- **Camera**: never fully frozen for more than 12 frames; holds creep in 0.15-0.35% per frame. Lens height about 0.8x character height. Wide lens.
- **Settings**: **≥ 6** distinct, story-specific locations per 60 s (seen: 5-13 in his hits).
- **Light arc**: ≥ 2 lighting states per short (day, sunset or storm, night or warm interior). Act 3 changes light.
- **Colour**: frame mean brightness **150/255** [134-168] and saturation **110/255** [100-125] (HSV, measured the same way as `tools/measure_shorts.py`). No pixel below about 5% luma outside the ink lines. Shadows violet or blue, never brown or grey.
- **Depth of field** on about a third of shots (close and medium). Fog equals the horizon colour.
- **Characters**: flat 2D, white bean head, dark ink outline about 3 px at 1080p, stick limbs, one identifying accessory each, 2-5 named characters, the same design all the way through.
- **Frame 0**: the main character mid-act, the key object large, the setting readable.

### 7.5 Text
- **Caption**: the current word (1-2 words), white bold sans, black outline, centred at **70%** of the height, a hard swap on each word.
- **Story labels**: painted on objects in the world (signs, labels), never floating.

### 7.6 Sound
- **Loudness**: **-14.0 LUFS** integrated [-15.0 to -14.0], loudness range **2.3 LU** [1.8-2.5], true peak **-2 dBTP** [-2.7 to -2.0].
- **Voice**: one calm narrator, voice first, with word timings from the narration driving every cut and move.
- **Music**: a bed well under the speech, swelling at the turn or reveal.
- **SFX**: on exact words.

### 7.7 QA checks before publishing (all measurable with `tools/measure_shorts.py` and `tools/cuts.py`)
- Duration 55-66 s · wps 3.6-3.8 · speech_start = 0.00 · speech_end_gap 0.4-1.0 s.
- cuts_per_min 20-28 · median_shot 1.8-2.5 s · max_shot ≤ 6 s.
- LUFS -15 to -14 · LRA ≤ 3 · true peak ≤ -1 dBTP.
- Brightness 130-170 · saturation 95-130.
- The title passes 7.3, and the concept passes 7.1.

---

## 8. Method and limits

- **Sample.** Public stats, captions and low-resolution copies of the 31 shorts, used only to measure them.
- **Measuring.** `tools/measure_shorts.py` measures each short and `tools/cuts.py` finds the framing changes. Both are in the skill.
- **Hand labels.** Topic, opening type, title pattern and fiction flag are my labels.
- **Limits**
  - n = 30 ranked shorts from one channel.
  - No retention data (YouTube does not publish it).
  - Views are a snapshot on 2026-11-18.
  - Auto-caption word counts can be off by a few words.
  - The framing-change detector is about ±15% against one hand count.
  - Topic, opening and title groups are my labels and some have n ≤ 2.
  - Nothing here proves cause.
- **Not reused.** None of his footage, frames or assets are in this report or in the skill.

---

## Appendix A: every short [measured]

Sorted by views. Comments are the true totals. The opening and topic columns are hand labels.

| # | Title | Upload | Views | Likes | Comments | Len (s) | Words | w/s | Framings/min | Med framing (s) | LUFS | Bright | Sat | Opening | Topic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | The Ancient Jar That Warned an Empire (`VS1Z_Q-Klt8`) | 2026-10-19 | 35,079,811 | 938,425 | 1,500 | 64.9 | 237 | 3.65 | 25.9 | 2.1 | -14.1 | 145.0 | 101.1 | he_did | real_invention_trick |
| 2 | Why Perfect Railroads Don't Work (`7xS87iActkU`) | 2026-11-01 | 30,184,904 | 576,185 | 1,100 | 65.22 | 216 | 3.31 | 26.7 | 2.0 | -14.1 | 157.6 | 119.3 | he_did | real_invention_trick |
| 3 | The Job Nobody Wants in Japan (`0m6G8pDtzNs`) | 2026-10-22 | 18,784,340 | 652,011 | 11,000 | 60.56 | 226 | 3.73 | 27.7 | 1.8 | -14.1 | 173.4 | 106.4 | fact_claim | odd_law_society |
| 4 | Why Sailors Carried Storm Oil (`Mz72MuPgnGY`) | 2026-10-30 | 16,820,210 | 349,200 | 1,000 | 64.62 | 247 | 3.82 | 21.4 | 2.5 | -14.0 | 166.8 | 158.4 | he_did | real_invention_trick |
| 5 | Your Brain's Secret Idea Zone (`PL-Yro2meY4`) | 2026-10-11 | 16,484,463 | 433,194 | 2,700 | 39.13 | 145 | 3.71 | 24.5 | 2.0 | -15.6 | 84.8 | 118.1 | if_you | mind_science |
| 6 | The Window That Breaks Japan's Gambling Law (`eQR3pgMiUF0`) | 2026-10-15 | 16,144,146 | 383,876 | 1,300 | 45.09 | 161 | 3.57 | 18.6 | 2.4 | -14.3 | 118.1 | 124.9 | fact_claim | odd_law_society |
| 7 | What the Grave Bell Really Meant (`GM9UKnZ6JFw`) | 2026-10-24 | 13,796,451 | 293,946 | 631 | 59.56 | 221 | 3.71 | 24.2 | 2.1 | -14.0 | 151.8 | 132.7 | he_did | real_invention_trick |
| 8 | This Shape Saved Roller Coasters (`QlDPMzGmYac`) | 2026-11-06 | 12,418,108 | 213,268 | 521 | 63.2 | 239 | 3.78 | 24.7 | 2.1 | -14.0 | 143.1 | 116.9 | he_did | real_invention_trick |
| 9 | The Pink Prison Cell Experiment (`HxqtHI62otM`) | 2026-11-04 | 11,389,967 | 248,129 | 634 | 65.29 | 239 | 3.66 | 23.0 | 2.25 | -14.2 | 168.8 | 92.1 | he_did | mind_science |
| 10 | The Burglar Who Only Moved Furniture (`nzbkkEZFM8g`) | 2026-10-21 | 10,220,241 | 235,292 | 555 | 58.42 | 240 | 4.11 | 25.7 | 2.1 | -14.1 | 181.4 | 108.2 | he_did | crime_scam |
| 11 | Why Cashiers Keep Winning The Lottery (`VKsamN3Fk4U`) | 2026-10-23 | 10,003,571 | 265,908 | 639 | 57.79 | 198 | 3.43 | 24.9 | 1.9 | -15.1 | 168.3 | 106.7 | he_did | crime_scam |
| 12 | Levels of Pirate Cannonballs (`lnYLIWP2l-I`) | 2026-10-19 | 9,959,650 | 227,142 | 519 | 63.55 | 221 | 3.48 | 27.4 | 1.95 | -14.0 | 159.6 | 116.2 | if_you | real_invention_trick |
| 13 | The Instinct That Makes You Crash (`aD73kaL_PtY`) | 2026-11-15 | 9,874,032 | 189,044 | 1,100 | 59.49 | 219 | 3.68 | 28.2 | 1.9 | -14.0 | 128.4 | 69.6 | if_you | mind_science |
| 14 | Why the Second Draw Always Wins (`LC8hYwUZ-kU`) | 2026-10-27 | 9,855,594 | 317,580 | 813 | 56.12 | 222 | 3.96 | 26.7 | 1.75 | -14.0 | 147.7 | 116.7 | fact_claim | mind_science |
| 15 | An Unstoppable Spear vs an Unbreakable Shield (`PLe2Gu3FDuA`) | 2026-10-17 | 9,610,549 | 166,939 | 526 | 45.07 | 164 | 3.64 | 21.3 | 2.6 | -15.1 | 158.0 | 109.4 | he_did | legend_paradox |
| 16 | Why Humans Can't Pick Random Numbers (`TgyHSIttwdM`) | 2026-10-14 | 9,582,488 | 173,785 | 559 | 47.16 | 165 | 3.5 | 21.6 | 2.6 | -15.1 | 181.6 | 91.0 | if_you | mind_science |
| 17 | How One Cart Stopped an Entire Army (`i4hYq1oSXTg`) | 2026-11-11 | 9,212,141 | 164,456 | 698 | 66.9 | 239 | 3.57 | 17.9 | 2.4 | -14.1 | 136.5 | 97.7 | he_did | real_invention_trick |
| 18 | What If Humans Invented Teleportation? (`WbRdDyaPuAU`) | 2026-10-07 | 7,298,659 | 200,839 | 2,400 | 54.15 | 203 | 3.75 | 28.8 | 1.7 | -14.1 | 143.5 | 86.0 | fact_claim | hypothetical |
| 19 | The Scientist's Insane Time Test (`hdhggSABEws`) | 2026-10-14 | 6,786,194 | 98,323 | 312 | 40.05 | 144 | 3.6 | 21.0 | 2.2 | -15.1 | 172.2 | 99.6 | he_did | mind_science |
| 20 | He Could Spot Winning Tickets Just by Looking (`DEe0iKH4KIw`) | 2026-10-25 | 6,737,335 | 185,551 | 668 | 63.32 | 233 | 3.68 | 23.7 | 1.95 | -14.0 | 131.9 | 109.4 | fact_claim | crime_scam |
| 21 | How Mine Salting Worked (`TRUkQ1wbV2E`) | 2026-11-13 | 6,725,047 | 162,345 | 530 | 61.11 | 233 | 3.81 | 28.5 | 1.85 | -14.1 | 126.1 | 134.7 | he_did | crime_scam |
| 22 | How a Mirror Rigged a Horse Race (`5WMQhPObNqQ`) | 2026-10-29 | 5,681,846 | 156,608 | 325 | 64.13 | 245 | 3.82 | 23.4 | 1.85 | -14.0 | 149.6 | 107.3 | he_did | crime_scam |
| 23 | Why Drivers Started Filming The Road (`e9NoHjAXYIY`) | 2026-11-08 | 4,752,693 | 126,957 | 563 | 62.3 | 237 | 3.8 | 31.8 | 1.5 | -14.1 | 134.4 | 111.7 | he_did | crime_scam |
| 24 | Would You Upload Your Brain? (`eSRnuL-fVSE`) | 2026-10-08 | 3,966,688 | 116,895 | 2,400 | 56.98 | 214 | 3.76 | 24.2 | 2.1 | -15.0 | 183.3 | 72.9 | if_you | hypothetical |
| 25 | The Town Built Around a Button (`ZDy3xXA2iHk`) | 2026-10-28 | 3,841,609 | 110,367 | 383 | 65.57 | 246 | 3.75 | 22.0 | 2.5 | -14.1 | 161.4 | 112.1 | fact_claim | hypothetical |
| 26 | This Knight Found the Ultimate Loophole (`jpFJ8Z_F-qU`) | 2026-10-18 | 1,690,827 | 42,195 | 207 | 40.68 | 160 | 3.93 | 32.4 | 1.9 | -15.0 | 171.6 | 106.8 | he_did | legend_paradox |
| 27 | This Tree Hates You (`uRkLhDrKQeU`) | 2026-10-10 | 1,029,831 | 18,267 | 95 | 68.17 | 236 | 3.46 | 23.8 | 1.85 | -16.1 | 153.9 | 129.5 | if_you | nature_danger |
| 28 | Why Samurai Feared The Flying Thunder (`R-mWVMM-LAs`) | 2026-11-17 | 917,154 | 16,548 | 201 | 59.12 | 216 | 3.65 | 19.3 | 2.9 | -14.1 | 99.7 | 89.7 | he_did | real_invention_trick |
| 29 | Every Memory Has a Price (`t3OXkhlI6NQ`) | 2026-10-26 | 571,241 | 21,885 | 210 | 77.86 | 300 | 3.85 | 24.7 | 2.1 | -14.1 | 130.6 | 127.1 | he_did | hypothetical |
| 30 | How Painkillers Actually Work (`_sUAXTvJquk`) | 2026-10-17 | 326,909 | 7,431 | 48 | 34.5 | 137 | 3.97 | 24.3 | 1.8 | -14.1 | 162.3 | 127.9 | you_question | mind_science |
| 31 | The Science Behind Slot Machines (`CJwgTrfrHL0`) | 2026-10-15 | 146,970 | 2,835 | 30 | 30.98 | 114 | 3.68 | 19.4 | 3.0 | -15.1 | 146.5 | 147.9 | you_question | mind_science |
