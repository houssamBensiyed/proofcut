# Technique coverage

## 01 — Visual Assets

### Real-World Media

#### Original footage

Specialists

- [Original footage planner](../.codex/agents/techniques/01/t01_original_footage_planner.toml)
- [Original footage worker](../.codex/agents/techniques/01/t01_original_footage_worker.toml)
- [Original footage reviewer](../.codex/agents/techniques/01/t01_original_footage_reviewer.toml)

Dependencies

- **Rushes** — camera roll, take number, capture clock
- **Action** — subject mark, entry frame, exit frame
- **Continuity** — screen direction, ambient bed

Steps

1. Match slate to shot log
2. Sync field tracks
3. Trim to the complete action

Playback review

Does the shot preserve the recorded sequence?

Repair

Recheck slate and handles

#### Stock footage

Specialists

- [Stock footage planner](../.codex/agents/techniques/01/t01_stock_footage_planner.toml)
- [Stock footage worker](../.codex/agents/techniques/01/t01_stock_footage_worker.toml)
- [Stock footage reviewer](../.codex/agents/techniques/01/t01_stock_footage_reviewer.toml)

Dependencies

- **Work** — asset ID, provider, actual location
- **Match** — period cues, subject exclusions
- **Edit** — crop bounds, usage range, illustrative label

Steps

1. Compare preview to brief
2. Conform the full resolution master
3. Mark contextual use

Playback review

Could viewers mistake stock for a specific event?

Repair

Replace the misleading excerpt

#### Cinematic B-roll

Specialists

- [Cinematic B-roll planner](../.codex/agents/techniques/01/t01_cinematic_b_roll_planner.toml)
- [Cinematic B-roll worker](../.codex/agents/techniques/01/t01_cinematic_b_roll_worker.toml)
- [Cinematic B-roll reviewer](../.codex/agents/techniques/01/t01_cinematic_b_roll_reviewer.toml)

Dependencies

- **Motif** — story link, visual detail
- **Motion** — leading edge, move duration
- **Cut** — light continuity, phrase landing

Steps

1. Find the motivated detail
2. Match motion into the insert
3. Hold through the phrase

Playback review

Does the detail explain the line without distracting from it?

Repair

Shorten the entrance

#### Observational footage

Specialists

- [Observational footage planner](../.codex/agents/techniques/01/t01_observational_footage_planner.toml)
- [Observational footage worker](../.codex/agents/techniques/01/t01_observational_footage_worker.toml)
- [Observational footage reviewer](../.codex/agents/techniques/01/t01_observational_footage_reviewer.toml)

Dependencies

- **Observation** — continuous take, observer position
- **Timing** — actual delay, unbroken interval
- **Ethics** — identity limits, staging disclosures

Steps

1. Verify chronology
2. Retain natural pauses
3. Mark removed time

Playback review

Does the edit imply intervention or a faster response?

Repair

Restore the observation interval

### Archival Media

#### Archival videos

Specialists

- [Archival videos planner](../.codex/agents/techniques/01/t01_archival_videos_planner.toml)
- [Archival videos worker](../.codex/agents/techniques/01/t01_archival_videos_worker.toml)
- [Archival videos reviewer](../.codex/agents/techniques/01/t01_archival_videos_reviewer.toml)

Dependencies

- **Reel** — accession, edge codes, transfer generation
- **Cadence** — source fps, interlace order
- **Context** — shot date, original framing

Steps

1. Locate the reel frames
2. Recover the recorded cadence
3. Fit the original aperture

Playback review

Do movement and original framing survive conversion?

Repair

Correct field order and retime

#### Archival photographs

Specialists

- [Archival photographs planner](../.codex/agents/techniques/01/t01_archival_photographs_planner.toml)
- [Archival photographs worker](../.codex/agents/techniques/01/t01_archival_photographs_worker.toml)
- [Archival photographs reviewer](../.codex/agents/techniques/01/t01_archival_photographs_reviewer.toml)

Dependencies

- **Origin** — Photographer, negative ID, capture date
- **Image** — Uncropped scan, resolution, damage
- **Framing** — Reveal region, crop limits, source credit

Steps

1. Verify the original
2. Prepare a reversible cleanup
3. Move from context to the chosen detail

Playback review

Does the crop preserve the meaning of the full photograph?

Repair

Lost context → restore the surrounding area.

#### Historical recordings

Specialists

- [Historical recordings planner](../.codex/agents/techniques/01/t01_historical_recordings_planner.toml)
- [Historical recordings worker](../.codex/agents/techniques/01/t01_historical_recordings_worker.toml)
- [Historical recordings reviewer](../.codex/agents/techniques/01/t01_historical_recordings_reviewer.toml)

Dependencies

- **Carrier** — catalog ID, transfer speed
- **Speech** — speaker, timecoded transcript
- **Presentation** — noise limits, source caption

Steps

1. Check the transfer speed
2. Align intelligible phrases
3. Pair them with the dated credit

Playback review

Is every quoted word traceable to the recording?

Repair

Return to the unprocessed transfer

#### Restored archival footage

Specialists

- [Restored archival footage planner](../.codex/agents/techniques/01/t01_restored_archival_footage_planner.toml)
- [Restored archival footage worker](../.codex/agents/techniques/01/t01_restored_archival_footage_worker.toml)
- [Restored archival footage reviewer](../.codex/agents/techniques/01/t01_restored_archival_footage_reviewer.toml)

Dependencies

- **Scan** — source generation, scratch map
- **Treatment** — stabilization anchors, cleanup mask
- **Comparison** — untreated frame, disclosure

Steps

1. Lock the reference scan
2. Stabilize and repair marked defects
3. Compare before and after at speed

Playback review

Did restoration erase a real feature or invent motion?

Repair

Reduce cleanup in the affected region

### Historical Evidence

#### Newspapers

Specialists

- [Newspapers planner](../.codex/agents/techniques/01/t01_newspapers_planner.toml)
- [Newspapers worker](../.codex/agents/techniques/01/t01_newspapers_worker.toml)
- [Newspapers reviewer](../.codex/agents/techniques/01/t01_newspapers_reviewer.toml)

Dependencies

- **Issue** — Masthead, edition, date, page
- **Passage** — Headline, article text, neighboring qualification
- **Highlight** — Column coordinates, exact words, reading hold

Steps

1. Identify the issue
2. Register the article crop
3. Highlight the passage with the publication date

Playback review

Can the viewer distinguish what was reported from what was proven?

Repair

Truncated quote → widen the passage and extend the hold.

#### Manuscripts

Specialists

- [Manuscripts planner](../.codex/agents/techniques/01/t01_manuscripts_planner.toml)
- [Manuscripts worker](../.codex/agents/techniques/01/t01_manuscripts_worker.toml)
- [Manuscripts reviewer](../.codex/agents/techniques/01/t01_manuscripts_reviewer.toml)

Dependencies

- **Folio** — shelfmark, recto or verso
- **Handwriting** — line positions, uncertain glyphs
- **Gloss** — literal transcription, translation notes

Steps

1. Orient the folio
2. Match each glyph to its transcription
3. Reveal uncertain readings separately

Playback review

Can the viewer distinguish ink from editorial additions?

Repair

Correct the glyph overlay

#### Letters

Specialists

- [Letters planner](../.codex/agents/techniques/01/t01_letters_planner.toml)
- [Letters worker](../.codex/agents/techniques/01/t01_letters_worker.toml)
- [Letters reviewer](../.codex/agents/techniques/01/t01_letters_reviewer.toml)

Dependencies

- **Provenance** — sender, recipient, postmark
- **Passage** — salutation, adjacent lines, omissions
- **Privacy** — address mask, signature treatment

Steps

1. Check correspondence order
2. Locate the quoted sentences
3. Mask protected personal details

Playback review

Is the writer and intended recipient clear?

Repair

Restore the relevant heading

#### Historical documents

Specialists

- [Historical documents planner](../.codex/agents/techniques/01/t01_historical_documents_planner.toml)
- [Historical documents worker](../.codex/agents/techniques/01/t01_historical_documents_worker.toml)
- [Historical documents reviewer](../.codex/agents/techniques/01/t01_historical_documents_reviewer.toml)

Dependencies

- **Record** — issuing body, revision number
- **Status** — draft or final, effective date
- **Excerpt** — article number, exceptions

Steps

1. Verify the operative edition
2. Locate the provision
3. Show it with its exceptions

Playback review

Is the right version in force at the narrated date?

Repair

Replace the edition and re-anchor the provision

#### Historical maps

Specialists

- [Historical maps planner](../.codex/agents/techniques/01/t01_historical_maps_planner.toml)
- [Historical maps worker](../.codex/agents/techniques/01/t01_historical_maps_worker.toml)
- [Historical maps reviewer](../.codex/agents/techniques/01/t01_historical_maps_reviewer.toml)

Dependencies

- **Sheet** — survey date, edition, cartographer
- **Reference** — historic names, map key, scale
- **Alignment** — control landmarks, distortion limits

Steps

1. Date the map sheet
2. Match stable landmarks
3. Reveal historic names within the original legend

Playback review

Are later boundaries clearly separated from the period map?

Repair

Remove anachronistic boundaries

### Digital Evidence

#### Website screenshots

Specialists

- [Website screenshots planner](../.codex/agents/techniques/01/t01_website_screenshots_planner.toml)
- [Website screenshots worker](../.codex/agents/techniques/01/t01_website_screenshots_worker.toml)
- [Website screenshots reviewer](../.codex/agents/techniques/01/t01_website_screenshots_reviewer.toml)

Dependencies

- **Capture** — URL, archive timestamp
- **Viewport** — scroll offset, zoom
- **Integrity** — domain visibility, personal fields

Steps

1. Verify capture time
2. Crop with domain context
3. Highlight the cited interface state

Playback review

Is the screenshot from the relevant version?

Repair

Restore the dated viewport

#### Social media screenshots

Specialists

- [Social media screenshots planner](../.codex/agents/techniques/01/t01_social_media_screenshots_planner.toml)
- [Social media screenshots worker](../.codex/agents/techniques/01/t01_social_media_screenshots_worker.toml)
- [Social media screenshots reviewer](../.codex/agents/techniques/01/t01_social_media_screenshots_reviewer.toml)

Dependencies

- **Post** — canonical link, time zone, edit status
- **Thread** — parent post, reply relation
- **Privacy** — handles, avatar treatment

Steps

1. Verify the quoted thread
2. Keep the parent context
3. Redact unrelated accounts

Playback review

Could a reply be mistaken for the original statement?

Repair

Reinstate thread hierarchy

#### Screen recordings

Specialists

- [Screen recordings planner](../.codex/agents/techniques/01/t01_screen_recordings_planner.toml)
- [Screen recordings worker](../.codex/agents/techniques/01/t01_screen_recordings_worker.toml)
- [Screen recordings reviewer](../.codex/agents/techniques/01/t01_screen_recordings_reviewer.toml)

Dependencies

- **Session** — application version, starting state
- **Actions** — cursor path, click frames, loading time
- **Privacy** — notification masks, account fields

Steps

1. Inspect the full session
2. Mark action and response frames
3. Track redactions through scrolling

Playback review

Does each visible click precede its actual response?

Repair

Restore missing interaction frames

### AI-Generated Media

#### AI-generated images

Specialists

- [AI-generated images planner](../.codex/agents/techniques/01/t01_ai_generated_images_planner.toml)
- [AI-generated images worker](../.codex/agents/techniques/01/t01_ai_generated_images_worker.toml)
- [AI-generated images reviewer](../.codex/agents/techniques/01/t01_ai_generated_images_reviewer.toml)

Dependencies

- **Artwork** — generation or edit prompt, visual references
- **Limits** — excluded factual details, disclosure wording
- **Plate** — transparent edges, placement anchors

Steps

1. Generate or edit the directed image
2. Inspect identity and margins
3. Place the labeled illustration

Playback review

Can viewers identify the image as illustrative?

Repair

Edit the approved reference to remove the invented detail

#### Photorealistic AI videos

Specialists

- [Photorealistic AI videos planner](../.codex/agents/techniques/01/t01_photorealistic_ai_videos_planner.toml)
- [Photorealistic AI videos worker](../.codex/agents/techniques/01/t01_photorealistic_ai_videos_worker.toml)
- [Photorealistic AI videos reviewer](../.codex/agents/techniques/01/t01_photorealistic_ai_videos_reviewer.toml)

Dependencies

- **Basis** — approved imagery, forbidden likenesses
- **Motion** — action limits, temporal anchors
- **Disclosure** — persistent label, comparison frames

Steps

1. Verify the approved synthetic clip
2. Inspect temporal consistency
3. Label the full range

Playback review

Are identities and geometry stable with unmistakable disclosure?

Repair

Replace the unstable segment

#### Cinematic AI recreations

Specialists

- [Cinematic AI recreations planner](../.codex/agents/techniques/01/t01_cinematic_ai_recreations_planner.toml)
- [Cinematic AI recreations worker](../.codex/agents/techniques/01/t01_cinematic_ai_recreations_worker.toml)
- [Cinematic AI recreations reviewer](../.codex/agents/techniques/01/t01_cinematic_ai_recreations_reviewer.toml)

Dependencies

- **Period** — documented setting, fictional details
- **Continuity** — reference frame, wardrobe, light direction
- **Treatment** — movement limits, recreation notice

Steps

1. Align with the approved reference
2. Match motion across generated takes
3. Carry the disclosure through every cut

Playback review

Does the recreation stay consistent with the dated evidence?

Repair

Correct the inconsistent reference and affected take

### Reconstructed Media

#### Historical reenactments

Specialists

- [Historical reenactments planner](../.codex/agents/techniques/01/t01_historical_reenactments_planner.toml)
- [Historical reenactments worker](../.codex/agents/techniques/01/t01_historical_reenactments_worker.toml)
- [Historical reenactments reviewer](../.codex/agents/techniques/01/t01_historical_reenactments_reviewer.toml)

Dependencies

- **Take** — production log, depicted event
- **Period** — costume check, prop exclusions
- **Use** — performance range, staging notice

Steps

1. Match the take to the event
2. Check period cues frame by frame
3. Trim with staging clearly marked

Playback review

Is the staged source distinct from original archive?

Repair

Replace the anachronistic take

#### 3D reconstructions

Specialists

- [3D reconstructions planner](../.codex/agents/techniques/01/t01_3d_reconstructions_planner.toml)
- [3D reconstructions worker](../.codex/agents/techniques/01/t01_3d_reconstructions_worker.toml)
- [3D reconstructions reviewer](../.codex/agents/techniques/01/t01_3d_reconstructions_reviewer.toml)

Dependencies

- **Survey** — reference drawings, measured anchors
- **Mesh** — world scale, missing geometry, material references
- **Coverage** — occlusion landmarks, reconstruction notice

Steps

1. Normalize survey units
2. Build the evidenced mesh
3. Test sightlines from the approved camera

Playback review

Do model dimensions and occlusions match the survey?

Repair

Correct scale before camera integration

#### Digital environments

Specialists

- [Digital environments planner](../.codex/agents/techniques/01/t01_digital_environments_planner.toml)
- [Digital environments worker](../.codex/agents/techniques/01/t01_digital_environments_worker.toml)
- [Digital environments reviewer](../.codex/agents/techniques/01/t01_digital_environments_reviewer.toml)

Dependencies

- **World** — layout reference, depth planes
- **Surfaces** — material scale, texture sources
- **Continuity** — vanishing lines, atmosphere limits

Steps

1. Register the environment layout
2. Apply directed surface detail
3. Match depth across the moving view

Playback review

Do perspective and texture scale stay coherent?

Repair

Repair the affected depth plane

#### Period illustrations

Specialists

- [Period illustrations planner](../.codex/agents/techniques/01/t01_period_illustrations_planner.toml)
- [Period illustrations worker](../.codex/agents/techniques/01/t01_period_illustrations_worker.toml)
- [Period illustrations reviewer](../.codex/agents/techniques/01/t01_period_illustrations_reviewer.toml)

Dependencies

- **Print** — illustrator, publication date
- **Intent** — commission, audience bias
- **Framing** — caption margin, attribution

Steps

1. Verify publication context
2. Preserve the original caption
3. Identify the illustration as an interpretation

Playback review

Is the illustration presented in its historical context?

Repair

Restore original attribution

#### Silhouette recreations

Specialists

- [Silhouette recreations planner](../.codex/agents/techniques/01/t01_silhouette_recreations_planner.toml)
- [Silhouette recreations worker](../.codex/agents/techniques/01/t01_silhouette_recreations_worker.toml)
- [Silhouette recreations reviewer](../.codex/agents/techniques/01/t01_silhouette_recreations_reviewer.toml)

Dependencies

- **Pose** — approved silhouette reference, identity limits
- **Layers** — profile cutout, background contrast
- **Action** — joint pivots, overlap order

Steps

1. Obtain the directed silhouette
2. Separate moving parts by reference edits
3. Animate the readable contour

Playback review

Is the gesture legible without invented identifying features?

Repair

Edit the profile and re-register pivots

### Human Recordings

#### Interviews

Specialists

- [Interviews planner](../.codex/agents/techniques/01/t01_interviews_planner.toml)
- [Interviews worker](../.codex/agents/techniques/01/t01_interviews_worker.toml)
- [Interviews reviewer](../.codex/agents/techniques/01/t01_interviews_reviewer.toml)

Dependencies

- **Session** — respondent, interviewer, date
- **Answer** — question context, quote boundaries
- **Sync** — audio slate, caption timing

Steps

1. Match speaker to session
2. Align original sound
3. Retain the question where it changes meaning

Playback review

Does the excerpt answer the actual question asked?

Repair

Restore the qualifying exchange

#### Public speeches

Specialists

- [Public speeches planner](../.codex/agents/techniques/01/t01_public_speeches_planner.toml)
- [Public speeches worker](../.codex/agents/techniques/01/t01_public_speeches_worker.toml)
- [Public speeches reviewer](../.codex/agents/techniques/01/t01_public_speeches_reviewer.toml)

Dependencies

- **Event** — venue, occasion, date
- **Address** — transcript paragraph, full sentence
- **Crowd** — reaction source, applause duration

Steps

1. Match the event record
2. Locate the sentence in the address
3. Preserve the actual audience response

Playback review

Does the response belong to this line?

Repair

Remove unrelated crowd coverage

#### Witness recordings

Specialists

- [Witness recordings planner](../.codex/agents/techniques/01/t01_witness_recordings_planner.toml)
- [Witness recordings worker](../.codex/agents/techniques/01/t01_witness_recordings_worker.toml)
- [Witness recordings reviewer](../.codex/agents/techniques/01/t01_witness_recordings_reviewer.toml)

Dependencies

- **Origin** — recorder, capture conditions
- **Account** — direct observations, reported details
- **Protection** — voice masking, identifying visuals

Steps

1. Authenticate the capture
2. Mark what was personally observed
3. Apply approved privacy treatment

Playback review

Is secondhand information separated from direct testimony?

Repair

Restore the witness qualification

#### Expert recordings

Specialists

- [Expert recordings planner](../.codex/agents/techniques/01/t01_expert_recordings_planner.toml)
- [Expert recordings worker](../.codex/agents/techniques/01/t01_expert_recordings_worker.toml)
- [Expert recordings reviewer](../.codex/agents/techniques/01/t01_expert_recordings_reviewer.toml)

Dependencies

- **Credentials** — discipline, recorded affiliation
- **Statement** — scope, confidence interval
- **Source** — session timestamp, linked study

Steps

1. Verify credentials at recording
2. Trace the claim to its research
3. Trim without losing confidence limits

Playback review

Is the claim narrower than the evidence allows or overstated?

Repair

Reinstate the stated uncertainty

## 02 — Cinematography

### Camera Framing

#### Extreme wide shot

Specialists

- [Extreme wide shot planner](../.codex/agents/techniques/02/t02_extreme_wide_shot_planner.toml)
- [Extreme wide shot worker](../.codex/agents/techniques/02/t02_extreme_wide_shot_worker.toml)
- [Extreme wide shot reviewer](../.codex/agents/techniques/02/t02_extreme_wide_shot_reviewer.toml)

Dependencies

- **Geography** — horizon, terrain bounds
- **Scale** — tiny subject, reference landmark
- **Read** — orientation cue, hold frames

Steps

1. Establish terrain limits
2. Place the scale reference
3. Hold until the subject can be located

Playback review

Is the subject findable within the geography?

Repair

Adjust the landmark framing

#### Wide shot

Specialists

- [Wide shot planner](../.codex/agents/techniques/02/t02_wide_shot_planner.toml)
- [Wide shot worker](../.codex/agents/techniques/02/t02_wide_shot_worker.toml)
- [Wide shot reviewer](../.codex/agents/techniques/02/t02_wide_shot_reviewer.toml)

Dependencies

- **Stage** — action bounds, entry routes
- **Framing** — headroom, ground contact
- **Travel** — exit direction, edge clearance

Steps

1. Trace the complete action
2. Fit the full body and ground
3. Protect exits throughout the move

Playback review

Is the whole action visible without edge clipping?

Repair

Widen the travel margin

#### Medium shot

Specialists

- [Medium shot planner](../.codex/agents/techniques/02/t02_medium_shot_planner.toml)
- [Medium shot worker](../.codex/agents/techniques/02/t02_medium_shot_worker.toml)
- [Medium shot reviewer](../.codex/agents/techniques/02/t02_medium_shot_reviewer.toml)

Dependencies

- **Body** — torso crop, hand range
- **Look** — eyeline, lead room
- **Space** — background separation, caption area

Steps

1. Frame the torso
2. Check the widest gesture
3. Reserve room on the gaze side

Playback review

Are gestures and expression readable together?

Repair

Move the crop below the hands

#### Close-up

Specialists

- [Close-up planner](../.codex/agents/techniques/02/t02_close_up_planner.toml)
- [Close-up worker](../.codex/agents/techniques/02/t02_close_up_worker.toml)
- [Close-up reviewer](../.codex/agents/techniques/02/t02_close_up_reviewer.toml)

Dependencies

- **Focus** — expression or feature, sharp plane
- **Composition** — eye line, edge crop
- **Timing** — reaction onset, settled beat

Steps

1. Locate the expressive feature
2. Set the tight frame
3. Hold through the reaction

Playback review

Can the expression be read at normal speed?

Repair

Adjust the reaction hold

#### Extreme close-up

Specialists

- [Extreme close-up planner](../.codex/agents/techniques/02/t02_extreme_close_up_planner.toml)
- [Extreme close-up worker](../.codex/agents/techniques/02/t02_extreme_close_up_worker.toml)
- [Extreme close-up reviewer](../.codex/agents/techniques/02/t02_extreme_close_up_reviewer.toml)

Dependencies

- **Detail** — target mark, surrounding identifier
- **Resolution** — source pixels, magnification ceiling
- **Context** — preceding wide reference, match position

Steps

1. Anchor the detail in context
2. Isolate within pixel limits
3. Match into the tight crop

Playback review

Can the viewer still identify the object?

Repair

Restore the contextual lead-in

#### Macro shot

Specialists

- [Macro shot planner](../.codex/agents/techniques/02/t02_macro_shot_planner.toml)
- [Macro shot worker](../.codex/agents/techniques/02/t02_macro_shot_worker.toml)
- [Macro shot reviewer](../.codex/agents/techniques/02/t02_macro_shot_reviewer.toml)

Dependencies

- **Scale** — reproduction ratio, scale cue
- **Optics** — working distance, critical focus depth
- **Surface** — glare angle, texture detail

Steps

1. Set the physical scale
2. Align the sharp plane
3. Check reflections across the detail

Playback review

Is the tiny feature sharp with a credible size cue?

Repair

Refine the focal plane

### Camera Perspectives

#### Aerial / drone shot

Specialists

- [Aerial / drone shot planner](../.codex/agents/techniques/02/t02_aerial_drone_shot_planner.toml)
- [Aerial / drone shot worker](../.codex/agents/techniques/02/t02_aerial_drone_shot_worker.toml)
- [Aerial / drone shot reviewer](../.codex/agents/techniques/02/t02_aerial_drone_shot_reviewer.toml)

Dependencies

- **Route** — flight path, altitude range
- **Ground** — orientation landmark, travel vector
- **View** — horizon roll, descent timing

Steps

1. Align aerial footage to geography
2. Follow the approved path
3. Settle on the ground reference

Playback review

Can the viewer orient the aerial view relative to the ground?

Repair

Correct roll or landmark alignment

#### Low-angle shot

Specialists

- [Low-angle shot planner](../.codex/agents/techniques/02/t02_low_angle_shot_planner.toml)
- [Low-angle shot worker](../.codex/agents/techniques/02/t02_low_angle_shot_worker.toml)
- [Low-angle shot reviewer](../.codex/agents/techniques/02/t02_low_angle_shot_reviewer.toml)

Dependencies

- **View** — eye height, upward angle
- **Lines** — vertical convergence, foreground limits
- **Meaning** — scale cue, subject emphasis

Steps

1. Establish the low viewpoint
2. Protect vertical references
3. Evaluate the implied stature

Playback review

Does the angle exaggerate authority or scale beyond intent?

Repair

Reduce the upward angle

#### High-angle shot

Specialists

- [High-angle shot planner](../.codex/agents/techniques/02/t02_high_angle_shot_planner.toml)
- [High-angle shot worker](../.codex/agents/techniques/02/t02_high_angle_shot_worker.toml)
- [High-angle shot reviewer](../.codex/agents/techniques/02/t02_high_angle_shot_reviewer.toml)

Dependencies

- **Position** — elevated origin, downward pitch
- **Coverage** — floor plan, subject footprint
- **Overlap** — foreground clearance, shadow shapes

Steps

1. Check the elevated sightline
2. Separate subjects against the ground
3. Maintain layout through movement

Playback review

Are relative positions visible without misleading scale?

Repair

Change elevation to clear the overlap

#### POV shot

Specialists

- [POV shot planner](../.codex/agents/techniques/02/t02_pov_shot_planner.toml)
- [POV shot worker](../.codex/agents/techniques/02/t02_pov_shot_worker.toml)
- [POV shot reviewer](../.codex/agents/techniques/02/t02_pov_shot_reviewer.toml)

Dependencies

- **Observer** — eye position, height
- **Look** — gaze target, visible field
- **Continuity** — preceding eyeline, return angle

Steps

1. Match the observer’s gaze
2. Restrict the view to their sightline
3. Return to the observer

Playback review

Does the shot show only what the observer could see?

Repair

Remove objects outside the sightline

#### Over-the-shoulder shot

Specialists

- [Over-the-shoulder shot planner](../.codex/agents/techniques/02/t02_over_the_shoulder_shot_planner.toml)
- [Over-the-shoulder shot worker](../.codex/agents/techniques/02/t02_over_the_shoulder_shot_worker.toml)
- [Over-the-shoulder shot reviewer](../.codex/agents/techniques/02/t02_over_the_shoulder_shot_reviewer.toml)

Dependencies

- **Anchor** — foreground shoulder, screen side
- **Partner** — eye height, face clearance
- **Axis** — conversation line, reverse angle

Steps

1. Establish the dialogue axis
2. Place shoulder and partner
3. Match the reverse eyeline

Playback review

Does the shoulder frame the partner without hiding expression?

Repair

Shift the foreground crop

#### Bird's-eye view

Specialists

- [Bird's-eye view planner](../.codex/agents/techniques/02/t02_bird_s_eye_view_planner.toml)
- [Bird's-eye view worker](../.codex/agents/techniques/02/t02_bird_s_eye_view_worker.toml)
- [Bird's-eye view reviewer](../.codex/agents/techniques/02/t02_bird_s_eye_view_reviewer.toml)

Dependencies

- **Plane** — ground origin, north reference
- **Projection** — vertical axis, scale variation
- **Layout** — object footprints, route spacing

Steps

1. Align to the ground plane
2. Correct unwanted tilt
3. Separate overlapping footprints

Playback review

Are plan-view distances and directions legible?

Repair

Restore top-down alignment

### Camera Movement

#### Static shot

Specialists

- [Static shot planner](../.codex/agents/techniques/02/t02_static_shot_planner.toml)
- [Static shot worker](../.codex/agents/techniques/02/t02_static_shot_worker.toml)
- [Static shot reviewer](../.codex/agents/techniques/02/t02_static_shot_reviewer.toml)

Dependencies

- **Anchor** — locked frame, stable landmark
- **Action** — internal movement, frame edges
- **Hold** — start frame, exit frame

Steps

1. Register a fixed reference
2. Remove unintended drift
3. Play the complete internal action

Playback review

Does framing stay still while the action remains visible?

Repair

Stabilize against the anchor

#### Pan

Specialists

- [Pan planner](../.codex/agents/techniques/02/t02_pan_planner.toml)
- [Pan worker](../.codex/agents/techniques/02/t02_pan_worker.toml)
- [Pan reviewer](../.codex/agents/techniques/02/t02_pan_reviewer.toml)

Dependencies

- **Arc** — start bearing, end bearing
- **Rate** — turn duration, easing
- **Landing** — target landmark, settle length

Steps

1. Lock pitch and origin
2. Sweep the approved horizontal arc
3. Settle on the landmark

Playback review

Is the horizontal move readable without judder?

Repair

Lengthen the turn or adjust easing

#### Tilt

Specialists

- [Tilt planner](../.codex/agents/techniques/02/t02_tilt_planner.toml)
- [Tilt worker](../.codex/agents/techniques/02/t02_tilt_worker.toml)
- [Tilt reviewer](../.codex/agents/techniques/02/t02_tilt_reviewer.toml)

Dependencies

- **Axis** — pivot height, pitch endpoints
- **Reveal** — vertical landmark, occlusion frame
- **Limits** — roll tolerance, top clearance

Steps

1. Fix the horizontal bearing
2. Rotate through the specified pitch
3. Hold the upper or lower detail

Playback review

Does the vertical reveal land without rolling the frame?

Repair

Rekey pitch endpoints

#### Push-in

Specialists

- [Push-in planner](../.codex/agents/techniques/02/t02_push_in_planner.toml)
- [Push-in worker](../.codex/agents/techniques/02/t02_push_in_worker.toml)
- [Push-in reviewer](../.codex/agents/techniques/02/t02_push_in_reviewer.toml)

Dependencies

- **Focus** — target point, initial scale
- **Approach** — path length, foreground clearance
- **Finish** — final size, deceleration

Steps

1. Set the starting separation
2. Advance toward the subject
3. Ease into the final emphasis

Playback review

Does the approach reveal useful detail without collision?

Repair

Shorten the approach path

#### Pull-out

Specialists

- [Pull-out planner](../.codex/agents/techniques/02/t02_pull_out_planner.toml)
- [Pull-out worker](../.codex/agents/techniques/02/t02_pull_out_worker.toml)
- [Pull-out reviewer](../.codex/agents/techniques/02/t02_pull_out_reviewer.toml)

Dependencies

- **Start** — detail bounds, focal subject
- **Retreat** — distance, obstacles
- **Reveal** — context landmark, closing composition

Steps

1. Begin on the known detail
2. Retreat along the cleared route
3. Hold the newly visible context

Playback review

Does the wider view explain the detail’s surroundings?

Repair

Change the retreat endpoint

#### Tracking

Specialists

- [Tracking planner](../.codex/agents/techniques/02/t02_tracking_planner.toml)
- [Tracking worker](../.codex/agents/techniques/02/t02_tracking_worker.toml)
- [Tracking reviewer](../.codex/agents/techniques/02/t02_tracking_reviewer.toml)

Dependencies

- **Subject** — position samples, heading
- **Follow** — relative offset, lag
- **Coverage** — screen position, lead clearance

Steps

1. Sample subject movement
2. Apply the directed follow offset
3. Smooth turns while retaining lead room

Playback review

Does the subject remain consistently framed during turns?

Repair

Correct lag on the affected keys

#### Dolly

Specialists

- [Dolly planner](../.codex/agents/techniques/02/t02_dolly_planner.toml)
- [Dolly worker](../.codex/agents/techniques/02/t02_dolly_worker.toml)
- [Dolly reviewer](../.codex/agents/techniques/02/t02_dolly_reviewer.toml)

Dependencies

- **Track** — world endpoints, rail curve
- **Lens** — fixed focal length, focus distances
- **Parallax** — near reference, far reference

Steps

1. Lay out the travel rail
2. Move the viewpoint at fixed focal length
3. Measure relative foreground shift

Playback review

Does genuine parallax accompany camera travel?

Repair

Correct the translation track

#### Orbit

Specialists

- [Orbit planner](../.codex/agents/techniques/02/t02_orbit_planner.toml)
- [Orbit worker](../.codex/agents/techniques/02/t02_orbit_worker.toml)
- [Orbit reviewer](../.codex/agents/techniques/02/t02_orbit_reviewer.toml)

Dependencies

- **Center** — pivot, radius
- **Arc** — elevation, angular endpoints
- **Visibility** — clearance, backside coverage

Steps

1. Locate the pivot
2. Sample the orbit for obstructions
3. Maintain subject aim through the arc

Playback review

Does the orbit reveal a new side without losing its center?

Repair

Adjust radius near the obstruction

#### Zoom

Specialists

- [Zoom planner](../.codex/agents/techniques/02/t02_zoom_planner.toml)
- [Zoom worker](../.codex/agents/techniques/02/t02_zoom_worker.toml)
- [Zoom reviewer](../.codex/agents/techniques/02/t02_zoom_reviewer.toml)

Dependencies

- **Lens** — starting field of view, ending field of view
- **Target** — optical center, final crop
- **Timing** — zoom rate, hold

Steps

1. Fix the viewpoint
2. Interpolate the lens or crop
3. Check center and final resolution

Playback review

Does scale change without unintended translation?

Repair

Recenter the zoom

#### Crane

Specialists

- [Crane planner](../.codex/agents/techniques/02/t02_crane_planner.toml)
- [Crane worker](../.codex/agents/techniques/02/t02_crane_worker.toml)
- [Crane reviewer](../.codex/agents/techniques/02/t02_crane_reviewer.toml)

Dependencies

- **Lift** — height range, horizontal reach
- **Arc** — pivot position, clearance
- **Aim** — target change, final horizon

Steps

1. Map the lift arc
2. Check overhead clearances
3. Coordinate tilt with elevation

Playback review

Does the rising view reveal geography smoothly?

Repair

Correct lift and tilt synchronization

#### Handheld

Specialists

- [Handheld planner](../.codex/agents/techniques/02/t02_handheld_planner.toml)
- [Handheld worker](../.codex/agents/techniques/02/t02_handheld_worker.toml)
- [Handheld reviewer](../.codex/agents/techniques/02/t02_handheld_reviewer.toml)

Dependencies

- **Basis** — stable action, operator position
- **Motion** — translation envelope, roll limit
- **Readability** — stabilized intervals, caption protection

Steps

1. Preserve the main action
2. Constrain irregular motion
3. Settle during essential detail

Playback review

Is motion motivated and comfortable at playback speed?

Repair

Reduce disruptive high-frequency shake

#### Rack focus

Specialists

- [Rack focus planner](../.codex/agents/techniques/02/t02_rack_focus_planner.toml)
- [Rack focus worker](../.codex/agents/techniques/02/t02_rack_focus_worker.toml)
- [Rack focus reviewer](../.codex/agents/techniques/02/t02_rack_focus_reviewer.toml)

Dependencies

- **Host** — 3D camera with supported focus or a recorded focus pull, source reference
- **Targets** — Near point, far point, subject distance
- **Transfer** — Start and end frames, blur limit, settled hold

Steps

1. Check the host supports the pull
2. Set focus marks and interpolation
3. Render or trim the transition in context

Playback review

Does the intended subject become sharp on the spoken cue?

Repair

Focus lands late → repair the lens track or source range.

### Time Manipulation

#### Slow motion

Specialists

- [Slow motion planner](../.codex/agents/techniques/02/t02_slow_motion_planner.toml)
- [Slow motion worker](../.codex/agents/techniques/02/t02_slow_motion_worker.toml)
- [Slow motion reviewer](../.codex/agents/techniques/02/t02_slow_motion_reviewer.toml)

Dependencies

- **Capture** — native frame rate, exposure
- **Retime** — conform rate, interpolation limits
- **Clarity** — event anchor, slow-motion disclosure

Steps

1. Verify available frames
2. Conform to the slower rate
3. Align the decisive frame and label

Playback review

Do repeated or invented frames misrepresent the event?

Repair

Return to native captured frames

#### Fast motion

Specialists

- [Fast motion planner](../.codex/agents/techniques/02/t02_fast_motion_planner.toml)
- [Fast motion worker](../.codex/agents/techniques/02/t02_fast_motion_worker.toml)
- [Fast motion reviewer](../.codex/agents/techniques/02/t02_fast_motion_reviewer.toml)

Dependencies

- **Interval** — real duration, compression factor
- **Sampling** — frame stride, critical events
- **Context** — clock cue, audio treatment

Steps

1. Map real time to screen time
2. Protect essential action frames
3. Show elapsed time

Playback review

Is compression apparent without losing the important step?

Repair

Restore omitted action frames

#### Time-lapse

Specialists

- [Time-lapse planner](../.codex/agents/techniques/02/t02_time_lapse_planner.toml)
- [Time-lapse worker](../.codex/agents/techniques/02/t02_time_lapse_worker.toml)
- [Time-lapse reviewer](../.codex/agents/techniques/02/t02_time_lapse_reviewer.toml)

Dependencies

- **Series** — timestamps, capture interval
- **Alignment** — locked reference, exposure drift
- **Display** — elapsed time, output cadence

Steps

1. Sort captures by time
2. Align and deflicker
3. Encode with elapsed-time context

Playback review

Does the passage of time read accurately across gaps?

Repair

Mark gaps or correct the cadence

#### Hyperlapse

Specialists

- [Hyperlapse planner](../.codex/agents/techniques/02/t02_hyperlapse_planner.toml)
- [Hyperlapse worker](../.codex/agents/techniques/02/t02_hyperlapse_worker.toml)
- [Hyperlapse reviewer](../.codex/agents/techniques/02/t02_hyperlapse_reviewer.toml)

Dependencies

- **Travel** — path samples, step distance
- **Anchor** — tracking landmark, rotation tolerance
- **Cadence** — speed profile, missing positions

Steps

1. Order frames by distance
2. Register the anchor
3. Smooth travel while retaining real turns

Playback review

Does the route progress continuously without landmark jumps?

Repair

Realign the unstable path segment

#### Freeze frame

Specialists

- [Freeze frame planner](../.codex/agents/techniques/02/t02_freeze_frame_planner.toml)
- [Freeze frame worker](../.codex/agents/techniques/02/t02_freeze_frame_worker.toml)
- [Freeze frame reviewer](../.codex/agents/techniques/02/t02_freeze_frame_reviewer.toml)

Dependencies

- **Source** — frame number, sharpness
- **Hold** — duration, annotation timing
- **Resume** — return frame, audio continuity

Steps

1. Extract the exact evidence frame
2. Hold for reading
3. Resume at the intended motion phase

Playback review

Can viewers distinguish the deliberate freeze from a playback fault?

Repair

Adjust the freeze boundary

#### Reverse motion

Specialists

- [Reverse motion planner](../.codex/agents/techniques/02/t02_reverse_motion_planner.toml)
- [Reverse motion worker](../.codex/agents/techniques/02/t02_reverse_motion_worker.toml)
- [Reverse motion reviewer](../.codex/agents/techniques/02/t02_reverse_motion_reviewer.toml)

Dependencies

- **Range** — original order, reverse limits
- **Purpose** — replay cue, chronology warning
- **Audio** — replacement bed, return point

Steps

1. Preserve a forward reference
2. Reverse the bounded interval
3. Signal the replay and return to chronology

Playback review

Could the reversal be misread as a real event sequence?

Repair

Restore the forward context

#### Speed ramping

Specialists

- [Speed ramping planner](../.codex/agents/techniques/02/t02_speed_ramping_planner.toml)
- [Speed ramping worker](../.codex/agents/techniques/02/t02_speed_ramping_worker.toml)
- [Speed ramping reviewer](../.codex/agents/techniques/02/t02_speed_ramping_reviewer.toml)

Dependencies

- **Curve** — speed keys, transition frames
- **Anchor** — impact frame, normal-speed interval
- **Quality** — sample density, artifact limits

Steps

1. Pin the event frame
2. Integrate the speed curve
3. Check motion at each rate change

Playback review

Are timing changes smooth and the event on cue?

Repair

Recalculate the ramp near the event

## 03 — Visual Animation

### Image Animation

#### Ken Burns effect

Specialists

- [Ken Burns effect planner](../.codex/agents/techniques/03/t03_ken_burns_effect_planner.toml)
- [Ken Burns effect worker](../.codex/agents/techniques/03/t03_ken_burns_effect_worker.toml)
- [Ken Burns effect reviewer](../.codex/agents/techniques/03/t03_ken_burns_effect_reviewer.toml)

Dependencies

- **Still** — source dimensions, safe enlargement
- **Framing** — opening crop, closing crop
- **Timing** — attention cue, ease and hold

Steps

1. Check usable resolution
2. Interpolate between approved crops
3. Settle on the named detail

Playback review

Does the motion guide attention without losing image context?

Repair

Reposition the closing crop

#### 2.5D parallax

Specialists

- [2.5D parallax planner](../.codex/agents/techniques/03/t03_2_5d_parallax_planner.toml)
- [2.5D parallax worker](../.codex/agents/techniques/03/t03_2_5d_parallax_worker.toml)
- [2.5D parallax reviewer](../.codex/agents/techniques/03/t03_2_5d_parallax_reviewer.toml)

Dependencies

- **Plate** — Original scan, approved crop, edge limits
- **Planes** — Foreground mask, background repair, overlap
- **Motion** — Layer offsets, relative speeds, final hold

Steps

1. Separate the planes
2. Fill only the exposed gaps
3. Animate layer offsets and inspect edges

Playback review

Do newly revealed areas stay plausible without fabricating evidence?

Repair

Exposed seam → repair the matte and recompose.

#### Image-to-video

Specialists

- [Image-to-video planner](../.codex/agents/techniques/03/t03_image_to_video_planner.toml)
- [Image-to-video worker](../.codex/agents/techniques/03/t03_image_to_video_worker.toml)
- [Image-to-video reviewer](../.codex/agents/techniques/03/t03_image_to_video_reviewer.toml)

Dependencies

- **Reference** — approved still, preserved identity
- **Action** — allowed motion, protected regions
- **Duration** — opening pose, final pose

Steps

1. Register the source image
2. Apply only the specified motion
3. Inspect contours and identity over time

Playback review

Does the moving result preserve the reference subject?

Repair

Edit the source or restrict motion

#### Depth-based animation

Specialists

- [Depth-based animation planner](../.codex/agents/techniques/03/t03_depth_based_animation_planner.toml)
- [Depth-based animation worker](../.codex/agents/techniques/03/t03_depth_based_animation_worker.toml)
- [Depth-based animation reviewer](../.codex/agents/techniques/03/t03_depth_based_animation_reviewer.toml)

Dependencies

- **Depth** — depth map, scale calibration
- **Occlusion** — edge masks, hidden background
- **Move** — displacement limits, focus region

Steps

1. Align depth to the image
2. Protect discontinuities
3. Animate depth offsets and check reveals

Playback review

Do foreground contours remain intact during movement?

Repair

Refine depth boundaries

#### Animated portraits

Specialists

- [Animated portraits planner](../.codex/agents/techniques/03/t03_animated_portraits_planner.toml)
- [Animated portraits worker](../.codex/agents/techniques/03/t03_animated_portraits_worker.toml)
- [Animated portraits reviewer](../.codex/agents/techniques/03/t03_animated_portraits_reviewer.toml)

Dependencies

- **Portrait** — approved likeness, source attribution
- **Motion** — permitted gestures, stationary landmarks
- **Integrity** — illustration label, speech exclusions

Steps

1. Anchor facial landmarks
2. Apply only approved portrait motion
3. Check the label through the hold

Playback review

Could the movement falsely imply speech or testimony?

Repair

Remove the unsupported gesture

#### Illustration animation

Specialists

- [Illustration animation planner](../.codex/agents/techniques/03/t03_illustration_animation_planner.toml)
- [Illustration animation worker](../.codex/agents/techniques/03/t03_illustration_animation_worker.toml)
- [Illustration animation reviewer](../.codex/agents/techniques/03/t03_illustration_animation_reviewer.toml)

Dependencies

- **Master** — image prompt, style reference
- **Parts** — edit prompts, pivots, hidden seams
- **Poses** — keyframes, overlap timing

Steps

1. Generate or edit the master
2. Extract registered layers with reference edits
3. Animate joints and inspect extremes

Playback review

Do separate parts preserve the original proportions and attachment points?

Repair

Re-edit the affected layer

### Advanced Animation

#### 3D animation

Specialists

- [3D animation planner](../.codex/agents/techniques/03/t03_3d_animation_planner.toml)
- [3D animation worker](../.codex/agents/techniques/03/t03_3d_animation_worker.toml)
- [3D animation reviewer](../.codex/agents/techniques/03/t03_3d_animation_reviewer.toml)

Dependencies

- **Rig** — joint hierarchy, rest pose
- **Dynamics** — mass cues, contact constraints
- **Timing** — motion arcs, settling frames

Steps

1. Verify the rest pose
2. Key constrained movement
3. Inspect contacts from the shot camera

Playback review

Are weight and contact believable throughout the move?

Repair

Rekey the slipping joint

#### 3D reconstruction

Specialists

- [3D reconstruction planner](../.codex/agents/techniques/03/t03_3d_reconstruction_planner.toml)
- [3D reconstruction worker](../.codex/agents/techniques/03/t03_3d_reconstruction_worker.toml)
- [3D reconstruction reviewer](../.codex/agents/techniques/03/t03_3d_reconstruction_reviewer.toml)

Dependencies

- **Subjects and set** — Measured geometry, period materials, contacts and blocking
- **Lighting** — Light positions, intensity, falloff, contact shadows
- **Camera and focus** — Path, field of view, clipping, depth of field and focus marks

Steps

1. Build the set and timed action
2. Implement light and camera in parallel
3. Integrate and render with disclosure

Playback review

Does the reveal follow real occlusion and preserve the intended depth cues?

Repair

Focus error → rerun camera and render, retaining the light rig.

#### Particle animation

Specialists

- [Particle animation planner](../.codex/agents/techniques/03/t03_particle_animation_planner.toml)
- [Particle animation worker](../.codex/agents/techniques/03/t03_particle_animation_worker.toml)
- [Particle animation reviewer](../.codex/agents/techniques/03/t03_particle_animation_reviewer.toml)

Dependencies

- **Emitter** — origin, rate, seed
- **Behavior** — lifetime, velocity, forces
- **Composition** — density cap, protected text

Steps

1. Initialize the directed emitter
2. Simulate deterministic trajectories
3. Composite behind protected elements

Playback review

Do particles follow the intended flow without obscuring evidence?

Repair

Correct the emitter or density envelope

#### Shape animation

Specialists

- [Shape animation planner](../.codex/agents/techniques/03/t03_shape_animation_planner.toml)
- [Shape animation worker](../.codex/agents/techniques/03/t03_shape_animation_worker.toml)
- [Shape animation reviewer](../.codex/agents/techniques/03/t03_shape_animation_reviewer.toml)

Dependencies

- **Primitives** — meaning, bounds, anchors
- **Transform** — state endpoints, easing
- **Readability** — stroke width, minimum separation

Steps

1. Register the semantic shapes
2. Interpolate the intended properties
3. Check intermediate crossings

Playback review

Do the shapes retain distinct meanings while moving?

Repair

Separate intersecting trajectories

#### Masking animation

Specialists

- [Masking animation planner](../.codex/agents/techniques/03/t03_masking_animation_planner.toml)
- [Masking animation worker](../.codex/agents/techniques/03/t03_masking_animation_worker.toml)
- [Masking animation reviewer](../.codex/agents/techniques/03/t03_masking_animation_reviewer.toml)

Dependencies

- **Matte** — path, edge softness
- **Target** — protected area, reveal region
- **Timing** — progress keys, hold

Steps

1. Draw the directed reveal boundary
2. Bind it to the target layer
3. Scrub the edges through the reveal

Playback review

Is the hidden information concealed until its cue?

Repair

Repair the leaking mask

#### Silhouette animation

Specialists

- [Silhouette animation planner](../.codex/agents/techniques/03/t03_silhouette_animation_planner.toml)
- [Silhouette animation worker](../.codex/agents/techniques/03/t03_silhouette_animation_worker.toml)
- [Silhouette animation reviewer](../.codex/agents/techniques/03/t03_silhouette_animation_reviewer.toml)

Dependencies

- **Profile** — reference cutout, negative spaces
- **Rig** — joint positions, overlap masks
- **Performance** — key poses, readable pauses

Steps

1. Edit the reference into silhouettes
2. Register joints to the original canvas
3. Play poses against the intended background

Playback review

Can the gesture be identified from the outer contour?

Repair

Re-edit the merged silhouette

#### Stop motion

Specialists

- [Stop motion planner](../.codex/agents/techniques/03/t03_stop_motion_planner.toml)
- [Stop motion worker](../.codex/agents/techniques/03/t03_stop_motion_worker.toml)
- [Stop motion reviewer](../.codex/agents/techniques/03/t03_stop_motion_reviewer.toml)

Dependencies

- **Frames** — ordered stills, pose spacing
- **Registration** — fixed points, exposure range
- **Timing** — frames per pose, deliberate holds

Steps

1. Register the image sequence
2. Assign exposures to poses
3. Inspect cadence and unwanted flicker

Playback review

Are intentional pose changes distinct from accidental jitter?

Repair

Re-register the affected stills

#### Morphing

Specialists

- [Morphing planner](../.codex/agents/techniques/03/t03_morphing_planner.toml)
- [Morphing worker](../.codex/agents/techniques/03/t03_morphing_worker.toml)
- [Morphing reviewer](../.codex/agents/techniques/03/t03_morphing_reviewer.toml)

Dependencies

- **Endpoints** — source silhouette, target silhouette
- **Correspondence** — landmarks, winding direction
- **Interpolation** — shape keys, protected areas

Steps

1. Pair matching landmarks
2. Interpolate corresponding contours
3. Inspect intermediate topology

Playback review

Do contours transform without folds or inverted features?

Repair

Reassign crossing landmark pairs

### Visual Restoration

#### Photo restoration

Specialists

- [Photo restoration planner](../.codex/agents/techniques/03/t03_photo_restoration_planner.toml)
- [Photo restoration worker](../.codex/agents/techniques/03/t03_photo_restoration_worker.toml)
- [Photo restoration reviewer](../.codex/agents/techniques/03/t03_photo_restoration_reviewer.toml)

Dependencies

- **Original** — scan identifier, damage inventory
- **Repair** — mask coordinates, permitted edits
- **Fidelity** — untouched regions, comparison plate

Steps

1. Preserve the raw scan
2. Repair approved defects on a copy
3. Compare texture and factual details

Playback review

Does repair change any historically meaningful detail?

Repair

Revert the disputed repair

#### Footage restoration

Specialists

- [Footage restoration planner](../.codex/agents/techniques/03/t03_footage_restoration_planner.toml)
- [Footage restoration worker](../.codex/agents/techniques/03/t03_footage_restoration_worker.toml)
- [Footage restoration reviewer](../.codex/agents/techniques/03/t03_footage_restoration_reviewer.toml)

Dependencies

- **Transfer** — frame sequence, damage intervals
- **Stability** — tracking anchors, flicker baseline
- **Treatment** — temporal repair limits, source disclosure

Steps

1. Identify affected frames
2. Stabilize against static references
3. Check restored motion against original frames

Playback review

Is genuine movement preserved across repairs?

Repair

Restore the original moving region

## 04 — Motion Graphics

### Geographic Visualization

#### Animated maps

Specialists

- [Animated maps planner](../.codex/agents/techniques/04/t04_animated_maps_planner.toml)
- [Animated maps worker](../.codex/agents/techniques/04/t04_animated_maps_worker.toml)
- [Animated maps reviewer](../.codex/agents/techniques/04/t04_animated_maps_reviewer.toml)

Dependencies

- **Base** — dated geography, coordinate system
- **Viewport** — opening extent, final bounds
- **Labels** — priority towns, decluttering thresholds

Steps

1. Project the basemap
2. Animate the directed viewport
3. Place labels at readable zoom levels

Playback review

Do moving labels stay attached to the correct locations?

Repair

Reproject the drifting anchors

#### Route animation

Specialists

- [Route animation planner](../.codex/agents/techniques/04/t04_route_animation_planner.toml)
- [Route animation worker](../.codex/agents/techniques/04/t04_route_animation_worker.toml)
- [Route animation reviewer](../.codex/agents/techniques/04/t04_route_animation_reviewer.toml)

Dependencies

- **Geography** — Source map, projection, dated boundaries
- **Journey** — Ordered waypoints, documented gaps, distances
- **Animation** — Marker anchors, trace frames, labels, arrival hold

Steps

1. Project the verified points
2. Build the route and uncertainty marks
3. Synchronize the trace and marker

Playback review

Do the labels, arrival time and certainty of the route agree with the source?

Repair

Drifting marker → repair the path binding.

#### Territorial changes

Specialists

- [Territorial changes planner](../.codex/agents/techniques/04/t04_territorial_changes_planner.toml)
- [Territorial changes worker](../.codex/agents/techniques/04/t04_territorial_changes_worker.toml)
- [Territorial changes reviewer](../.codex/agents/techniques/04/t04_territorial_changes_reviewer.toml)

Dependencies

- **Borders** — dated polygons, disputed areas
- **Geography** — projection, unchanged anchors
- **Change** — effective dates, uncertainty convention

Steps

1. Register successive boundaries
2. Isolate changed areas
3. Reveal dated states without inventing intermediate borders

Playback review

Are control and legal claims distinguishable at every date?

Repair

Replace the affected boundary state

### Data Visualization

#### Bar charts

Specialists

- [Bar charts planner](../.codex/agents/techniques/04/t04_bar_charts_planner.toml)
- [Bar charts worker](../.codex/agents/techniques/04/t04_bar_charts_worker.toml)
- [Bar charts reviewer](../.codex/agents/techniques/04/t04_bar_charts_reviewer.toml)

Dependencies

- **Data** — Values, units, group labels, missing values
- **Axis** — Zero baseline, tick spacing, scale limits
- **Motion** — Shared growth origin, label timing, reading hold

Steps

1. Check the values and units
2. Compute lengths from a common zero
3. Animate bars and reveal exact values

Playback review

Do relative lengths match the source values at the comparison frame?

Repair

Wrong bar length → fix scaling and regenerate marks.

#### Line charts

Specialists

- [Line charts planner](../.codex/agents/techniques/04/t04_line_charts_planner.toml)
- [Line charts worker](../.codex/agents/techniques/04/t04_line_charts_worker.toml)
- [Line charts reviewer](../.codex/agents/techniques/04/t04_line_charts_reviewer.toml)

Dependencies

- **Series** — sample dates, units, missing readings
- **Axes** — time spacing, value domain
- **Trace** — point order, gap convention

Steps

1. Sort observations by time
2. Project values on calibrated axes
3. Trace observed segments and leave gaps

Playback review

Are irregular intervals and missing observations represented honestly?

Repair

Reproject the affected time segment

#### Pie charts

Specialists

- [Pie charts planner](../.codex/agents/techniques/04/t04_pie_charts_planner.toml)
- [Pie charts worker](../.codex/agents/techniques/04/t04_pie_charts_worker.toml)
- [Pie charts reviewer](../.codex/agents/techniques/04/t04_pie_charts_reviewer.toml)

Dependencies

- **Whole** — total, population definition
- **Slices** — fractions, rounding, ordering
- **Labels** — leader paths, small slice policy

Steps

1. Verify an exhaustive partition
2. Convert shares to angles
3. Reveal labels with the final circle

Playback review

Do angles and labels account for the whole?

Repair

Recompute sectors from unrounded shares

#### Animated statistics

Specialists

- [Animated statistics planner](../.codex/agents/techniques/04/t04_animated_statistics_planner.toml)
- [Animated statistics worker](../.codex/agents/techniques/04/t04_animated_statistics_worker.toml)
- [Animated statistics reviewer](../.codex/agents/techniques/04/t04_animated_statistics_reviewer.toml)

Dependencies

- **Measure** — statistic, denominator, date range
- **Change** — starting value, ending value, uncertainty
- **Readout** — precision, units, hold

Steps

1. Verify the underlying statistic
2. Animate the supported change
3. Hold the exact result with its qualifier

Playback review

Does the animation preserve the population and period?

Repair

Restore the qualifier beside the value

#### Number counters

Specialists

- [Number counters planner](../.codex/agents/techniques/04/t04_number_counters_planner.toml)
- [Number counters worker](../.codex/agents/techniques/04/t04_number_counters_worker.toml)
- [Number counters reviewer](../.codex/agents/techniques/04/t04_number_counters_reviewer.toml)

Dependencies

- **Quantity** — start value, final value, unit
- **Format** — grouping, decimals, sign
- **Timing** — step function, arrival frame

Steps

1. Format the widest value
2. Interpolate using the approved rounding
3. Lock the final number on cue

Playback review

Does the counter finish exactly without overshoot or digit drift?

Repair

Correct rounding and tabular spacing

#### Heatmaps

Specialists

- [Heatmaps planner](../.codex/agents/techniques/04/t04_heatmaps_planner.toml)
- [Heatmaps worker](../.codex/agents/techniques/04/t04_heatmaps_worker.toml)
- [Heatmaps reviewer](../.codex/agents/techniques/04/t04_heatmaps_reviewer.toml)

Dependencies

- **Grid** — cell boundaries, aggregation rule
- **Scale** — bin thresholds, legend, missing color
- **Surface** — geographic alignment, smoothing limits

Steps

1. Aggregate observations per cell
2. Apply the fixed color scale
3. Reveal the legend and missing cells

Playback review

Are zero values visibly distinct from absent observations?

Repair

Reassign the missing-data encoding

#### Scatter plots

Specialists

- [Scatter plots planner](../.codex/agents/techniques/04/t04_scatter_plots_planner.toml)
- [Scatter plots worker](../.codex/agents/techniques/04/t04_scatter_plots_worker.toml)
- [Scatter plots reviewer](../.codex/agents/techniques/04/t04_scatter_plots_reviewer.toml)

Dependencies

- **Samples** — paired variables, point identifiers
- **Axes** — transform, units, domain limits
- **Density** — overlap treatment, outlier labels

Steps

1. Check paired observations
2. Project coordinates and preserve outliers
3. Reveal any supported trend separately

Playback review

Are outliers and overlap visible without implying causation?

Repair

Correct point placement or trend labeling

#### Ranking animations

Specialists

- [Ranking animations planner](../.codex/agents/techniques/04/t04_ranking_animations_planner.toml)
- [Ranking animations worker](../.codex/agents/techniques/04/t04_ranking_animations_worker.toml)
- [Ranking animations reviewer](../.codex/agents/techniques/04/t04_ranking_animations_reviewer.toml)

Dependencies

- **Entries** — stable IDs, score dates
- **Rules** — tie handling, rank direction
- **Motion** — crossing paths, rank labels

Steps

1. Rank each snapshot
2. Bind labels to persistent IDs
3. Animate order changes and settle ties

Playback review

Can each entry be followed through a rank swap?

Repair

Rebind the crossed labels

#### Data comparisons

Specialists

- [Data comparisons planner](../.codex/agents/techniques/04/t04_data_comparisons_planner.toml)
- [Data comparisons worker](../.codex/agents/techniques/04/t04_data_comparisons_worker.toml)
- [Data comparisons reviewer](../.codex/agents/techniques/04/t04_data_comparisons_reviewer.toml)

Dependencies

- **Cohorts** — selection rules, base populations
- **Normalization** — currency or units, reference year
- **Marks** — shared scale, difference callout

Steps

1. Convert to comparable units
2. Align marks on the same baseline
3. Reveal the signed difference

Playback review

Is the comparison fair across groups and years?

Repair

Normalize the incompatible value

### Structural Visualization

#### Timelines

Specialists

- [Timelines planner](../.codex/agents/techniques/04/t04_timelines_planner.toml)
- [Timelines worker](../.codex/agents/techniques/04/t04_timelines_worker.toml)
- [Timelines reviewer](../.codex/agents/techniques/04/t04_timelines_reviewer.toml)

Dependencies

- **Events** — date ranges, source confidence
- **Axis** — scale breaks, period labels
- **Reveal** — cursor frames, simultaneous events

Steps

1. Normalize dates
2. Lay out proportional intervals
3. Advance the cursor with the narration

Playback review

Can viewers distinguish elapsed time from compressed gaps?

Repair

Reposition the time break

#### Family trees

Specialists

- [Family trees planner](../.codex/agents/techniques/04/t04_family_trees_planner.toml)
- [Family trees worker](../.codex/agents/techniques/04/t04_family_trees_worker.toml)
- [Family trees reviewer](../.codex/agents/techniques/04/t04_family_trees_reviewer.toml)

Dependencies

- **People** — stable identities, generations
- **Kinship** — relationship types, uncertain parentage
- **Layout** — branch spacing, focus lineage

Steps

1. Resolve duplicate names
2. Connect evidenced relationships
3. Trace the selected lineage

Playback review

Are biological and other relationships accurately distinguished?

Repair

Correct the disputed link

#### Organizational charts

Specialists

- [Organizational charts planner](../.codex/agents/techniques/04/t04_organizational_charts_planner.toml)
- [Organizational charts worker](../.codex/agents/techniques/04/t04_organizational_charts_worker.toml)
- [Organizational charts reviewer](../.codex/agents/techniques/04/t04_organizational_charts_reviewer.toml)

Dependencies

- **Roles** — position IDs, effective date
- **Authority** — reporting lines, advisory ties
- **Structure** — levels, department boundaries

Steps

1. Freeze the relevant date
2. Arrange positions by authority
3. Reveal reporting paths with a key

Playback review

Do links represent the actual authority at that time?

Repair

Rewire the affected reporting branch

#### Relationship diagrams

Specialists

- [Relationship diagrams planner](../.codex/agents/techniques/04/t04_relationship_diagrams_planner.toml)
- [Relationship diagrams worker](../.codex/agents/techniques/04/t04_relationship_diagrams_worker.toml)
- [Relationship diagrams reviewer](../.codex/agents/techniques/04/t04_relationship_diagrams_reviewer.toml)

Dependencies

- **Entities** — identity, role
- **Edges** — relationship meaning, direction, evidence
- **Focus** — reveal sequence, uncertain link style

Steps

1. Resolve identities
2. Attach sourced directional links
3. Highlight the relationship under discussion

Playback review

Could an association be mistaken for control?

Repair

Correct edge semantics and legend

#### Network graphs

Specialists

- [Network graphs planner](../.codex/agents/techniques/04/t04_network_graphs_planner.toml)
- [Network graphs worker](../.codex/agents/techniques/04/t04_network_graphs_worker.toml)
- [Network graphs reviewer](../.codex/agents/techniques/04/t04_network_graphs_reviewer.toml)

Dependencies

- **Graph** — node set, edge weights
- **Layout** — cluster rule, stable seed
- **Focus** — neighborhood radius, label priority

Steps

1. Validate the weighted graph
2. Freeze a stable layout
3. Reveal the selected neighborhood

Playback review

Does node proximity imply a relationship unsupported by edges?

Repair

Recompute layout and isolate the relevant links

#### Flowcharts

Specialists

- [Flowcharts planner](../.codex/agents/techniques/04/t04_flowcharts_planner.toml)
- [Flowcharts worker](../.codex/agents/techniques/04/t04_flowcharts_worker.toml)
- [Flowcharts reviewer](../.codex/agents/techniques/04/t04_flowcharts_reviewer.toml)

Dependencies

- **Process** — start condition, terminal states
- **Decisions** — predicates, branch labels
- **Routing** — connector lanes, loop direction

Steps

1. Check reachable outcomes
2. Lay out labeled branches
3. Animate the specific decision path

Playback review

Can viewers follow every shown decision to its result?

Repair

Correct the misplaced branch label

#### Infographics

Specialists

- [Infographics planner](../.codex/agents/techniques/04/t04_infographics_planner.toml)
- [Infographics worker](../.codex/agents/techniques/04/t04_infographics_worker.toml)
- [Infographics reviewer](../.codex/agents/techniques/04/t04_infographics_reviewer.toml)

Dependencies

- **Measures** — source table, unit conversions
- **Hierarchy** — headline measure, secondary comparisons
- **Layout** — visual key, spacing, citation block

Steps

1. Validate the summary measure
2. Arrange subordinate comparisons
3. Reveal the key and citation with the headline

Playback review

Do all marks decode consistently under the same key?

Repair

Unify mark scales and legend

#### Mind maps

Specialists

- [Mind maps planner](../.codex/agents/techniques/04/t04_mind_maps_planner.toml)
- [Mind maps worker](../.codex/agents/techniques/04/t04_mind_maps_worker.toml)
- [Mind maps reviewer](../.codex/agents/techniques/04/t04_mind_maps_reviewer.toml)

Dependencies

- **Center** — core idea, scope boundary
- **Branches** — topic groups, subtopic labels
- **Traversal** — reading path, expansion order

Steps

1. Anchor the central idea
2. Distribute related concepts
3. Expand the narrated branch in sequence

Playback review

Is association distinguishable from chronological order?

Repair

Regroup the ambiguous branch

### Technical Visualization

#### Cross-section animation

Specialists

- [Cross-section animation planner](../.codex/agents/techniques/04/t04_cross_section_animation_planner.toml)
- [Cross-section animation worker](../.codex/agents/techniques/04/t04_cross_section_animation_worker.toml)
- [Cross-section animation reviewer](../.codex/agents/techniques/04/t04_cross_section_animation_reviewer.toml)

Dependencies

- **Section** — plane position, view direction
- **Interior** — layer order, thickness ratios
- **Reveal** — cut line, section labels

Steps

1. Align the exterior reference
2. Expose the approved section plane
3. Label internal layers in depth order

Playback review

Are hidden structures aligned with the original exterior?

Repair

Correct the section plane

#### Exploded views

Specialists

- [Exploded views planner](../.codex/agents/techniques/04/t04_exploded_views_planner.toml)
- [Exploded views worker](../.codex/agents/techniques/04/t04_exploded_views_worker.toml)
- [Exploded views reviewer](../.codex/agents/techniques/04/t04_exploded_views_reviewer.toml)

Dependencies

- **Assembly** — part IDs, reference positions
- **Separation** — movement axes, clearances
- **Guides** — leader lines, return timing

Steps

1. Register the assembled state
2. Separate parts along approved axes
3. Return each part to its origin

Playback review

Can viewers identify where each part belongs?

Repair

Repair the displaced part trajectory

#### Technical diagrams

Specialists

- [Technical diagrams planner](../.codex/agents/techniques/04/t04_technical_diagrams_planner.toml)
- [Technical diagrams worker](../.codex/agents/techniques/04/t04_technical_diagrams_worker.toml)
- [Technical diagrams reviewer](../.codex/agents/techniques/04/t04_technical_diagrams_reviewer.toml)

Dependencies

- **Reference** — dimensions, view convention
- **Geometry** — datum lines, tolerance cues
- **Annotation** — dimension offsets, unit key

Steps

1. Register geometry to the datum
2. Place measurement guides
3. Reveal dimensions without obscuring edges

Playback review

Are dimension endpoints attached to the correct features?

Repair

Re-anchor the measurement endpoints

#### 3D object showcases

Specialists

- [3D object showcases planner](../.codex/agents/techniques/04/t04_3d_object_showcases_planner.toml)
- [3D object showcases worker](../.codex/agents/techniques/04/t04_3d_object_showcases_worker.toml)
- [3D object showcases reviewer](../.codex/agents/techniques/04/t04_3d_object_showcases_reviewer.toml)

Dependencies

- **Model** — dimensions, signature features
- **Surface** — material response, texture detail
- **Views** — hero angle, inspection path

Steps

1. Set real-world scale
2. Light the revealing surface
3. Move through the approved inspection views

Playback review

Do reflections and perspective preserve the object’s form?

Repair

Correct the surface response and rerender

#### Cutaway animation

Specialists

- [Cutaway animation planner](../.codex/agents/techniques/04/t04_cutaway_animation_planner.toml)
- [Cutaway animation worker](../.codex/agents/techniques/04/t04_cutaway_animation_worker.toml)
- [Cutaway animation reviewer](../.codex/agents/techniques/04/t04_cutaway_animation_reviewer.toml)

Dependencies

- **Housing** — outer profile, removal region
- **Interior** — hidden action, depth order
- **Timing** — opening transition, closing restoration

Steps

1. Establish the exterior
2. Remove the selected surface
3. Expose the action and restore context

Playback review

Is the opening clearly explanatory rather than physical damage?

Repair

Adjust the removal mask

#### Scientific simulations

Specialists

- [Scientific simulations planner](../.codex/agents/techniques/04/t04_scientific_simulations_planner.toml)
- [Scientific simulations worker](../.codex/agents/techniques/04/t04_scientific_simulations_worker.toml)
- [Scientific simulations reviewer](../.codex/agents/techniques/04/t04_scientific_simulations_reviewer.toml)

Dependencies

- **Model** — governing assumptions, units
- **Run** — initial values, time step, reference result
- **Display** — scale mapping, uncertainty label

Steps

1. Validate a reference case
2. Compute the approved states
3. Render samples with units and limitations

Playback review

Do displayed values agree with the reference calculation?

Repair

Correct the input units and rerun

#### Process animation

Specialists

- [Process animation planner](../.codex/agents/techniques/04/t04_process_animation_planner.toml)
- [Process animation worker](../.codex/agents/techniques/04/t04_process_animation_worker.toml)
- [Process animation reviewer](../.codex/agents/techniques/04/t04_process_animation_reviewer.toml)

Dependencies

- **Stages** — input states, output states
- **Flow** — transfer points, branch conditions
- **Timing** — durations, parallel actions

Steps

1. Check stage prerequisites
2. Animate material or information handoffs
3. Compare the output to the starting state

Playback review

Does every output have a visible cause?

Repair

Restore the omitted handoff

#### Hypothetical simulations

Specialists

- [Hypothetical simulations planner](../.codex/agents/techniques/04/t04_hypothetical_simulations_planner.toml)
- [Hypothetical simulations worker](../.codex/agents/techniques/04/t04_hypothetical_simulations_worker.toml)
- [Hypothetical simulations reviewer](../.codex/agents/techniques/04/t04_hypothetical_simulations_reviewer.toml)

Dependencies

- **Baseline** — observed state, source range
- **Scenario** — changed variable, fixed assumptions
- **Comparison** — common scale, counterfactual label

Steps

1. Render the observed baseline
2. Change only the stated input
3. Display both outcomes with their assumptions

Playback review

Is the hypothetical outcome clearly conditional?

Repair

Rebuild the comparison on a shared baseline

## 05 — Evidence Presentation

### Document Techniques

#### Document reveals

Specialists

- [Document reveals planner](../.codex/agents/techniques/05/t05_document_reveals_planner.toml)
- [Document reveals worker](../.codex/agents/techniques/05/t05_document_reveals_worker.toml)
- [Document reveals reviewer](../.codex/agents/techniques/05/t05_document_reveals_reviewer.toml)

Dependencies

- **Page** — original bounds, document ID
- **Reveal** — covered region, reveal direction
- **Read** — line length, final hold

Steps

1. Show the document identity
2. Uncover the referenced region
3. Hold until the passage is readable

Playback review

Does the source appear before the isolated claim?

Repair

Restore the establishing page

#### Document highlighting

Specialists

- [Document highlighting planner](../.codex/agents/techniques/05/t05_document_highlighting_planner.toml)
- [Document highlighting worker](../.codex/agents/techniques/05/t05_document_highlighting_worker.toml)
- [Document highlighting reviewer](../.codex/agents/techniques/05/t05_document_highlighting_reviewer.toml)

Dependencies

- **Excerpt** — exact words, line breaks
- **Highlight** — bounding boxes, blend opacity
- **Timing** — spoken cue, reading duration

Steps

1. Verify the transcription
2. Trace the relevant lines
3. Animate the highlight under the text

Playback review

Are negations and qualifiers still included and legible?

Repair

Extend the highlighted span

#### Newspaper montages

Specialists

- [Newspaper montages planner](../.codex/agents/techniques/05/t05_newspaper_montages_planner.toml)
- [Newspaper montages worker](../.codex/agents/techniques/05/t05_newspaper_montages_worker.toml)
- [Newspaper montages reviewer](../.codex/agents/techniques/05/t05_newspaper_montages_reviewer.toml)

Dependencies

- **Issues** — mastheads, dates, syndication links
- **Sequence** — headline order, source variety
- **Composition** — overlap margins, hold per headline

Steps

1. Trace duplicate reporting
2. Arrange issues chronologically
3. Reveal headlines with visible mastheads

Playback review

Are syndicated copies mistaken for independent corroboration?

Repair

Group reports from the same source

#### Quotation reveals

Specialists

- [Quotation reveals planner](../.codex/agents/techniques/05/t05_quotation_reveals_planner.toml)
- [Quotation reveals worker](../.codex/agents/techniques/05/t05_quotation_reveals_worker.toml)
- [Quotation reveals reviewer](../.codex/agents/techniques/05/t05_quotation_reveals_reviewer.toml)

Dependencies

- **Original** — speaker, complete passage
- **Excerpt** — omissions, translation, attribution
- **Timing** — phrase units, source hold

Steps

1. Compare against the full passage
2. Mark omissions visibly
3. Reveal the quotation with attribution

Playback review

Does the excerpt preserve the speaker’s meaning?

Repair

Restore omitted context

### Investigative Techniques

#### Evidence boards

Specialists

- [Evidence boards planner](../.codex/agents/techniques/05/t05_evidence_boards_planner.toml)
- [Evidence boards worker](../.codex/agents/techniques/05/t05_evidence_boards_worker.toml)
- [Evidence boards reviewer](../.codex/agents/techniques/05/t05_evidence_boards_reviewer.toml)

Dependencies

- **Items** — record IDs, source locators
- **Links** — proof type, unconfirmed relationships
- **Navigation** — focus route, anchor positions

Steps

1. Index the records
2. Connect only supported relationships
3. Trace the narrated chain on the board

Playback review

Can viewers tell verified links from working theories?

Repair

Relabel speculative connections

#### Photo investigation

Specialists

- [Photo investigation planner](../.codex/agents/techniques/05/t05_photo_investigation_planner.toml)
- [Photo investigation worker](../.codex/agents/techniques/05/t05_photo_investigation_worker.toml)
- [Photo investigation reviewer](../.codex/agents/techniques/05/t05_photo_investigation_reviewer.toml)

Dependencies

- **Original** — negative reference, uncropped frame
- **Clue** — pixel location, comparison source
- **Limits** — zoom ceiling, confidence wording

Steps

1. Establish the original field
2. Locate the clue without generative enhancement
3. Compare to the cited reference

Playback review

Is the claimed feature actually resolved by the original?

Repair

Reduce magnification or narrow the claim

#### Magnification

Specialists

- [Magnification planner](../.codex/agents/techniques/05/t05_magnification_planner.toml)
- [Magnification worker](../.codex/agents/techniques/05/t05_magnification_worker.toml)
- [Magnification reviewer](../.codex/agents/techniques/05/t05_magnification_reviewer.toml)

Dependencies

- **Target** — source coordinates, detail bounds
- **Lens** — scale cap, interpolation
- **Context** — leader line, uncropped inset

Steps

1. Locate native pixels
2. Expand the detail within resolution limits
3. Preserve a pointer to the original

Playback review

Does the enlarged area show the same pixels as the indicated region?

Repair

Correct the inset mapping

#### Evidence sequencing

Specialists

- [Evidence sequencing planner](../.codex/agents/techniques/05/t05_evidence_sequencing_planner.toml)
- [Evidence sequencing worker](../.codex/agents/techniques/05/t05_evidence_sequencing_worker.toml)
- [Evidence sequencing reviewer](../.codex/agents/techniques/05/t05_evidence_sequencing_reviewer.toml)

Dependencies

- **Records** — dates, dependency order
- **Inference** — claim supported, remaining gap
- **Pacing** — reveal cue, recap duration

Steps

1. Verify prerequisite records
2. Reveal each item before its inference
3. Mark remaining unknowns

Playback review

Is every inference earned by records already shown?

Repair

Move the supporting record earlier

#### Annotation overlays

Specialists

- [Annotation overlays planner](../.codex/agents/techniques/05/t05_annotation_overlays_planner.toml)
- [Annotation overlays worker](../.codex/agents/techniques/05/t05_annotation_overlays_worker.toml)
- [Annotation overlays reviewer](../.codex/agents/techniques/05/t05_annotation_overlays_reviewer.toml)

Dependencies

- **Anchor** — target coordinates, tracking landmarks
- **Note** — approved text, leader endpoint
- **Visibility** — collision limits, exit cue

Steps

1. Track the feature
2. Place the callout clear of evidence
3. Follow it through motion and cut

Playback review

Does the leader remain attached to the intended feature?

Repair

Repair the drifted tracking keys

### Digital Techniques

#### Screen-recording presentations

Specialists

- [Screen-recording presentations planner](../.codex/agents/techniques/05/t05_screen_recording_presentations_planner.toml)
- [Screen-recording presentations worker](../.codex/agents/techniques/05/t05_screen_recording_presentations_worker.toml)
- [Screen-recording presentations reviewer](../.codex/agents/techniques/05/t05_screen_recording_presentations_reviewer.toml)

Dependencies

- **Capture** — session ID, window dimensions
- **Action** — input landmarks, response delays
- **Presentation** — zoom region, cursor contrast, redactions

Steps

1. Inspect the real session
2. Frame the interaction and response
3. Protect private regions throughout motion

Playback review

Is the interface response shown in its recorded order?

Repair

Restore the missing interaction interval

#### Screenshot highlighting

Specialists

- [Screenshot highlighting planner](../.codex/agents/techniques/05/t05_screenshot_highlighting_planner.toml)
- [Screenshot highlighting worker](../.codex/agents/techniques/05/t05_screenshot_highlighting_worker.toml)
- [Screenshot highlighting reviewer](../.codex/agents/techniques/05/t05_screenshot_highlighting_reviewer.toml)

Dependencies

- **Snapshot** — capture time, viewport
- **Focus** — element rectangle, context margin
- **Contrast** — dim strength, highlight duration

Steps

1. Verify the interface state
2. Locate the exact element
3. Dim the surroundings without removing context

Playback review

Can viewers identify the original page and highlighted value?

Repair

Reduce the dimmed region

#### Source citation overlays

Specialists

- [Source citation overlays planner](../.codex/agents/techniques/05/t05_source_citation_overlays_planner.toml)
- [Source citation overlays worker](../.codex/agents/techniques/05/t05_source_citation_overlays_worker.toml)
- [Source citation overlays reviewer](../.codex/agents/techniques/05/t05_source_citation_overlays_reviewer.toml)

Dependencies

- **Citation** — author, publication, locator
- **Anchor** — claim interval, corresponding image
- **Typography** — minimum size, contrast, hold

Steps

1. Check the cited passage
2. Shorten the credit without losing traceability
3. Display alongside the supported claim

Playback review

Does each source remain associated with the correct claim?

Repair

Retime the citation to its claim

### Comparison Techniques

#### Evidence comparison

Specialists

- [Evidence comparison planner](../.codex/agents/techniques/05/t05_evidence_comparison_planner.toml)
- [Evidence comparison worker](../.codex/agents/techniques/05/t05_evidence_comparison_worker.toml)
- [Evidence comparison reviewer](../.codex/agents/techniques/05/t05_evidence_comparison_reviewer.toml)

Dependencies

- **Record A** — Date, source, exact claim
- **Record B** — Date, comparable scope, differing detail
- **Alignment** — Shared reference point, synchronized highlights

Steps

1. Verify both passages independently
2. Align their comparable regions
3. Reveal the difference with both citations

Playback review

Can viewers see precisely where the two records disagree?

Repair

Unequal context → adjust one crop and retime the comparison.

#### Before-and-after comparison

Specialists

- [Before-and-after comparison planner](../.codex/agents/techniques/05/t05_before_and_after_comparison_planner.toml)
- [Before-and-after comparison worker](../.codex/agents/techniques/05/t05_before_and_after_comparison_worker.toml)
- [Before-and-after comparison reviewer](../.codex/agents/techniques/05/t05_before_and_after_comparison_reviewer.toml)

Dependencies

- **Baseline** — recording date, reference landmarks
- **Later view** — date, matching viewpoint
- **Registration** — crop match, unchanged elements

Steps

1. Verify chronological order
2. Register stable landmarks
3. Reveal the change at identical scale

Playback review

Could framing or exposure account for the apparent difference?

Repair

Rematch framing and exposure

#### Split-screen comparison

Specialists

- [Split-screen comparison planner](../.codex/agents/techniques/05/t05_split_screen_comparison_planner.toml)
- [Split-screen comparison worker](../.codex/agents/techniques/05/t05_split_screen_comparison_worker.toml)
- [Split-screen comparison reviewer](../.codex/agents/techniques/05/t05_split_screen_comparison_reviewer.toml)

Dependencies

- **Pair** — source IDs, comparison criterion
- **Panels** — scale ratio, reference alignment
- **Sync** — matching events, time labels

Steps

1. Normalize comparable regions
2. Align the event markers
3. Hold both panels with explicit labels

Playback review

Does the side-by-side edit imply a false time relationship?

Repair

Correct panel offsets and date labels

## 06 — Documentary Scenes

### Environmental Scenes

#### Nature

Specialists

- [Nature planner](../.codex/agents/techniques/06/t06_nature_planner.toml)
- [Nature worker](../.codex/agents/techniques/06/t06_nature_worker.toml)
- [Nature reviewer](../.codex/agents/techniques/06/t06_nature_reviewer.toml)

Dependencies

- **Subject** — Species, habitat, seasonal behavior
- **Action** — Behavior start, decisive moment, natural duration
- **Continuity** — Weather, light, location-specific sound

Steps

1. Confirm identification
2. Extract the complete behavior
3. Match habitat and seasonal context

Playback review

Is the depicted behavior real and shown at a credible speed?

Repair

Species mismatch → replace the animal shot.

#### Landscape

Specialists

- [Landscape planner](../.codex/agents/techniques/06/t06_landscape_planner.toml)
- [Landscape worker](../.codex/agents/techniques/06/t06_landscape_worker.toml)
- [Landscape reviewer](../.codex/agents/techniques/06/t06_landscape_reviewer.toml)

Dependencies

- **Terrain** — Coordinate, horizon, relief landmarks
- **Scale** — Foreground reference, distance, direction
- **Progression** — Wide view, route cue, destination

Steps

1. Match the terrain to a reference
2. Establish horizon and scale
3. Connect the landmark to the next view

Playback review

Can the audience locate the destination relative to the terrain?

Repair

Wrong orientation → reframe the establishing view.

#### Cityscape

Specialists

- [Cityscape planner](../.codex/agents/techniques/06/t06_cityscape_planner.toml)
- [Cityscape worker](../.codex/agents/techniques/06/t06_cityscape_worker.toml)
- [Cityscape reviewer](../.codex/agents/techniques/06/t06_cityscape_reviewer.toml)

Dependencies

- **City** — Neighborhood, skyline, construction dates
- **Activity** — Traffic, public transport, time of day
- **Continuity** — Landmark, travel direction, street transition

Steps

1. Verify skyline and era
2. Sequence skyline to street level
3. Match movement across the cut

Playback review

Do landmarks and traffic belong to the same city and period?

Repair

Modern landmark → replace the mismatched shot.

#### Architecture

Specialists

- [Architecture planner](../.codex/agents/techniques/06/t06_architecture_planner.toml)
- [Architecture worker](../.codex/agents/techniques/06/t06_architecture_worker.toml)
- [Architecture reviewer](../.codex/agents/techniques/06/t06_architecture_reviewer.toml)

Dependencies

- **Structure** — Plan, facade, load-bearing elements
- **Viewpoints** — Axis, elevations, scale reference
- **Explanation** — Section line, named feature, reveal order

Steps

1. Register views to the floor plan
2. Match exterior to interior
3. Reveal the relevant structural feature

Playback review

Can the viewer follow the same feature from outside to inside?

Repair

Misaligned section → re-register the overlay.

#### Interiors

Specialists

- [Interiors planner](../.codex/agents/techniques/06/t06_interiors_planner.toml)
- [Interiors worker](../.codex/agents/techniques/06/t06_interiors_worker.toml)
- [Interiors reviewer](../.codex/agents/techniques/06/t06_interiors_reviewer.toml)

Dependencies

- **Layout** — Doors, windows, principal objects
- **Blocking** — Movement path, entrance and exit points
- **Continuity** — Eyeline, light direction, room tone

Steps

1. Map the room
2. Assemble the wide view and details
3. Match entry, action and exit

Playback review

Do doors, positions and movement remain consistent after cuts?

Repair

Reversed doorway → correct the coverage order.

#### Atmospheric scenes

Specialists

- [Atmospheric scenes planner](../.codex/agents/techniques/06/t06_atmospheric_scenes_planner.toml)
- [Atmospheric scenes worker](../.codex/agents/techniques/06/t06_atmospheric_scenes_worker.toml)
- [Atmospheric scenes reviewer](../.codex/agents/techniques/06/t06_atmospheric_scenes_reviewer.toml)

Dependencies

- **Conditions** — Weather, visibility, hour and location
- **Texture** — Density, direction, movement over time
- **Transition** — Hold, contrast change, ambience handoff

Steps

1. Select matching weather material
2. Match density and drift
3. Time the transition to the next beat

Playback review

Does the mood fit the evidence without inventing an event?

Repair

Conflicting weather → replace the inconsistent layer.

### Human-Centered Scenes

#### Personal portraits

Specialists

- [Personal portraits planner](../.codex/agents/techniques/06/t06_personal_portraits_planner.toml)
- [Personal portraits worker](../.codex/agents/techniques/06/t06_personal_portraits_worker.toml)
- [Personal portraits reviewer](../.codex/agents/techniques/06/t06_personal_portraits_reviewer.toml)

Dependencies

- **Identity** — Confirmed name, role, relevant period
- **Character** — Specific gesture, work, personal surroundings
- **Presentation** — Framing, name timing, personal boundaries

Steps

1. Verify identity
2. Pair a portrait with a revealing detail
3. Time identification to the first mention

Playback review

Does the sequence convey the person’s role without implying an unsupported trait?

Repair

Misleading detail → replace the insert.

#### Daily life

Specialists

- [Daily life planner](../.codex/agents/techniques/06/t06_daily_life_planner.toml)
- [Daily life worker](../.codex/agents/techniques/06/t06_daily_life_worker.toml)
- [Daily life reviewer](../.codex/agents/techniques/06/t06_daily_life_reviewer.toml)

Dependencies

- **Routine** — Location, time span, actual task
- **Stages** — Beginning, repeated actions, result
- **Continuity** — Object state, clothing, elapsed-time cues

Steps

1. Order the observed actions
2. Match hands and objects across cuts
3. Mark any compression of time

Playback review

Does the routine remain plausible across the time jumps?

Repair

Object state jump → repair the action cut.

#### Character introduction

Specialists

- [Character introduction planner](../.codex/agents/techniques/06/t06_character_introduction_planner.toml)
- [Character introduction worker](../.codex/agents/techniques/06/t06_character_introduction_worker.toml)
- [Character introduction reviewer](../.codex/agents/techniques/06/t06_character_introduction_reviewer.toml)

Dependencies

- **Person** — Identity, role at the time, relationship
- **Entrance** — First readable view, spoken name, nameplate
- **Stakes** — Decision facing the person, supporting action

Steps

1. Find the approved first appearance
2. Pair the name with the face
3. Reveal the decision and consequence

Playback review

Can a first-time viewer identify the person and their immediate stake?

Repair

Late nameplate → retime the introduction.

#### Reaction footage

Specialists

- [Reaction footage planner](../.codex/agents/techniques/06/t06_reaction_footage_planner.toml)
- [Reaction footage worker](../.codex/agents/techniques/06/t06_reaction_footage_worker.toml)
- [Reaction footage reviewer](../.codex/agents/techniques/06/t06_reaction_footage_reviewer.toml)

Dependencies

- **Trigger** — Source event, actual time, location
- **Response** — Continuous take, delay, expression duration
- **Context** — Other possible triggers, edits to avoid

Steps

1. Verify the trigger and reaction share context
2. Preserve the actual delay
3. Cut around the response

Playback review

Is the edit attributing an emotion or cause the source does not establish?

Repair

False connection → remove the juxtaposition.

### Interview Scenes

#### Expert interviews

Specialists

- [Expert interviews planner](../.codex/agents/techniques/06/t06_expert_interviews_planner.toml)
- [Expert interviews worker](../.codex/agents/techniques/06/t06_expert_interviews_worker.toml)
- [Expert interviews reviewer](../.codex/agents/techniques/06/t06_expert_interviews_reviewer.toml)

Dependencies

- **Authority** — Specialty, affiliation at recording, relevant research
- **Excerpt** — Full answer, source timecodes, caveats to keep
- **Identification** — Exact title, affiliation dates, lower-third timing

Steps

1. Verify the expert’s work
2. Cut the answer with its qualification
3. Place the title, align captions and mix the original voice

Playback review

Does the clip support the claim within the speaker’s expertise?

Repair

Missing caveat → recut the answer and resync captions.

#### Witness interviews

Specialists

- [Witness interviews planner](../.codex/agents/techniques/06/t06_witness_interviews_planner.toml)
- [Witness interviews worker](../.codex/agents/techniques/06/t06_witness_interviews_worker.toml)
- [Witness interviews reviewer](../.codex/agents/techniques/06/t06_witness_interviews_reviewer.toml)

Dependencies

- **Vantage point** — Position, time, sightline, events personally observed
- **Testimony** — Question, uncut answer, uncertainty and hearsay
- **Identity protection** — Approved name, face treatment, voice and subtitle rules

Steps

1. Map the account to the event timeline
2. Isolate the firsthand passage
3. Apply identity protection across picture and sound

Playback review

Can viewers tell what the witness saw from what they learned later?

Repair

Identity leak → repair affected frames, audio or subtitles.

#### Talking heads

Specialists

- [Talking heads planner](../.codex/agents/techniques/06/t06_talking_heads_planner.toml)
- [Talking heads worker](../.codex/agents/techniques/06/t06_talking_heads_worker.toml)
- [Talking heads reviewer](../.codex/agents/techniques/06/t06_talking_heads_reviewer.toml)

Dependencies

- **Performance** — Source take, breath points, eyeline
- **Coverage** — Matching angles, jump cuts, approved inserts
- **Speech sync** — Lip landmarks, room tone, caption boundaries

Steps

1. Sync takes to speech
2. Choose the specified angle at each cut
3. Bridge the edits with matching room tone

Playback review

Do the lips, eyeline and room tone stay continuous at every cut?

Repair

Sync drift → realign the affected take.

#### Audio interview visualization

Specialists

- [Audio interview visualization planner](../.codex/agents/techniques/06/t06_audio_interview_visualization_planner.toml)
- [Audio interview visualization worker](../.codex/agents/techniques/06/t06_audio_interview_visualization_worker.toml)
- [Audio interview visualization reviewer](../.codex/agents/techniques/06/t06_audio_interview_visualization_reviewer.toml)

Dependencies

- **Voice** — Recording ID, speaker, transcript anchors
- **Graphic** — Portrait or waveform source, active speaker states
- **Text** — Exact words, cue breaks, speaker changes

Steps

1. Align transcript to the recording
2. Build the timed speaker graphic
3. Composite the transcript over the original audio

Playback review

Do captions and speaker changes match the voice without suggesting filmed testimony?

Repair

Late highlight → retime the text track.

### Presenter Scenes

#### Presenter-led scenes

Specialists

- [Presenter-led scenes planner](../.codex/agents/techniques/06/t06_presenter_led_scenes_planner.toml)
- [Presenter-led scenes worker](../.codex/agents/techniques/06/t06_presenter_led_scenes_worker.toml)
- [Presenter-led scenes reviewer](../.codex/agents/techniques/06/t06_presenter_led_scenes_reviewer.toml)

Dependencies

- **Delivery** — Take, words, pauses, eyeline
- **Gesture** — Pointing position, demonstration beats
- **Graphics** — Callout anchors, body clearance, captions

Steps

1. Sync the presenter take
2. Track gestures
3. Reveal each graphic at the matching gesture

Playback review

Do gestures land on the correct graphics without covering the presenter?

Repair

Missed pointer → retime or reposition the graphic.

#### On-location reporting

Specialists

- [On-location reporting planner](../.codex/agents/techniques/06/t06_on_location_reporting_planner.toml)
- [On-location reporting worker](../.codex/agents/techniques/06/t06_on_location_reporting_worker.toml)
- [On-location reporting reviewer](../.codex/agents/techniques/06/t06_on_location_reporting_reviewer.toml)

Dependencies

- **Position** — Verified location, date, recognizable landmark
- **Report** — Stand-up take, observed facts, recorded sound
- **Coverage** — Matched cutaways, location slug, time context

Steps

1. Confirm the location and date
2. Align the stand-up with its sound
3. Cut to the observed details

Playback review

Can the audience distinguish conditions at recording from later context?

Repair

Mismatched cutaway → replace the location insert.

### Historical Scenes

#### Historical reenactments

Specialists

- [Historical reenactments planner](../.codex/agents/techniques/06/t06_historical_reenactments_planner.toml)
- [Historical reenactments worker](../.codex/agents/techniques/06/t06_historical_reenactments_worker.toml)
- [Historical reenactments reviewer](../.codex/agents/techniques/06/t06_historical_reenactments_reviewer.toml)

Dependencies

- **Period record** — Date, setting, witnesses, documented actions
- **Performance** — Cast positions, gestures, props, continuity
- **Disclosure** — Reenactment label, opening frame, hold time

Steps

1. Check period details
2. Assemble the directed performance takes
3. Match action and add the disclosure

Playback review

Are invented details distinguishable from documented events?

Repair

Anachronism → replace the affected take or prop.

#### Archival scenes

Specialists

- [Archival scenes planner](../.codex/agents/techniques/06/t06_archival_scenes_planner.toml)
- [Archival scenes worker](../.codex/agents/techniques/06/t06_archival_scenes_worker.toml)
- [Archival scenes reviewer](../.codex/agents/techniques/06/t06_archival_scenes_reviewer.toml)

Dependencies

- **Provenance** — Collection, reel, shot, capture date and place
- **Event match** — Depicted event, participant, contextual footage limits
- **Transfer** — Source cadence, aspect ratio, damage, credit

Steps

1. Verify reel and capture date
2. Extract the exact range and conform cadence
3. Add date, source and contextual label

Playback review

Does the sequence show the event it claims to show, at an honest speed?

Repair

Wrong date → replace or relabel the affected excerpt.

#### Historical recreations

Specialists

- [Historical recreations planner](../.codex/agents/techniques/06/t06_historical_recreations_planner.toml)
- [Historical recreations worker](../.codex/agents/techniques/06/t06_historical_recreations_worker.toml)
- [Historical recreations reviewer](../.codex/agents/techniques/06/t06_historical_recreations_reviewer.toml)

Dependencies

- **References** — Period plans, photographs, accounts, confidence
- **Reconstruction** — Known dimensions, missing forms, materials
- **Presentation** — 2D plate or 3D set, viewpoint, visible uncertainty

Steps

1. Align references to one scale
2. Construct the approved representation
3. Render with uncertainty and reconstruction labels

Playback review

Could a viewer mistake a conjectural detail for a documented feature?

Repair

Unsupported facade → change only that surface and its views.

### Object-Focused Scenes

#### Product showcases

Specialists

- [Product showcases planner](../.codex/agents/techniques/06/t06_product_showcases_planner.toml)
- [Product showcases worker](../.codex/agents/techniques/06/t06_product_showcases_worker.toml)
- [Product showcases reviewer](../.codex/agents/techniques/06/t06_product_showcases_reviewer.toml)

Dependencies

- **Identity** — Model, variant, reference dimensions
- **Feature** — Operating states, input, visible output
- **Coverage** — Whole object, detail angle, comparison scale

Steps

1. Confirm the exact variant
2. Show the product at rest
3. Demonstrate the named feature in sequence

Playback review

Does the shot show what this specific variant can do?

Repair

Wrong variant → replace the affected reference and view.

#### Artifact examination

Specialists

- [Artifact examination planner](../.codex/agents/techniques/06/t06_artifact_examination_planner.toml)
- [Artifact examination worker](../.codex/agents/techniques/06/t06_artifact_examination_worker.toml)
- [Artifact examination reviewer](../.codex/agents/techniques/06/t06_artifact_examination_reviewer.toml)

Dependencies

- **Provenance** — Catalog ID, chain of custody, dating confidence
- **Surface** — Wear marks, inscriptions, restoration history
- **Inspection** — Scale reference, orientation, detail order

Steps

1. Match the object to its catalog entry
2. Orient the full artifact
3. Isolate and annotate the diagnostic mark

Playback review

Is the mark visible at the stated scale and distinguished from restoration?

Repair

Wrong inscription → revisit the detail crop and label.

#### Object close-ups

Specialists

- [Object close-ups planner](../.codex/agents/techniques/06/t06_object_close_ups_planner.toml)
- [Object close-ups worker](../.codex/agents/techniques/06/t06_object_close_ups_worker.toml)
- [Object close-ups reviewer](../.codex/agents/techniques/06/t06_object_close_ups_reviewer.toml)

Dependencies

- **Target** — Feature size, position on the object
- **Optics** — Sharp region, magnification, glare limits
- **Continuity** — Wider reference, cut point, detail hold

Steps

1. Establish the object
2. Match the feature into close-up
3. Hold the sharp detail on the narrated cue

Playback review

Can viewers locate the detail on the whole object and read it clearly?

Repair

Glare obscures the mark → replace or relight the detail.

### Explanatory Scenes

#### Animated diagrams

Specialists

- [Animated diagrams planner](../.codex/agents/techniques/06/t06_animated_diagrams_planner.toml)
- [Animated diagrams worker](../.codex/agents/techniques/06/t06_animated_diagrams_worker.toml)
- [Animated diagrams reviewer](../.codex/agents/techniques/06/t06_animated_diagrams_reviewer.toml)

Dependencies

- **Model** — Parts, labels, connections, units
- **States** — Inputs, intermediate states, output
- **Motion** — Anchor points, direction, handoff frames

Steps

1. Lay out the parts
2. Link state changes to the narration
3. Animate and hold the result

Playback review

Can viewers trace cause to effect without following an ambiguous arrow?

Repair

Reversed arrow → repair that path and its timing.

#### Infographics

Specialists

- [Infographics planner](../.codex/agents/techniques/06/t06_infographics_planner.toml)
- [Infographics worker](../.codex/agents/techniques/06/t06_infographics_worker.toml)
- [Infographics reviewer](../.codex/agents/techniques/06/t06_infographics_reviewer.toml)

Dependencies

- **Data** — Source, unit, denominator, period
- **Encoding** — Scale, visual key, hierarchy
- **Pacing** — Reveal order, comparison hold, citation

Steps

1. Recalculate the values
2. Lay out comparable marks
3. Reveal the key difference and hold

Playback review

Can viewers read the right units and compare like with like?

Repair

Mismatched denominator → correct the data and redraw dependent marks.

#### Technical demonstrations

Specialists

- [Technical demonstrations planner](../.codex/agents/techniques/06/t06_technical_demonstrations_planner.toml)
- [Technical demonstrations worker](../.codex/agents/techniques/06/t06_technical_demonstrations_worker.toml)
- [Technical demonstrations reviewer](../.codex/agents/techniques/06/t06_technical_demonstrations_reviewer.toml)

Dependencies

- **Setup** — Starting state, components, known conditions
- **Action** — Ordered operations, prerequisites, expected responses
- **Result** — Visible measurement, baseline, exceptions

Steps

1. Document the baseline
2. Show each directed operation
3. Compare the measured result with the baseline

Playback review

Does the demonstration show all steps needed to explain the result?

Repair

Missing step → insert the relevant action and adjust the transition.

### Investigative Scenes

#### Evidence presentation

Specialists

- [Evidence presentation planner](../.codex/agents/techniques/06/t06_evidence_presentation_planner.toml)
- [Evidence presentation worker](../.codex/agents/techniques/06/t06_evidence_presentation_worker.toml)
- [Evidence presentation reviewer](../.codex/agents/techniques/06/t06_evidence_presentation_reviewer.toml)

Dependencies

- **Record** — Original source, page, complete passage
- **Claim** — Exact supported phrase, excluded inferences
- **Reading path** — Context view, detail crop, highlight and citation

Steps

1. Verify the passage
2. Establish the full record
3. Reveal the cited words and hold for reading

Playback review

Can a viewer locate the passage and distinguish fact from interpretation?

Repair

Lost context → widen the crop and redo the highlight.

#### Document analysis

Specialists

- [Document analysis planner](../.codex/agents/techniques/06/t06_document_analysis_planner.toml)
- [Document analysis worker](../.codex/agents/techniques/06/t06_document_analysis_worker.toml)
- [Document analysis reviewer](../.codex/agents/techniques/06/t06_document_analysis_reviewer.toml)

Dependencies

- **Original** — Edition, page order, unaltered scan
- **Transcription** — Matched lines, uncertain characters, units
- **Analysis** — Reference marks, comparison order, inference limits

Steps

1. Register the page and transcript
2. Link annotations to the cited lines
3. Reveal each inference after its evidence

Playback review

Does every annotation point to the right passage, with ambiguity preserved?

Repair

Misread character → correct transcription and dependent annotations.

#### Investigative reconstruction

Specialists

- [Investigative reconstruction planner](../.codex/agents/techniques/06/t06_investigative_reconstruction_planner.toml)
- [Investigative reconstruction worker](../.codex/agents/techniques/06/t06_investigative_reconstruction_worker.toml)
- [Investigative reconstruction reviewer](../.codex/agents/techniques/06/t06_investigative_reconstruction_reviewer.toml)

Dependencies

- **Timeline** — Source timestamps, clock offsets, known gaps
- **Space** — Verified positions, distances, lines of sight
- **Uncertainty** — Alternative paths, inferred intervals, disclosure

Steps

1. Normalize the clocks
2. Build the directed map or 3D set
3. Stage known events and distinguish hypotheses

Playback review

Can the viewer identify the last confirmed event and where inference begins?

Repair

Impossible sightline → revisit the positions and affected views.

### Conceptual and Emotional Scenes

#### Abstract visualization

Specialists

- [Abstract visualization planner](../.codex/agents/techniques/06/t06_abstract_visualization_planner.toml)
- [Abstract visualization worker](../.codex/agents/techniques/06/t06_abstract_visualization_worker.toml)
- [Abstract visualization reviewer](../.codex/agents/techniques/06/t06_abstract_visualization_reviewer.toml)

Dependencies

- **Idea** — Variables, relationships, changing state
- **Encoding** — Shape, position, color meaning
- **Progression** — Starting pattern, transformation, final read

Steps

1. Map each idea to a visual property
2. Build the initial state
3. Animate the single explanatory change

Playback review

Can viewers interpret the change without mistaking it for measured data?

Repair

Ambiguous encoding → revise the visual key.

#### Artistic recreation

Specialists

- [Artistic recreation planner](../.codex/agents/techniques/06/t06_artistic_recreation_planner.toml)
- [Artistic recreation worker](../.codex/agents/techniques/06/t06_artistic_recreation_worker.toml)
- [Artistic recreation reviewer](../.codex/agents/techniques/06/t06_artistic_recreation_reviewer.toml)

Dependencies

- **Source** — Reference accounts, verified details, omissions
- **Art direction** — Medium, silhouettes, palette, visual motifs
- **Disclosure** — Interpretation label, factual boundaries

Steps

1. Separate evidence from interpretation
2. Build the approved composition
3. Reveal the artwork with its label

Playback review

Is the artistic interpretation clearly identifiable?

Repair

Invented detail reads as fact → simplify that element.

#### Conceptual simulations

Specialists

- [Conceptual simulations planner](../.codex/agents/techniques/06/t06_conceptual_simulations_planner.toml)
- [Conceptual simulations worker](../.codex/agents/techniques/06/t06_conceptual_simulations_worker.toml)
- [Conceptual simulations reviewer](../.codex/agents/techniques/06/t06_conceptual_simulations_reviewer.toml)

Dependencies

- **Assumptions** — Starting state, rules, parameter range
- **Scenarios** — Baseline, one changed factor, predicted outcome
- **Presentation** — Common scale, uncertainty, hypothetical label

Steps

1. Build and check the baseline
2. Run the directed alternative
3. Compare states with assumptions visible

Playback review

Can viewers see what changed and why this is a scenario?

Repair

Inconsistent starting state → rerun the affected scenario.

#### Symbolic imagery

Specialists

- [Symbolic imagery planner](../.codex/agents/techniques/06/t06_symbolic_imagery_planner.toml)
- [Symbolic imagery worker](../.codex/agents/techniques/06/t06_symbolic_imagery_worker.toml)
- [Symbolic imagery reviewer](../.codex/agents/techniques/06/t06_symbolic_imagery_reviewer.toml)

Dependencies

- **Symbol** — Object, intended meaning, cultural context
- **Placement** — First appearance, repetition, variation
- **Payoff** — Return cue, duration, final association

Steps

1. Establish the motif
2. Place it at the approved turning point
3. Return to it at the payoff

Playback review

Does the motif earn its meaning without implying a false connection?

Repair

Distracting recurrence → adjust the specified beat.

#### Visual metaphors

Specialists

- [Visual metaphors planner](../.codex/agents/techniques/06/t06_visual_metaphors_planner.toml)
- [Visual metaphors worker](../.codex/agents/techniques/06/t06_visual_metaphors_worker.toml)
- [Visual metaphors reviewer](../.codex/agents/techniques/06/t06_visual_metaphors_reviewer.toml)

Dependencies

- **Concept** — Abstract relation, its limits
- **Analogy** — Mapped objects, shared behavior, breaking point
- **Transition** — Entry cue, demonstration, return to reality

Steps

1. Establish the real question
2. Show the corresponding action
3. Return before the analogy breaks down

Playback review

Is the intended relationship clear without adding a false implication?

Repair

Overextended analogy → shorten the demonstration.

#### Emotional montages

Specialists

- [Emotional montages planner](../.codex/agents/techniques/06/t06_emotional_montages_planner.toml)
- [Emotional montages worker](../.codex/agents/techniques/06/t06_emotional_montages_worker.toml)
- [Emotional montages reviewer](../.codex/agents/techniques/06/t06_emotional_montages_reviewer.toml)

Dependencies

- **Arc** — Opening feeling, turning beat, destination
- **Material** — Verified subjects, dates, original context
- **Rhythm** — Shot lengths, pauses, score handoff

Steps

1. Group shots by the intended progression
2. Cut to the narration and pauses
3. Check the sequence again with the score

Playback review

Does the montage retain each person’s context and avoid false causality?

Repair

Misleading adjacency → reorder the two affected shots.

## 07 — Storytelling and Narrative

### Introduction

#### Opening hook

Specialists

- [Opening hook planner](../.codex/agents/techniques/07/t07_opening_hook_planner.toml)
- [Opening hook worker](../.codex/agents/techniques/07/t07_opening_hook_worker.toml)
- [Opening hook reviewer](../.codex/agents/techniques/07/t07_opening_hook_reviewer.toml)

Dependencies

- **Promise** — Verified puzzle, stakes, first spoken line
- **Anchor** — Visual clue, withheld detail, opening phrase
- **Payoff** — Answer scene, supporting evidence, resolution time

Steps

1. Astra writes the hook and identifies its payoff
2. Terra times the approved opening
3. Assemble the opening and compare it with the answer

Playback review

Does the film actually deliver the promise made in the opening?

Repair

Overstatement → return the lines to Astra for rewriting.

#### Cold open

Specialists

- [Cold open planner](../.codex/agents/techniques/07/t07_cold_open_planner.toml)
- [Cold open worker](../.codex/agents/techniques/07/t07_cold_open_worker.toml)
- [Cold open reviewer](../.codex/agents/techniques/07/t07_cold_open_reviewer.toml)

Dependencies

- **Moment** — source event, unexplained action
- **Context** — withheld detail, disclosure deadline
- **Return** — title break, chronology reset

Steps

1. Start on the approved action
2. Carry its unresolved consequence
3. Restore time and place after the title

Playback review

Does the opening remain honest when context returns?

Repair

Restore the essential opening qualification

#### Establishing scene

Specialists

- [Establishing scene planner](../.codex/agents/techniques/07/t07_establishing_scene_planner.toml)
- [Establishing scene worker](../.codex/agents/techniques/07/t07_establishing_scene_worker.toml)
- [Establishing scene reviewer](../.codex/agents/techniques/07/t07_establishing_scene_reviewer.toml)

Dependencies

- **Orientation** — place, period, scale
- **Anchor** — recognizable detail, geographic reference
- **Bridge** — first character, entry direction

Steps

1. Reveal the location
2. Introduce the period cue
3. Connect the wide context to the first action

Playback review

Can viewers place the first action in time and space?

Repair

Lengthen the orienting beat

#### Character introduction

Specialists

- [Character introduction planner](../.codex/agents/techniques/07/t07_character_introduction_planner.toml)
- [Character introduction worker](../.codex/agents/techniques/07/t07_character_introduction_worker.toml)
- [Character introduction reviewer](../.codex/agents/techniques/07/t07_character_introduction_reviewer.toml)

Dependencies

- **Identity** — name, relationship
- **Motivation** — documented goal, obstacle
- **Stakes** — first choice, consequence

Steps

1. Identify the person through action
2. Establish the documented goal
3. Link their choice to the central question

Playback review

Is the person’s relevance clear without invented motive?

Repair

Return unsupported motivation to the writer

### Context Building

#### Background explanation

Specialists

- [Background explanation planner](../.codex/agents/techniques/07/t07_background_explanation_planner.toml)
- [Background explanation worker](../.codex/agents/techniques/07/t07_background_explanation_worker.toml)
- [Background explanation reviewer](../.codex/agents/techniques/07/t07_background_explanation_reviewer.toml)

Dependencies

- **Gap** — assumed knowledge, missing fact
- **Context** — source, minimum terminology
- **Return** — current question, linking phrase

Steps

1. Identify the knowledge gap
2. Present the minimum context
3. Reconnect to the present question

Playback review

Can viewers follow the next claim without extra background?

Repair

Restore the prerequisite fact

#### Exposition

Specialists

- [Exposition planner](../.codex/agents/techniques/07/t07_exposition_planner.toml)
- [Exposition worker](../.codex/agents/techniques/07/t07_exposition_worker.toml)
- [Exposition reviewer](../.codex/agents/techniques/07/t07_exposition_reviewer.toml)

Dependencies

- **Concepts** — defined terms, order of introduction
- **Support** — example, visual referent
- **Pace** — phrase breaks, comprehension pause

Steps

1. Introduce one term at a time
2. Pair each term with an example
3. Pause before applying the concept

Playback review

Does the example arrive before the term is reused?

Repair

Separate competing definitions

#### Historical context

Specialists

- [Historical context planner](../.codex/agents/techniques/07/t07_historical_context_planner.toml)
- [Historical context worker](../.codex/agents/techniques/07/t07_historical_context_worker.toml)
- [Historical context reviewer](../.codex/agents/techniques/07/t07_historical_context_reviewer.toml)

Dependencies

- **Period** — dated conditions, contemporary sources
- **Perspective** — knowledge then, later discoveries
- **Link** — turning event, causal limits

Steps

1. Establish the period
2. Separate contemporary evidence from hindsight
3. Connect conditions to the event

Playback review

Are later discoveries incorrectly attributed to historical actors?

Repair

Move hindsight to its proper date

### Curiosity

#### Open loops

Specialists

- [Open loops planner](../.codex/agents/techniques/07/t07_open_loops_planner.toml)
- [Open loops worker](../.codex/agents/techniques/07/t07_open_loops_worker.toml)
- [Open loops reviewer](../.codex/agents/techniques/07/t07_open_loops_reviewer.toml)

Dependencies

- **Setup** — question ID, opening time
- **Deferral** — intermediate clue, reminder cue
- **Closure** — payoff ID, answer evidence

Steps

1. Register the question
2. Preserve a meaningful intermediate clue
3. Close it at the designated answer

Playback review

Does each promised answer have a visible payoff?

Repair

Reconnect the unanswered setup

#### Mystery introduction

Specialists

- [Mystery introduction planner](../.codex/agents/techniques/07/t07_mystery_introduction_planner.toml)
- [Mystery introduction worker](../.codex/agents/techniques/07/t07_mystery_introduction_worker.toml)
- [Mystery introduction reviewer](../.codex/agents/techniques/07/t07_mystery_introduction_reviewer.toml)

Dependencies

- **Anomaly** — known baseline, verified departure
- **Clue** — visible detail, source reliability
- **Question** — possible explanations, scope boundary

Steps

1. Show the expected state
2. Present the anomaly
3. Frame the question without implying a culprit

Playback review

Is the puzzle grounded in an actual discrepancy?

Repair

Restore the baseline comparison

#### Unanswered questions

Specialists

- [Unanswered questions planner](../.codex/agents/techniques/07/t07_unanswered_questions_planner.toml)
- [Unanswered questions worker](../.codex/agents/techniques/07/t07_unanswered_questions_worker.toml)
- [Unanswered questions reviewer](../.codex/agents/techniques/07/t07_unanswered_questions_reviewer.toml)

Dependencies

- **Evidence gap** — precise gap, known facts
- **Limits** — missing record, conflicting accounts
- **Closure** — next evidence, uncertainty wording

Steps

1. State what is established
2. Identify the remaining gap
3. Preserve uncertainty through the cut

Playback review

Does imagery accidentally imply a settled answer?

Repair

Remove the unsupported visual conclusion

### Suspense

#### Foreshadowing

Specialists

- [Foreshadowing planner](../.codex/agents/techniques/07/t07_foreshadowing_planner.toml)
- [Foreshadowing worker](../.codex/agents/techniques/07/t07_foreshadowing_worker.toml)
- [Foreshadowing reviewer](../.codex/agents/techniques/07/t07_foreshadowing_reviewer.toml)

Dependencies

- **Setup** — earlier detail, source context
- **Echo** — recognition cue, repeat interval
- **Payoff** — later significance, evidence link

Steps

1. Introduce the documented detail
2. Repeat its identifying cue
3. Reveal its significance at the payoff

Playback review

Was the clue visible before the later explanation?

Repair

Strengthen the earlier visual anchor

#### Suspense building

Specialists

- [Suspense building planner](../.codex/agents/techniques/07/t07_suspense_building_planner.toml)
- [Suspense building worker](../.codex/agents/techniques/07/t07_suspense_building_worker.toml)
- [Suspense building reviewer](../.codex/agents/techniques/07/t07_suspense_building_reviewer.toml)

Dependencies

- **Stakes** — documented risk, affected people
- **Time** — real deadline, elapsed interval
- **Release** — resolution beat, pacing limits

Steps

1. Establish the stakes
2. Preserve the real sequence of constraints
3. Release tension on the outcome

Playback review

Does pacing create a deadline absent from the record?

Repair

Restore the recorded timing

#### Gradual revelation

Specialists

- [Gradual revelation planner](../.codex/agents/techniques/07/t07_gradual_revelation_planner.toml)
- [Gradual revelation worker](../.codex/agents/techniques/07/t07_gradual_revelation_worker.toml)
- [Gradual revelation reviewer](../.codex/agents/techniques/07/t07_gradual_revelation_reviewer.toml)

Dependencies

- **Sequence** — ordered clues, prerequisites
- **Concealment** — remaining detail, earliest reveal
- **Recognition** — threshold clue, final hold

Steps

1. Show the first supported clue
2. Add evidence in dependency order
3. Hold the final connection for recognition

Playback review

Does any early frame spoil the later evidence?

Repair

Delay the premature detail

### Chronology

#### Flashback

Specialists

- [Flashback planner](../.codex/agents/techniques/07/t07_flashback_planner.toml)
- [Flashback worker](../.codex/agents/techniques/07/t07_flashback_worker.toml)
- [Flashback reviewer](../.codex/agents/techniques/07/t07_flashback_reviewer.toml)

Dependencies

- **Present** — departure cue, current date
- **Past** — target period, archival anchor
- **Return** — shared motif, reentry date

Steps

1. Mark the departure from present
2. Establish the earlier time
3. Return through the matching cue

Playback review

Is the time shift clear in both directions?

Repair

Restore the return date

#### Flash-forward

Specialists

- [Flash-forward planner](../.codex/agents/techniques/07/t07_flash_forward_planner.toml)
- [Flash-forward worker](../.codex/agents/techniques/07/t07_flash_forward_worker.toml)
- [Flash-forward reviewer](../.codex/agents/techniques/07/t07_flash_forward_reviewer.toml)

Dependencies

- **Origin** — current point, unresolved event
- **Future** — verified outcome, time offset
- **Return** — withheld context, resumption marker

Steps

1. Anchor the current moment
2. Preview the later event with a date
3. Resume the original timeline

Playback review

Could a future consequence be mistaken for present knowledge?

Repair

Clarify the future marker

#### Chronological progression

Specialists

- [Chronological progression planner](../.codex/agents/techniques/07/t07_chronological_progression_planner.toml)
- [Chronological progression worker](../.codex/agents/techniques/07/t07_chronological_progression_worker.toml)
- [Chronological progression reviewer](../.codex/agents/techniques/07/t07_chronological_progression_reviewer.toml)

Dependencies

- **Events** — verified timestamps, time zones
- **Intervals** — elapsed durations, missing periods
- **Continuity** — cause limits, date markers

Steps

1. Normalize timestamps
2. Order the events
3. Mark gaps and simultaneous developments

Playback review

Does ordering imply a causal link unsupported by evidence?

Repair

Separate sequence from causation

### Emotional Storytelling

#### Emotional montage

Specialists

- [Emotional montage planner](../.codex/agents/techniques/07/t07_emotional_montage_planner.toml)
- [Emotional montage worker](../.codex/agents/techniques/07/t07_emotional_montage_worker.toml)
- [Emotional montage reviewer](../.codex/agents/techniques/07/t07_emotional_montage_reviewer.toml)

Dependencies

- **Feeling** — opening state, turning moment
- **Evidence** — subject context, chronological limits
- **Cadence** — beat lengths, last pause

Steps

1. Establish the human stakes
2. Sequence verified moments by emotional turn
3. Land on the documented consequence

Playback review

Is the emotional progression faithful to the people shown?

Repair

Remove the misattributed reaction

#### Visual metaphor

Specialists

- [Visual metaphor planner](../.codex/agents/techniques/07/t07_visual_metaphor_planner.toml)
- [Visual metaphor worker](../.codex/agents/techniques/07/t07_visual_metaphor_worker.toml)
- [Visual metaphor reviewer](../.codex/agents/techniques/07/t07_visual_metaphor_reviewer.toml)

Dependencies

- **Idea** — abstract claim, essential relation
- **Mapping** — shared property, limits
- **Exit** — return phrase, literal evidence

Steps

1. State the underlying question
2. Pair it with the mapped visual action
3. Return to the literal evidence

Playback review

Does the metaphor imply a mechanism the evidence excludes?

Repair

Shorten the analogy

#### Symbolism

Specialists

- [Symbolism planner](../.codex/agents/techniques/07/t07_symbolism_planner.toml)
- [Symbolism worker](../.codex/agents/techniques/07/t07_symbolism_worker.toml)
- [Symbolism reviewer](../.codex/agents/techniques/07/t07_symbolism_reviewer.toml)

Dependencies

- **Motif** — documented object, cultural meaning
- **Use** — first association, later variation
- **Resolution** — last appearance, interpretive limits

Steps

1. Introduce the object in context
2. Repeat it at the relevant change
3. Resolve its association at the end

Playback review

Is a symbolic association being presented as historical intent?

Repair

Qualify the interpretation

#### Contrast

Specialists

- [Contrast planner](../.codex/agents/techniques/07/t07_contrast_planner.toml)
- [Contrast worker](../.codex/agents/techniques/07/t07_contrast_worker.toml)
- [Contrast reviewer](../.codex/agents/techniques/07/t07_contrast_reviewer.toml)

Dependencies

- **Pair** — shared premise, differing outcome
- **Fairness** — matching period, comparable conditions
- **Turn** — pivot sentence, read time

Steps

1. Establish the common premise
2. Show the different outcomes
3. Identify the relevant difference

Playback review

Does unequal context distort the comparison?

Repair

Restore the missing shared condition

### Revelation

#### Dramatic reveal

Specialists

- [Dramatic reveal planner](../.codex/agents/techniques/07/t07_dramatic_reveal_planner.toml)
- [Dramatic reveal worker](../.codex/agents/techniques/07/t07_dramatic_reveal_worker.toml)
- [Dramatic reveal reviewer](../.codex/agents/techniques/07/t07_dramatic_reveal_reviewer.toml)

Dependencies

- **Expectation** — prior belief, evidence ceiling
- **Trigger** — decisive fact, spoken cue
- **Aftermath** — reaction interval, consequence

Steps

1. Establish the prior expectation
2. Reveal the verified fact on cue
3. Allow time for the consequence

Playback review

Is the reveal legible before its consequence begins?

Repair

Extend the recognition interval

#### Discovery

Specialists

- [Discovery planner](../.codex/agents/techniques/07/t07_discovery_planner.toml)
- [Discovery worker](../.codex/agents/techniques/07/t07_discovery_worker.toml)
- [Discovery reviewer](../.codex/agents/techniques/07/t07_discovery_reviewer.toml)

Dependencies

- **Search** — research question, method
- **Finding** — primary source, discovery date
- **Implication** — changed understanding, remaining limits

Steps

1. Show how the source was found
2. Expose the decisive detail
3. Update the interpretation within its limits

Playback review

Can the viewer trace the discovery to its source?

Repair

Reinstate the missing source step

#### Plot twist

Specialists

- [Plot twist planner](../.codex/agents/techniques/07/t07_plot_twist_planner.toml)
- [Plot twist worker](../.codex/agents/techniques/07/t07_plot_twist_worker.toml)
- [Plot twist reviewer](../.codex/agents/techniques/07/t07_plot_twist_reviewer.toml)

Dependencies

- **Premise** — earlier explanation, known limitations
- **Contradiction** — new evidence, timing
- **Revision** — revised explanation, earlier clue

Steps

1. Recall the previous explanation
2. Present the contradicting evidence
3. Revisit the earlier clue in context

Playback review

Was essential information unfairly withheld to manufacture the reversal?

Repair

Restore the earlier qualification

### Reflection and Conclusion

#### Silent scene

Specialists

- [Silent scene planner](../.codex/agents/techniques/07/t07_silent_scene_planner.toml)
- [Silent scene worker](../.codex/agents/techniques/07/t07_silent_scene_worker.toml)
- [Silent scene reviewer](../.codex/agents/techniques/07/t07_silent_scene_reviewer.toml)

Dependencies

- **Pause** — last spoken word, next phrase
- **Image** — observable action, reading need
- **Sound** — narration gap, permitted ambience

Steps

1. Check the actual gap in speech
2. Hold the approved action
3. Bring narration back at the marked boundary

Playback review

Does the pause preserve every spoken word and its intended room tone?

Repair

Retarget the pause to a real speech gap

#### Reflective scene

Specialists

- [Reflective scene planner](../.codex/agents/techniques/07/t07_reflective_scene_planner.toml)
- [Reflective scene worker](../.codex/agents/techniques/07/t07_reflective_scene_worker.toml)
- [Reflective scene reviewer](../.codex/agents/techniques/07/t07_reflective_scene_reviewer.toml)

Dependencies

- **Prompt** — preceding event, question
- **Image** — contemplative detail, hold length
- **Return** — next thought, breath point

Steps

1. End the previous action
2. Let the selected detail settle
3. Resume on the next thought

Playback review

Is there enough time to absorb the prior event?

Repair

Lengthen the settled image

#### Emotional resolution

Specialists

- [Emotional resolution planner](../.codex/agents/techniques/07/t07_emotional_resolution_planner.toml)
- [Emotional resolution worker](../.codex/agents/techniques/07/t07_emotional_resolution_worker.toml)
- [Emotional resolution reviewer](../.codex/agents/techniques/07/t07_emotional_resolution_reviewer.toml)

Dependencies

- **Arc** — opening stakes, final outcome
- **Callback** — person or object, evidence of change
- **Release** — final reaction, tail duration

Steps

1. Recall the stakes
2. Show the supported outcome
3. Let the reaction finish before moving on

Playback review

Is the ending emotionally earned without overstating closure?

Repair

Restore the unresolved element

#### Recap

Specialists

- [Recap planner](../.codex/agents/techniques/07/t07_recap_planner.toml)
- [Recap worker](../.codex/agents/techniques/07/t07_recap_worker.toml)
- [Recap reviewer](../.codex/agents/techniques/07/t07_recap_reviewer.toml)

Dependencies

- **Claims** — earlier IDs, verified wording
- **Recall** — recognizable images, sequence
- **Compression** — time budget, remaining question

Steps

1. Match claims to established evidence
2. Reuse their identifying visuals
3. Connect them to the remaining question

Playback review

Does the recap introduce any unverified new information?

Repair

Remove the unsupported addition

#### Closing statement

Specialists

- [Closing statement planner](../.codex/agents/techniques/07/t07_closing_statement_planner.toml)
- [Closing statement worker](../.codex/agents/techniques/07/t07_closing_statement_worker.toml)
- [Closing statement reviewer](../.codex/agents/techniques/07/t07_closing_statement_reviewer.toml)

Dependencies

- **Promise** — opening question, answer scope
- **Support** — last finding, remaining caveat
- **Ending** — last words, terminal image

Steps

1. Return to the original question
2. State the supported answer
3. Hold the final image after the last word

Playback review

Does the closing answer match the opening promise?

Repair

Return overstated wording to Astra

#### Final question

Specialists

- [Final question planner](../.codex/agents/techniques/07/t07_final_question_planner.toml)
- [Final question worker](../.codex/agents/techniques/07/t07_final_question_worker.toml)
- [Final question reviewer](../.codex/agents/techniques/07/t07_final_question_reviewer.toml)

Dependencies

- **Boundary** — answered issue, remaining uncertainty
- **Prompt** — open question, evidence needed
- **Exit** — final punctuation, reflection time

Steps

1. Confirm the resolved issue
2. Raise the specific remaining uncertainty
3. Leave a clean pause before credits

Playback review

Is the question genuinely unresolved without insinuation?

Repair

Narrow the question to documented uncertainty

## 08 — Typography and Text

### Structural Typography

#### Opening titles

Specialists

- [Opening titles planner](../.codex/agents/techniques/08/t08_opening_titles_planner.toml)
- [Opening titles worker](../.codex/agents/techniques/08/t08_opening_titles_worker.toml)
- [Opening titles reviewer](../.codex/agents/techniques/08/t08_opening_titles_reviewer.toml)

Dependencies

- **Title** — approved spelling, line breaks
- **Placement** — visual focal point, safe margins
- **Entrance** — first frame, reading hold

Steps

1. Measure the full title
2. Balance it against the opening image
3. Time the hold before the first cut

Playback review

Is the title readable without covering the opening clue?

Repair

Reflow the title

#### Title sequences

Specialists

- [Title sequences planner](../.codex/agents/techniques/08/t08_title_sequences_planner.toml)
- [Title sequences worker](../.codex/agents/techniques/08/t08_title_sequences_worker.toml)
- [Title sequences reviewer](../.codex/agents/techniques/08/t08_title_sequences_reviewer.toml)

Dependencies

- **Sequence** — ordered title blocks, credit priority
- **Design** — shared type system, motion motif
- **Continuity** — beat map, final lockup

Steps

1. Set the recurring title system
2. Animate each named block
3. Resolve into the final lockup

Playback review

Can viewers read each credit at full speed?

Repair

Retain the affected block longer

#### Chapter cards

Specialists

- [Chapter cards planner](../.codex/agents/techniques/08/t08_chapter_cards_planner.toml)
- [Chapter cards worker](../.codex/agents/techniques/08/t08_chapter_cards_worker.toml)
- [Chapter cards reviewer](../.codex/agents/techniques/08/t08_chapter_cards_reviewer.toml)

Dependencies

- **Chapter** — number, exact heading
- **Hierarchy** — section label, secondary date
- **Boundary** — preceding finish, next opening

Steps

1. Check chapter order
2. Set the numbered heading
3. Hold at the chapter boundary

Playback review

Does the heading match the chapter that follows?

Repair

Correct chapter order and time

#### Transition cards

Specialists

- [Transition cards planner](../.codex/agents/techniques/08/t08_transition_cards_planner.toml)
- [Transition cards worker](../.codex/agents/techniques/08/t08_transition_cards_worker.toml)
- [Transition cards reviewer](../.codex/agents/techniques/08/t08_transition_cards_reviewer.toml)

Dependencies

- **Change** — old state, new state
- **Copy** — bridging phrase, time or place cue
- **Timing** — outgoing gap, incoming reveal

Steps

1. Identify the change
2. Insert the bridging text
3. Clear it before the next evidence appears

Playback review

Is the shift understandable without extra narration?

Repair

Clarify the bridge wording

#### End credits

Specialists

- [End credits planner](../.codex/agents/techniques/08/t08_end_credits_planner.toml)
- [End credits worker](../.codex/agents/techniques/08/t08_end_credits_worker.toml)
- [End credits reviewer](../.codex/agents/techniques/08/t08_end_credits_reviewer.toml)

Dependencies

- **Credits** — contributor names, required source wording
- **Layout** — role columns, line wraps
- **Timing** — reading speed, final tail

Steps

1. Check the credit inventory
2. Compose aligned blocks
3. Play the full credit pass at delivery speed

Playback review

Are all names complete and readable through the final frame?

Repair

Reflow or extend the affected credit

### Animated Typography

#### Kinetic typography

Specialists

- [Kinetic typography planner](../.codex/agents/techniques/08/t08_kinetic_typography_planner.toml)
- [Kinetic typography worker](../.codex/agents/techniques/08/t08_kinetic_typography_worker.toml)
- [Kinetic typography reviewer](../.codex/agents/techniques/08/t08_kinetic_typography_reviewer.toml)

Dependencies

- **Words** — transcript, stress syllables
- **Motion** — word pivots, entry curves
- **Cadence** — word onset, rest frames

Steps

1. Align stressed words to speech
2. Animate the specified emphasis
3. Settle complete phrases for reading

Playback review

Does emphasis land on the spoken word while preserving sentence meaning?

Repair

Retime the stressed word

#### Quotation reveals

Specialists

- [Quotation reveals planner](../.codex/agents/techniques/08/t08_quotation_reveals_planner.toml)
- [Quotation reveals worker](../.codex/agents/techniques/08/t08_quotation_reveals_worker.toml)
- [Quotation reveals reviewer](../.codex/agents/techniques/08/t08_quotation_reveals_reviewer.toml)

Dependencies

- **Copy** — verbatim quote, punctuation
- **Typesetting** — line lengths, attribution hierarchy
- **Reveal** — phrase order, hold duration

Steps

1. Set the complete quotation
2. Expose text in meaningful phrases
3. Hold author and quote together

Playback review

Can viewers read the sentence before attribution disappears?

Repair

Adjust phrase breaks and hold

### Informational Typography

#### Lower thirds

Specialists

- [Lower thirds planner](../.codex/agents/techniques/08/t08_lower_thirds_planner.toml)
- [Lower thirds worker](../.codex/agents/techniques/08/t08_lower_thirds_worker.toml)
- [Lower thirds reviewer](../.codex/agents/techniques/08/t08_lower_thirds_reviewer.toml)

Dependencies

- **Copy** — Verified name, role, relevant date
- **Placement** — Face and subtitle exclusion zones, safe margins
- **Timing** — First appearance, entrance, readable duration, exit

Steps

1. Measure text and identify safe areas
2. Place the name and role
3. Time the entrance and exit against the cut

Playback review

Can viewers read the correct title without losing the subject’s face or captions?

Repair

Collision → change placement and recompose the shot.

#### Location cards

Specialists

- [Location cards planner](../.codex/agents/techniques/08/t08_location_cards_planner.toml)
- [Location cards worker](../.codex/agents/techniques/08/t08_location_cards_worker.toml)
- [Location cards reviewer](../.codex/agents/techniques/08/t08_location_cards_reviewer.toml)

Dependencies

- **Place** — local spelling, region
- **Geography** — map anchor, ambiguous names
- **Timing** — first location view, exit

Steps

1. Verify the place name
2. Place it beside the geographic anchor
3. Clear it after orientation

Playback review

Is the correct locality identifiable among similar names?

Repair

Add the distinguishing region

#### Date cards

Specialists

- [Date cards planner](../.codex/agents/techniques/08/t08_date_cards_planner.toml)
- [Date cards worker](../.codex/agents/techniques/08/t08_date_cards_worker.toml)
- [Date cards reviewer](../.codex/agents/techniques/08/t08_date_cards_reviewer.toml)

Dependencies

- **Date** — calendar convention, precision
- **Wording** — range format, uncertainty marker
- **Placement** — event boundary, screen duration

Steps

1. Normalize the date
2. Typeset only supported precision
3. Align with the dated event

Playback review

Does the card suggest more precision than the source provides?

Repair

Replace the day with the supported range

#### Question cards

Specialists

- [Question cards planner](../.codex/agents/techniques/08/t08_question_cards_planner.toml)
- [Question cards worker](../.codex/agents/techniques/08/t08_question_cards_worker.toml)
- [Question cards reviewer](../.codex/agents/techniques/08/t08_question_cards_reviewer.toml)

Dependencies

- **Question** — approved wording, key phrase
- **Layout** — line break, focus word
- **Timing** — spoken cue, answer boundary

Steps

1. Set the question as one reading unit
2. Reveal on the question beat
3. Clear before the answer

Playback review

Can the whole question be read without revealing the answer early?

Repair

Move the exit frame

#### Key fact cards

Specialists

- [Key fact cards planner](../.codex/agents/techniques/08/t08_key_fact_cards_planner.toml)
- [Key fact cards worker](../.codex/agents/techniques/08/t08_key_fact_cards_worker.toml)
- [Key fact cards reviewer](../.codex/agents/techniques/08/t08_key_fact_cards_reviewer.toml)

Dependencies

- **Fact** — verified number, unit, qualifier
- **Hierarchy** — primary value, source line
- **Duration** — entry cue, comparison hold

Steps

1. Check the original figure
2. Bind unit and qualifier to the value
3. Hold the source alongside it

Playback review

Does the fact retain its unit and qualification at all times?

Repair

Restore the unit beside the number

### Supporting Typography

#### Subtitles

Specialists

- [Subtitles planner](../.codex/agents/techniques/08/t08_subtitles_planner.toml)
- [Subtitles worker](../.codex/agents/techniques/08/t08_subtitles_worker.toml)
- [Subtitles reviewer](../.codex/agents/techniques/08/t08_subtitles_reviewer.toml)

Dependencies

- **Language** — spoken transcript, target translation
- **Segmentation** — phrase boundaries, line length
- **Sync** — entry speech, exit speech

Steps

1. Align the translation with the spoken phrases
2. Break at grammatical boundaries
3. Verify timing against speech

Playback review

Can viewers finish each phrase before the next subtitle?

Repair

Resegment the rushed passage

#### Captions

Specialists

- [Captions planner](../.codex/agents/techniques/08/t08_captions_planner.toml)
- [Captions worker](../.codex/agents/techniques/08/t08_captions_worker.toml)
- [Captions reviewer](../.codex/agents/techniques/08/t08_captions_reviewer.toml)

Dependencies

- **Speech** — speaker changes, exact wording
- **Sound** — meaningful nonverbal events, music cues
- **Access** — reading speed, protected region

Steps

1. Time the spoken transcript
2. Insert relevant sound descriptions
3. Check readability with picture and audio

Playback review

Is essential sound information available with audio muted?

Repair

Restore the missing speaker or sound cue

#### Annotations

Specialists

- [Annotations planner](../.codex/agents/techniques/08/t08_annotations_planner.toml)
- [Annotations worker](../.codex/agents/techniques/08/t08_annotations_worker.toml)
- [Annotations reviewer](../.codex/agents/techniques/08/t08_annotations_reviewer.toml)

Dependencies

- **Referent** — object ID, anchor coordinates
- **Text** — concise wording, line length
- **Connector** — leader angle, collision clearance

Steps

1. Locate the named object
2. Place its note and connector
3. Check tracking at maximum motion

Playback review

Is each note unambiguously attached to its object?

Repair

Reposition the leader line

#### Source citations

Specialists

- [Source citations planner](../.codex/agents/techniques/08/t08_source_citations_planner.toml)
- [Source citations worker](../.codex/agents/techniques/08/t08_source_citations_worker.toml)
- [Source citations reviewer](../.codex/agents/techniques/08/t08_source_citations_reviewer.toml)

Dependencies

- **Reference** — creator, work, publication year
- **Locator** — page or timestamp, record ID
- **Style** — abbreviation rules, minimum type size

Steps

1. Check the original record
2. Format the short citation
3. Keep the locator legible through the claim

Playback review

Can an interested viewer find the cited passage?

Repair

Restore a unique locator

## 09 — Editing and Composition

### Visual Composition

#### Montage

Specialists

- [Montage planner](../.codex/agents/techniques/09/t09_montage_planner.toml)
- [Montage worker](../.codex/agents/techniques/09/t09_montage_worker.toml)
- [Montage reviewer](../.codex/agents/techniques/09/t09_montage_reviewer.toml)

Dependencies

- **Material** — shot IDs, distinct actions
- **Sequence** — order, visual bridges
- **Rhythm** — shot lengths, closing beat

Steps

1. Index the selected shots
2. Arrange the approved progression
3. Trim to the closing beat

Playback review

Does each cut contribute a distinct piece of information?

Repair

Remove the redundant insert

#### Archival collage

Specialists

- [Archival collage planner](../.codex/agents/techniques/09/t09_archival_collage_planner.toml)
- [Archival collage worker](../.codex/agents/techniques/09/t09_archival_collage_worker.toml)
- [Archival collage reviewer](../.codex/agents/techniques/09/t09_archival_collage_reviewer.toml)

Dependencies

- **Records** — source dates, credit keys
- **Placement** — stacking order, crop protection
- **Context** — date labels, overlap limits

Steps

1. Verify each record
2. Layer them without concealing crucial words
3. Keep source identities attached

Playback review

Can the viewer trace every fragment to its original record?

Repair

Uncover the clipped attribution

#### Split screen

Specialists

- [Split screen planner](../.codex/agents/techniques/09/t09_split_screen_planner.toml)
- [Split screen worker](../.codex/agents/techniques/09/t09_split_screen_worker.toml)
- [Split screen reviewer](../.codex/agents/techniques/09/t09_split_screen_reviewer.toml)

Dependencies

- **Sources** — Identity, timing, original proportions
- **Layout** — Panel ratio, reference line, crop limits
- **Sync** — Matched event, offsets, difference labels

Steps

1. Prepare both ranges
2. Align common features
3. Synchronize the panels and captions

Playback review

Does the layout imply simultaneity or equal scale where neither exists?

Repair

False alignment → correct the panel timing or scale.

#### Picture-in-picture

Specialists

- [Picture-in-picture planner](../.codex/agents/techniques/09/t09_picture_in_picture_planner.toml)
- [Picture-in-picture worker](../.codex/agents/techniques/09/t09_picture_in_picture_worker.toml)
- [Picture-in-picture reviewer](../.codex/agents/techniques/09/t09_picture_in_picture_reviewer.toml)

Dependencies

- **Base** — main action, protected region
- **Inset** — source range, aspect ratio
- **Placement** — corner bounds, sync offset

Steps

1. Register the main view
2. Fit the inset outside critical action
3. Align inset timing with the main event

Playback review

Does the inset remain readable without obscuring the main point?

Repair

Move or resize the inset

#### Before-and-after

Specialists

- [Before-and-after planner](../.codex/agents/techniques/09/t09_before_and_after_planner.toml)
- [Before-and-after worker](../.codex/agents/techniques/09/t09_before_and_after_worker.toml)
- [Before-and-after reviewer](../.codex/agents/techniques/09/t09_before_and_after_reviewer.toml)

Dependencies

- **Pair** — original state, changed state
- **Registration** — landmarks, relative scale
- **Switch** — divider path, condition labels

Steps

1. Align the two states
2. Place clear before and after labels
3. Reveal the difference along the divider

Playback review

Does the change remain visible when matching scale and perspective?

Repair

Correct registration at the divider

#### Double exposure

Specialists

- [Double exposure planner](../.codex/agents/techniques/09/t09_double_exposure_planner.toml)
- [Double exposure worker](../.codex/agents/techniques/09/t09_double_exposure_worker.toml)
- [Double exposure reviewer](../.codex/agents/techniques/09/t09_double_exposure_reviewer.toml)

Dependencies

- **Base** — subject outline, luminance range
- **Second image** — motif, alignment
- **Blend** — opacity curve, protected details

Steps

1. Register the silhouette
2. Apply the second exposure within its matte
3. Balance both images during the overlap

Playback review

Can viewers distinguish the two images as a creative composite?

Repair

Reduce secondary exposure

#### Layered composition

Specialists

- [Layered composition planner](../.codex/agents/techniques/09/t09_layered_composition_planner.toml)
- [Layered composition worker](../.codex/agents/techniques/09/t09_layered_composition_worker.toml)
- [Layered composition reviewer](../.codex/agents/techniques/09/t09_layered_composition_reviewer.toml)

Dependencies

- **Stack** — layer IDs, depth order
- **Bounds** — clipping regions, margins
- **Motion** — parent transforms, overlap states

Steps

1. Sort layers by depth
2. Bind transforms to their parents
3. Inspect the busiest overlap

Playback review

Do labels and foreground objects remain unobstructed?

Repair

Correct the occluding layer

#### Visual juxtaposition

Specialists

- [Visual juxtaposition planner](../.codex/agents/techniques/09/t09_visual_juxtaposition_planner.toml)
- [Visual juxtaposition worker](../.codex/agents/techniques/09/t09_visual_juxtaposition_worker.toml)
- [Visual juxtaposition reviewer](../.codex/agents/techniques/09/t09_visual_juxtaposition_reviewer.toml)

Dependencies

- **Pair** — shared theme, documented differences
- **Compare** — scale cues, visual anchors
- **Meaning** — context labels, inference limits

Steps

1. Establish the two contexts
2. Align the intended visual contrast
3. Hold the pair for comparison

Playback review

Does proximity imply an unsupported relationship?

Repair

Restore independent context labels

### Editing Techniques

#### Cross-cutting

Specialists

- [Cross-cutting planner](../.codex/agents/techniques/09/t09_cross_cutting_planner.toml)
- [Cross-cutting worker](../.codex/agents/techniques/09/t09_cross_cutting_worker.toml)
- [Cross-cutting reviewer](../.codex/agents/techniques/09/t09_cross_cutting_reviewer.toml)

Dependencies

- **Threads** — locations, event times
- **Cuts** — alternation order, action phases
- **Orientation** — reentry anchors, time qualifiers

Steps

1. Verify the two timelines
2. Interleave the specified action beats
3. Reestablish each location on return

Playback review

Is any implied simultaneity supported by timestamps?

Repair

Correct the misleading interleave

#### Parallel editing

Specialists

- [Parallel editing planner](../.codex/agents/techniques/09/t09_parallel_editing_planner.toml)
- [Parallel editing worker](../.codex/agents/techniques/09/t09_parallel_editing_worker.toml)
- [Parallel editing reviewer](../.codex/agents/techniques/09/t09_parallel_editing_reviewer.toml)

Dependencies

- **Stories** — thread IDs, shared theme
- **Structure** — corresponding beats, contrast points
- **Clarity** — time labels, return cues

Steps

1. Pair comparable moments
2. Alternate the story threads
3. Resolve their thematic link

Playback review

Is thematic similarity distinct from simultaneous action?

Repair

Restore the time separation

#### Match cut

Specialists

- [Match cut planner](../.codex/agents/techniques/09/t09_match_cut_planner.toml)
- [Match cut worker](../.codex/agents/techniques/09/t09_match_cut_worker.toml)
- [Match cut reviewer](../.codex/agents/techniques/09/t09_match_cut_reviewer.toml)

Dependencies

- **Actions** — outgoing movement, incoming movement
- **Match** — direction, pose phase
- **Cut** — matching frames, available handles

Steps

1. Find corresponding action phases
2. Match direction and speed
3. Cut at the aligned gesture

Playback review

Does the action continue across the change of scene?

Repair

Slip the incoming action by the measured offset

#### Jump cut

Specialists

- [Jump cut planner](../.codex/agents/techniques/09/t09_jump_cut_planner.toml)
- [Jump cut worker](../.codex/agents/techniques/09/t09_jump_cut_worker.toml)
- [Jump cut reviewer](../.codex/agents/techniques/09/t09_jump_cut_reviewer.toml)

Dependencies

- **Take** — source continuity, removed interval
- **Boundary** — pose before, pose after
- **Sound** — speech seam, room tone

Steps

1. Locate redundant time
2. Make the deliberate position jump
3. Repair the speech seam

Playback review

Is the time skip clear without dropping a word?

Repair

Restore speech handles

#### Insert shot

Specialists

- [Insert shot planner](../.codex/agents/techniques/09/t09_insert_shot_planner.toml)
- [Insert shot worker](../.codex/agents/techniques/09/t09_insert_shot_worker.toml)
- [Insert shot reviewer](../.codex/agents/techniques/09/t09_insert_shot_reviewer.toml)

Dependencies

- **Host** — departure frame, return frame
- **Insert** — detail range, orientation
- **Timing** — cue, required read time

Steps

1. Mark the host action
2. Insert the detail on its cue
3. Return at the corresponding action state

Playback review

Does the object return in the expected state?

Repair

Adjust the return frame

#### Cutaway

Specialists

- [Cutaway planner](../.codex/agents/techniques/09/t09_cutaway_planner.toml)
- [Cutaway worker](../.codex/agents/techniques/09/t09_cutaway_worker.toml)
- [Cutaway reviewer](../.codex/agents/techniques/09/t09_cutaway_reviewer.toml)

Dependencies

- **Primary** — continuous audio, covered interval
- **Cutaway** — relevant subject, context limits
- **Return** — eyeline, action match

Steps

1. Preserve the main audio
2. Select the directed contextual view
3. Return on a matching beat

Playback review

Does the cutaway clarify the line without inventing a reaction?

Repair

Replace the unrelated contextual shot

## 10 — Transitions

### Standard Transitions

#### Hard cut

Specialists

- [Hard cut planner](../.codex/agents/techniques/10/t10_hard_cut_planner.toml)
- [Hard cut worker](../.codex/agents/techniques/10/t10_hard_cut_worker.toml)
- [Hard cut reviewer](../.codex/agents/techniques/10/t10_hard_cut_reviewer.toml)

Dependencies

- **Outgoing** — last clean frame, action end
- **Incoming** — first readable frame, action start
- **Boundary** — edit frame, speech continuity

Steps

1. Remove unwanted handles
2. Join adjacent frames
3. Listen across the exact boundary

Playback review

Is the cut free of stray frames and lost syllables?

Repair

Move the cut by the measured frames

#### Fade-in

Specialists

- [Fade-in planner](../.codex/agents/techniques/10/t10_fade_in_planner.toml)
- [Fade-in worker](../.codex/agents/techniques/10/t10_fade_in_worker.toml)
- [Fade-in reviewer](../.codex/agents/techniques/10/t10_fade_in_reviewer.toml)

Dependencies

- **Start** — black level, first visible frame
- **Ramp** — duration, luminance curve
- **End** — full exposure, first legible detail

Steps

1. Establish the initial black
2. Raise picture along the ramp
3. Reach full contrast before reading begins

Playback review

Is essential information visible after the fade?

Repair

Finish the ramp earlier

#### Fade-out

Specialists

- [Fade-out planner](../.codex/agents/techniques/10/t10_fade_out_planner.toml)
- [Fade-out worker](../.codex/agents/techniques/10/t10_fade_out_worker.toml)
- [Fade-out reviewer](../.codex/agents/techniques/10/t10_fade_out_reviewer.toml)

Dependencies

- **Departure** — last readable detail, hold
- **Curve** — fade onset, falloff
- **End** — black frame, tail length

Steps

1. Preserve the final reading interval
2. Lower the picture to black
3. Hold the requested tail

Playback review

Does the closing detail remain readable long enough?

Repair

Delay fade onset

#### Cross-dissolve

Specialists

- [Cross-dissolve planner](../.codex/agents/techniques/10/t10_cross_dissolve_planner.toml)
- [Cross-dissolve worker](../.codex/agents/techniques/10/t10_cross_dissolve_worker.toml)
- [Cross-dissolve reviewer](../.codex/agents/techniques/10/t10_cross_dissolve_reviewer.toml)

Dependencies

- **Overlap** — tail handle, head handle
- **Mix** — opacity curves, midpoint
- **Protection** — faces, titles

Steps

1. Confirm overlapping handles
2. Blend the two images
3. Inspect midpoint ghosting

Playback review

Do doubled subjects or letters obscure the intended passage?

Repair

Shift or shorten the overlap

### Cinematic Transitions

#### Match cut

Specialists

- [Match cut planner](../.codex/agents/techniques/10/t10_match_cut_planner.toml)
- [Match cut worker](../.codex/agents/techniques/10/t10_match_cut_worker.toml)
- [Match cut reviewer](../.codex/agents/techniques/10/t10_match_cut_reviewer.toml)

Dependencies

- **Landmark** — outgoing shape, incoming contour
- **Transform** — scale, rotation, position
- **Join** — match frame, settle duration

Steps

1. Register the shared contour
2. Align size and screen position
3. Cut on the graphic match

Playback review

Does the viewer’s eye stay on the aligned shape?

Repair

Reposition the incoming landmark

#### Dip to black

Specialists

- [Dip to black planner](../.codex/agents/techniques/10/t10_dip_to_black_planner.toml)
- [Dip to black worker](../.codex/agents/techniques/10/t10_dip_to_black_worker.toml)
- [Dip to black reviewer](../.codex/agents/techniques/10/t10_dip_to_black_reviewer.toml)

Dependencies

- **Exit** — outgoing ramp, last image
- **Black** — minimum level, dwell frames
- **Entry** — incoming ramp, first clue

Steps

1. Fade the first image down
2. Hold the separation
3. Bring up the new scene

Playback review

Is the pause deliberate without looking like a dropout?

Repair

Correct the black dwell

#### Whip pan

Specialists

- [Whip pan planner](../.codex/agents/techniques/10/t10_whip_pan_planner.toml)
- [Whip pan worker](../.codex/agents/techniques/10/t10_whip_pan_worker.toml)
- [Whip pan reviewer](../.codex/agents/techniques/10/t10_whip_pan_reviewer.toml)

Dependencies

- **Motion** — exit direction, incoming velocity
- **Blur** — maximum smear, clear frames
- **Cut** — motion peak, settle point

Steps

1. Match the direction of travel
2. Join at peak motion
3. Settle on a readable incoming subject

Playback review

Is there a directional reversal or uncomfortable flash?

Repair

Align velocity peaks

### Graphic Transitions

#### Wipe

Specialists

- [Wipe planner](../.codex/agents/techniques/10/t10_wipe_planner.toml)
- [Wipe worker](../.codex/agents/techniques/10/t10_wipe_worker.toml)
- [Wipe reviewer](../.codex/agents/techniques/10/t10_wipe_reviewer.toml)

Dependencies

- **Boundary** — edge shape, feather width
- **Travel** — origin, direction, progress keys
- **Reveal** — protected region, end frame

Steps

1. Place the wipe edge
2. Move it along the prescribed path
3. Clear the last edge completely

Playback review

Is any outgoing sliver visible after the wipe?

Repair

Extend the edge past the frame

#### Masking

Specialists

- [Masking planner](../.codex/agents/techniques/10/t10_masking_planner.toml)
- [Masking worker](../.codex/agents/techniques/10/t10_masking_worker.toml)
- [Masking reviewer](../.codex/agents/techniques/10/t10_masking_reviewer.toml)

Dependencies

- **Occluder** — tracked contour, reference frames
- **Matte** — edge expansion, softness
- **Transfer** — full coverage frame, incoming offset

Steps

1. Track the foreground occluder
2. Swap views under its coverage
3. Refine the moving matte

Playback review

Is the join hidden without holes or halos?

Repair

Repair the mask on leaking frames

#### Shape transition

Specialists

- [Shape transition planner](../.codex/agents/techniques/10/t10_shape_transition_planner.toml)
- [Shape transition worker](../.codex/agents/techniques/10/t10_shape_transition_worker.toml)
- [Shape transition reviewer](../.codex/agents/techniques/10/t10_shape_transition_reviewer.toml)

Dependencies

- **Shape** — source outline, target outline
- **Travel** — pivot, scale ramp
- **Handoff** — coverage time, reveal order

Steps

1. Anchor the graphic shape
2. Expand to cover the cut
3. Resolve into the destination motif

Playback review

Does the shape remain recognizable through the handoff?

Repair

Correct the coverage keyframe

### Spatial Transitions

#### Zoom transition

Specialists

- [Zoom transition planner](../.codex/agents/techniques/10/t10_zoom_transition_planner.toml)
- [Zoom transition worker](../.codex/agents/techniques/10/t10_zoom_transition_worker.toml)
- [Zoom transition reviewer](../.codex/agents/techniques/10/t10_zoom_transition_reviewer.toml)

Dependencies

- **Anchor** — source point, destination point
- **Scale** — exit ratio, entry ratio
- **Speed** — acceleration, settle frames

Steps

1. Align the focal points
2. Match scale velocity at the cut
3. Ease out to the new view

Playback review

Does the zoom preserve a stable point of attention?

Repair

Align the focal centers

#### Seamless movement

Specialists

- [Seamless movement planner](../.codex/agents/techniques/10/t10_seamless_movement_planner.toml)
- [Seamless movement worker](../.codex/agents/techniques/10/t10_seamless_movement_worker.toml)
- [Seamless movement reviewer](../.codex/agents/techniques/10/t10_seamless_movement_reviewer.toml)

Dependencies

- **Path** — outgoing vector, incoming vector
- **Alignment** — horizon, parallax reference
- **Speed** — velocity match, cut location

Steps

1. Track both trajectories
2. Align their spatial anchors
3. Join at consistent velocity

Playback review

Is there a visible position or speed discontinuity?

Repair

Correct the incoming movement curve

### Creative Transitions

#### Morphing

Specialists

- [Morphing planner](../.codex/agents/techniques/10/t10_morphing_planner.toml)
- [Morphing worker](../.codex/agents/techniques/10/t10_morphing_worker.toml)
- [Morphing reviewer](../.codex/agents/techniques/10/t10_morphing_reviewer.toml)

Dependencies

- **Pair** — outgoing image, incoming image
- **Warp** — matched anchors, protected faces
- **Blend** — warp midpoint, dissolve curve

Steps

1. Register corresponding details
2. Interpolate the transition mesh
3. Blend while preserving protected features

Playback review

Does the transition avoid misleading intermediate imagery?

Repair

Shorten the warp interval

#### Film burn

Specialists

- [Film burn planner](../.codex/agents/techniques/10/t10_film_burn_planner.toml)
- [Film burn worker](../.codex/agents/techniques/10/t10_film_burn_worker.toml)
- [Film burn reviewer](../.codex/agents/techniques/10/t10_film_burn_reviewer.toml)

Dependencies

- **Texture** — approved burn plate, edge direction
- **Blend** — exposure limit, color rolloff
- **Timing** — peak frame, clear frame

Steps

1. Place the burn texture
2. Cap the luminance peak
3. Clear it before the next detail

Playback review

Is the bright transition comfortable with no lost text?

Repair

Reduce the peak exposure

#### Glitch

Specialists

- [Glitch planner](../.codex/agents/techniques/10/t10_glitch_planner.toml)
- [Glitch worker](../.codex/agents/techniques/10/t10_glitch_worker.toml)
- [Glitch reviewer](../.codex/agents/techniques/10/t10_glitch_reviewer.toml)

Dependencies

- **Signal** — approved distortion, affected channels
- **Bounds** — displacement limit, protected content
- **Burst** — frame pattern, recovery time

Steps

1. Isolate permitted regions
2. Apply the short distortion
3. Restore a clean incoming frame

Playback review

Could the effect look like actual corruption of evidence?

Repair

Exclude the source record from distortion

#### Light leak

Specialists

- [Light leak planner](../.codex/agents/techniques/10/t10_light_leak_planner.toml)
- [Light leak worker](../.codex/agents/techniques/10/t10_light_leak_worker.toml)
- [Light leak reviewer](../.codex/agents/techniques/10/t10_light_leak_reviewer.toml)

Dependencies

- **Source** — light plate, entry edge
- **Blend** — tint, opacity range
- **Timing** — rise, decay

Steps

1. Match the light direction
2. Blend across the join
3. Fade back to neutral exposure

Playback review

Does the leak avoid obscuring the subject or changing apparent evidence?

Repair

Reduce the overlay on protected areas

### Audio-Driven Transitions

#### J-cut

Specialists

- [J-cut planner](../.codex/agents/techniques/10/t10_j_cut_planner.toml)
- [J-cut worker](../.codex/agents/techniques/10/t10_j_cut_worker.toml)
- [J-cut reviewer](../.codex/agents/techniques/10/t10_j_cut_reviewer.toml)

Dependencies

- **Audio** — incoming source, prelap length
- **Picture** — outgoing tail, incoming cut
- **Speech** — word onset, overlap limits

Steps

1. Locate the incoming sound onset
2. Lead it under the outgoing image
3. Resolve to its visible source

Playback review

Is the incoming voice attributable before the picture changes?

Repair

Shorten the prelap

#### L-cut

Specialists

- [L-cut planner](../.codex/agents/techniques/10/t10_l_cut_planner.toml)
- [L-cut worker](../.codex/agents/techniques/10/t10_l_cut_worker.toml)
- [L-cut reviewer](../.codex/agents/techniques/10/t10_l_cut_reviewer.toml)

Dependencies

- **Audio** — outgoing phrase, tail length
- **Picture** — new image, cut point
- **Clarity** — next speech, tail fade

Steps

1. Preserve the complete outgoing phrase
2. Change picture under its tail
3. Clear the tail before competing speech

Playback review

Does the previous voice remain identifiable over the next view?

Repair

Adjust the outgoing tail

#### Sound bridge

Specialists

- [Sound bridge planner](../.codex/agents/techniques/10/t10_sound_bridge_planner.toml)
- [Sound bridge worker](../.codex/agents/techniques/10/t10_sound_bridge_worker.toml)
- [Sound bridge reviewer](../.codex/agents/techniques/10/t10_sound_bridge_reviewer.toml)

Dependencies

- **Source** — shared motif, origin scene
- **Span** — entry frame, exit frame
- **Blend** — perspective shift, level envelope

Steps

1. Establish the shared sound
2. Carry it across the picture cut
3. Resolve to the new acoustic space

Playback review

Does the bridge connect scenes without suggesting false continuity?

Repair

Change the bridge perspective

## 11 — Visual Styling

### Realistic Styles

#### Photorealistic

Specialists

- [Photorealistic planner](../.codex/agents/techniques/11/t11_photorealistic_planner.toml)
- [Photorealistic worker](../.codex/agents/techniques/11/t11_photorealistic_worker.toml)
- [Photorealistic reviewer](../.codex/agents/techniques/11/t11_photorealistic_reviewer.toml)

Dependencies

- **Reference** — surface examples, physical scale
- **Shading** — light response, contact detail
- **Integrity** — synthetic disclosure, authenticity limits

Steps

1. Match the material references
2. Balance contact and reflection
3. Check the reconstruction label

Playback review

Are scale and lighting credible while synthetic status remains clear?

Repair

Correct the inconsistent surface

#### Dark cinematic

Specialists

- [Dark cinematic planner](../.codex/agents/techniques/11/t11_dark_cinematic_planner.toml)
- [Dark cinematic worker](../.codex/agents/techniques/11/t11_dark_cinematic_worker.toml)
- [Dark cinematic reviewer](../.codex/agents/techniques/11/t11_dark_cinematic_reviewer.toml)

Dependencies

- **Tones** — black floor, midpoint
- **Subject** — edge separation, facial detail
- **Delivery** — shadow visibility, highlight cap

Steps

1. Set the dark tonal range
2. Separate the subject from shadow
3. Check detail at low brightness

Playback review

Is essential shadow detail still visible on a dim display?

Repair

Raise the protected midtones

#### 3D cinematic

Specialists

- [3D cinematic planner](../.codex/agents/techniques/11/t11_3d_cinematic_planner.toml)
- [3D cinematic worker](../.codex/agents/techniques/11/t11_3d_cinematic_worker.toml)
- [3D cinematic reviewer](../.codex/agents/techniques/11/t11_3d_cinematic_reviewer.toml)

Dependencies

- **Set** — material contrast, object scale
- **Optics** — lens intent, depth separation
- **Lighting** — motivated key, rim direction

Steps

1. Match shading to the set
2. Separate planes with directed light
3. Inspect the move at delivery exposure

Playback review

Do moving surfaces retain readable depth without clipped highlights?

Repair

Rebalance the key and rim

#### High-contrast documentary

Specialists

- [High-contrast documentary planner](../.codex/agents/techniques/11/t11_high_contrast_documentary_planner.toml)
- [High-contrast documentary worker](../.codex/agents/techniques/11/t11_high_contrast_documentary_worker.toml)
- [High-contrast documentary reviewer](../.codex/agents/techniques/11/t11_high_contrast_documentary_reviewer.toml)

Dependencies

- **Reference** — neutral target, black reference
- **Curve** — toe, highlight shoulder
- **Protection** — skin tones, printed detail

Steps

1. Normalize the reference
2. Apply the contrast curve
3. Inspect highlight and shadow information

Playback review

Does the contrast preserve fine evidence and faces?

Repair

Soften the clipping portion of the curve

### Historical Styles

#### Vintage archival

Specialists

- [Vintage archival planner](../.codex/agents/techniques/11/t11_vintage_archival_planner.toml)
- [Vintage archival worker](../.codex/agents/techniques/11/t11_vintage_archival_worker.toml)
- [Vintage archival reviewer](../.codex/agents/techniques/11/t11_vintage_archival_reviewer.toml)

Dependencies

- **Host** — Actual archive or labeled recreation, source format
- **Reference** — Period process, tonal range, grain scale
- **Protection** — Readable type, faces, original image boundaries

Steps

1. Match the approved period reference
2. Apply the treatment to eligible layers
3. Compare the processed shot to the source

Playback review

Does the treatment preserve legibility and the status of the material?

Repair

Misleading wear → remove the artificial damage.

#### Black and white

Specialists

- [Black and white planner](../.codex/agents/techniques/11/t11_black_and_white_planner.toml)
- [Black and white worker](../.codex/agents/techniques/11/t11_black_and_white_worker.toml)
- [Black and white reviewer](../.codex/agents/techniques/11/t11_black_and_white_reviewer.toml)

Dependencies

- **Conversion** — channel weights, neutral reference
- **Separation** — subject luminance, background luminance
- **Detail** — shadow texture, white point

Steps

1. Mix the color channels
2. Separate similar tones
3. Check information formerly conveyed by color

Playback review

Can viewers still distinguish all meaningful categories?

Repair

Add a noncolor cue or adjust channel weights

#### Sepia

Specialists

- [Sepia planner](../.codex/agents/techniques/11/t11_sepia_planner.toml)
- [Sepia worker](../.codex/agents/techniques/11/t11_sepia_worker.toml)
- [Sepia reviewer](../.codex/agents/techniques/11/t11_sepia_reviewer.toml)

Dependencies

- **Reference** — print sample, period context
- **Tint** — shadow hue, highlight strength
- **Limits** — neutral text, source disclosure

Steps

1. Match the print reference
2. Apply the directed tint curve
3. Protect neutral captions

Playback review

Does the tint imply an unsupported historical origin?

Repair

Reduce tint and restore the source label

#### Retro film

Specialists

- [Retro film planner](../.codex/agents/techniques/11/t11_retro_film_planner.toml)
- [Retro film worker](../.codex/agents/techniques/11/t11_retro_film_worker.toml)
- [Retro film reviewer](../.codex/agents/techniques/11/t11_retro_film_reviewer.toml)

Dependencies

- **Stock** — film reference, grain scale
- **Motion** — gate movement, flicker limits
- **Protection** — source labels, readable regions

Steps

1. Match the film reference
2. Apply controlled grain and movement
3. Inspect stability around type

Playback review

Does the treatment preserve evidence and avoid distracting flicker?

Repair

Remove the unstable film layer

#### Historical painting

Specialists

- [Historical painting planner](../.codex/agents/techniques/11/t11_historical_painting_planner.toml)
- [Historical painting worker](../.codex/agents/techniques/11/t11_historical_painting_worker.toml)
- [Historical painting reviewer](../.codex/agents/techniques/11/t11_historical_painting_reviewer.toml)

Dependencies

- **Medium** — period reference, paint texture
- **Composition** — approved subject, documented costume
- **Interpretation** — palette constraints, illustration label

Steps

1. Prepare the directed painting prompt
2. Edit the plate against period references
3. Place the interpretation label

Playback review

Is the image recognizable as a modern interpretation?

Repair

Edit anachronistic details on the reference

### Illustrative Styles

#### Minimalist illustration

Specialists

- [Minimalist illustration planner](../.codex/agents/techniques/11/t11_minimalist_illustration_planner.toml)
- [Minimalist illustration worker](../.codex/agents/techniques/11/t11_minimalist_illustration_worker.toml)
- [Minimalist illustration reviewer](../.codex/agents/techniques/11/t11_minimalist_illustration_reviewer.toml)

Dependencies

- **Subject** — essential silhouette, visual reference
- **Style** — palette count, line weight
- **Placement** — negative space, minimum scale

Steps

1. Request the simplified subject plate
2. Check silhouette at delivery scale
3. Place it against the specified field

Playback review

Can viewers identify the subject at a glance?

Repair

Edit the silhouette for clearer recognition

#### Realistic illustration

Specialists

- [Realistic illustration planner](../.codex/agents/techniques/11/t11_realistic_illustration_planner.toml)
- [Realistic illustration worker](../.codex/agents/techniques/11/t11_realistic_illustration_worker.toml)
- [Realistic illustration reviewer](../.codex/agents/techniques/11/t11_realistic_illustration_reviewer.toml)

Dependencies

- **Subject** — anatomy reference, proportions
- **Surface** — material cues, light source
- **Integration** — edge quality, disclosure

Steps

1. Direct the reference-based illustration
2. Check proportion and lighting
3. Composite at the approved scale

Playback review

Do proportions and cast light agree with surrounding imagery?

Repair

Edit the mismatched region

#### Watercolor

Specialists

- [Watercolor planner](../.codex/agents/techniques/11/t11_watercolor_planner.toml)
- [Watercolor worker](../.codex/agents/techniques/11/t11_watercolor_worker.toml)
- [Watercolor reviewer](../.codex/agents/techniques/11/t11_watercolor_reviewer.toml)

Dependencies

- **Plate** — paper reference, pigment palette
- **Texture** — bleed limits, wash density
- **Layering** — edge transparency, protected labels

Steps

1. Generate or edit the wash plate
2. Preserve transparent pigment edges
3. Place crisp labels above the wash

Playback review

Do translucent edges survive compositing without muddying text?

Repair

Edit pigment density

#### Paper cutout

Specialists

- [Paper cutout planner](../.codex/agents/techniques/11/t11_paper_cutout_planner.toml)
- [Paper cutout worker](../.codex/agents/techniques/11/t11_paper_cutout_worker.toml)
- [Paper cutout reviewer](../.codex/agents/techniques/11/t11_paper_cutout_reviewer.toml)

Dependencies

- **Stock** — paper texture, edge character
- **Pieces** — master reference, cut boundaries
- **Depth** — layer offsets, contact shadows

Steps

1. Create the complete paper subject
2. Extract pieces through reference edits
3. Stack and move the registered cutouts

Playback review

Do overlapping pieces maintain consistent paper scale and contact?

Repair

Re-edit the misregistered piece

#### Sketch

Specialists

- [Sketch planner](../.codex/agents/techniques/11/t11_sketch_planner.toml)
- [Sketch worker](../.codex/agents/techniques/11/t11_sketch_worker.toml)
- [Sketch reviewer](../.codex/agents/techniques/11/t11_sketch_reviewer.toml)

Dependencies

- **Drawing** — reference contour, stroke character
- **Tone** — hatching density, blank regions
- **Motion** — line stability, registration

Steps

1. Prepare the approved sketch plate
2. Separate contour and tone as directed
3. Check strokes during movement

Playback review

Do fine strokes remain stable at screen resolution?

Repair

Edit the dense hatching

### Technical Styles

#### Blueprint

Specialists

- [Blueprint planner](../.codex/agents/techniques/11/t11_blueprint_planner.toml)
- [Blueprint worker](../.codex/agents/techniques/11/t11_blueprint_worker.toml)
- [Blueprint reviewer](../.codex/agents/techniques/11/t11_blueprint_reviewer.toml)

Dependencies

- **Drawing** — verified geometry, scale datum
- **Grid** — spacing, axis reference
- **Ink** — line weights, dimension contrast

Steps

1. Align verified outlines to the grid
2. Apply the line hierarchy
3. Place measured labels above construction lines

Playback review

Are dimensions distinct from decorative grid marks?

Repair

Reduce construction line weight

#### Low-poly 3D

Specialists

- [Low-poly 3D planner](../.codex/agents/techniques/11/t11_low_poly_3d_planner.toml)
- [Low-poly 3D worker](../.codex/agents/techniques/11/t11_low_poly_3d_worker.toml)
- [Low-poly 3D reviewer](../.codex/agents/techniques/11/t11_low_poly_3d_reviewer.toml)

Dependencies

- **Mesh** — facet budget, silhouette tolerance
- **Material** — face colors, shading convention
- **Motion** — edge stability, lighting continuity

Steps

1. Simplify nonessential surfaces
2. Apply the specified face shading
3. Check silhouette across the move

Playback review

Are important contours intact without distracting facet flicker?

Repair

Restore geometry on the affected contour

## 12 — Audio and Sound Design

### Narration

#### Voice-over

Specialists

- [Voice-over planner](../.codex/agents/techniques/12/t12_voice_over_planner.toml)
- [Voice-over worker](../.codex/agents/techniques/12/t12_voice_over_worker.toml)
- [Voice-over reviewer](../.codex/agents/techniques/12/t12_voice_over_reviewer.toml)

Dependencies

- **Script** — section ID, spoken phrase
- **Delivery** — pronunciation, emphasis, breath
- **Alignment** — take boundaries, visual cue

Steps

1. Match the approved take to the line
2. Align the visual reveal to delivery
3. Listen for omitted words and clipped breaths

Playback review

Is the line complete and synchronized with its visual evidence?

Repair

Return direction changes to the writer

#### Dialogue

Specialists

- [Dialogue planner](../.codex/agents/techniques/12/t12_dialogue_planner.toml)
- [Dialogue worker](../.codex/agents/techniques/12/t12_dialogue_worker.toml)
- [Dialogue reviewer](../.codex/agents/techniques/12/t12_dialogue_reviewer.toml)

Dependencies

- **Exchange** — speakers, original take
- **Turns** — interruptions, meaningful pauses
- **Mix** — relative speech levels, room continuity

Steps

1. Verify the full exchange
2. Align the original turns
3. Balance the voices without changing their timing

Playback review

Are speakers identifiable and interruptions preserved?

Repair

Restore the original turn boundary

#### Interview audio

Specialists

- [Interview audio planner](../.codex/agents/techniques/12/t12_interview_audio_planner.toml)
- [Interview audio worker](../.codex/agents/techniques/12/t12_interview_audio_worker.toml)
- [Interview audio reviewer](../.codex/agents/techniques/12/t12_interview_audio_reviewer.toml)

Dependencies

- **Recording** — session, channel, speaker
- **Excerpt** — question, answer timestamps, qualifier
- **Sync** — lip landmark, room tone

Steps

1. Select the verified microphone track
2. Match it to the answer frames
3. Preserve pauses and room continuity

Playback review

Do the original words match the lips and captions?

Repair

Correct the dialogue offset

### Music

#### Cinematic score

Specialists

- [Cinematic score planner](../.codex/agents/techniques/12/t12_cinematic_score_planner.toml)
- [Cinematic score worker](../.codex/agents/techniques/12/t12_cinematic_score_worker.toml)
- [Cinematic score reviewer](../.codex/agents/techniques/12/t12_cinematic_score_reviewer.toml)

Dependencies

- **Arc** — dramatic turn, emotional restraint
- **Search** — OpenGameArt texture, instrument limits
- **Spotting** — musical downbeat, dialogue gaps, release

Steps

1. Audition understated score passages
2. Align the approved change to the story turn
3. Check dynamics under narration

Playback review

Does the cue support scale without manufacturing drama?

Repair

Move the swell away from the factual line

#### Emotional music

Specialists

- [Emotional music planner](../.codex/agents/techniques/12/t12_emotional_music_planner.toml)
- [Emotional music worker](../.codex/agents/techniques/12/t12_emotional_music_worker.toml)
- [Emotional music reviewer](../.codex/agents/techniques/12/t12_emotional_music_reviewer.toml)

Dependencies

- **Intent** — documented feeling, emotional limits
- **Palette** — OpenGameArt motif, timbre exclusions
- **Timing** — entry after evidence, resolution tail

Steps

1. Compare cues under the actual words
2. Bring in the selected motif after the beat
3. Release it before the next claim

Playback review

Does the music tell viewers how to judge ambiguous testimony?

Repair

Reduce or remove the early emotional cue

#### Ambient music

Specialists

- [Ambient music planner](../.codex/agents/techniques/12/t12_ambient_music_planner.toml)
- [Ambient music worker](../.codex/agents/techniques/12/t12_ambient_music_worker.toml)
- [Ambient music reviewer](../.codex/agents/techniques/12/t12_ambient_music_reviewer.toml)

Dependencies

- **Context** — Narrated picture, emotional turn, speech density
- **Candidates** — OpenGameArt works, audition windows, source offsets
- **Mix** — Cue boundaries, fades, trim, speech clearance

Steps

1. Terra prepares in-context auditions
2. Astra selects the exact excerpt and mix plan
3. Terra renders the scored picture

Playback review

On playback, does the score support the turn while every word stays clear?

Repair

Masked phrase → adjust the approved cue and replay the score before SFX.

#### Suspense music

Specialists

- [Suspense music planner](../.codex/agents/techniques/12/t12_suspense_music_planner.toml)
- [Suspense music worker](../.codex/agents/techniques/12/t12_suspense_music_worker.toml)
- [Suspense music reviewer](../.codex/agents/techniques/12/t12_suspense_music_reviewer.toml)

Dependencies

- **Tension** — open question, release event
- **Pulse** — OpenGameArt material, tempo range
- **Envelope** — build length, peak, exit

Steps

1. Test a restrained pulse under speech
2. Align the build to real uncertainty
3. Release at the verified answer

Playback review

Does the cue suggest danger or guilt beyond the facts?

Repair

Replace the threatening texture

### Environmental Audio

#### Wind

Specialists

- [Wind planner](../.codex/agents/techniques/12/t12_wind_planner.toml)
- [Wind worker](../.codex/agents/techniques/12/t12_wind_worker.toml)
- [Wind reviewer](../.codex/agents/techniques/12/t12_wind_reviewer.toml)

Dependencies

- **Location** — exposure, terrain
- **Texture** — OpenGameArt gust type, wind direction
- **Mix** — gust envelope, low frequency limits

Steps

1. Match wind to visible movement
2. Shape gusts around speech
3. Transition at shelter changes

Playback review

Does gust intensity match the visible environment?

Repair

Reduce the unsupported gust

#### Rain

Specialists

- [Rain planner](../.codex/agents/techniques/12/t12_rain_planner.toml)
- [Rain worker](../.codex/agents/techniques/12/t12_rain_worker.toml)
- [Rain reviewer](../.codex/agents/techniques/12/t12_rain_reviewer.toml)

Dependencies

- **Weather** — visible intensity, surface type
- **Layers** — OpenGameArt rainfall, near droplets
- **Perspective** — interior filtering, exterior level

Steps

1. Choose the directed surface sound
2. Align density with visible rain
3. Change perspective across the shelter boundary

Playback review

Does rain remain consistent with the surface and viewpoint?

Repair

Replace the mismatched surface recording

#### Crowds

Specialists

- [Crowds planner](../.codex/agents/techniques/12/t12_crowds_planner.toml)
- [Crowds worker](../.codex/agents/techniques/12/t12_crowds_worker.toml)
- [Crowds reviewer](../.codex/agents/techniques/12/t12_crowds_reviewer.toml)

Dependencies

- **Setting** — group size, venue
- **Texture** — OpenGameArt murmur, language limits
- **Dynamics** — reaction evidence, peak limit

Steps

1. Match the ambient crowd size
2. Exclude unrelated intelligible speech
3. Keep reactions tied to documented events

Playback review

Does the bed invent public approval or hostility?

Repair

Remove unsupported reactions

#### Nature

Specialists

- [Nature planner](../.codex/agents/techniques/12/t12_nature_planner.toml)
- [Nature worker](../.codex/agents/techniques/12/t12_nature_worker.toml)
- [Nature reviewer](../.codex/agents/techniques/12/t12_nature_reviewer.toml)

Dependencies

- **Habitat** — region, season, time of day
- **Calls** — species range, OpenGameArt source
- **Space** — distance, recurrence limits

Steps

1. Match the habitat to the recorded location
2. Place plausible calls at directed intervals
3. Listen across adjacent outdoor shots

Playback review

Are audible species plausible for the time and location?

Repair

Replace the inconsistent call

#### Room ambience

Specialists

- [Room ambience planner](../.codex/agents/techniques/12/t12_room_ambience_planner.toml)
- [Room ambience worker](../.codex/agents/techniques/12/t12_room_ambience_worker.toml)
- [Room ambience reviewer](../.codex/agents/techniques/12/t12_room_ambience_reviewer.toml)

Dependencies

- **Room** — dimensions, surface character
- **Bed** — OpenGameArt room tone, noise floor
- **Joins** — loop region, dialogue transitions

Steps

1. Match the room character
2. Build an unobtrusive loop
3. Bridge speech edits at a consistent floor

Playback review

Can the room change be heard only where location changes?

Repair

Repair the tone seam

### Foley

#### Footsteps

Specialists

- [Footsteps planner](../.codex/agents/techniques/12/t12_footsteps_planner.toml)
- [Footsteps worker](../.codex/agents/techniques/12/t12_footsteps_worker.toml)
- [Footsteps reviewer](../.codex/agents/techniques/12/t12_footsteps_reviewer.toml)

Dependencies

- **Contact** — Visible footfall frames, surface, weight
- **Perspective** — Distance, space, cut position
- **Mix** — OpenGameArt excerpt, attack, gain, tail, speech and music gaps

Steps

1. Terra prepares scored auditions
2. Astra selects the contact sound and exact placement
3. Terra aligns the attacks and renders the full mix

Playback review

Do footfalls match the visible contacts without doubling the music or masking speech?

Repair

Early attack → retime that effect and replay the combined movie.

#### Doors

Specialists

- [Doors planner](../.codex/agents/techniques/12/t12_doors_planner.toml)
- [Doors worker](../.codex/agents/techniques/12/t12_doors_worker.toml)
- [Doors reviewer](../.codex/agents/techniques/12/t12_doors_reviewer.toml)

Dependencies

- **Object** — door material, latch type
- **Action** — handle frame, swing, contact frame
- **Tail** — room decay, distance

Steps

1. Align latch release
2. Follow the swing
3. Place impact and decay at closure

Playback review

Does the latch precede motion and impact match closure?

Repair

Retime the contact transient

#### Paper

Specialists

- [Paper planner](../.codex/agents/techniques/12/t12_paper_planner.toml)
- [Paper worker](../.codex/agents/techniques/12/t12_paper_worker.toml)
- [Paper reviewer](../.codex/agents/techniques/12/t12_paper_reviewer.toml)

Dependencies

- **Material** — paper stiffness, sheet count
- **Gesture** — grip frame, slide or fold duration
- **Balance** — high-frequency limit, speech overlap

Steps

1. Match paper texture
2. Align the rustle to hand movement
3. Trim the tail before the next word

Playback review

Can the viewer hear the movement without losing consonants?

Repair

Shorten the rustle tail

#### Object manipulation

Specialists

- [Object manipulation planner](../.codex/agents/techniques/12/t12_object_manipulation_planner.toml)
- [Object manipulation worker](../.codex/agents/techniques/12/t12_object_manipulation_worker.toml)
- [Object manipulation reviewer](../.codex/agents/techniques/12/t12_object_manipulation_reviewer.toml)

Dependencies

- **Contact** — object material, support material
- **Action** — pickup, handling, release
- **Perspective** — proximity, resonance

Steps

1. Map material pair to the directed sound
2. Align handling with grip changes
3. Settle on the visible surface contact

Playback review

Does the sound convey the intended weight and material?

Repair

Replace the contact layer

### Sound Effects

#### Whooshes

Specialists

- [Whooshes planner](../.codex/agents/techniques/12/t12_whooshes_planner.toml)
- [Whooshes worker](../.codex/agents/techniques/12/t12_whooshes_worker.toml)
- [Whooshes reviewer](../.codex/agents/techniques/12/t12_whooshes_reviewer.toml)

Dependencies

- **Motion** — travel direction, speed peak
- **Sample** — OpenGameArt air texture, duration
- **Placement** — peak frame, tail clearance

Steps

1. Locate fastest motion
2. Align the selected air sweep
3. Fade before the next spoken attack

Playback review

Is the accent motivated by an actual move?

Repair

Remove the redundant sweep

#### Impacts

Specialists

- [Impacts planner](../.codex/agents/techniques/12/t12_impacts_planner.toml)
- [Impacts worker](../.codex/agents/techniques/12/t12_impacts_worker.toml)
- [Impacts reviewer](../.codex/agents/techniques/12/t12_impacts_reviewer.toml)

Dependencies

- **Collision** — contact frame, mass cues
- **Transient** — attack length, material response
- **Decay** — environment tail, score conflicts

Steps

1. Sync the transient to contact
2. Match body weight to the action
3. Check the decay against musical attacks

Playback review

Is the impact believable without a doubled beat?

Repair

Shift or attenuate the attack

#### Risers

Specialists

- [Risers planner](../.codex/agents/techniques/12/t12_risers_planner.toml)
- [Risers worker](../.codex/agents/techniques/12/t12_risers_worker.toml)
- [Risers reviewer](../.codex/agents/techniques/12/t12_risers_reviewer.toml)

Dependencies

- **Event** — setup time, reveal frame
- **Sweep** — pitch contour, source length
- **Release** — peak level, cutoff time

Steps

1. Measure the available lead-in
2. Align the rise to the reveal
3. Stop before the spoken payoff

Playback review

Does the rise reveal the answer prematurely?

Repair

Delay the ramp onset

#### Drones

Specialists

- [Drones planner](../.codex/agents/techniques/12/t12_drones_planner.toml)
- [Drones worker](../.codex/agents/techniques/12/t12_drones_worker.toml)
- [Drones reviewer](../.codex/agents/techniques/12/t12_drones_reviewer.toml)

Dependencies

- **Undertone** — tonal center, OpenGameArt source
- **Interaction** — score harmony, speech band
- **Envelope** — entry floor, exit point

Steps

1. Compare the drone against the score
2. Place the approved tone in the gap
3. Check sustained masking and release

Playback review

Does the tone remain unobtrusive beneath quiet words?

Repair

Move or remove the conflicting frequency layer

### Historical Audio

#### Archival recordings

Specialists

- [Archival recordings planner](../.codex/agents/techniques/12/t12_archival_recordings_planner.toml)
- [Archival recordings worker](../.codex/agents/techniques/12/t12_archival_recordings_worker.toml)
- [Archival recordings reviewer](../.codex/agents/techniques/12/t12_archival_recordings_reviewer.toml)

Dependencies

- **Record** — accession, transfer identity
- **Excerpt** — source clock, exact words
- **Presentation** — original speed, dated credit

Steps

1. Verify the original transfer
2. Extract the documented passage
3. Keep the source date audible or visible

Playback review

Can the listener distinguish archive from newly produced sound?

Repair

Restore the original source introduction

#### Radio broadcasts

Specialists

- [Radio broadcasts planner](../.codex/agents/techniques/12/t12_radio_broadcasts_planner.toml)
- [Radio broadcasts worker](../.codex/agents/techniques/12/t12_radio_broadcasts_worker.toml)
- [Radio broadcasts reviewer](../.codex/agents/techniques/12/t12_radio_broadcasts_reviewer.toml)

Dependencies

- **Broadcast** — station, air date, programme
- **Range** — announcer ID, context window
- **Transfer** — tuning artifacts, intelligibility limits

Steps

1. Confirm the broadcast log
2. Keep identifying words with the excerpt
3. Control noise without altering speech

Playback review

Is the broadcast recognizable without invented interference?

Repair

Return to the authenticated station recording

#### Historical speeches

Specialists

- [Historical speeches planner](../.codex/agents/techniques/12/t12_historical_speeches_planner.toml)
- [Historical speeches worker](../.codex/agents/techniques/12/t12_historical_speeches_worker.toml)
- [Historical speeches reviewer](../.codex/agents/techniques/12/t12_historical_speeches_reviewer.toml)

Dependencies

- **Address** — speaker, venue, date
- **Text** — verified transcript, adjacent clauses
- **Audio** — recording speed, actual crowd response

Steps

1. Align the address to the transcript
2. Preserve the full proposition
3. Retain only the authentic response

Playback review

Does the excerpt preserve the historical speaker’s intended meaning?

Repair

Restore the omitted clause

### Dramatic Audio

#### Silence

Specialists

- [Silence planner](../.codex/agents/techniques/12/t12_silence_planner.toml)
- [Silence worker](../.codex/agents/techniques/12/t12_silence_worker.toml)
- [Silence reviewer](../.codex/agents/techniques/12/t12_silence_reviewer.toml)

Dependencies

- **Purpose** — dramatic beat, protected narration
- **Scope** — muted layers, remaining room tone
- **Timing** — fade start, quiet interval, return cue

Steps

1. Identify which layers fall away
2. Shape the quiet interval
3. Restore sound at the directed moment

Playback review

Is the silence intentional and free of lost speech?

Repair

Restore the protected dialogue

#### Heartbeat

Specialists

- [Heartbeat planner](../.codex/agents/techniques/12/t12_heartbeat_planner.toml)
- [Heartbeat worker](../.codex/agents/techniques/12/t12_heartbeat_worker.toml)
- [Heartbeat reviewer](../.codex/agents/techniques/12/t12_heartbeat_reviewer.toml)

Dependencies

- **Intent** — subjective perspective, ethical limits
- **Pulse** — OpenGameArt sample, beat interval
- **Mix** — strength curve, exit frame

Steps

1. Place the directed subjective pulse
2. Check spacing against the score
3. Fade before returning to observation

Playback review

Could the pulse be mistaken for a medical recording?

Repair

Remove the unsupported pulse

#### Tension building

Specialists

- [Tension building planner](../.codex/agents/techniques/12/t12_tension_building_planner.toml)
- [Tension building worker](../.codex/agents/techniques/12/t12_tension_building_worker.toml)
- [Tension building reviewer](../.codex/agents/techniques/12/t12_tension_building_reviewer.toml)

Dependencies

- **Arc** — uncertainty onset, release point
- **Layers** — music pulse, effects activity
- **Limits** — speech priority, peak ceiling

Steps

1. Map the tension curve
2. Stagger score and effect entries
3. Resolve both layers at the outcome

Playback review

Does combined sound exaggerate risk or cover the narration?

Repair

Reduce the competing build

### Audio Editing

#### Sound bridges

Specialists

- [Sound bridges planner](../.codex/agents/techniques/12/t12_sound_bridges_planner.toml)
- [Sound bridges worker](../.codex/agents/techniques/12/t12_sound_bridges_worker.toml)
- [Sound bridges reviewer](../.codex/agents/techniques/12/t12_sound_bridges_reviewer.toml)

Dependencies

- **Link** — shared source, scene pair
- **Range** — prelap, tail extension
- **Perspective** — entry acoustics, exit acoustics

Steps

1. Align the sound across both scene ranges
2. Blend the acoustic perspectives
3. Verify the transition against both images

Playback review

Does the sound join the cuts without falsifying the location?

Repair

Correct the perspective change

#### Audio fades

Specialists

- [Audio fades planner](../.codex/agents/techniques/12/t12_audio_fades_planner.toml)
- [Audio fades worker](../.codex/agents/techniques/12/t12_audio_fades_worker.toml)
- [Audio fades reviewer](../.codex/agents/techniques/12/t12_audio_fades_reviewer.toml)

Dependencies

- **Boundary** — incoming source, outgoing source
- **Envelope** — curve shape, duration
- **Floor** — noise level, tail protection

Steps

1. Locate clean handles
2. Apply the specified gain ramps
3. Check for clicks and missing tails

Playback review

Does the fade preserve natural note and room decays?

Repair

Extend the release envelope

#### Ducking

Specialists

- [Ducking planner](../.codex/agents/techniques/12/t12_ducking_planner.toml)
- [Ducking worker](../.codex/agents/techniques/12/t12_ducking_worker.toml)
- [Ducking reviewer](../.codex/agents/techniques/12/t12_ducking_reviewer.toml)

Dependencies

- **Trigger** — speech region, soft consonants
- **Reduction** — target voice lead, maximum attenuation
- **Timing** — anticipation, release

Steps

1. Locate quiet speech
2. Apply the directed reduction
3. Check the return between phrases in mono

Playback review

Does the bed recover naturally without pumping or hiding soft words?

Repair

Correct release timing or cue trim

#### Spatial audio

Specialists

- [Spatial audio planner](../.codex/agents/techniques/12/t12_spatial_audio_planner.toml)
- [Spatial audio worker](../.codex/agents/techniques/12/t12_spatial_audio_worker.toml)
- [Spatial audio reviewer](../.codex/agents/techniques/12/t12_spatial_audio_reviewer.toml)

Dependencies

- **Scene** — source position, listener orientation
- **Movement** — pan keys, distance change
- **Compatibility** — phase limits, mono balance

Steps

1. Map sources to screen positions
2. Follow motion with the approved stereo placement
3. Check mono fold-down and speech center

Playback review

Are source movements believable without mono cancellation?

Repair

Narrow the conflicting stereo placement
