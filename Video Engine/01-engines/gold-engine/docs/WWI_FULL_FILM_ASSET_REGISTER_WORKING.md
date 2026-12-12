# WWI full-film asset register — working

**Rule:** Do not use unverified archive as decoration. Each archival image must have an on-screen date/place and a source/rights record. Use only as evidence inside designed, moving compositions. No fabricated archive, fabricated quotations, synthetic suffering, or unlabelled reconstruction.

## Local assets with existing provenance

| Asset | Likely use | Rights / cautions |
|---|---|---|
| `engine/projects/ww1_hook_demo/assets/archduke_franz_ferdinand_sarajevo_national_library_pd.jpg` | Sarajevo context / departure evidence | 1915 illustrated history; National Library of Poland; marked public domain on Commons. It is a departure/context image, **not** the assassination. See `ASSET_CREDITS_INTRO.md`. |
| `engine/projects/ww1_hook_demo/assets/german_soldiers_railcar_1914_pd.jpg` | Mobilisation / train transport | Commons describes 1914; unknown photographer; Commons lists public-domain/no-known-restrictions basis. See `ASSET_CREDITS_INTRO.md`. |
| `engine/projects/ww1_hook_demo/assets/wwi_british_cemetery_abbeville_1918_iwm_Q8467_pd.jpg` | Memorial context and the cost of war | IWM Q 8467, 9 Feb 1918; WAAC members at British graves; Commons public-domain statement. Use only as a respectful memorial illustration, not a literal image of all casualties. Verify territory-specific status for public distribution. |
| `engine/projects/ww1_hook_demo/assets/versailles_peace_terms_signing_1919_nara_pd.jpg` | Versailles / peace conference | NARA 531150, 28 June 1919; public domain. Keep the 1919 date visible so it is not confused with the 1918 Armistice. |
| `engine/projects/ww1_hook_demo/assets/war_room_reconstruction_v2.png` | Short, authored planning-desk reconstruction | AI-generated illustrative reconstruction, not a historical room or archival evidence. Label “ILLUSTRATIVE RECONSTRUCTION”; use only if it clarifies a planning mechanism. |
| `engine/assets/geo/world_1914.geojson` + `engine/assets/geo/world_tex_lcc.png` | Global 1914 map and selected land-checked markers | Existing map bundle contains a historical-basemap GPL notice but no named dataset author in the current credits. Do not claim more specific provenance without further confirmation. It is not a substitute for a 1918/1919 map. |
| `engine/assets/geo/relief_eu.png` | Relief texture under authored European maps | Bundled with engine. Preserve the available attribution/license notice; do not imply it is a full historical boundary dataset. |

## Existing files requiring rights or source re-check before use

The following files are present locally, but filenames alone are **not** proof of rights or provenance. Do not place them in the final cut until the source page and intended license are recorded:

- `archduke_franz_ferdinand_sarajevo_iwm_Q91848.jpg`
- `franz_ferdinand_sarajevo_brurner_dvorak_pd.jpg`
- `franz_ferdinand_sophie_guildhall_cc0.jpg`
- `franz_ferdinand_sophie_sarajevo_cc0.jpg`
- `canadian_war_graves_ypres_1916_pd.jpg` — prior notes warn that Canadian/US public-domain status does not automatically establish reuse rights in every country; verify for the target release.

Never use the LIFE-watermarked Sarajevo image noted in the project handoff.

## Sourced asset needs for acts 01–13

| Act | Asset need | Preferred treatment |
|---|---|---|
| 01 | 1914 political map / capitals / rail and naval competition | Authored date-labelled map layers. Avoid battle photographs as background. |
| 02 | Sarajevo route and conspirators | Use existing verified National Library photo; use designed route and labelled non-archival editorial graphics for the failed and later attempts. No assassination recreation. |
| 03 | Ultimatum, Serbian reply, telegram/date stamps | Primary-document scans only after confirming text/source; otherwise clearly label as authored reconstruction/editorial transcription. Never fabricate a facsimile. |
| 04 | Mobilisation platforms, Marne/Tannenberg/Balkan maps, trench details, Christmas 1914 | Create factual map animation and cross-section. Add only a few sourced photos in captioned evidence windows. |
| 05 | Indian troops, African carriers/labourers, Japan/Qingdao, African campaigns | Seek archival images from institutional collections or public-domain catalogues; identify region, date and colonial relationship. Avoid exoticising ambient audio. |
| 06 | Gallipoli, Ottoman/Caucasus/Mesopotamia, Armenian Genocide, Arab Revolt and documents | Prefer dated maps/documents and memorial/place-name design for the genocide; no graphic or sensational imagery. Confirm claims and rights for every archive. |
| 07 | Trench/arms technology, U-boats, Jutland, Verdun/Somme, early tanks | Use authored diagrams for mechanism; only sourced archive for evidence. Keep Somme killed/casualty figures distinct. |
| 08 | British home front, women in industry, rationing, air raids | Label national example as British; source images from recognized archives, show workers as agents. |
| 09 | Russian revolutions, Zimmermann Telegram, U.S. mobilization, Passchendaele/Caporetto | Prefer public primary documents and dated maps. Use a real telegram image/transcription or label editorial text clearly. |
| 10 | 1918 operations, rail movement, Amiens, Kiel, abdication, armistice carriage | Map for operations; authentic captions for photo evidence. Separate signature time from 11:00 effective time. |
| 11 | Armistice news and East Africa | Respectful, sourced archival evidence after the 5–7 second silence; distinguish the Western Front from other theatres. |
| 12 | Versailles, post-war states/mandates, League, influenza | Reuse the NARA Versailles image; create separately dated map states; do not attribute every later border directly to Sykes–Picot. Clarify that “Spanish flu” does not establish a Spanish origin. |
| 13 | Nultrace end-card / post-war trace | Designed typography and map/line motion; no archival image needed. |

## Asset acquisition workflow

1. Log the collection/source page, original creator when known, date, place, item/catalogue number, license and required credit.
2. Download original-resolution file; preserve checksum and source URL in the final credits sheet.
3. Check the crop actually used: no misleading uniforms/flags/date, no cropping that changes meaning, no visible third-party watermark.
4. Caption the image unobtrusively in the film. If the source or date is uncertain, do not present it as established fact.
5. Keep each asset paired with a designed visual action. Never stretch an archive still into a background hold to fill narration.
