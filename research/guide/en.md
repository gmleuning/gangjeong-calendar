# Translation Guide

Reading Korean writing on Jeju and Gangjeong in English with machine translation

## About this guide

This guide is for English readers among Gangjeong friends who want to read Korean scholarship on Jeju and Gangjeong. A machine translation can give you a usable draft in minutes, but it gets Jeju's places, people and history wrong in predictable ways. The guide is organized by what you are translating: **a paragraph** (section 1) or **a whole article** (section 2). Section 3 is a word list of Jeju terms, section 4 is how to check a translation, and section 5 covers privacy.

Treat any translation as a draft. When a translation and the original disagree, the original is what you cite.

## 1. Translating a paragraph

For a paragraph or a few sentences, use **DeepL** first. It is fast, free with an account, and lets you swap a word that doesn't make sense for another translation of it.

**Using DeepL's alternatives**

1. Paste the paragraph into the left box at deepl.com (or the DeepL app) and pick English as the target.
2. If a word in the translation doesn't make sense, **click that word in the translation**. DeepL shows a list of alternative words; scroll to see them all.
3. Pick one. DeepL may rebuild the rest of the sentence around your choice, so read the whole sentence again.
4. For a short translation, DeepL also shows alternative versions of the whole sentence under the text.

Alternatives work with Korean ([DeepL support](https://support.deepl.com/hc/articles/4407359201938)). They help most when the problem is a word with several meanings, for example 당 (shrine or political party) or 소개 (evacuation or introduction). If none of the alternatives fits, the word is probably a Jeju term: check the word list in section 3.

**When DeepL isn't enough**

- **Compare a second tool.** Paste the same paragraph into Papago. If the two disagree, the passage is hard; slow down there.
- **Ask a chat model** (Claude, ChatGPT or Gemini) about the one phrase that still doesn't make sense:

```
In this paragraph, what does [word or phrase] mean here? Give the literal meaning, what it means in Jeju or 4·3 context, and how sure you are. If you don't know, say so.

[paste the paragraph]
```

**Privacy.** The free DeepL translator uses what you paste to train its models; DeepL Pro does not ([summary of DeepL's terms](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html)). That is fine for a paragraph of published scholarship, but don't paste anyone's personal details or unpublished interviews.

| Tool | Good for | Watch for |
| --- | --- | --- |
| DeepL | Paragraphs; clicking a word for alternatives | Free version trains on your text; can't be given a Jeju word list |
| Papago | A second opinion on Korean | Takes no instructions or word list |
| Google Translate | A quick look at a phrase; works offline | Weakest of the three on context in a 2026 test ([benchmark](https://github.com/kapitalismho/korean-llm-context-translation-benchmark)) |
| Chat model | Explaining one confusing phrase | Will answer confidently even when it doesn't know |

## 2. Translating a whole article

For a whole article, use a chat model (Claude, ChatGPT or Gemini) with three things in place: **training turned off, a carefully written prompt, and the word list** from section 3. DeepL and Papago can't take instructions or a word list, and they won't tell you which passages they were unsure of.

A second, checking pass is part of the method, not an extra. In a 2026 test of 57 translation systems, no single-pass English→Korean translation met even the basic quality bar; only systems that translated, checked and then repaired did ([Intento, October 2026](https://inten.to/state-of-translation-automation/languages/english-to-korean-translation.html)). That test did not use academic or Jeju texts.

### Step 1: Turn off training

An uploaded article is a copy shared with the company that runs the tool. Turn off training before you upload anything ([Malwarebytes, September 2026](https://www.malwarebytes.com/blog/news/2026/09/how-to-opt-out-of-ai-chatbot-training)):

- **ChatGPT:** Settings → Data Controls → turn off "Improve the model for everyone".
- **Claude:** Settings → Privacy → turn off "Help improve our AI models".
- **Gemini:** turn off Gemini Apps Activity in your Google account.

Menu names change; look for the nearest match.

### Step 2: Get clean text

1. **Test the PDF.** Copy a paragraph from it into a plain text editor. Readable text means you can upload the PDF. Boxes, broken syllables or nothing (common in older Korean PDFs and scans) mean the model has to read the page as an image.
2. **For scans,** send a few page images at a time and ask the model to transcribe the original first, then translate. You can check the transcription against the page.
3. **Work in sections of 2 to 4 pages,** not the whole article at once. Long outputs are where models start to summarize, merge paragraphs or drop footnotes without saying so.
4. **Translate footnotes and tables separately.**

### Step 3: Translate with a prompt and the word list

Start a new chat, copy the prompt, paste the word-list block from section 3 where marked, then attach or paste one section.

**Prompt A: Korean → English**

```
You are translating a Korean scholarly text on Jeju Island and Gangjeong village into English for a reader who does not read Korean.

Rules:
- Translate faithfully and completely. Do not summarize, merge or skip paragraphs. Number each paragraph [1], [2], ... to match the original.
- Keep the author's own terms and stance. Words for the 4·3 events and the naval base are political choices; follow the word list and keep the Korean in brackets the first time each appears, e.g. "uprising (항쟁)".
- Write Korean names surname first (e.g. Kim Seong-nae). If a person has a published English spelling, use it.
- Keep hanja and Jeju-language words in brackets beside your reading. If you are unsure of a Jeju word, write [uncertain: …] instead of guessing.
- After the translation, list every passage you were unsure of, with the Korean original.

Word list (use these renderings): [paste the word-list block]

Text: [paste or attach one section]
```

### Step 4: Check it in a new chat

Run this in a **new chat**, so the model reviews the translation instead of defending its own work.

**Prompt B: check and repair**

```
Below are an original text and a translation of it. Compare them paragraph by paragraph.

List, with paragraph numbers:
1. Anything omitted, added or summarized.
2. Mistranslations, including wrong names, dates, numbers and negations.
3. Places where the translation changes the author's political or ethical stance (for example "incident" where the author wrote "massacre").
4. Word-list terms not followed.

Then give a corrected translation of only the paragraphs that need it.

Word list: [paste the word-list block]
Original: [paste]
Translation: [paste]
```

### Names and older spellings

- **Korean names go surname first:** Kim Seong-nae, not "Seong-nae Kim". English-language publications often print names in Western order, and models sometimes take the last word as the given name. Check the Hangul or the author's other work.
- **A person's own spelling wins.** If an author publishes as Lee rather than I, or Park rather than Bak, keep that spelling. The official romanization system sets no standard for surnames ([National Institute of Korean Language](https://korean.go.kr/front_eng/roman/roman_01.do)).
- **Older work uses McCune–Reischauer spellings.** Writing from before about 2000 spells Jeju as Cheju, Gangjeong as Kangjŏng, Seogwipo as Sŏgwip'o and Jeju-do as Cheju-do. These are the same places. Tell the model so if it treats them as different, and use the modern spelling in your own notes.
- **Turning romanized names back into Hangul is guesswork for a model.** Treat any Hangul name it produces as unconfirmed.

## 3. Word list: Jeju and Gangjeong terms

The terms below are where translations of Jeju scholarship most often go wrong: words that are ordinary elsewhere but mean something specific on Jeju, and political words whose choice is the author's argument. The "Risk" column lists the likely error, not tested output from any one tool.

### History and politics

| Korean | English | Risk | Note |
| --- | --- | --- | --- |
| 제주 4·3 | Jeju 4·3 | "4.3" read as a number; "March 4" | The date is 3 April 1948. Write "Jeju 4·3" or "4·3" with the middle dot. |
| 4·3사건 / 항쟁 / 폭동 / 사태 / 학살 | incident / uprising / riot / disturbance / massacre | All flattened to "incident" | The name is contested, which is why the memorial stele at the 4·3 Peace Memorial Hall is blank ([Asia Economy, 2023](https://view.asiae.co.kr/en/article/2023040311352589742)). The 2000 Special Act uses 사건 (incident). Translate the author's word, not a neutral one. |
| 무장대 | armed insurgents (mujangdae) | "armed forces", "army" | The islander guerrillas, not the state |
| 토벌대 | suppression forces | "punitive expedition" | Police, military and paramilitary units on the state side |
| 서북청년회 | Northwest Youth League | "Seobuk Youth Association" | Anti-communist paramilitary from the north |
| 초토화 작전 | scorched-earth campaign | | Late 1948 to 1949 |
| 소개령 | evacuation order | "introduction order" (소개 also means "introduction") | |
| 예비검속 | preventive detention | | 1950 mass arrests and killings |
| 희생자 / 유족 | victims / bereaved families | "sacrificers" | |
| 폭도, 빨갱이 | "rioters", "Reds" (in quotation marks) | Rendered as plain description | Slurs used by the state; keep the quotation marks the author implies |
| 육지 / 육지것 | the mainland / mainlanders (pejorative) | "land", "land things" | Jeju usage for the Korean peninsula |

### Gangjeong and the naval base

| Korean | English | Risk | Note |
| --- | --- | --- | --- |
| 강정(마을) | Gangjeong (village) | "sweet rice puffs" (강정 is also a confection); "Kangjung" | In Seogwipo, on Jeju's south coast |
| 구럼비 | Gureombi (rock) | "Gurumbi", "Kurumbi" | The volcanic rock coast blasted for the base from 2012 ([Save Jeju Now](https://savejejunow.org/tag/gureombi-rock)) |
| 제주 해군기지 | Jeju naval base | | What opponents call it |
| 민군복합형 관광미항 | Civilian-Military Complex Port for Beautiful Tourism | "tourist beauty port" | The official name; built 2012–2015 ([Wikipedia](https://en.wikipedia.org/wiki/Jeju_Civilian-Military_Complex_Port_for_Beautiful_Tourism)). Which name the author uses is a stance. |
| 강정마을회 | Gangjeong Village Association | "village meeting" | |
| 생명평화 | life-peace | "life and peace" as two topics | A single movement concept |
| 범섬 / 강정천 / 중덕 해안 | Beomseom (islet) / Gangjeong Stream / Jungdeok coast | Literal ("Tiger Island") | |
| 연산호 | soft coral | | Protected reef off Gangjeong |

### Haenyeo, land and village life

| Korean | English | Risk | Note |
| --- | --- | --- | --- |
| 해녀 / 잠녀 / 잠수 | haenyeo / jamnyeo / jamsu (women divers) | "mermaids", "sea women" without the term | Keep the Korean term; scholars disagree on which is right, so keep the author's |
| 불턱 | bulteok (divers' fire hearth) | "fire hill" | |
| 삼촌 | samchon (respected elder, any gender) | "uncle" | On Jeju, used for older neighbours of either sex |
| 괸당 | gwendang (kin network) | | |
| 수눌음 | sunureum (labour exchange) | | |
| 오름 | oreum (volcanic cone) | "rising" | |
| 곶자왈 | gotjawal (lava forest) | | |
| 제주어 / 제주말 | Jeju language (Jejueo) | "Jeju dialect" | UNESCO lists it as critically endangered; some authors call it a dialect. Keep the author's word. |

### Shamanism and belief

| Korean | English | Risk | Note |
| --- | --- | --- | --- |
| 심방 | simbang (Jeju shaman) | "heart room"; "mudang" | Jeju term; 무당 is the mainland word |
| 굿 | gut (ritual) | "good" | |
| 본풀이 | bonpuri (origin narrative of a deity) | "main solution" | |
| 당 / 본향당 / 신당 | dang / bonhyangdang (village tutelary shrine) / sindang (shrine) | "party" (당 also means political party) | |
| 할망 | halmang (grandmother; a goddess) | "grandma" in a divine name | e.g. Seolmundae Halmang (설문대할망) |
| 칠머리당 영등굿 | Chilmeoridang Yeongdeunggut | | UNESCO Intangible Cultural Heritage, 2009 ([UNESCO](https://ich.unesco.org/en/RL/jeju-chilmeoridang-yeongdeunggut-00187)) |

### Word-list block to paste into a prompt

```
제주 4·3 = Jeju 4·3 (3 April 1948; never "4.3" or "March 4")
사건/항쟁/폭동/사태/학살 = incident/uprising/riot/disturbance/massacre (keep the author's word)
무장대 = armed insurgents; 토벌대 = suppression forces; 서북청년회 = Northwest Youth League
초토화 작전 = scorched-earth campaign; 소개령 = evacuation order; 예비검속 = preventive detention
폭도, 빨갱이 = "rioters", "Reds" (keep quotation marks); 육지 = the mainland
강정 = Gangjeong (village, never the confection); 구럼비 = Gureombi rock
민군복합형 관광미항 = Civilian-Military Complex Port for Beautiful Tourism; 해군기지 = naval base
강정마을회 = Gangjeong Village Association; 생명평화 = life-peace; 범섬 = Beomseom
해녀/잠녀/잠수 = haenyeo/jamnyeo/jamsu (keep the term); 불턱 = bulteok
삼촌 = samchon (elder neighbour, any gender, not "uncle"); 괸당 = gwendang; 수눌음 = sunureum
오름 = oreum; 곶자왈 = gotjawal; 제주어 = Jeju language (Jejueo)
심방 = simbang; 굿 = gut; 본풀이 = bonpuri; 당/본향당 = dang/bonhyangdang (shrine, not party); 할망 = halmang (goddess)
```

## 4. Limits and checking a translation

A machine translation is good enough to decide whether a work matters to you and to follow its argument. It is not good enough to quote, cite or publish without checking against the original.

**What goes wrong most often**

- **Fluent but wrong.** LLM output reads well even where it is mistaken, which makes errors harder to spot than in older machine translation.
- **Silent omission.** Paragraphs, footnotes or hedges ("perhaps", "some villagers") disappear, especially in long passages.
- **Flattened stance.** Political and ethical words drift toward neutral ones: massacre becomes incident, struggle becomes protest.
- **Invented specifics.** Names, dates, figures and citations can be altered or made up, most often when the input is a poor scan.
- **Jeju language and local terms.** Models know standard Korean far better than Jeju language; see section 3.
- **Over-confident explanations.** Asked what a term means, a model will usually give an answer even when it doesn't know.

**Checks before you rely on a passage**

- The paragraph count matches the original.
- Every name, date and number matches the original.
- Negations and hedges survived (않다, 못하다, …일 수 있다; not, may, perhaps).
- Word-list terms are used, and the author's words for 4·3 and the base are kept.
- Prompt B, run in a new chat, found nothing serious, or you fixed what it found.
- Any passage you will quote has been read against the original by someone who reads both languages.

When you cite, cite the original work and say the translation is your own machine-assisted one, e.g. "(Kim 2008, 45; my translation, machine-assisted)."

## 5. Privacy and sharing

Most of the articles you will translate are still under their authors' or publishers' copyright, and some sources name living people. Two cautions:

- **Uploading is sharing with the tool's company.** Turn off training first (section 2, step 1). For whole articles, a paid plan that doesn't train on your text is better still. Never upload a full book.
- **Take care with people's names and stories.** Oral histories, 4·3 testimony and records of arrests and trials name living people and families. Don't upload unpublished interview material or personal records to any translation service. DeepL's free terms prohibit personal data outright ([summary of terms](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html)).

## Sources

- [Intento, State of Translation Automation 2026: English to Korean](https://inten.to/state-of-translation-automation/languages/english-to-korean-translation.html) (October 2026)
- [Korean LLM context translation benchmark](https://github.com/kapitalismho/korean-llm-context-translation-benchmark) (November 2026)
- [DeepL support: alternatives in DeepL Translator](https://support.deepl.com/hc/articles/4407359201938)
- [Braindetox: official limits and data handling of Google Translate, DeepL, Papago, ChatGPT](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html) (November 2026)
- [Malwarebytes: How to opt out of AI chatbot training](https://www.malwarebytes.com/blog/news/2026/09/how-to-opt-out-of-ai-chatbot-training) (September 2026)
- [National Institute of Korean Language: Romanization of Korean](https://korean.go.kr/front_eng/roman/roman_01.do)
- [Asia Economy: on the naming of Jeju 4·3](https://view.asiae.co.kr/en/article/2023040311352589742) (2023)
- [Wikipedia: Jeju Civilian-Military Complex Port for Beautiful Tourism](https://en.wikipedia.org/wiki/Jeju_Civilian-Military_Complex_Port_for_Beautiful_Tourism)
- [UNESCO: Jeju Chilmeoridang Yeongdeunggut](https://ich.unesco.org/en/RL/jeju-chilmeoridang-yeongdeunggut-00187)
- [Save Jeju Now: Gureombi rock](https://savejejunow.org/tag/gureombi-rock)
