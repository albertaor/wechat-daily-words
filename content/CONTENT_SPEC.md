# 晨间三十词 · 词库编写规范

你是一位资深英语词汇编辑，为中文英语学习者编写“词根记忆法”词库。最终产物是 12 批、每批 30 个词条，合计 360 个词。每个指定词根/词缀写 3 个不同的英文单词。

## 词条字段

每个词条必须是一个 JSON 对象，字段如下：

| 字段 | 类型 | 要求 |
|---|---|---|
| `word` | string | 小写英文基础形式，4–14 个字母，常见 CET-4/CET-6/考研/雅思词 |
| `ipa` | string | 美式音标，斜杠包裹，必须有重音符号，如 `/ˈæspekt/` |
| `pos` | string | `n.` / `v.` / `adj.` / `adv.` 等 |
| `meaning` | string | 简洁中文释义，不超过 22 个汉字 |
| `root` | string | 词根/词缀简短标注，如 `spect = 看`；两个词根用 `；` 分隔 |
| `root_parts` | array | 2–4 项，每项 `{"part": "...", "meaning": "..."}`；前缀写 `re-`，词根写 `-spect-`，后缀写 `-ion` |
| `root_note` | string | 60 字以内，讲清“部件含义 → 单词含义”的记忆逻辑，不要空话 |
| `phrase` | string | 4–10 个英文词的自然短语/短句，必须包含该词或其变形 |
| `phrase_ipa` | string | 整句美式音标，斜杠包裹；按词标重音，词间空格 |
| `phrase_cn` | string | 短语/短句的准确中文翻译 |
| `level` | string | `CET4` / `CET6` / `考研` / `雅思` 之一 |

示例（仅示范质量，不要照抄）：

```json
{
  "word": "carnivore",
  "ipa": "/ˈkɑːrnɪvɔːr/",
  "pos": "n.",
  "meaning": "食肉动物",
  "root": "carn = 肉；vor = 吃",
  "root_parts": [
    {"part": "carn-", "meaning": "肉"},
    {"part": "-vor-", "meaning": "吃"},
    {"part": "-e", "meaning": "名词后缀"}
  ],
  "root_note": "carn（肉）+ vor（吃）+ e → 吃肉的动物，即食肉动物。",
  "phrase": "A lion is a fierce carnivore.",
  "phrase_ipa": "/ə ˈlaɪən ɪz ə fɪrs ˈkɑːrnɪvɔːr/",
  "phrase_cn": "狮子是凶猛的食肉动物。",
  "level": "CET6"
}
```

## 硬性规则

1. 每个单词必须真正含有指定词根/词缀，现代词义能通过词根逻辑解释；不要硬套。
2. 每个词根恰好 3 个不同单词；整批恰好 30 个，不重复。优先使用下面给出的建议词；若某词过偏或不合适，可换同词根更常见的词。
3. 不要专有名词、缩写、生僻学术词；不要 `sample`、`example` 等占位词。
4. `phrase` 要像真人会说的话，不要生硬搭配；必须包含目标词或其变形（如复数、过去式）。
5. `phrase_ipa` 要覆盖整句，不能只写目标词；使用美式音标，重音符号不能少。
6. `root_note` 要具体，例如“re（回）+ spect（看）→ 回头再看 → 尊重”，不要写“帮助记忆”这类空话。
7. 输出前自检：30 条、每词根 3 条、字段齐全、IPA 有斜杠、短语含目标词、JSON 合法。

## 第 1 批：spect / vis / aud / dict / loqu / scrib / graph / phon / log / liter

- spect（看）：inspect / respect / spectator
- vis/vid（看）：visible / video / evidence
- aud（听）：audience / audio / audit
- dict（说）：dictate / dictionary / verdict
- loqu/locut（说）：eloquent / colloquial / soliloquy
- scrib/script（写）：describe / prescribe / transcript
- graph（写/画）：paragraph / photograph / graphic
- phon（声音）：telephone / microphone / symphony
- log（言语/理性）：logic / logistics / analogy
- liter（文字）：literature / literal / literacy

## 第 2 批：port / fer / duc / mit / ject / tract / pel / press / ten / cap

- port（携带）：import / export / portable
- fer（带来）：offer / refer / fertile
- duc/duct（引导）：conduct / introduce / reduce
- mit/miss（送）：submit / transmit / dismiss
- ject（扔）：reject / object / inject
- tract（拉）：attract / contract / distract
- pel/puls（推）：compel / expel / impulse
- press（压）：express / pressure / compress
- ten/tain（握持）：contain / maintain / tenant
- cap/cept/ceive（拿/抓）：accept / receive / capture

## 第 3 批：struct / form / morph / fac / cre / gen / nat / par / pos / sum

- struct（建造）：construct / structure / instruct
- form（形状）：reform / conform / deform
- morph（形态）：amorphous / morphology / anthropomorphic
- fac/fect（做）：effect / perfect / infect
- cre/cret（生长）：create / increase / concrete
- gen（产生）：generate / genetic / generous
- nat（出生）：native / natural / nation
- par（准备）：prepare / repair / parade
- pos/pon（放置）：compose / deposit / opponent
- sum/sumpt（拿/取）：assume / consume / resume

## 第 4 批：man / ped / corp / dent / derm / cardi / bio / viv / mort / anim

- man（手）：manual / manage / manipulate
- ped/pod（脚）：pedestrian / pedal / tripod
- corp（身体）：corporation / corpse / corporal
- dent（牙）：dental / dentist / indent
- derm（皮肤）：dermatology / epidermis / hypodermic
- cardi（心）：cardiac / cardiology / cardiovascular
- bio（生命）：biology / biography / biosphere
- viv/vit（生命）：survive / vital / revive
- mort（死）：mortal / mortgage / immortal
- anim（生命/精神）：animal / animate / unanimous

## 第 5 批：psych / soph / phil / theo / arch / cracy / geo / terr / aqu / hydr

- psych（心灵）：psychology / psychic / psychiatry
- soph（智慧）：sophisticated / sophomore / sophistry
- phil（爱）：philanthropy / bibliophile / philosophy
- theo（神）：theology / atheist / theory
- arch（统治/首领）：architect / archaeology / monarchy
- cracy/crat（统治）：democracy / bureaucracy / aristocrat
- geo（地）：geography / geology / geometry
- terr（土地）：territory / terrain / terrestrial
- aqu（水）：aquarium / aquatic / aqueduct
- hydr（水）：hydrogen / hydrate / dehydrate

## 第 6 批：mar / sol / lun / astro / cosm / chron / tempor / ann / noct / path

- mar（海）：marine / maritime / marina
- sol（太阳）：solar / solstice / parasol
- lun（月亮）：lunar / lunatic / lunacy
- astro（星）：astronomy / astronaut / asteroid
- cosm（宇宙）：cosmos / cosmic / cosmopolitan
- chron（时间）：chronic / synchronize / chronology
- tempor（时间）：temporary / contemporary / tempo
- ann/enn（年）：annual / anniversary / perennial
- noct/nox（夜）：nocturnal / equinox / nocturne
- path（感情/疾病）：pathology / apathy / empathize

## 第 7 批：sens / cur / pre / post / ante / retro / pro / re / sub / super

- sens/sent（感觉）：sense / sentiment / sensitive
- cur（关心）：curious / secure / accurate
- pre（前）：predict / preserve / prejudice
- post（后）：postpone / postwar / posterior
- ante（前）：anticipate / anterior / antecedent
- retro（后）：retrospect / retroactive / retrograde
- pro（向前）：promote / proceed / protect
- re（回/再）：return / review / recover
- sub（下）：submarine / submit / substitute
- super（上）：superior / supervise / supernatural

## 第 8 批：trans / inter / intra / extra / circum / contra / anti / syn / dia / para

- trans（跨越）：transport / transform / translate
- inter（之间）：international / interfere / intervene
- intra（内部）：intranet / intravenous / intramural
- extra（外部）：extraordinary / extract / extracurricular
- circum（周围）：circumstance / circumference / circumvent
- contra（反对）：contradict / contrast / contravene
- anti（反对）：antibiotic / antisocial / antagonist
- syn/sym（一起）：synonym / sympathy / synthesis
- dia（穿过）：dialogue / diameter / diagnose
- para（旁边）：parallel / parasite / paradox

## 第 9 批：meta / hyper / hypo / mono / bi / tri / multi / semi / equ / omni

- meta（超越）：metaphor / metabolism / metamorphosis
- hyper（过度）：hyperactive / hypertension / hyperbole
- hypo（下/不足）：hypothesis / hypocrisy / hypothermia
- mono（一）：monopoly / monologue / monotonous
- bi（二）：bilingual / bicycle / bilateral
- tri（三）：triangle / trilogy / triple
- multi（多）：multiple / multimedia / multicultural
- semi（半）：semicircle / semifinal / semicolon
- equ（相等）：equal / equivalent / equilibrium
- omni（全部）：omnipotent / omniscient / omnipresent

## 第 10 批：bene / mal / magn / min / micro / macro / cred / fid / tend / vert

- bene（好）：benefit / benevolent / benefactor
- mal（坏）：malicious / malnutrition / malfunction
- magn（大）：magnitude / magnify / magnificent
- min（小）：minimum / diminish / miniature
- micro（小）：microscope / microwave / microorganism
- macro（大）：macroeconomics / macroscopic / macrocosm
- cred（相信）：credit / credible / incredible
- fid（信任）：confident / fidelity / infidel
- tend/tens（伸展）：extend / tension / tendency
- vert/vers（转）：convert / reverse / versatile

## 第 11 批：flect / rupt / fract / junct / sect / cid / grad / sequ / flu / voc

- flect/flex（弯曲）：reflect / flexible / deflect
- rupt（断裂）：interrupt / erupt / bankrupt
- fract/frag（破碎）：fracture / fragment / fragile
- junct（连接）：junction / conjunction / adjacent
- sect（切）：section / insect / dissect
- cid/cis（切/决定）：decide / precise / incision
- grad/gress（走）：gradual / progress / aggressive
- sequ/secut（跟随）：sequence / consequence / consecutive
- flu/flux（流）：fluent / influence / fluctuate
- voc/vok（叫/声音）：vocal / invoke / provoke

## 第 12 批：nom / clam / tact / manu / bell / pac / jud / test / fort / val

- nom/nym（名字）：nominal / anonymous / nominate
- clam/claim（喊）：exclaim / proclaim / claim
- tact/tang（触摸）：contact / tangible / tactile
- manu（手）：manufacture / manuscript / maneuver
- bell（战争）：rebellion / belligerent / bellicose
- pac（和平）：pacific / pacify / pacifist
- jud/jur（法律/判断）：judge / jury / jurisdiction
- test（证明）：testify / testimony / contest
- fort（强）：fortify / fortress / comfort
- val（价值/强）：value / valid / prevail
