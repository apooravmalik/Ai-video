# Voice cast

One voice per character, so they sound the same in every episode. The maker chooses. Claude adds a row only after the maker approves a voice.

**Where:** Google AI Studio, Audio page. **Model:** Gemini 3.8 Flash TTS (`gemini-3.8-flash-tts`)

| Character | `who` in episode.json | Voice | Usual style |
|---|---|---|---|
| Narrator | `narr` | Charon | curious, quick, like sharing a crazy fact with a friend |
| Guttu | `guttu` | Algenib | smug, lazy, overconfident fake expert, slightly nasal |
| Guttu in love (Episode 11) | `guttu` | Algenib | extremely slow, lazy and smooth, dreamily in love, stretching the vowels like a sleepy romantic film hero, soft and warm, slightly nasal |
| Guttu flirting (Episode 12) | `guttu` | Algenib | very flirty and playful, smooth and slow like a charming romantic film hero, a teasing smile in the voice, almost purring on the last word, slightly nasal |
| Auto driver (model: `driver_v2`) | `driver` | Fenrir | panicking auto driver, high-pitched, shouting |
| Auto driver as the desi farmer (Episode 6, "Gayi bhains paani mein!") | `driver` | Sadachbia | funny desi village farmer, thick rural Haryanvi accent, wailing loudly in comic despair, voice cracking, dragging out the last word |
| Slowmato's sloth (Episode 9) | `sloth` | Enceladus | deep, sleepy, very sweet, extremely slow, like a sloth who just woke up |

## Words that needed a special spelling

| Word | Type this | Avoid |
|---|---|---|
| Kaboot-er (should sound close to Uber) | `Kabooter`, with "stretching the oo in the brand name" in the style | `कबूट-अर` |
| Mercedes Bhainzzz (should rhyme with Benz) | `मर्सिडीज़ भेंज़ज़ज़ज़ज़ज़ज़!!!`, style "screaming at the top of his lungs like a wild rock concert announcer, very fast", then stretch the last zzz | `मर्सिडीज़... भैंज़ज़ज़!` with a slow style |
| Slowmato (a scream) | `स्लोमैटोओओओओ!`, style "screaming at the top of his lungs like a wild rock concert announcer, stretching the last vowel" | |
| Kauwa-li (the kauwa must be heard) | `कौवा... लीईईईई!`, style "screaming like a qawwali singer hitting the high note" | |
