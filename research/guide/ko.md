# 번역 안내

기계 번역으로 제주·강정에 관한 영어 문헌 읽기

## 이 안내서에 대해

이 안내서는 제주와 강정에 관한 영어 학술 문헌을 한국어로 읽고 싶은 강정 친구들을 위한 것입니다. 기계 번역은 몇 분 만에 읽을 만한 초벌 번역을 주지만, 영어 이론 용어와 로마자로 쓴 제주의 지명·인명은 일정한 방식으로 틀립니다.

번역할 분량에 따라 나누어 설명합니다.

- **한 문단**을 읽을 때: 1절
- **논문 한 편**을 읽을 때: 2절
- 영어 → 한국어 용어집: 3절
- 번역을 검토하는 방법: 4절
- 개인정보와 공유: 5절

기계 번역은 언제나 초벌 번역입니다. 번역과 원문이 다를 때는 원문을 기준으로 삼고, 인용할 때도 원문을 출처로 밝혀 주세요.

## 1. 한 문단 번역하기

한두 문단이나 몇 문장은 **DeepL**을 먼저 쓰세요. 빠르고, 계정만 만들면 무료이며, 뜻이 통하지 않는 단어를 다른 번역어로 바꿀 수 있습니다.

**DeepL의 대안 단어 기능 쓰기**

1. deepl.com(또는 DeepL 앱)의 왼쪽 칸에 영어 문단을 붙여 넣고, 번역 언어를 한국어로 고릅니다.
2. 번역문에서 뜻이 이상한 단어를 **클릭**하면 다른 번역어 목록이 나옵니다. 스크롤하면 더 볼 수 있습니다.
3. 하나를 고르면 DeepL이 문장 나머지를 그에 맞게 다시 짜기도 하므로, 문장 전체를 다시 읽어 보세요.
4. 짧은 번역에서는 문장 전체의 다른 번역도 번역문 아래에 보여 줍니다.

이 기능은 한국어에서도 됩니다([DeepL 고객지원](https://support.deepl.com/hc/articles/4407359201938)). 여러 뜻을 가진 영어 단어에서 특히 쓸모가 있습니다. 예를 들어 *appearance*는 ‘외모’가 아니라 ‘나타남’이고, *base*는 ‘기초’가 아니라 ‘기지’일 때가 많습니다. 어느 대안도 맞지 않으면 이론 용어이거나 로마자로 쓴 제주 말일 가능성이 높으니 3절 용어집을 확인하세요.

**DeepL로 부족할 때**

- **파파고와 비교하기.** 같은 문단을 파파고에도 넣어 보세요. 파파고는 자연스러운 한국어 문장에 강합니다. 두 번역이 다르면 어려운 문장이니 천천히 읽으세요.
- **대화형 AI에게 물어보기.** Claude, ChatGPT, Gemini에게 끝까지 이해되지 않는 표현만 물어보세요.

```
아래 문단에서 [단어나 표현]은 무슨 뜻인가요? 사전적 뜻, 이 문맥(제주, 강정, 또는 저자가 기대는 이론)에서의 뜻, 한국 학계에서 자주 쓰는 번역어를 알려 주고, 얼마나 확실한지도 말해 주세요. 모르면 모른다고 답해 주세요.

[문단 붙여넣기]
```

**개인정보.** 무료 DeepL은 입력한 내용을 모델 학습에 사용하고, DeepL Pro는 사용하지 않습니다([약관 요약](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html)). 출판된 논문의 한 문단은 괜찮지만, 개인정보나 미공개 구술 자료는 넣지 마세요.

| 도구 | 쓰기 좋은 경우 | 주의할 점 |
| --- | --- | --- |
| DeepL | 문단 번역, 단어를 클릭해 대안 보기 | 무료판은 입력 내용을 학습에 사용, 제주 용어집을 줄 수 없음 |
| 파파고 | 자연스러운 한국어 문장, 두 번째 의견 | 지시나 용어집을 따르지 못함 |
| 구글 번역 | 짧은 표현 빠르게 확인, 오프라인 사용 | 2026년 평가에서 세 도구 중 문맥 번역이 가장 약함([벤치마크](https://github.com/kapitalismho/korean-llm-context-translation-benchmark)) |
| 대화형 AI | 어려운 표현 하나를 설명받기 | 모르는 것도 자신 있게 답할 수 있음 |

## 2. 논문 한 편 번역하기

논문 한 편은 Claude, ChatGPT, Gemini 같은 대화형 AI로 번역하되, 세 가지를 꼭 갖추세요: **학습 사용 끄기, 꼼꼼한 프롬프트, 3절의 용어집**. DeepL과 파파고는 지시나 용어집을 따르지 못하고, 어느 부분이 불확실한지도 알려 주지 않습니다.

검토 단계는 선택이 아니라 필수입니다. 2026년 57개 번역 시스템을 비교한 평가에서, 영어→한국어 번역을 한 번에 끝낸 방식은 모두 기본 품질 기준에도 미달했고, 번역 → 검토 → 수정을 거친 방식만 통과했습니다([Intento, 2026년 10월](https://inten.to/state-of-translation-automation/languages/english-to-korean-translation.html)). 단, 이 평가는 학술 문헌이나 제주 관련 글로 하지 않았습니다.

### 1단계: 학습 사용 끄기

논문을 올리는 것은 그 회사와 사본을 공유하는 것입니다. 올리기 전에 학습 사용을 끄세요([Malwarebytes, 2026년 9월](https://www.malwarebytes.com/blog/news/2026/09/how-to-opt-out-of-ai-chatbot-training)).

- **ChatGPT:** 설정 → 데이터 제어 → ‘모두를 위한 모델 개선’ 끄기
- **Claude:** Settings(설정) → Privacy(개인정보) → ‘Help improve our AI models’(모델 개선에 도움) 끄기
- **Gemini:** Google 계정에서 ‘Gemini 앱 활동’ 끄기

메뉴 이름은 바뀔 수 있으니 가장 비슷한 항목을 찾으세요.

### 2단계: 깨끗한 텍스트 준비하기

1. **PDF를 시험해 보세요.** 한 문단을 복사해 메모장에 붙여 넣었을 때 글자가 제대로 나오면 PDF를 그대로 올려도 됩니다. 깨진 글자나 빈칸이 나오면(스캔본) 모델이 쪽을 이미지로 읽어야 합니다.
2. **스캔본은** 몇 쪽씩 이미지로 보내고, 원문을 먼저 전사한 뒤 번역하게 하세요. 전사문을 원본과 대조할 수 있습니다.
3. **2~4쪽씩 나눠 번역하세요.** 긴 출력에서 모델은 알리지 않고 요약하거나 문단을 합치거나 각주를 빼기 시작합니다.
4. **각주와 표는 따로 번역하세요.**

### 3단계: 프롬프트와 용어집으로 번역하기

새 대화창을 열고 아래 프롬프트를 복사한 뒤, 표시된 곳에 3절의 용어집 상자를 붙여 넣고 한 절을 첨부하거나 붙여 넣으세요.

**프롬프트 A: 번역**

```
다음은 제주도와 강정마을에 관한 영어 학술 문헌입니다. 영어를 잘 읽지 못하는 한국어 독자를 위해 번역해 주세요.

규칙:
- 요약하거나 문단을 합치거나 건너뛰지 말고 전부 충실하게 번역하세요. 원문에 맞춰 문단마다 [1], [2] 번호를 붙이세요.
- 학술 문체(한다체)로 쓰세요.
- 제주의 지명·역사·민속 용어와 이론 용어는 아래 용어집을 따르세요. 로마자로 쓴 제주 말(halmang, simbang 등)은 한글로 되돌리세요.
- 4·3과 해군기지를 가리키는 말은 저자의 입장이 담긴 선택입니다. 중립적인 말로 바꾸지 말고 저자의 말을 그대로 옮기세요.
- 영어 개념어는 처음 나올 때 괄호에 영어 원어를 남기세요. 예: 나타남(appearance).
- 로마자로 된 한국 이름은 성을 앞에 두고 한글로 되돌리되, 확실하지 않으면 [확인 필요: 원문 표기]로 표시하세요.
- 번역 뒤에 확신이 없는 부분을 원문과 함께 모두 나열하세요.

용어집: [용어집 붙여넣기]

본문: [한 절을 붙여넣거나 첨부]
```

### 4단계: 새 대화창에서 검토하기

검토는 **새 대화창**에서 하세요. 같은 대화창에서는 모델이 자기 번역을 감싸는 경향이 있습니다.

**프롬프트 B: 검토와 수정**

```
아래는 영어 원문과 그 한국어 번역입니다. 문단별로 비교해 주세요.

문단 번호와 함께 다음을 나열해 주세요.
1. 빠지거나, 더해지거나, 요약된 부분
2. 오역(이름, 날짜, 숫자, 부정문의 오류 포함)
3. 저자의 정치적·윤리적 입장이 바뀐 곳(예: 저자는 massacre라고 썼는데 ‘사건’으로 옮긴 경우)
4. 용어집을 따르지 않은 용어
5. 한글로 되돌린 한국 이름 중 확인이 필요한 것

그런 다음, 고쳐야 할 문단만 수정한 번역을 주세요.

용어집: [용어집 붙여넣기]
원문: [붙여넣기]
번역: [붙여넣기]
```

### 한국 이름과 옛 로마자 표기

- **영어 문헌은 한국 이름을 서양식 순서로 쓰는 경우가 많습니다.** ‘Seong-nae Kim’은 ‘Kim Seong-nae’와 같은 사람입니다. 모델이 성과 이름을 바꾸어 읽기도 합니다.
- **로마자 이름을 한글로 되돌리는 것은 모델에게 추측입니다.** ‘Kim Seong-nae’는 김성례일 수도, 김성내일 수도 있습니다. KCI나 RISS에서 저자의 한국어 논문을 찾아 확인하세요.
- **2000년대 이전 문헌은 매큔-라이샤워 표기를 씁니다.** Cheju는 제주, Kangjŏng은 강정, Sŏgwip'o는 서귀포, Cheju-do는 제주도, Halla-san은 한라산입니다. 모델이 다른 곳으로 알면 같은 곳이라고 알려 주세요.
- **한국 문헌을 인용한 영어 논문은** 원래 한국어 제목과 인용문을 찾아 쓰는 것이 기계 역번역보다 정확합니다.

## 3. 용어집: 영어 → 한국어

영어 문헌은 제주의 것들을 여러 가지 영어 표현으로 쓰고, 기계 번역은 이를 다시 엉뚱한 한국어로 옮기기 쉽습니다. ‘오류 예’ 칸은 나올 수 있는 잘못을 적은 것이며, 특정 도구로 시험한 결과는 아닙니다.

### 역사와 정치

| 영어 표현 | 한국어 | 오류 예 | 참고 |
| --- | --- | --- | --- |
| Jeju 4·3, April 3rd Incident, Jeju Uprising, Jeju Massacre | 제주 4·3, 4·3사건, 4·3항쟁, 4·3 학살 | 모두 ‘4·3 사건’으로 통일; ‘3월 4일’ | 이름 자체가 논쟁적입니다. 저자의 단어를 그대로 옮기세요. |
| armed insurgents, guerrillas, rebels | 무장대 | ‘반란군’으로 통일 | rebels처럼 저자의 입장이 드러나는 단어는 살려서 옮기세요. |
| suppression forces, counterinsurgency | 토벌대, 토벌 | ‘진압 장교’ | |
| Northwest Youth League | 서북청년회 | ‘북서 청년 동맹’ | |
| scorched-earth campaign | 초토화 작전 | | |
| preventive detention | 예비검속 | ‘예방 구금’ | 1950년 |
| victims, bereaved families | 희생자, 유족 | | |
| the mainland | 육지 | ‘본토’ | 제주에서 한반도를 가리키는 말 |
| Island of World Peace | 세계평화의 섬 | ‘세계 평화 섬’ | 2005년 지정 |

### 강정과 해군기지

| 영어 표현 | 한국어 | 오류 예 | 참고 |
| --- | --- | --- | --- |
| Gangjeong, Kangjung, Kangjŏng | 강정(마을) | ‘강정’ 과자와 혼동 | 서귀포시 |
| Gureombi (rock) | 구럼비 (바위) | ‘구름비’, ‘구르미’ | |
| Jeju naval base | 제주 해군기지 | | 반대하는 쪽이 쓰는 이름 |
| Civilian-Military Complex Port for Beautiful Tourism | 민군복합형 관광미항 | ‘아름다운 관광을 위한 민군 복합 항구’ | 공식 명칭([위키백과](https://en.wikipedia.org/wiki/Jeju_Civilian-Military_Complex_Port_for_Beautiful_Tourism)). 어느 이름을 쓰는지가 입장입니다. |
| Gangjeong Village Association | 강정마을회 | ‘강정 마을 협회’ | |
| life-peace | 생명평화 | ‘삶과 평화’ | 하나의 운동 개념 |
| anti-base movement, struggle | 해군기지 반대 운동, 투쟁 | | struggle은 ‘투쟁’으로 |
| Beomseom | 범섬 | ‘범섬 섬’ | |
| soft coral | 연산호 | ‘부드러운 산호’ | |

### 해녀, 마을, 믿음

| 영어 표현 | 한국어 | 오류 예 | 참고 |
| --- | --- | --- | --- |
| haenyeo, women divers, sea women | 해녀 (잠녀, 잠수) | ‘바다 여성’, ‘여성 잠수부’ | |
| bulteok | 불턱 | | |
| shaman (Jeju), simbang | 심방 | ‘무당’ | 제주 맥락에서는 심방 |
| gut, bonpuri | 굿, 본풀이 | | |
| shrine, dang, bonhyangdang | 당, 본향당, 신당 | ‘사당’, ‘신사’ | |
| halmang, Grandmother (goddess) | 할망 | ‘할머니’ | 예: 설문대할망, 영등할망 |
| samchon | 삼촌 | ‘삼촌(아저씨)’로만 이해 | 성별과 관계없이 이웃 어른 |
| gwendang, kin network | 괸당 | ‘친족망’ | |
| oreum, gotjawal, olle | 오름, 곶자왈, 올레 | ‘기생 화산’ | |
| Jeju language, Jejueo | 제주어 | ‘제주 사투리’ | 저자가 dialect라 썼으면 ‘방언’ |

### 이론 용어

이론 용어는 번역어가 여럿인 경우가 많습니다. 저자가 기대는 이론가(아렌트, 푸코, 아감벤 등)의 한국어 번역본이 있으면 그 책의 말을 따르세요. 아래는 흔히 쓰는 번역어입니다.

| 영어 | 흔한 번역어 | 주의 |
| --- | --- | --- |
| militarization / demilitarization / militarism | 군사화 / 탈군사화 / 군사주의 | |
| securitization | 안보화 | |
| decolonization / settler colonialism | 탈식민화 / 정착민 식민주의 | |
| state violence / transitional justice | 국가폭력 / 이행기 정의 | |
| biopolitics / necropolitics | 생명정치 / 죽음정치(네크로폴리틱스) | |
| state of exception / bare life | 예외상태 / 벌거벗은 생명 | |
| affect | 정동 | ‘영향’으로 오역하기 쉬움 |
| appearance, space of appearance (Arendt) | 나타남, 출현의 공간 | ‘외모’로 오역; 번역본마다 다름 |
| place / space / sense of place | 장소 / 공간 / 장소감 | place와 space를 구별해 옮기세요 |
| phenomenology | 현상학 | |
| subaltern | 서발턴 | |
| postmemory / trauma / mourning | 포스트메모리(후기억) / 트라우마 / 애도 | |
| testimony | 증언 | |
| Indigenous | 선주민, 원주민 | 저자의 맥락에 따라 |
| commons | 공유지, 커먼즈 | |

### 프롬프트에 붙여 넣을 용어집

```
Jeju 4·3 / April 3rd Incident / Jeju Uprising / Jeju Massacre = 제주 4·3 / 4·3사건 / 4·3항쟁 / 4·3 학살 (저자의 단어를 그대로)
armed insurgents = 무장대; suppression forces = 토벌대; Northwest Youth League = 서북청년회
scorched-earth campaign = 초토화 작전; preventive detention = 예비검속; the mainland = 육지
Gangjeong = 강정(마을); Gureombi = 구럼비; Beomseom = 범섬; soft coral = 연산호
Civilian-Military Complex Port for Beautiful Tourism = 민군복합형 관광미항; naval base = 해군기지
Gangjeong Village Association = 강정마을회; life-peace = 생명평화; struggle = 투쟁
haenyeo / women divers / sea women = 해녀; shaman(Jeju) / simbang = 심방; gut = 굿; bonpuri = 본풀이
dang / shrine = 당; halmang / Grandmother(goddess) = 할망; samchon = 삼촌; gwendang = 괸당
oreum = 오름; gotjawal = 곶자왈; Jejueo = 제주어
militarization = 군사화; demilitarization = 탈군사화; decolonization = 탈식민화; state violence = 국가폭력
affect = 정동; appearance(Arendt) = 나타남; place = 장소; space = 공간; necropolitics = 죽음정치
```

## 4. 한계와 검토

기계 번역은 자료가 필요한지 판단하고 논지를 따라가기에는 충분합니다. 하지만 원문과 대조하지 않고 인용하거나 출판할 수는 없습니다.

**자주 생기는 문제**

- **매끄럽지만 틀린 문장.** AI 번역은 틀려도 자연스럽게 읽혀서 오류를 알아채기 어렵습니다.
- **조용한 누락.** 문단, 각주, 유보 표현(perhaps, some villagers)이 특히 긴 글에서 사라집니다.
- **중립화된 입장.** massacre가 ‘사건’으로, struggle이 ‘시위’로 바뀝니다.
- **바뀐 세부 사항.** 이름, 날짜, 숫자, 출처가 바뀌거나 지어내지기도 합니다. 스캔 품질이 나쁠 때 더 심합니다.
- **이론 용어의 일상어 번역.** affect가 ‘영향’으로, appearance가 ‘외모’로 옮겨집니다. 3절을 참고하세요.
- **한글 이름 추측.** 로마자 이름을 한글로 되돌릴 때 틀리기 쉽습니다.

**인용하기 전에 확인할 것**

- 문단 수가 원문과 같다.
- 이름, 날짜, 숫자가 원문과 같다.
- 부정과 유보 표현(not, may, perhaps)이 살아 있다.
- 용어집을 따랐고, 4·3과 기지에 대한 저자의 말이 그대로다.
- 한글 이름을 KCI나 RISS 등에서 확인했다.
- 새 대화창에서 프롬프트 B로 검토했고, 찾은 문제를 고쳤다.
- 인용할 부분은 두 언어를 모두 읽는 사람이 원문과 대조했다.

인용할 때는 원서를 출처로 밝히고 번역이 기계 번역을 바탕으로 한 것임을 적어 주세요. 예: (Kim 2008, 45; 기계 번역을 바탕으로 한 필자 번역).

## 5. 개인정보와 공유

번역할 논문 대부분은 저자나 출판사의 저작권이 있고, 어떤 자료에는 살아 있는 사람의 이름이 나옵니다. 두 가지를 주의해 주세요.

- **AI 서비스에 올리는 것은 그 회사와 공유하는 것입니다.** 먼저 학습 사용을 끄세요(2절 1단계). 논문 전체를 번역한다면 학습에 쓰지 않는 유료 요금제가 더 좋습니다. 책 한 권을 통째로 올리지는 마세요.
- **사람들의 이름과 이야기를 조심히 다루세요.** 구술 자료, 4·3 증언, 체포·재판 기록에는 살아 있는 사람과 가족의 이름이 나옵니다. 미공개 인터뷰나 개인 기록은 어떤 번역 서비스에도 올리지 마세요. 무료 DeepL 약관은 개인정보가 담긴 텍스트의 번역을 금지합니다([약관 요약](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html)).

## 출처

- [Intento, State of Translation Automation 2026: English to Korean](https://inten.to/state-of-translation-automation/languages/english-to-korean-translation.html) (2026년 10월)
- [한국어 문맥 번역 벤치마크](https://github.com/kapitalismho/korean-llm-context-translation-benchmark) (2026년 11월)
- [DeepL 고객지원: 번역기의 대안 기능](https://support.deepl.com/hc/articles/4407359201938)
- [Braindetox: 구글 번역·DeepL·파파고·ChatGPT의 공식 제한과 데이터 처리](https://braindetox.kr/en/posts/ai_translation_tools_official_compare.html) (2026년 11월)
- [Malwarebytes: AI 챗봇 학습 거부 방법](https://www.malwarebytes.com/blog/news/2026/09/how-to-opt-out-of-ai-chatbot-training) (2026년 9월)
- [위키백과: 제주 민군복합형 관광미항](https://en.wikipedia.org/wiki/Jeju_Civilian-Military_Complex_Port_for_Beautiful_Tourism)
