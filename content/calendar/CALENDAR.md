# Zenith Melodics - 30 Day Production Calendar

> Goal: 1 hour of lofi content per day, Monday-Friday, starting 4/13/2026
> Dry run week: 4/6 - 4/10 | Production begins: 4/13

---

## Week 0: Dry Runs (Apr 6-10)

| Date | Title | Instruments | Theme | Visual Style |
|------|-------|-------------|-------|--------------|
| Mon 4/6 | **Rainy Windowsill** | Jazzy piano, mellow drums, soft bass, rain ambience | Cozy rainy evening study session | Anime interior, warm tones, rain effect |
| Tue 4/7 | **Golden Hour Drift** | Rhodes piano, vinyl drums, fingerpicked guitar, ambient pad | Sunset chill vibes | Anime rooftop, golden/orange palette, city skyline |
| Wed 4/8 | **Café Daydream** | Upright piano, brush drums, upright bass, coffee shop ambience | Morning coffee shop ambiance | Anime cafe interior, warm morning light, wood tones |
| Thu 4/9 | **Stargazer** | Synth pad, plucked guitar, lo-fi drums, subtle bells | Late night contemplation under stars | Anime night scene, deep blue/purple, starry sky |
| Fri 4/10 | **Autumn Leaves** | Warm piano, tape-saturated drums, cello, wind ambience | Peaceful autumn afternoon walk | Anime autumn park, orange/red/gold, falling leaves |

---

## Week 1: Production (Apr 13-17)

| Date | Title | Instruments | Theme | Visual Style |
|------|-------|-------------|-------|--------------|
| Mon 4/13 | **Moonlit Pages** | Soft piano, lo-fi drums, vinyl crackle, page turning | Late night reading session | Anime reading nook, moonlit blue, candlelight warmth |
| Tue 4/14 | **Sunday Morning** | Music box, gentle drums, acoustic guitar, birdsong | Lazy weekend morning | Anime sunny bedroom, white/cream/pastel, morning light |
| Wed 4/15 | **Tidal Whisper** | Marimba, lo-fi drums, synth bass, ocean waves | Seaside relaxation | Anime coastal scene, pastel sunset, ocean blues |
| Thu 4/16 | **Velvet Dawn** | Flute, jazzy chords, tape drums, ambient strings | Early morning peace | Anime dawn landscape, pink/lavender/soft gold |
| Fri 4/17 | **Neon Puddles** | Synth keys, 808 drums, electric bass, city rain | Night walk through rainy city | Anime urban night, neon pink/blue/purple, rain reflections |

---

## Week 2: Production (Apr 20-24)

| Date | Title | Instruments | Theme | Visual Style |
|------|-------|-------------|-------|--------------|
| Mon 4/20 | **Greenhouse Mornings** | Kalimba, soft drums, acoustic bass, nature ambience | Tending plants in a sunny greenhouse | Anime greenhouse, lush green/warm sunlight, botanical |
| Tue 4/21 | **Paper Cranes** | Koto, lo-fi drums, soft bass, wind chimes | Japanese-inspired tranquility | Anime Japanese traditional, cherry blossom pink, zen |
| Wed 4/22 | **Foggy Harbor** | Accordion, muted trumpet, swing drums, foghorn | Misty morning at a quiet harbor | Anime harbor, muted blue/grey/white, foggy |
| Thu 4/23 | **Cinnamon Clouds** | Warm piano, shaker, fretless bass, rain on tin roof | Baking on a rainy afternoon | Anime kitchen, warm amber/cream, cozy baking |
| Fri 4/24 | **Skyline Reverie** | Vibraphone, lo-fi drums, synth pad, distant traffic | Rooftop daydreaming above the city | Anime rooftop panorama, warm sunset orange/pink |

---

## Week 3: Production (Apr 27 - May 1)

| Date | Title | Instruments | Theme | Visual Style |
|------|-------|-------------|-------|--------------|
| Mon 4/27 | **Library Echoes** | Celesta, brush drums, double bass, quiet footsteps | Studying in a grand library | Anime grand library, rich wood/amber, light beams |
| Tue 4/28 | **Honey & Lavender** | Ukulele, finger snaps, soft bass, bees buzzing | Sunny afternoon in a flower field | Anime countryside, lavender purple/sunny gold, pastoral |
| Wed 4/29 | **Basement Grooves** | Electric piano, boom bap drums, slap bass, record scratch | Vintage vinyl session | Anime retro studio, warm brown/orange, vinyl culture |
| Thu 4/30 | **Wandering Lanterns** | Erhu, lo-fi drums, ambient pad, flowing water | Night festival along a lantern-lit river | Anime festival night, golden glow, river reflections |
| Fri 5/1 | **Pillow Fort Chronicles** | Glockenspiel, gentle drums, warm bass, fairy lights | Childhood nostalgia | Anime pillow fort, fairy light glow, childhood cozy |

---

## Week 4: Production (May 4-8)

| Date | Title | Instruments | Theme | Visual Style |
|------|-------|-------------|-------|--------------|
| Mon 5/4 | **Moss & Stone** | Acoustic guitar, hand drums, flute, forest ambience | Hiking through ancient moss-covered forest | Anime enchanted forest, deep green/dappled gold |
| Tue 5/5 | **Rooftop Garden** | Thumb piano, lo-fi drums, synth bass, wind | Urban rooftop garden oasis | Anime rooftop garden, lush green/blue sky |
| Wed 5/6 | **Ink & Solitude** | Piano, lo-fi drums, bowed bass, pen scratching | Late night journaling | Anime desk scene, dark blue/candlelight amber |
| Thu 5/7 | **Tangerine Sky** | Steel drum, lo-fi drums, bass guitar, seagulls | Tropical beach sunset chill | Anime tropical sunset, tangerine/pink/teal |
| Fri 5/8 | **Closing Time** | Saxophone, piano chords, swing drums, bar ambience | Last song at a quiet jazz bar | Anime jazz bar, dim warm amber/dark wood |

---

## Pipeline Usage

```bash
# Dry run (no generation, just prints plan)
python -m src.pipeline --dry-run

# Generate for a specific date
python -m src.pipeline --date 2026-04-13

# Generate without uploading (local testing)
python -m src.pipeline --date 2026-04-13 --skip-upload

# Generate full week
python -m src.pipeline --all-week --skip-upload
```
