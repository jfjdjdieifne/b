# Runtime architecture and production contracts

## The director does not render

Arena's AI performs semantic interpretation, research, scripting and visual directing. It emits a versioned JSON production job. The runtime treats that output as untrusted data, validates it and dispatches only to installed, probed adapters. The model never supplies shell commands or Python source for direct execution.

## Core flow

`brief -> evidence ledger -> story beats -> shot graph -> asset resolution -> scene tasks -> render tasks -> editorial timeline -> QC -> delivery`

The shot graph is causal and spatial, not merely a numbered list. Every shot has a purpose, medium, scene identity, camera start/end, actions, evidence/assets, audio cues, continuity-in and continuity-out. Every transition has a narrative motivation and an explicit next-shot handoff. The continuity validator rejects broken links, missing evidence, cycles and mismatched handoffs.

## Adapters

- `BlenderAdapter`: renders a supplied, authored .blend scene headlessly. It does not claim to generate a scene from prose.
- `ChromiumSceneAdapter`: invokes the existing repository `youtube_documentary/tools/build_scene.py` scene renderer, which uses Playwright/Chromium. It requires an authored scene config.
- `FFmpegAdapter`: assembles compatible rendered segments and inspects encoded stream metadata.
- Additional adapters must implement the common probe/validate/execute/inspect contract and include cloud smoke tests.

## Task execution

Tasks declare dependencies and are run in topological order. Successful task receipts are fingerprinted and can be resumed. The workspace path guard prevents relative artifact paths escaping the job directory. Only trusted registered handler code is invoked. No shell is used for subprocess calls.

## Capability states

- discovered: repository or executable found, not runnable yet.
- runnable: environment probe passed.
- quality_verified: actual artifact reviewed and verification receipt recorded.

A package import or executable presence is not proof of production quality. Quality verification must include the actual artifact and reviewer/time/findings.

## Editorial grammar

Transitions are selected for meaning, not for novelty. Supported transition vocabulary includes cut, dissolve, match move, whip pan, occlusion, focus handoff, sound bridge, map flythrough and continuous camera. Camera continuity is required for spatial handoffs; sound bridges can carry narrative across a visual transition. A hard cut is valid when it is the clearest editorial choice.

## Human/agent review remains a separate gate

Metadata QC cannot see whether a door opens correctly, whether a person walks naturally, whether a match move is convincing or whether music is emotionally appropriate. Actual encoded frames must be inspected in sequence and audio must be listened to. Contact sheets are triage aids, not final review.
