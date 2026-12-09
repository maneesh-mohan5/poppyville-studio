# Poppyville Child-Safety and YouTube Compliance Guide

_Version 0.1.0. This is an operating guide, **not legal advice**. YouTube's policies and children's-privacy law change; the
owner (or a lawyer, if the channel grows) remains responsible. Re-check the official pages linked in section 6 before the
first upload and again every few months._

## 1. Position

Poppyville is intentionally made for children aged 2-8. It is treated as **child-directed ("Made for Kids")** in every
case. The system stores `youtube_audience: "made_for_kids"` on every episode, and the publishing gate refuses anything else.

## 2. Content checklist (every script and every video)

Tick every line; any "no" blocks release.

- [ ] Dialogue is age-appropriate; no insults, swearing or labels such as "bad boy/girl"
- [ ] Nothing frightening or disturbing: no dark scenes, loud sudden noises, chases, injuries, or peril played for drama
- [ ] No dangerous challenges, dares, or stunts a child could copy
- [ ] No unsafe imitation: stove, knives, scissors, heat, water, road, tools, medicine, electricity and the bath are handled
  by adults or shown safely (and the script carries a `safety_notes` entry)
- [ ] No bullying presented as acceptable; teasing is gentle and resolved kindly
- [ ] No misleading educational claims; each claim was fact-checked
- [ ] No manipulative engagement tactics (no "subscribe or Charlie will be sad", no guilt, no cliffhanger bait, no fake countdowns)
- [ ] No request for personal information from viewers (names, ages, school, address, photos, "tell us in the comments")
- [ ] No inappropriate advertising or product placement; no real brands, products or logos appear
- [ ] No exploitation of children; no real children's faces, voices or images used without documented permission
- [ ] Only original or licensed music, artwork, characters and sound effects; nothing copied from other shows
- [ ] No magic, fantasy or supernatural content (brand rule)
- [ ] Stereotypes avoided; cultural detail is natural and respectful

## 3. Hazard handling (built into the validator)

The validator flags words such as knife, stove, oven, boiling, scissors, fire, matches, medicine, road, crossing, traffic,
chemical, bleach, electric, socket, pond, swimming, hose, bath, tub. When any appear:

1. The script **must** contain a `safety_notes` entry describing how the situation is kept safe (an error otherwise).
2. A **human must review** the flagged shots (a warning is always raised so it cannot be skipped).

Standing rules used in the pilots and for future scripts:

- Only adults use the stove, oven, knives and hot items; children stay at the table.
- Pets get pet food. Human snacks are not fed to the dog or cat; the cat is never fed apple or other unsuitable foods.
- Pet baths use warm water and pet shampoo with an adult present.
- Roads: an adult always holds a child's hand at crossings.
- Water play is always supervised.

## 4. Per-video audit (a human signs this off before the review package is complete)

| # | Audit question | Evidence |
|---|---|---|
| 1 | Does every shot match the approved script and safety notes? | Script v. video |
| 2 | Is any behaviour in the video unsafe for a child to imitate? | Reviewer note |
| 3 | Are there any frightening visuals or sounds (including loud spikes)? | Reviewer note |
| 4 | Any text, logo, brand or lookalike character visible by accident? | Frame review |
| 5 | Do captions match the audio and contain no inappropriate wording? | Caption check |
| 6 | Are the educational claims true and age-appropriate? | Fact-check note |
| 7 | Are music, sound effects and voices original or licensed, with proof on file? | `copyright_check` |
| 8 | Does the title, description and thumbnail avoid clickbait, shock imagery and misleading promises? | Metadata review |
| 9 | Is the audience set to Made for Kids? | Publish settings |
|10 | Has the owner explicitly approved this video? | `approval` record |

The audit result goes into the QC report in the review package.

## 4b. Assets and rights

- **Characters, scenes, scripts:** original to Poppyville. Nothing is copied from Magic Mini Kids TV or any other source.
- **Music:** original compositions, or tracks with a licence that clearly covers commercial use on YouTube, including
  Content ID. Keep the licence text. Never use "free" music without reading the licence. No song lyrics or melodies from
  existing songs.
- **Voices:** voices come from licensed or synthetic voice services whose terms allow commercial use, or from voice actors
  with signed agreements. **No cloning of a real person's voice without written consent. No real children's voices or
  images.** Child-sounding synthetic voices must be checked against the provider's terms and reviewed for naturalness.
- **AI generation terms:** before paying for any provider, read its commercial-use and children's-content terms.
- **Records:** every episode review package contains a `copyright_check` file listing each asset and its licence.

## 5. Publishing safety gate (working code)

- Master pause is **ON** by default (`records/publishing_controls.json`).
- Only owner-approved episodes can enter the queue; rejected, failed and draft videos never can.
- Approval needs a named approver, evidence (their message) and a timestamp.
- A real, non-empty `.mp4`, a passed QC report and a complete 10-item review package are all required.
- **First 7 days of publishing: every video needs explicit owner approval.** Unattended publishing can only be enabled
  by the owner afterwards, with their explicit authorisation recorded.
- There is currently **no upload code** in the project.

## 6. YouTube facts to re-verify before the first upload

These were checked on 2026-12-08. Confirm they still hold.

- **Audience setting is mandatory.** Creators must set videos (or the channel) as made for kids or not; YouTube says it may
  override incorrect settings, and a video is not "Made for Kids" just because it is family-friendly, but children's songs,
  stories and animated characters aimed at kids are strong signals. Made for Kids limits data collection and some features.
  Source: [Set your channel or video's audience](https://support.google.com/youtube/answer/9527654) and
  [Determining if your content is Made for Kids](https://support.google.com/youtube/answer/9528076).
- **AI disclosure applies to realistic content.** YouTube asks creators to disclose meaningfully altered or synthetic
  content that **seems realistic**; clearly unrealistic or animated content does not need disclosure. A stylised cartoon
  family is unlikely to require it, but this is a **judgement for the owner**, and disclosing voluntarily as a trust measure
  is an option. Source: [Disclosing use of altered or synthetic content](https://support.google.com/youtube/answer/14328491).
- **Repetitive and mass-produced content cannot be monetised.** YouTube's Partner Program policy on "inauthentic content"
  (clarified in July 2026 into categories including generic or repetitive, template-based content) is the main risk for a
  3-per-day AI-assisted channel. Distinct stories, real variety, original characters and human review are the protection.
  Sources: [YouTube Help: inauthentic content](https://support.google.com/youtube/answer/1311392),
  [TechCrunch, 20 July 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/),
  [Tubefilter, 13 July 2026](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/).
- **Children's privacy law (COPPA and similar) is the reason the audience setting exists.** Poppyville collects nothing from
  children and never asks viewers for personal information.

## 7. Open compliance questions for the owner

1. Will AI use be disclosed voluntarily, even if not required?
2. Who is the legal "operator" of the channel (individual or company), and in which country is it monetised?
3. Will a lawyer or advisor review the first Made for Kids setup before launch?
