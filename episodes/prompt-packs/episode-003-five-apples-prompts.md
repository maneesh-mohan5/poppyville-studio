# Prompt pack: Where Did the Five Apples Go? (PV-003)

14 clips, 44.0 s in total, vertical 9:16. Generated from the storyboard; paste these into an AI video tool by hand.

## How to use it

1. Open your AI video tool's text-to-video page. Read its terms first: free tiers often add a watermark or forbid commercial use, which matters for a monetised channel.
2. Settings for every clip: **aspect ratio 9:16 (vertical)**, the shortest length it offers that covers the clip (usually 5 s; extra seconds are trimmed automatically), **sound off** if there is a choice (voices and music are added later), highest free quality.
3. Paste the clip's prompt. If the tool has a separate **negative prompt** box, paste the negative prompt below into it; otherwise add it to the end of the prompt as "Avoid: ...".
4. Generate. If a character looks wrong (wrong hair, extra fingers, different outfit), generate again. Keep the best take.
5. Download it and save it with the exact file name shown, inside the project folder at `media/PV-003/clips/`.
6. When every clip is saved, run:

```
python -m poppyville assemble episodes/assembly/episode-003-five-apples-assembly.json --allow-placeholders
```

   `--allow-placeholders` lets you preview with clips or voices still missing (the result is a DRAFT). Leave it off for the finished video.

**Don't ask the AI for on-screen numbers or words.** Video models garble text; on-screen text is added in editing.

## Characters (keep these looks identical in every clip)

- **Emma**: Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers
- **Sophie**: Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces
- **Leo**: Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers
- **Max**: Max, a chubby 2-year-old toddler with warm light-brown skin, huge round dark eyes, rosy cheeks and one soft curl of black hair on top of his head, wearing sunshine-yellow dungarees over a white top and little white soft shoes
- **Charlie**: Charlie, a medium-sized friendly golden-tan dog with a white chest patch, floppy ears (the left ear slightly darker brown), a wagging tail and a red collar with a round gold tag
- **Daisy**: Daisy, a sleek small black cat with bright green eyes, four white sock-like paws, a long slim tail and no collar

## Negative prompt (same for every clip)

```
no text or watermark, no extra characters, no changing outfits or hairstyles, no distorted hands or fingers, no extra limbs, no scary or dark mood, no realistic photographic style, no uncanny faces, no static slideshow motion, no fantasy or magical elements
```

## Clips

### C01: shot 003-01, 0.0-3.0s (3.0 s; generate 5 s)

- **Save as:** `C01.mp4`  
- **In shot:** Emma, Daisy
- **On-screen text (added in editing, not by the AI):** 1 / 2 / 3 / 4 / 5 (large rounded numerals, one per apple, matching the palette). If the prompt mentions numbers or words appearing and they come out garbled, delete that phrase and generate again.

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: top-down close-up. Camera: Top-down close-up on a wicker basket, static with a slight push-in. Action: Top-down close-up of a wicker basket on a sunny kitchen counter. Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers's hand drops five shiny red apples one by one into the basket, each landing with a bouncy pop and a large rounded numeral from 1 to 5 popping above it. After the fifth apple, a pair of bright green cat eyes glints out of focus from the top of the fridge in the background, where Daisy, a sleek small black cat with bright green eyes, four white sock-like paws, a long slim tail and no collar is watching. Slight push-in. Expressions: Emma: cheerful (hands only); Daisy: wide-eyed pupils, watching. Duration 3.0 seconds. Vertical 9:16.
```

### C02: shot 003-02, 3.0-6.5s (3.5 s; generate 5 s)

- **Save as:** `C02.mp4`  
- **In shot:** Emma, Sophie
- **Spoken in this clip (added later as voice):** Emma: "We need five apples. Please count them!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: medium two-shot. Camera: Medium two-shot at the counter, gentle dolly-in. Action: Medium two-shot at a sunny kitchen counter. Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers leans on the counter and gestures toward a basket of red apples. Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces stands on a small step stool beside her, eager. Emma says 'We need five apples. Please count them!' Gentle dolly-in. Expressions: Emma: warm, encouraging; Sophie: keen, ready to prove herself. Duration 3.5 seconds. Vertical 9:16.
```

### C03: shot 003-03, 6.5-9.5s (3.0 s; generate 5 s)

- **Save as:** `C03.mp4`  
- **In shot:** Sophie, Emma
- **Spoken in this clip (added later as voice):** Sophie: "One, two, three, four, five!" / Emma: "Perfect!"
- **On-screen text (added in editing, not by the AI):** 1 / 2 / 3 / 4 / 5 (numerals pop over each apple as Sophie touches it). If the prompt mentions numbers or words appearing and they come out garbled, delete that phrase and generate again.

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: close-up. Camera: Close-up on Sophie and her pointing finger, with the basket in soft focus. Action: Close-up of Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces touching each of five red apples in a wicker basket with her index finger and counting 'One, two, three, four, five!', a large rounded numeral popping above each apple as she touches it. After five she raises both arms in triumph. Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers, off-screen, says 'Perfect!'. Sunny kitchen, soft focus. Expressions: Sophie: focused, then proud grin; Emma: off-screen, proud. Duration 3.0 seconds. Vertical 9:16.
```

### C04: shot 003-04, 9.5-11.5s (2.0 s; generate 5 s)

- **Save as:** `C04.mp4`  
- **In shot:** Emma, Sophie
- **Spoken in this clip (added later as voice):** Emma: "Back in a minute!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: wide. Camera: Wide shot of the kitchen, static. Action: Wide shot of a sunny kitchen. Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers and Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces walk out of frame toward a pantry door, leaving a wicker basket of five apples alone on the counter. Emma calls 'Back in a minute!' over her shoulder. Static camera. Expressions: Emma: relaxed, friendly; Sophie: skipping with pride. Duration 2.0 seconds. Vertical 9:16.
```

### C05: shot 003-05, 11.5-14.5s (3.0 s; generate 5 s)

- **Save as:** `C05.mp4`  
- **In shot:** Daisy

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: close-up tracking. Camera: Close-up on the counter, tracking with the rolling apple, then a tilt down to the floor. Action: Close-up on a sunny kitchen counter. Daisy, a sleek small black cat with bright green eyes, four white sock-like paws, a long slim tail and no collar silently hops up and taps a red apple in a wicker basket with her white-socked paw. The apple rolls off the counter edge and drops, plop, into a small yellow bowl on the floor, which wobbles. Daisy hops down, sits beside the basket and calmly washes her paw. Tracking shot following the apple, then a tilt down. Expressions: Daisy: innocent, sly, a quick half-smile. Duration 3.0 seconds. Vertical 9:16.
```

### C06: shot 003-06, 14.5-18.0s (3.5 s; generate 5 s)

- **Save as:** `C06.mp4`  
- **In shot:** Leo, Sophie
- **Spoken in this clip (added later as voice):** Leo: "One, two, three, four!" / Leo: "Only four apples!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: medium. Camera: Medium shot over Leo's shoulder toward the basket. Action: Medium shot over Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers's shoulder toward the apple basket. Leo stands on a stool, touches four apples in turn counting 'One, two, three, four!' then holds up four fingers and says 'Only four apples!' with a puzzled face. Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces comes in behind him carrying a big mixing bowl. Sunny kitchen. Expressions: Leo: confident counting turning to puzzled; Sophie: puzzled. Duration 3.5 seconds. Vertical 9:16.
```

### C07: shot 003-07, 18.0-21.0s (3.0 s; generate 5 s)

- **Save as:** `C07.mp4`  
- **In shot:** Sophie
- **Spoken in this clip (added later as voice):** Sophie: "Four? Where did the fifth apple go?"
- **On-screen text (added in editing, not by the AI):** 4 (numeral popping over the last apple, then a question mark). If the prompt mentions numbers or words appearing and they come out garbled, delete that phrase and generate again.

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: medium close-up. Camera: Medium close-up on Sophie, push-in to her eyes. Action: Medium close-up of Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces at the counter touching apples in a wicker basket, counting silently, her finger stopping at four. She gasps and says 'Four? Where did the fifth apple go?' with wide eyes. Sunny kitchen, slow push-in. Expressions: Sophie: confident, shock, determined. Duration 3.0 seconds. Vertical 9:16.
```

### C08: shot 003-08, 21.0-24.5s (3.5 s; generate 5 s)

- **Save as:** `C08.mp4`  
- **In shot:** Leo, Sophie
- **Spoken in this clip (added later as voice):** Leo: "Not here!" / Sophie: "Not here!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: split montage. Camera: Quick cut between low shots: Leo under the table, Sophie at the cupboard. Action: Two quick low shots in a sunny kitchen. First: Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers crawls under the breakfast table, peering around the chair legs and saying 'Not here!'. Second: Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces opens a low cupboard, pots and pans clatter out, and she says 'Not here!'. Playful quick cuts. Expressions: Leo: detective squint; Sophie: searching, determined. Duration 3.5 seconds. Vertical 9:16.
```

### C09: shot 003-09, 24.5-27.5s (3.0 s; generate 5 s)

- **Save as:** `C09.mp4`  
- **In shot:** Charlie, Sophie
- **Spoken in this clip (added later as voice):** Sophie: "That's not an apple, Charlie!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: medium. Camera: Medium shot, tracking Charlie as he trots in, then a push to the toy. Action: Medium shot. Charlie, a medium-sized friendly golden-tan dog with a white chest patch, floppy ears (the left ear slightly darker brown), a wagging tail and a red collar with a round gold tag trots into a sunny kitchen proudly carrying a squeaky yellow toy duck in his mouth and drops it at Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces's feet, tail wagging. Sophie laughs and says 'That's not an apple, Charlie!'. Tracking shot. Expressions: Charlie: proud, expecting praise; Sophie: amused patience. Duration 3.0 seconds. Vertical 9:16.
```

### C10: shot 003-10, 27.5-30.5s (3.0 s; generate 5 s)

- **Save as:** `C10.mp4`  
- **In shot:** Daisy, Leo
- **Spoken in this clip (added later as voice):** Leo: "Daisy, did you see it?"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: close-up. Camera: Slow push-in on Daisy beside the basket, Leo's face enters soft in the foreground. Action: Close-up of Daisy, a sleek small black cat with bright green eyes, four white sock-like paws, a long slim tail and no collar sitting perfectly still beside a wicker apple basket with her tail curled around her white-socked paws. Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers's face leans into the foreground in soft focus, squinting suspiciously, whispering 'Daisy, did you see it?'. Daisy gives one slow innocent blink. Slow push-in. Expressions: Daisy: perfectly innocent slow blink; Leo: suspicious squint. Duration 3.0 seconds. Vertical 9:16.
```

### C11: shot 003-11, 30.5-34.0s (3.5 s; generate 5 s)

- **Save as:** `C11.mp4`  
- **In shot:** Max, Sophie, Leo
- **Spoken in this clip (added later as voice):** Max: "Apple!" / Sophie: "Found it!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: floor-level medium. Camera: Floor-level shot at toddler height, tracking Max as he waddles into frame. Action: Floor-level tracking shot at toddler height. Max, a chubby 2-year-old toddler with warm light-brown skin, huge round dark eyes, rosy cheeks and one soft curl of black hair on top of his head, wearing sunshine-yellow dungarees over a white top and little white soft shoes waddles into a sunny kitchen holding a small yellow bowl with a shiny red apple inside, lifting it proudly with both hands and saying 'Apple!'. Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces and Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers spin around with wide eyes; Sophie says 'Found it!'. Expressions: Max: delighted, proud; Sophie: wide-eyed relief; Leo: wide-eyed amazement. Duration 3.5 seconds. Vertical 9:16.
```

### C12: shot 003-12, 34.0-38.0s (4.0 s; generate 5 s)

- **Save as:** `C12.mp4`  
- **In shot:** Sophie, Leo, Max
- **Spoken in this clip (added later as voice):** Sophie: "One, two, three, four, five!" / Max: "Five!"
- **On-screen text (added in editing, not by the AI):** 1 / 2 / 3 / 4 / 5 (numerals pop over each apple). If the prompt mentions numbers or words appearing and they come out garbled, delete that phrase and generate again.

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: top-down close-up. Camera: Top-down on the basket, static with a slight pull-out as hands enter. Action: Top-down close-up of a wicker basket of five red apples. Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces's, Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers's and Max, a chubby 2-year-old toddler with warm light-brown skin, huge round dark eyes, rosy cheeks and one soft curl of black hair on top of his head, wearing sunshine-yellow dungarees over a white top and little white soft shoes's hands touch the apples one by one as the three children count 'One, two, three, four, five!' together, a large rounded numeral popping over each apple. On five, Max's small chubby hand lands on the last apple and he shouts 'Five!'. Slight pull-out. Expressions: Sophie: proud leading; Leo: excited; Max: excited toddler joy. Duration 4.0 seconds. Vertical 9:16.
```

### C13: shot 003-13, 38.0-41.5s (3.5 s; generate 5 s)

- **Save as:** `C13.mp4`  
- **In shot:** Emma, Sophie, Leo, Max
- **Spoken in this clip (added later as voice):** Emma: "Five apples! Great counting, everyone!"

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: wide. Camera: Wide shot of the counter, slight dolly-in. Action: Wide shot of a sunny kitchen counter. Emma, a warm 34-year-old mother with warm light-brown skin, long wavy black hair in a loose low ponytail with a mustard scrunchie, bright dark-brown eyes and small gold stud earrings, wearing a poppy-coral kurta-style top, blue jeans and white canvas sneakers returns with a cutting board and slices apples on the high counter. Sophie, a confident 6-year-old girl with warm light-brown skin, big dark-brown eyes, black hair in two low braided pigtails with lavender ribbons, wearing a lavender t-shirt with a small white star, navy shorts and white sneakers with purple laces washes apples at the sink standing on a step stool, while Leo, an energetic 4-year-old boy with warm medium-brown skin, round cheeks, short messy black hair with a small cowlick at the front and a gap-toothed grin, wearing a sky-blue t-shirt, grey shorts and red sneakers stirs a big bowl at the breakfast table with an oversized spoon and Max, a chubby 2-year-old toddler with warm light-brown skin, huge round dark eyes, rosy cheeks and one soft curl of black hair on top of his head, wearing sunshine-yellow dungarees over a white top and little white soft shoes sits beside the bowl clapping; the children stay at the sink and table, away from the cutting board. Emma says 'Five apples! Great counting, everyone!'. Slight dolly-in. Expressions: Emma: proud, warm; Sophie: proud helper; Leo: determined stirring; Max: clapping delight. Duration 3.5 seconds. Vertical 9:16.
```

### C14: shot 003-14, 41.5-44.0s (2.5 s; generate 5 s)

- **Save as:** `C14.mp4`  
- **In shot:** Daisy, Charlie

```
Polished stylised 3D cartoon animation, soft rounded character shapes, large expressive eyes, smooth natural body movement, warm cheerful colours, soft global illumination with gentle shadows, detailed everyday environments, shallow depth of field, vertical 9:16 framing, family-friendly children's animation. Location: Kitchen (open-plan kitchen with sunny window above the sink; wooden breakfast table with four chairs and a toddler booster seat; cream cabinets with sky-blue handles; fruit basket on the counter). Shot: close-up. Camera: Close-up on Daisy, static, held. Action: Close-up on Daisy, a sleek small black cat with bright green eyes, four white sock-like paws, a long slim tail and no collar sitting beside a wicker basket of apples in a sunny kitchen, the happy family blurred behind her. She gives a slow smug blink at the camera, a tiny smile, and her tail tip flicks. Charlie, a medium-sized friendly golden-tan dog with a white chest patch, floppy ears (the left ear slightly darker brown), a wagging tail and a red collar with a round gold tag's wagging tail passes in the background. Static held shot. Expressions: Daisy: smug, slow blink; Charlie: happy tail wag (background). Duration 2.5 seconds. Vertical 9:16.
```

## Checklist

- [ ] `C01.mp4`
- [ ] `C02.mp4`
- [ ] `C03.mp4`
- [ ] `C04.mp4`
- [ ] `C05.mp4`
- [ ] `C06.mp4`
- [ ] `C07.mp4`
- [ ] `C08.mp4`
- [ ] `C09.mp4`
- [ ] `C10.mp4`
- [ ] `C11.mp4`
- [ ] `C12.mp4`
- [ ] `C13.mp4`
- [ ] `C14.mp4`
