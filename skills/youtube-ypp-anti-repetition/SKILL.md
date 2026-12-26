---
name: youtube-ypp-anti-repetition
description: Use when planning, creating, batching, or auditing YouTube videos, playlists, AI-assisted music mixes, or ambient/lo-fi episodes for a channel aiming for YouTube Partner Program (YPP) monetization—especially to prevent Inauthentic Content, Mass-Produced, or Reused Content rejections and ensure high creative differentiation across uploads.
---

# YouTube YPP Anti-Repetition & Creative Originality

## Overview

Under YouTube's **Inauthentic Content** policy (updated July 15, 2025, formerly *Repetitious / Mass-Produced Content*), channels are evaluated **channel-wide** by human reviewers for unmistakable human creative direction. AI-assisted music and visuals are eligible for YPP **only when each upload delivers distinct creative value** and fails the "interchangeable template" test.

## The Core Litmus Test: The Swap Test

Before producing or publishing any new episode, run the **Swap Test** against your last 5 uploads:

> *"If a YouTube reviewer swapped the audio tracklist, visual scene, or description between Episode A and Episode B, would they immediately notice it belongs to a completely different creative concept?"*

If the answer is **no** ("same room, different wallpaper", same beats reshuffled, same copy-paste description with 1 noun changed) — **stop and redesign before rendering.**

## 6 Mandatory YPP Originality Pillars

### 1. Visual Originality & Real Motion (Zero Static Wallpapers)
- **Unique World Per Episode:** Never reuse the same background image, room layout, or identical color palette across episodes. Vary setting, architecture, weather, time of day, and mascot pose/activity (`~1/4` frame hero mascot doing something scene-specific: curled by fireplace, watching seaside waves, reading in bamboo rain, riding midnight train).
- **Mandatory Per-Scene Object Animation:** Static JPEGs or bare particle overlays look mass-produced. Every new episode must include custom localized motion (e.g., `background/motion_rig.json` with mascot tail wagging, idle breathing, curtain/foliage sway, localized mug steam) layered with scene-matched weather/lighting.
- **No 3-in-a-Row Visual Monotony:** Never schedule 3 consecutive episodes with the same lighting/weather profile (rotate warm hearth → bright morning seaside → misty green rain → twilight autumn).

### 2. Zero Audio Recycling & Curated Sound Design
- **0% Track Overlap Across Long-Form Episodes:** Every long-form episode must use fresh, previously unpublished audio tracks (`MD5` verified across the whole catalog). Never reshuffle the exact same 10–15 tracks into a new upload.
- **Curated Mixing, Not Raw AI Dumps:** Crossfade tracks intentionally, normalize/limit loudness cleanly, and layer bespoke scene-matched environmental ambience (rain on glass, hearth crackle, ocean shore, forest wind) plus exact `HH:MM:SS` tracklist chapters.
- **Commercial Rights Hygiene:** Only monetize audio generated under a paid commercial-rights license (or original DAW recordings / cleared licenses); archive invoices/export receipts.

### 3. High Creative Differentiation & Storytelling (Worldbuilding)
- **Micro-Story Per Episode:** Every episode needs a distinct narrative moment, original 2-line scene hook, unique title angle, and unique pinned community question — never copy-paste boilerplate descriptions with 1 word swapped.
- **Channel Format Diversity (Break the "Factory Feed" Look):** Mix your channel's Videos & Shorts tabs so reviewers see an active human creator:
  1. **Themed Long-Form Worlds** (distinct seasons, locations, moods, music sub-genres).
  2. **Animated Character Shorts** (mascot micro-actions: tail wag, cozy check-ins, loopable moments).
  3. **Human Proof-of-Work Content (1 per ~10–15 uploads or Channel Trailer):** Short timelapse/behind-the-scenes clip showing your real workflow (pixel-art rigging, audio mixing, character sheet, editing timeline). Human reviewers treat visible creator workflow as strong proof against mass-production flags.

### 4. Metadata, Thumbnail & Disclosure Integrity
- **Distinct Editorial Thumbnails:** Every upload gets a bespoke title lockup & color grade (`designing-lofi-thumbnails`), distinct mood copy (2–3 words), never cloning identical text across uploads.
- **Honest AI Disclosure:** Always check YouTube Studio's altered/synthetic media box when AI music or visuals are central. YouTube explicitly states accurate disclosure does **not** disqualify YPP, whereas hiding synthetic media risks manual rejection.
- **No Spam Tags:** Never stuff unrelated franchises, games, or keyword blocks into descriptions.

### 5. Pre-Render Mechanical Gate (`pipeline/ypp_audit.py`)
Run automated checks before rendering/uploading every new episode:

| Gate | Threshold | Failure Action |
| :--- | :--- | :--- |
| **Audio MD5 Overlap** | `0%` reused tracks vs. prior long-form episodes | Block render until fresh tracks are supplied |
| **Background Image MD5** | `100%` unique image hash across all episodes | Block render; generate a new original scene |
| **Object Animation Rig** | `motion_rig.json` present (`tail_wag` / `curtain_sway` / `cat_breathe`) | Add custom per-scene rig before rendering |
| **Title & Hook Uniqueness** | Jaccard word similarity `< 0.55` vs. any prior episode | Rewrite title & description hook from scratch |
| **Consecutive Mood Variety** | Max `2` consecutive episodes with same `effect_profile` or `genre` | Reorder queue or switch scene weather/genre |

### 6. YPP Review & 21-Day Appeal Readiness
Keep every episode's original production workspace intact (`prompt.txt`, base art, `motion_rig.json`, raw music tracks, pipeline scripts, character reference sheet). Before applying at `1,000 subs + 4,000 watch hours`:
- Audit the **most-viewed** and **5 most recent** uploads first (these are what YPP human reviewers inspect first).
- Ensure zero generic/unmodified stock uploads sit at the top of the channel.
- If an appeal video is ever requested, record a 2-minute narrated screen walkthrough showing your custom animation rig code, audio mixing chain, and Kumo brand design process.

## Red-Flag Disqualifiers (Immediate Stop)

- Stretching 1 static unedited image with zero custom animation to 1–3 hours.
- Reusing the same tracklist across multiple long-form uploads with only a new title/background.
- Publishing 3+ visually identical "dark bedroom / neon desk" videos back-to-back.
- Using copy-paste title/description templates where only one noun changes (`Rainy X Lofi` × 15).
- Uploading raw single 2-minute AI tracks in bulk without curation, mixing, or original visual craft.
