# 考研 / 雅思 / 托福核心词扩展规范

本文件用于给现有 360 词库补充考试核心词。字段、音标、词根、例句的质量要求与 `content/CONTENT_SPEC.md` 完全一致；本文件只规定批次、词根和考试标签。

## 通用要求

- 每批 **50 个不同的英文单词**，10 个词根/词缀，每个 5 个词。
- 单词必须属于对应考试的核心/高频词，优先选考试阅读、写作常见词。
- **不得使用 `data/words.json` 中已有的单词**；同一批内也不得重复。
- 每条必须包含以下字段：

```json
{
  "word": "migrate",
  "ipa": "/ˈmaɪɡreɪt/",
  "pos": "v.",
  "meaning": "迁移；移居",
  "root": "migr = 移动",
  "root_parts": [
    {"part": "-migr-", "meaning": "移动"},
    {"part": "-ate", "meaning": "动词后缀"}
  ],
  "root_note": "migr（移动）+ ate（动词）→ 从一个地方移到另一个地方 → 迁移。",
  "phrase": "Many birds migrate south in winter.",
  "phrase_ipa": "/ˈmɛni bɝdz ˈmaɪɡreɪt saʊθ ɪn ˈwɪntɚ/",
  "phrase_cn": "许多鸟在冬天向南迁徙。",
  "level": "考研",
  "exam": "考研",
  "root_family": "migr"
}
```

- `exam` 只能是 `考研` / `雅思` / `托福`，与本批要求一致。
- `level` 与 `exam` 相同。
- `root_family` 填本批指定的词根/词缀（不带中文），例如 `migr`、`plic`。
- `phrase` 4–10 个词，必须包含目标词或其变形。
- `phrase_ipa` 覆盖整句，美式音标，斜杠包裹。
- `root_note` 60 字以内，必须讲清“部件含义 → 单词含义”。
- `meaning` 22 个汉字以内。

## 第 1 批：考研（一）

考试：`考研`

词根/词缀：

- `migr`（移动）：migrate / immigrant / emigrate / migration / migratory
- `plic`（折叠/重叠）：complicate / explicit / implicit / replicate / duplicate
- `ply`（折叠/应用）：apply / imply / reply / supply / multiply
- `trib`（给予/分配）：contribute / distribute / attribute / tribute / retribution
- `serv`（服务/保存）：preserve / reserve / observe / deserve / servant
- `sign`（标记）：signal / design / significant / assign / designate
- `tort`（扭曲）：distort / torture / retort / extort / tortuous
- `mand`（命令）：command / demand / mandate / recommend / mandatory
- `not`（知道/标记）：notify / notice / notable / notion / notorious
- `nov`（新）：novel / innovate / renovate / novice / novelty

## 第 2 批：考研（二）

考试：`考研`

- `nom/nym`（名字）：nominate / anonymous / synonym / antonym / pseudonym
- `voc/vok`（叫/声音）：vocal / invoke / provoke / advocate / vociferous
- `clam/claim`（喊）：exclaim / proclaim / acclaim / claim / clamor
- `son`（声音）：sonic / resonance / dissonance / sonorous / ultrasonic
- `tact/tang`（触摸）：contact / tangible / tactile / contagious / intact
- `manu`（手）：manual / manufacture / manuscript / maneuver / emancipate
- `ambul`（走）：ambulance / amble / ambulatory / preamble / somnambulist
- `bell`（战争）：rebellion / belligerent / bellicose / antebellum / bellicosity
- `pac`（和平）：pacific / pacify / pacifist / pact / pacifism
- `milit`（士兵/战争）：military / militia / militant / militarism / demilitarize

## 第 3 批：雅思（一）

考试：`雅思`

- `domin`（统治）：dominate / dominant / dominion / predominate / domain
- `reg/rect`（统治/直）：regular / regulate / regime / correct / direct
- `jur/jud`（法律/判断）：judge / jury / jurisdiction / judicial / prejudice
- `leg`（法律/读）：legal / legislate / legitimate / privilege / delegate
- `test`（证明）：testify / testimony / contest / protest / attest
- `prob`（证明/检验）：probable / prove / approve / reprove / probation
- `firm`（坚固）：firm / confirm / affirm / infirm / firmament
- `fort`（强）：fortify / fortress / comfort / effort / fortitude
- `val`（价值/强）：value / valid / prevail / evaluate / equivalent
- `pot`（能力）：potential / potent / omnipotent / potency / impotent

## 第 4 批：雅思（二）

考试：`雅思`

- `dyn`（力）：dynamic / dynasty / dynamo / dynamite / aerodynamic
- `labor`（劳动）：labor / laboratory / collaborate / elaborate / laborious
- `oper`（工作）：operate / cooperate / opera / operation / operative
- `mechan`（机器）：machine / mechanic / mechanism / mechanize / mechanics
- `techn`（技艺）：technique / technology / technical / technician / polytechnic
- `art`（技艺）：art / artist / artificial / artifact / artisan
- `cultur`（耕作/文化）：culture / agriculture / horticulture / cultural / cultivate
- `agri`（田地）：agriculture / agrarian / agribusiness / agrochemical / agronomy
- `numer`（数）：numerical / numerous / enumerate / innumerable / numerology
- `flor`（花）：flower / floral / florist / flourish / flora

## 第 5 批：托福（一）

考试：`托福`

- `foli`（叶）：foliage / folio / portfolio / defoliate / foliaceous
- `herb`（草）：herb / herbal / herbicide / herbivore / herbaceous
- `vor`（吃）：carnivore / herbivore / omnivore / voracious / devour
- `mont`（山）：mountain / montage / monument / amount / surmount
- `terr`（土地）：terrain / territory / terrestrial / extraterrestrial / subterranean
- `carn`（肉）：carnivore / carnivorous / carnage / carnal / incarnate
- `ov`（蛋）：ovum / oval / ovary / oviparous / ovulate
- `somn`（睡）：insomnia / somnolent / somnambulist / somniloquy / somniferous
- `avi`（鸟）：aviation / aviator / aviary / avian / avionics
- `anthrop`（人）：anthropology / philanthropy / misanthrope / anthropomorphic / anthropoid

## 第 6 批：托福（二）

考试：`托福`

- `dem`（人民）：democracy / demographic / epidemic / endemic / demagogue
- `popul`（人民）：population / popular / populate / populous / populism
- `civ`（公民）：civil / civilian / civilization / civic / civility
- `soci`（社会）：social / society / associate / sociology / sociable
- `famil`（家庭）：family / familiar / familiarity / familiarize / familial
- `matr`（母）：maternal / maternity / matriarch / matrix / matrimony
- `geront`（老人）：gerontology / geriatric / gerontocracy / gerontologist / gerontic
- `gyn`（女）：gynecology / misogyny / gynecologist / androgynous / gynarchy
- `andr`（男）：android / androgen / misandry / polyandry / androcentric
- `gam`（婚姻）：monogamy / polygamy / bigamy / gamete / exogamy
