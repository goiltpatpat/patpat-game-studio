# Patpat Game Studio — Crystallized Craft Lexicon

> **How to Use:** Load on demand to sharpen creative direction, shader/material calibration, procedural character animation, level pacing, and audio mixing with **exact studio vocabulary** — zero persona fluff, zero boilerplate. Apply proportionally to the genre.

---

## 1. Kinesthetics, Combat & Game Feel
*Lineage: Masahiro Sakurai, Maddy Thorson (*Celeste*), Jan Willem Nijman (Vlambeer), Freya Holmér.*

- **Hitstop / Hitlag:** `2–4` frames (light) or `5–10` frames (heavy) impact freeze. Advanced: asymmetric freeze (victim longer), micro-jitter on frozen victim mesh, keep particles/camera live. Never freeze rapid DOT ticks.
- **Frame Anatomy (`Startup -> Active -> Recovery + Cancel Windows`):** Clear anticipation wind-up -> crisp hitbox -> commit recovery, with hit-confirm cancel windows (`dash-cancel`, `jump-cancel`, IASA) rewarding skill while keeping whiff-punish risk.
- **Coyote Time & Input Buffering:** `80–120ms` (`5–7` frames @ 60Hz) post-ledge jump grace + pre-landing command buffer (consume immediately on execution).
- **Apex Hang-Time & Variable Jump Cut:** Cut gravity to `~0.5g` while `|vy| < v_apex` (jump held) for aerial precision; scale `vy *= 0.45` on early release + `1.5x–2.2x` fall gravity to kill floaty "moon physics."
- **Corner Bonk Forgiveness:** Nudge grazing head-bonks (`~0.15–0.25` capsule radii) past overhangs and pop ledge lips smoothly instead of dead-stopping momentum.
- **Framerate-Independent Damping:** Always use Freya Holmér's exponential decay `x = target + (x - target) * Math.exp(-lambda * dt)` (never `lerp(x, target, k * dt)`). Pair camera look-ahead with a small deadzone + hysteresis.
- **Trauma-Squared Micro-Juice:** `shake = trauma² * maxOffset * accessibilityScale`. Reinforce state with 1–2f hit-flash, directional sparks, and recoil—never drown hitboxes in opaque blur/shake overload.

---

## 2. 3D Art Direction, Silhouette & Lighting
*Lineage: Valve (*TF2* Illustrative Rendering), Acerola, Supergiant Games.*

- **60-30-10 Value Hierarchy:** `60%` low-chroma rough ground/backdrop (`roughness 0.72–0.92`), `30%` mid-contrast beveled architecture with AO crevices, `10%` high-chroma focal actors/objectives/threats.
- **Gameplay-Distance Silhouette & Value Grouping:** Every actor/hazard must read instantly in solid black fill at gameplay FOV. Use 3–4 broad value bands with a bottom-to-top luminance gradient (darker grounded feet -> brightest contrast at head, chest, hands, weapon).
- **Figure-Ground Luminance Separation (`>= 20–30%`):** Verify via mental grayscale squint pass—foreground actors and projectiles pop effortlessly from quieter floors.
- **Three-Point Lighting + IBL:** One dominant warm directional **Key** (casting crisp shadows) + cool **Hemisphere bounce fill** + `PMREMGenerator` **IBL (`scene.environment`)** so metals/bevels reflect real light + subtle backlight **Rim** carving silhouettes.
- **Contact Grounding:** Project a soft radial **contact blob shadow** directly onto exact `supportY` (floor *or* elevated platform) directly beneath dynamic actors so altitude & XZ landing align instantly.
- **Atmospheric Perspective & ACES/AgX Tonemapping:** Distance + height fog shifts far silhouettes toward horizon hue; ACES Filmic / AgX tonemapping smoothly desaturates bright highlights instead of harsh sRGB clipping.
- **Shape Language (Colorblind Redundancy):** Circle = safe/friendly/bouncy · Square = armored/grounded/solid · Triangle = sharp/fast/lethal.

---

## 3. PBR Materials & Stylized Shaders
- **Dielectric Albedo Calibration:** Never clip `#000000` or `#FFFFFF` on dielectrics — stay within `sRGB 40–235` (metals `sRGB 180–255`, `metalness >= 0.85`) so shadows and lighting gradients retain full dynamic range.
- **Micro-Roughness Breakup:** Modulate roughness by `±0.08–0.20` with toroidal seamless noise; uniform scalar roughness screams "untouched CGI plastic."
- **Edge-Wear Curvature, Cavity AO & Packed ORM:** Brighten/smooth convex edges, darken/roughen concave crevices, and pack glTF textures as **ORM (`R = AO, G = Roughness, B = Metalness`)** + **OpenGL `+Y` tangent-space Normal** (Scharr 3×3 gradient).
- **Masked Fresnel Rim & SSS:** Gate Fresnel `pow(1 - dot(N, V), p)` by upward/backlight masks; fake foliage/crystal/skin translucency via wrap-diffuse + backlit transmittance.
- **Triplanar Mapping & Specular AA:** Use world-space triplanar blending on cliffs/terrain to kill UV stretching; inflate roughness on high-frequency normals / use mip-safe pattern footprints to eliminate **motion shimmer** during camera pans.
- **Stylized Outlines:** Warm-to-cool hue-shifted cel ramps paired with either smooth-averaged **Inverted-Hull** meshes (clean hero silhouettes) or grazing-angle-compensated **Sobel Depth+Normal** outlines.

---

## 4. Character Design, Rigging & Procedural Animation
*Lineage: David Rosen (*Overgrowth*), Disney 12 Principles in 3D.*

- **Proportion Ratios by Camera:** Heroic 3rd-person `5–6` heads (broadened shoulders/hands/weapon); Isometric/Top-down/Chibi `2–4` heads so focal silhouettes survive steep angles.
- **70 / 20 / 10 Form Budget & Negative-Space Separation:** `70%` primary silhouette mass, `20%` secondary limbs/pauldrons/cape, `10%` tertiary rivets/trim clustered around focal joints — leave clean **rest areas**. Angle idle weapons, wands, and shields outward into clean negative space so they never cross facial expressions or collapse into the torso silhouette in a solid-black Silhouette Audit.
- **Velocity-Driven Procedural Gait:** Advance `stridePhase` proportional to ground speed (`speed * dt / strideLength`), layering double-frequency pelvic bob (`sin(2 * phase)`), lateral sway, opposite arm/leg counter-swing, and 2-bone Foot IK (eliminates foot-sliding).
- **Acceleration Pitch, Turn Banking & Secondary Spring Motion:** Pitch torso forward into velocity, bank inward on turns, drive capes/antennae/tails via damped spring/Verlet follow-through, and preserve mass during squash-and-stretch (`sx = sz = 1 / sqrt(sy)`).

---

## 5. Level Design, Streamer-Era Hook Craft & Anti-Slop
*Lineage: Nintendo (*Kishōtenketsu*), Valve, Stone Librande, LocalThunk (*Balatro*), Derek Yu, Chris Zukowski, Streamer/xQc Playtest Culture.*

- **15-Second Boot-to-Verb (xQc / Alt-F4 Filter):** Zero unskippable logos, zero modal tutorial cages, immediate playable/kinetic hook within 15 seconds, and `< 1s` frictionless restart.
- **Kishōtenketsu 4-Beat Pacing:** *Ki* (safe intro) -> *Shō* (develop) -> *Ten* (subversive twist / mechanic crossover) -> *Ketsu* (thrilling climax). Teaches without text walls.
- **Sightlines, "Weenies" & Spatial Affordances:** Anchor Macro/Meso/Micro landmarks along camera sightlines; use light pools, rails, and wear paths as leading lines.
- **Engineered Uncertainty & Clutch Escalation:** Pair clear risk-reward forks (greed vs. extraction, skip-vs-farm) with exponential escalation and **funny, readable failure** that makes players immediately think *"I can beat that on the next run."*
- **One Authored Surprise / Systemic Toy:** Include at least one deliberate multi-purpose physics/rule collision or mischievous detail so the world feels authored by a clever mind—not averaged from a dataset.
- **Anti-AI-UI-Slop, Ascending Combat Callouts & Chat-Readable HUD:** Reject generic SaaS web cards (bloated rounded pills, heavy drop shadows, gratuitous neon borders, tiny hover tooltips). Use game-native hairline/sharp geometry, high-contrast backing plates over bright skies, vertically staggered multi-hit damage ladders (`>= 1.2×` font height), and diegetic cues legible at 50% stream downscale.
- **Data-Driven World Synthesis (Frontier Scale):** Compile structured spatial data (LDtk JSON, heightmaps, GeoJSON/blueprints, or parametric grammars) directly into deterministic playable worlds rather than hand-placing monotonous repeated slabs.

---

## 6. Audio Design & Psychoacoustics
*Lineage: Andy Farnell (*Designing Sound*), Darren Korb (Supergiant).*

- **Transient / Body / Tail Layering:** `1–30ms` crisp attack transient + `30–300ms` resonant physical body + spatial decay tail.
- **Anti-Machine-Gun Jitter:** Randomize pitch (`±3–8%`), micro-gain (`±1.5dB`), and filter cutoff on repeated hits/footsteps.
- **Pentatonic Rising Combo Ladders:** Step consecutive pickups/streaks upward along a pentatonic scale (`[0, 2, 4, 7, 9, 12]` semitones) for effortless zero-UI dopamine escalation.
- **Dynamic Sidechain Ducking & Frequency Carving:** Duck music `3–8dB` (`10ms` attack / `250ms` release) on heavy impacts/telegraphs; high-pass non-bass SFX at `80–120Hz` and leave `1–4kHz` clear for combat cues.
- **Diegetic vs. Non-Diegetic Split:** Spatialize world threats/footsteps in 3D; keep HUD confirmations and streak chimes crisp in 2D.
