# 3D_PRINCIPLES: when to use 3D, when not to, and how to make it professional (v1, 2026-10-17)

> The user's correction (2026-10-17): "Not everything has to be 3D. You need to understand which shots need 3D and which don't. And 3D doesn't mean an ugly model floating in space or on a dark background like PowerPoint; it has its own rules and craft."
> This file is the law for choosing the dimension of every shot. It's written in two layers: **(A) what I saw in the references with timestamps** (the evidence) and **(B) the craft standard** (general professional knowledge). Layer B gets verified/corrected by every new reference (Apple next).

---
## 1. The three levels (it's not "3D or not")
| level | what it is | a reference example |
|---|---|---|
| **2D** | flat elements on a layer facing the camera (icons, text, charts, flat maps) | the Crypto pyramid 12:48, the VC cycle 48:37, the Axie economy 45:10, audio cards 48:13 |
| **2.5D** | flat planes (pages, photos, panels) placed in 3D space: tilt + perspective + DOF + a camera that moves between them | evidence pages tilted 5–35° (Crypto everywhere), the photo galleries 12:04, **the "CRYPTO MACHINE" board** (it was flat on a plane, it showed at 54:03), PayPal notifications flying 0:44, the ledger in perspective 15:25 |
| **True 3D** | an object or environment with volume, material and lighting | the gold coin in the vault 1:15 (Crypto), the old Macintosh 1:52, floppy disks on a dollar bill 2:06, the bank 8:45, envelopes folding 13:27–13:34, the eBay laptop 16:46 (PayPal) |

**My mistake that taught me this:** in the 2fps review I called the Crypto board "a real 3D neon world". Scope showed it's 2.5D. **Most of what feels like 3D in the references is actually 2.5D.**

## 2. The decision rule (for each sentence/shot)
Ask in order:
1. **Is the point a relationship, a number, a flow or a comparison?** → **2D.** Clarity before anything; 3D hurts reading here (the eye gets lost in perspective). The references explain all their economies and mechanisms in 2D (the pyramid, the VC, Axie).
2. **Is the content a document, a photo, a headline, a UI or a collection of evidence?** → **2.5D.** The material is flat by nature; it needs depth and life (tilt, DOF, camera), not a model.
3. **Does the thing have volume or material that carries meaning (gold, a building, a device, money), or is it a space we travel through (a vault, an office, a museum, a city)?** → **True 3D.**
4. **Is there a transformation that needs a third dimension?** (an envelope folding into a shape, a card flipping to reveal a face, a cube whose faces are the story's stages, a domino flip) → **True 3D** for the duration of the transformation only.
5. **A title or a logo at a big moment (title, a new player's entrance)?** → **3D text with a real material** (Crypto 1:16 gold glow, PayPal "FREE MONEY" 0:37, the eBay letters flying through the camera 16:46).

**Observed share (approximate from my review):** Crypto ≈ 5% true 3D, ≈ 45% 2.5D, the rest 2D/real footage. PayPal: true 3D is more frequent (stylised objects and environments), but it's always inside a set.

## 3. Ugly 3D (forbidden), and its professional counterpart
| ugly (PowerPoint-3D) | professional (observed + craft) |
|---|---|
| A lone model spinning in a void on black or a dark gradient | **A set that tells the story**: the floppy disks stand **on a dollar bill** (the floor = money) PayPal 2:06; the coin **inside a vault** with a door the camera passes through, Crypto 1:15; the offices as an open cutaway, PayPal 11:16 |
| A constant-speed turntable | **A camera with a purpose**: a push toward the meaning, a crane up that reveals 3 banks (8:45), an orbit that ends on the next element. Eased, never linear |
| Default grey/plastic material | **A material that carries meaning**: gold with variable roughness, paper with texture, glass, a lit screen |
| Flat lighting | **Key + a strong rim light** to separate from the background + practical lights (screen glow, neon) + soft bloom on the highlights |
| An object with no shadow, "floating" | A contact shadow/reflection on the floor, or a fog/haze that gives depth |
| Everything sharp | **DOF + a rack-focus**: the foreground and background blurred |
| A 3D look that doesn't match the 2D | **One look per video** (PayPal: stylised teal/blue renders; Crypto: gold metal + dark grunge) and the same grade + grain + vignette over the 3D and 2D |
| An empty atmosphere | Particles with meaning: drifting snow (2:00), flying bills (0:37), sparks/gold (1:19) |
| 3D text with a default bevel | 3D text on the plane of the world (aligned with its perspective) and lit like it |
| A long 3D shot without development | 2–6s with continuous slow motion + one change (a renewal) inside it, or a meaningful transformation |

## 4. Professional 3D standard (B: craft; to verify on Apple and later)
- **Lens:** 35–50mm for environments, 85mm+ (compression) for a single object. Avoid wide-angle distortion except for an intended effect.
- **Camera path:** in-out eased (ease-in-out cubic/expo), motion blur on fast moves, slight handheld drift (0.2–0.5%) so it doesn't look like a robot.
- **Lighting:** an HDRI environment for realistic reflections + key/rim + practicals. ACES/Filmic tone mapping.
- **Materials:** PBR (metalness/roughness + normal maps). No default materials.
- **Post:** bloom on highlights only, DOF/bokeh, film grain, vignette, subtle chromatic aberration at the edges, a grade matching the video's colour code.
- **Integration with 2D:** labels in 2.5D attached to the object's position (they follow the camera), not stickers fixed on the screen.
- **Engine (Three.js):** MeshPhysicalMaterial + PMREM/RoomEnvironment + ACESFilmic + ContactShadows + postprocessing (UnrealBloom, Bokeh, Film, Vignette) + camera paths (CatmullRom + easing). For 2.5D: textured planes in a perspective scene + DOF (cheaper and more readable than modelling).

## 5. Mapping by sentence type (short; the full index is in `SENTENCE_TO_VISUAL.md`)
- A number/statistic → 2D (a counter on an object) or 2.5D (an evidence page + a selection).
- A mechanism/economy → 2D icons that transform.
- A person → 2.5D (a gallery of floating frames) or a cut-out with depth layers.
- A company/institution → 3D building/product on a meaningful floor, **or** 2.5D logo/sign on the concept board.
- A place → a textured map (2D/2.5D with relief + extrusion); a 3D globe only for a global change of scale.
- A physical product (iPhone, a coin, a device) → **true 3D** with a professional material and lighting.
- A document/news/tweet → 2.5D.
- An emotional peak → real footage/stillness. No 3D.

## 6. Review rule from now on
In every reference's notes, each shot gets a dimension tag: `[2D]`, `[2.5D]` or `[3D]`, plus the reason (why the reference chose it). That builds the dimension DB from evidence, not from guessing.
