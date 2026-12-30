# 文档与 Wiki 同步记录

当前状态（2026-12-30）：`docs/zhCN/` 已完成 Phase 1 结构同步、Phase 2 D1—D3 与 Phase 4 复查；插件 `esr-wiki-overlay` 的 `ui-strings.txt`、`cube-wiki-data.txt`、`wiki-data.txt` 已完成 Phase 3 W1—W3 与 Phase 4 复查；上游 `3.4.02` 已合并，三个遗留页已删除。docs 审计为 **0 error / 14 warning**（仅 `unique_weapons.htm` 14 条上游锚点缺失），wiki 审计为 **0 error / 0 warning**。各节历史完成记录与逐项细节见 `i18n/completed.md`，当前待确认项见文末“未完成 / 待确认”。

## 术语表与官方复核（2026-12-29 补充）

- **职业与进阶职业**：按官方 `i18n/official/3.4.95041/` 与游戏 `AscendancyName*` 统一 15 个进阶职业名；升华石物品名按同一词根修正（剑术大师升华石、血魔法师升华石、铁矢升华石、破命者升华石、法力守望者升华石、灵魂守望者升华石、造世者升华石、觉醒者升华石、游牧民升华石等）；`docs-terms.csv` 原 20 项 `provisional` 已全部锁定，`glossary.csv` 扩充至 521 条。
- **51 项 provisional 术语复核（2026-12-29）**：`glossary.csv` 的 51 条 `provisional` 已全部锁定（现 locked 521、provisional 0）；`ModStr3m` 改为“撕裂伤口”并登记 `overrides.csv`，`ModStr1k` 统一为“冰霜抗性”并同步 `docs/zhCN` 与插件，`Skillname243` 按 ESR 改名清理为 `Primal Savagery`，`Skillname377`/`Skillname386` 因官方 3.4.95041 无对应分别统一为“神性”“古神风暴”。
- **Super Unique**：官方 3.4.95041 无 `Super Unique` 词条，ESR `strings` 也无对应 Key；`docs/zhCN` 与插件统一为“超级精英”（旧译“超级暗金”禁用）。
- **Act 1–5**：官方 `ui.json`/`quests.json`/`presence-states.json` 用“第一幕–第五幕”，`levels.json` 的 `act1` 为“一幕”；确认中文词根为“幕”而非“章节”，`docs/zhCN` 与插件统一为“第某幕”（中文数字）。
- **符文**：按 `item-runes.json` 与 `glossary.csv` 的 94 条锁定符文核对；`docs/zhCN` 与插件无旧符文名残留（旧 `I 符文`/`El 符文`/`月亮符文` 仅在 HTML `value`/`data-*` 内部筛选键中保留，避免破坏页面脚本）；`docs/zhCN` 的“汉字符文”改为“元素符文”，`暗金大符文` 改为“暗金巨型神符”，`套裝` 统一为“套装”。
- **残留职业称谓**：官方无“女巫专属技能/女巫技能等级”这类第二译法；`item-modifiers.json` 的 `u38desc` 改为“巫师专属技能”，`docs/zhCN/Eastern Sun Resurrected Cube Recipes.html` 10 处与 `wiki-data.txt` 9 处“女巫技能等级”改为“巫师技能等级”；保留专名“女巫猎人”“女巫之眼”及怪物名。

## 符文名（`docs/zhCN/gems.htm`，D1 已完成）

| 文档文本 | 游戏内文本 | 说明 |
|---|---|---|
| 金属符文 | 金符文 | 五行体系 `Fire/Water/Wood/Metal/Earth` 中 `Metal` 作“金” |
| 土之符文 | 土符文 | 概念统一去“之” |
| 神之符文 | 神符文 | 同上 |
| 无 `Heaven Rune` 中文条目 | 天符文 | D1 已按游戏文本补充 `天 符文` 条目 |

## 宝石品级（`docs/zhCN/gems.htm`，D1 已完成）

| 文档文本 | 游戏内文本 | 说明 |
|---|---|---|
| 瑕疵的（Blemished） | 莹润的 | Blemished 为 ESR 新增第 5 品级，文档沿用旧的“瑕疵的” |
| 缺 `有瑕疵的`（Flawed） | 有瑕疵的 | D1 已按游戏文本写入 |
| 缺 `无瑕的`（Flawless） | 无瑕的 | D1 已按游戏文本写入 |

## 水晶/原石品级前缀（`docs/zhCN/gems.htm`，D1 已完成）

| 文档文本 | 游戏内文本 | 说明 |
|---|---|---|
| 缺陷（16 处） | 有瑕疵的 | Flawed 水晶统一为宝石体系前缀 |
| 碎裂XX | 碎裂的XX | Chipped 水晶补“的” |

## 概念符文（`docs/zhCN/gems.htm`，D1 已完成）

| 文档文本 | 游戏内文本 | 说明 |
|---|---|---|
| 月亮符文 | 月 符文 | 与图标单字一致 |
| 太阳符文 | 日 符文 | 同上 |
| 雷霆符文 | 雷 符文 | 同上 |
| 生命符文 | 生 符文 | 同上 |
| 死亡符文 | 死 符文 | 同上 |
| 火/水/木/金/土/天/神符文 | X 符文 | 单字后补空格 |

## 赫拉迪姆魔盒（`docs/zhCN/` 多处；D1 已修正 Cube Recipes、unique_armors、unique_weapons，D2 已修正 special_crafting_outcomes，D3 已修正 drop-finder；原 `anointments.htm` 已于 2026-12-30 删除）

| 文档文本 | 游戏内文本 | 位置示例 |
|---|---|---|
| 赫拉迪姆方块配方 | 赫拉迪姆魔盒配方 | `unique_armors.htm` |
| 方块材料、方块试剂、放入方块 | 魔盒材料、魔盒试剂、放入魔盒 | `Eastern Sun Resurrected Cube Recipes.html`、`special_crafting_outcomes.htm` |

`specializations.htm` 的“神秘超立方体”对应 Mystical Tesseract，非魔盒，无需改。

## 插件 wiki 文本（`d2rloader/plugins/esr-wiki-overlay/locales/zhCN/`）

`esr-wiki-overlay` 的 `ui-strings.txt`、`cube-wiki-data.txt`、`wiki-data.txt` 已分别在 Phase 3 W1/W2/W3 修正（`i18n_wiki_check.py` 0 error/0 warning）；下表为历史差异及完成后的计数。

### 兑换券（2026-12-28 已改游戏文本；W1 已修 `ui-strings.txt`）

| wiki 旧文本 | 游戏内文本 | wiki-data.txt | cube-wiki-data.txt | ui-strings.txt |
|---|---|---:|---:|---:|
| 优惠券 | 兑换券 | 0 | 0 | 0 |

### 十字弓与剥皮者之皮（2026-12-28 已改游戏文本）

| wiki 旧文本 | 游戏内文本 | wiki-data.txt | cube-wiki-data.txt | ui-strings.txt |
|---|---|---:|---:|---:|
| 十字弓 | 弩 | 0 | 0 | 0 |
| 剥皮者之皮 | 剥离者之皮 | 0 | 0 | 0 |

### Phase 3 W2（`cube-wiki-data.txt` 已完成）

`cube-wiki-data.txt` 的旧译、符文名、未译英文与套装底材转换名称已修正；下表为 W2 修正前后的字面计数。`合成` 与 `城镇传送卷轴` 为锁定术语，按语境保留；`护符` 的剩余计数均为 Amulet（Charm 已改为神符）。

| 项目 | 修正前 | 修正后 | 说明 |
|---|---:|---:|---|
| 优惠券 | 27 | 0 | → 兑换券 |
| 十字弓 | 25 | 0 | → 弩 |
| 方块 | 2 | 0 | → 魔盒 |
| 护身符 | 125 | 0 | Amulet→护符，Charm→神符 |
| 护符（旧 Charm） | 14 | 0 | → 神符；现 115 处护符均为 Amulet |
| 城镇传送卷轴 | 6 | 6 | 锁定术语；cubemain 对应 `tsc`，Tome 对应 `城镇传送之书` |
| 合成 | 51 | 52 | `Craft` 锁定为合成（含 W2 新说明 1 处）；`Transmute` 使用重塑 |
| 扩充 / 菁英 / 瑕疵 | 44 / 29 / 30 | 0 / 0 / 0 | → 优异 / 精英 / 莹润的 |
| 古代解读者 / 古老的解码者 | 38 / 44 | 0 / 0 | → 古代解密者 |
| 贴纸 / 随机牌 / 钵金 / 堕落 / 机率 | 6 / 5 / 8 / 2 / 17 | 0 / 0 / 0 / 0 / 0 | → 贴花 / 野牌 / 额甲 / 腐化 / 几率 |
| 套裝 | 41 | 0 | → 套装 |

### Phase 3 W3（`wiki-data.txt` 已完成）

`wiki-data.txt` 的 15 个网站页面按 `locale_align` 节点对齐规则从修正后的 `docs/zhCN` 重建，welcome 手工校正，ias-calculator 通过 `ui-strings.txt` 与页面文本校正。17 个 PAGE 不变，ENTRY 150、BLOCK 4627 计数与当前持平；颜色码、`\x1e`/`\x1f` 控制符及行/列结构均与英文基准一致。旧译、符文名、未译英文与混合英文已清理，`i18n_wiki_check.py` 由 16168 warning 降至 0。

### 新增底材与神话底材（游戏文本与底材页已完成；历史底材旧称已清理，4 处平衡斧提示已修正）

`docs/zhCN/` 的 `armors.htm`、`weapons.htm` 已在 Phase 2 D2 按游戏文本同步底材名与分类标签，并同步 `sets.htm`、`unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 中指向底材页的链接文本。下表已按 2026-12-29 当前插件文件重新统计；`wiki-data`、`cube-wiki`、`ui-strings` 列为当前字面计数（包括新名称中的子串命中与仍为现行名称的底材，见下表后的说明）。D2 之后残留的 `斗蓬`、`灵魂之冠`、`军用盾牌`、`游侠靴子`、`泰坦靴子`、`荆棘盾牌`、`可怜的镰刀`、`黄铜拳套`、`伟大的权杖`、`部落斧`、`堡垒盾牌`、`仪式盾牌`、`神话古代碎片长矛`、`地狱之剑`、`刀剑` 已清理；`仪式匕首 (nrd)`、`天使权杖`（0gp）与`平衡斧` 等歧义项按上下文清理。

| Key | enUS | wiki 旧文本 | 游戏内新文本 | wiki-data | cube-wiki | ui-strings |
|---|---|---|---|---:|---:|---:|
| `yap` | Hood | 兜帽 | 头罩 | 0 | 0 | 0 |
| `ykp` | Fedora | 费多拉 | 费多拉帽 | 3 | 0 | 0 |
| `yrn` | Royal Crown | 皇家皇冠 | 皇家王冠 | 0 | 0 | 0 |
| `ysk` | Devil Mask | 魔鬼面具 | 魔鬼面甲 | 0 | 0 | 0 |
| `yui` | Padded Armor | 衬垫盔甲 | 衬垫甲 | 0 | 0 | 0 |
| `ytu` | Gemstoned Armor | 宝石铸造的盔甲 | 宝石铸甲 | 0 | 0 | 0 |
| `ycl` | Dragon Scale | 龙鳞 | 龙鳞甲 | 4 | 0 | 0 |
| `yhn` | Chain Shirt | 链甲衫 | 锁链甲衫 | 3 | 0 | 0 |
| `ypl` | Demon Fleece | 恶魔羊毛 | 恶魔羊绒皮甲 | 0 | 0 | 0 |
| `ylt` | Plated Cuirass | 铠甲胸甲 | 板甲胸甲 | 0 | 0 | 0 |
| `yld` | Combat Plate | 战斗铠甲 | 战斗板甲 | 0 | 0 | 0 |
| `yth` | Royal Armor | 皇家盔甲 | 皇家铠甲 | 0 | 0 | 0 |
| `yul` | Ceremonial Armor | 仪式盔甲 | 仪式铠甲 | 0 | 0 | 0 |
| `yar` | Archaic Armor | 古代盔甲 | 远古甲 | 0 | 0 | 0 |
| `ytp` | Archmage Plate | 大法师铠甲 | 大法师板甲 | 0 | 0 | 0 |
| `yml` | Desert Shield | 沙漠之盾 | 沙漠盾 | 0 | 0 | 0 |
| `yit` | Military Shield | 军用盾牌 | 军用盾 | 0 | 0 | 0 |
| `yow` | Royal Guard | 皇家卫队 | 皇家卫盾 | 0 | 0 | 0 |
| `yts` | Body Shield | 身体护盾 | 身体盾 | 0 | 0 | 0 |
| `ylg` | Spellcaster Gloves | 法术施展者手套 | 施法者手套 | 0 | 0 | 0 |
| `yvg` | Viper Hands | 毒蛇之手 | 毒蛇护手 | 0 | 0 | 0 |
| `ylb` | Rogue Boots | 游侠靴子 | 游侠靴 | 0 | 0 | 0 |
| `yhb` | Titan Boots | 泰坦靴子 | 泰坦靴 | 0 | 0 | 0 |
| `alb` | Hemp Band | 麻带 | 麻腰带 | 0 | 0 | 0 |
| `yh9` | Demon Skull | 恶魔头骨 | 恶魔颅骨 | 0 | 0 | 0 |
| `ysh` | Demon Shield | 恶魔之盾 | 恶魔盾 | 0 | 0 | 0 |
| `ypk` | Thorned Shield | 荆棘盾牌 | 荆棘盾 | 0 | 0 | 0 |
| `cix` | Hachigane | 哈奇甘 | 额甲 | 0 | 0 | 0 |
| `eht` | Spirit Crown | 灵魂之冠 | 灵魂王冠 | 0 | 0 | 0 |
| `xht` | Ethereal Crown | 虚无之冠 | 虚无王冠 | 0 | 0 | 0 |
| `xdw` | Dwarven Faceguard | 矮人面甲 | 矮人护面甲 | 0 | 0 | 0 |
| `clk` | Cloak | 斗蓬 | 披风 | 0 | 0 | 0 |
| `xlk` | Summoner's Cloak | 召唤者的斗篷 | 召唤者的披风 | 0 | 0 | 0 |
| `ylk` | Enchanted Cloak | 魔法斗篷 | 魔法披风 | 0 | 0 | 0 |
| `xhh` | Thorned Armor | 荆棘盔甲 | 荆棘甲 | 0 | 0 | 0 |
| `yhh` | Spiked Armor | 尖刺盔甲 | 尖刺甲 | 0 | 0 | 0 |
| `0ax` | Precision Cleaver | 精准切割者 | 精准剁肉斧 | 0 | 0 | 0 |
| `0ba` | Heavy Axe | 重斧 | 重型斧 | 6 | 0 | 0 |
| `0yw` | Sepulcher Wand | 墓穴法杖 | 墓穴魔杖 | 0 | 0 | 0 |
| `0bw` | Callous Wand | 冷酷法杖 | 冷酷魔杖 | 0 | 0 | 0 |
| `0qs` | Holy Scepter | 神圣权杖 | 圣洁权杖 | 3 | 0 | 0 |
| `0sp` | Thorned Club | 荆棘权杖 | 荆棘木棒 | 0 | 0 | 0 |
| `0fl` | Dire Flail | 恐怖钉锤 | 恐怖连枷 | 0 | 0 | 0 |
| `9sh` | Shaman Wand | 萨满法杖 | 萨满魔杖 | 0 | 0 | 0 |
| `0sh` | Shillelagh | 木棍 | 橡木棍 | 5 | 0 | 0 |
| `nrd` | Ritualistic Dagger | 仪式匕首 | 仪礼匕首 | 10 | 0 | 0 |
| `9rd` | Sacrificial Dagger | 祭祀匕首 | 献祭匕首 | 0 | 0 | 0 |
| `nsy` | Wretched Scythe | 可怜的镰刀 | 卑劣镰刀 | 0 | 0 | 0 |
| `kkl` | Brass Knuckle | 黄铜拳套 | 黄铜指拳 | 0 | 0 | 0 |
| `9kl` | Tekko | 铁手 | 铁手甲 | 2 | 1 | 0 |
| `0kl` | Raging Knuckle | 狂怒之拳 | 狂怒指拳 | 0 | 0 | 0 |
| `0cr` | Jeweled Edge | 宝石边缘 | 宝石之刃 | 0 | 0 | 0 |
| `0ls` | Arcane Sword | 秘法剑 | 奥术剑 | 0 | 0 | 0 |
| `0cm` | Titan's Dagger | 泰坦之匕 | 泰坦匕首 | 0 | 0 | 0 |
| `0dg` | Carved Bone | 雕刻的骨头 | 雕骨刀 | 0 | 0 | 0 |
| `0bl` | Ancient Spike | 古老的尖刺 | 古代尖刺 | 0 | 0 | 0 |
| `0ta` | Throwing Hatchet | 投掷斧头 | 投掷小斧 | 0 | 0 | 0 |
| `0b6` | Balanced Hatchet | 平衡斧 | 平衡小斧 | 4 | 0 | 0 |
| `0pi` | Dire Pilum | 恐怖长矛 | 恐怖重标枪 | 0 | 0 | 0 |
| `0s9` | Lissom Spear | 灵活之矛 | 灵活矛 | 0 | 0 | 0 |
| `0gl` | Ahab Spear | 亚哈布之矛 | 亚哈布矛 | 0 | 0 | 0 |
| `0vo` | Pole Gauche | 左杆 | 左长柄斧 | 0 | 0 | 0 |
| `0s8` | Shadow Scythe | 影之镰 | 暗影镰刀 | 0 | 0 | 0 |
| `1ss` | Elder Cane | 长者之杖 | 长者杖 | 0 | 0 | 0 |
| `1bs` | Mage Staff | 法师杖 | 法师法杖 | 0 | 0 | 0 |
| `1hb` | Sharp Bow | 锋利的弓 | 锋利弓 | 0 | 0 | 0 |
| `1cb` | Dark Bow | 黑暗之弓 | 黑暗弓 | 0 | 0 | 0 |
| `1s8` | Rogue Bow | 游侠之弓 | 游侠弓 | 0 | 0 | 0 |
| `1l8` | Marksman Bow | 神射手之弓 | 神射手弓 | 0 | 0 | 0 |
| `1lw` | Ancient Bow | 古老的弓 | 古代弓 | 0 | 0 | 0 |
| `gsp` | Great Scepter | 伟大的权杖 | 重权杖 | 0 | 0 | 0 |
| `9gp` | Consecrated Scepter | 神圣权杖 | 圣化权杖 | 3 | 0 | 0 |
| `0gp` | Seraphic Scepter | 天使权杖 | 炽天使权杖 | 4 | 1 | 0 |
| `0nn` | Katana | 刀剑 | 武士刀 | 0 | 0 | 0 |
| `bts` | Tribal Hatchet | 部落斧 | 部落小斧 | 0 | 0 | 0 |
| `9xb` | Highland Hatchet | 高地斧 | 高地小斧 | 0 | 0 | 0 |
| `0xb` | Arreat's Hatchet | 阿瑞特的斧头 | 亚瑞特的手斧 | 0 | 0 | 0 |
| `elv` | Elven Chain | 精灵链甲 | 精灵锁甲 | 0 | 0 | 0 |
| `ylv` | Sylvan Chain | 林间锁链 | 林间锁甲 | 0 | 0 | 0 |
| `fts` | Fortress Shield | 堡垒盾牌 | 堡垒盾 | 0 | 0 | 0 |
| `xft` | Reflection Shield | 反射护盾 | 反射盾 | 0 | 0 | 0 |
| `yft` | Ceremonial Shield | 仪式盾牌 | 仪式盾 | 0 | 0 | 0 |
| `irg` | Iron Guards | 铁卫 | 铁护臂 | 1 | 0 | 0 |
| `xig` | Military Guards | 军事卫兵 | 军用护臂 | 0 | 0 | 0 |
| `yig` | Royal Guards | 皇家卫队 | 皇家护臂 | 0 | 0 | 0 |
| `xbt` | Dimensional Boots | 维度靴 | 次元靴 | 0 | 0 | 0 |
| `msb` | Muscle Wrap | 肌肉包裹 | 肌肉束带 | 0 | 0 | 0 |
| `yms` | Herculean Wrap | 赫拉克勒斯之裹 | 赫拉克勒斯束带 | 0 | 0 | 0 |
| `ci4` | Faceguard | 面甲 | 护面甲 | 45 | 0 | 0 |
| `m01` | Mythical Marksman Bow | 神话射手弓 | 神话神射手弓 | 0 | 0 | 0 |
| `m02` | Mythical Odysseus Crossbow | 神话奥德修斯十字弓 | 神话奥德修斯弩 | 0 | 0 | 0 |
| `m06` | Mythical Gemstoned Armor | 神话宝石盔甲 | 神话宝石铸甲 | 0 | 0 | 0 |
| `m09` | Mythical Magic Blade | 神话魔法之刃 | 神话魔法刀刃 | 0 | 0 | 0 |
| `m10` | Mythical Hemp Band | 神话麻绳腰带 | 神话麻腰带 | 0 | 0 | 0 |
| `m15` | Mythical Dream Spirit | 神话梦魇之灵 | 神话梦境之灵 | 0 | 0 | 0 |
| `m16` | Mythical Rapier | 神话刺剑 | 神话细剑 | 0 | 0 | 0 |
| `m20` | Mythical Diadem | 神话头冠 | 神话权冠 | 0 | 0 | 0 |
| `m03` | Mythical Titan's Maul | 神话泰坦之槌 | 神话泰坦之锤 | 0 | 0 | 0 |
| `m13` | Mythical Scissors Suwayyah | 神话剪刃苏维亚 | 神话剪咬手推剑 | 0 | 0 | 0 |
| `9nn` | Wakizashi | 脇差 | 胁差 | 0 | 0 | 0 |
| `m40` | Mythical Slayer Axe | 神话弑杀者之斧 | 神话屠杀斧 | 0 | 0 | 0 |
| `m41` | Mythical Thorned Club | 神话棘刺之锤 | 神话荆棘木棒 | 0 | 0 | 0 |
| `m44` | Mythical Military Hammer | 神话破军战锤 | 神话军用锤 | 0 | 0 | 0 |
| `m45` | Mythical Ancient Maul | 神话太古碎地锤 | 神话古代巨锤 | 0 | 0 | 0 |
| `m46` | Mythical Jeweled Edge | 神话璀璨宝锋 | 神话宝石之刃 | 0 | 0 | 0 |
| `m47` | Mythical Ancient Spike | 神话上古殒刺 | 神话古代尖刺 | 0 | 0 | 0 |
| `m48` | Mythical Impaler | 神话噬魂穿刺 | 神话刺戟 | 0 | 0 | 0 |
| `m51` | Mythical Raging Knuckle | 神话狂暴指虎 | 神话狂怒指拳 | 0 | 0 | 0 |
| `m52` | Mythical Wrecking Arm | 神话破坏之臂 | 神话毁灭之臂 | 0 | 0 | 0 |
| `m53` | Mythical Matriarchal Bow | 神话主母之弓 | 神话女族长弓 | 0 | 0 | 0 |
| `m54` | Mythical Grand Matron Bow | 神话大院长之弓 | 神话仕女长之弓 | 0 | 0 | 0 |
| `m55` | Mythical Elven Bow | 神话精灵之弓 | 神话精灵弓 | 0 | 0 | 0 |
| `m56` | Mythical Matriarchal Spear | 神话主母之矛 | 神话女族长矛 | 0 | 0 | 0 |
| `m57` | Mythical Matriarchal Pike | 神话主母长矛 | 神话女族长尖枪 | 0 | 0 | 0 |
| `m58` | Mythical Runic Talons | 神话符文爪 | 神话符文刃爪 | 0 | 0 | 0 |
| `m59` | Mythical Demonic Scythe | 神话恶魔之镰 | 神话恶魔镰刀 | 0 | 0 | 0 |
| `m60` | Mythical Light Plate | 神话轻型铠甲 | 神话轻板甲 | 0 | 0 | 0 |
| `m26` | Mythical Balanced Hatchet | 神话平衡斧 | 神话平衡小斧 | 0 | 0 | 0 |
| `m33` | Mythical Ancient Shards | 神话古代碎片长矛 | 神话古代碎片 | 0 | 0 | 0 |
| `m34` | Mythical Shillelagh | 神话古橡灵杖 | 神话橡木棍 | 0 | 0 | 0 |
| `m35` | Mythical Celestial Sword | 神话天界之剑 | 神话天界之刃 | 0 | 0 | 0 |
| `m22` | Mythical Hellfire Sword | 神话地狱之火剑 | 神话地狱火剑 | 0 | 0 | 0 |
| `m24` | Mythical Shade Bow | 神话阴影之弓 | 神话阴影弓 | 0 | 0 | 0 |
| `nsw` | Nether Sword | 地狱之剑 | 幽冥剑 | 0 | 0 | 0 |
| `m38` | Mythical Arreat's Hatchet | 神话亚瑞特之斧 | 神话亚瑞特的手斧 | 0 | 0 | 0 |

> 注：余下非零项均为当前文件字面匹配：`费多拉`（费多拉帽）、`龙鳞`（龙鳞甲/龙鳞）、`链甲衫`（锁链甲衫）、`木棍`（橡木棍）、`铁手`（铁手甲）、`面甲`（护面甲等）、`天使权杖`（炽天使权杖）为子串命中；`重斧`（gax/p09）、`神圣权杖`（9ws/q17）、`仪式匕首`（0rd/m14）为另一现行名称；`铁卫` 为 `爱斯特龙的铁卫` 名称的一部分；`平衡斧` 曾为 wiki 中 4 处旧赌博提示，已按英文 `Balanced Axe`/`bal` 统一为 `平衡飞斧`，不再残留。这些非零项不属于需要全局替换的旧称，保留以免误改现行名称。

### Phase 4 复查（已完成）

- `docs/zhCN/gemwords.htm`：原 3419 条 warning（`old_term` 3329、`number_mismatch` 73）已全部修复；宝石品级/宝石名按官方 `item-gems`/`item-names`，属性术语按 `i18n/docs-terms.csv`，毒素伤害行按英文 `Adds X-Y Poison Damage to Attacks over N Seconds` 恢复数字顺序与持续时间。
- `wiki-data.txt`：修复 W3 重建时 `BLOCK` 字段 6（“类型”筛选标签）回退为英文的问题；除国家名由 `ui-strings.txt` 本地化外，类型标签均为简中，17 PAGE/150 ENTRY/4627 BLOCK 及控制符/颜色码/行结构保持不变；`gemwords` 页面已按修正后的 `docs/zhCN/gemwords.htm` 重建。
- 职业名称：按 `i18n/official/3.4.95041/` 校正 `Sorceress`→`巫师`、`Assassin`→`猎法者`，覆盖 `wiki-data.txt`、`cube-wiki-data.txt`、`ui-strings.txt` 与 `docs/zhCN` 的职业筛选、技能、合成与专属文本；同时更新 `item-modifiers.json` 的 `Assassin's`/`Assassin Claw` 与 `skills.json` 的 `eagleeyestacking`。官方/现行物品名（`刺客之匕`、`刺客的项圈`、`刺客弩`、`刺客之螺旋`、`刺客之手`、`幻影刺客`、`英雄刺客` 等）保留。
- 标点：`wiki-data.txt`、`cube-wiki-data.txt`、`ui-strings.txt` 中的中文文本 ASCII `:;(),?` 统一为全角 `：；，（）？`；颜色码、`\x1e`/`\x1f` 控制符、URL/域名、小数和列表编号保持原样。`wiki-data.txt` 文本变化 36,150 行，`cube-wiki-data.txt` 97 行，`ui-strings.txt` 19 行；wiki 审计仍为 0 error/0 warning。

## 2026-12-29 术语补全与残留统一

- **神话底材副标题**：`wiki-data.txt` 的 `item-bases` 页有 61 条 `BLOCK` 行的第 3 字段仍为 `普通 mXX`，但第 5 字段已是 `Mythic`（筛选器正常显示为神话）。核查 `web_bases_live.cpp` 与英文基准：这是底材生成器/英文基准遗留的副标题 bug，不是有意设计；已将 61 条中文副标题统一为 `神话 mXX`，其余 17 个页面无同类字段。
- **技能描述措辞（2026-12-29 复核改回 `技能等级`）**：官方 `i18n/official/3.4.95041/item-modifiers.json` 的 7 个旧职业均为 `%+d XXX技能等级`，仅 `ModStrge9`（术士）为 `+%d 术士技能`；按用户确认，将 ESR 模组、wiki、文档、插件统一为 `+X XXX技能等级`，官方基线保持只读不修改。ESR `item-modifiers.json` 的 `ModStrge9` 改为 `%+d 术士技能等级` 并登记 `overrides.csv`；同步 `docs/zhCN` 10 个页面、`wiki-data.txt` 9,804 行差异、`cube-wiki-data.txt` 17 行。保留 `职业技能等级`、`所有技能`、技能分页等官方独立表述。
- **技能分页与精通/冰霜系术语**：按官方/ESR `item-modifiers.json` 与 `skills.json` 统一 `冰霜箭`（旧 `冷霜箭`/`冰寒之箭`）、`冰系精通`/`火系精通`/`雷系精通`（旧 `冰寒专精`/`火焰专精`/`闪电专精`）、`冰霜伤害`/`冰霜抗性`/`冰霜伤害吸收`/`冰霜法术`/`冰霜穿透`/`冰霜新星`/`冰霜涌动`/`冰霜烙印`、`冰冻高地`（旧 `寒冷高地`）；技能分页与巫师三系分支当时曾按旧页签名统一，2026-12-30 已按方案 B 统一为官方 `SkillCategory*` 名称（见下节），`冰霜技能` 等伤害描述保留；`skills.json` 与 `item-modifiers.json` 同步残留 `冷霜箭`/`冰寒` 4 处。
- **神秘的奶牛关**：官方 `i18n/official/3.4.95041/levels.json` 的 `Moo Moo Farm`=`神秘的奶牛关`、`To The Moo Moo Farm`=`前往神秘的奶牛关`，ESR 字符串一致；`docs/zhCN`（Cube Recipes、Maps、drop-finder）与 `cube-wiki-data.txt` 已统一为 `神秘的奶牛关`，旧 `秘密牛关卡`/`秘密乳牛关` 清零。
- **术语表补全**：`glossary.csv` 由 521 条增至 555 条（后续方案 B 补齐 24 个 `StrSklTabItem*` 条目后为 565 条；新增 `Kanji Rune`/`LoD Rune`/`Elemental Rune`、`Moo Moo Farm`/`To The Moo Moo Farm`、`StrSklTabItem*` 技能分页、3 个精通、`Cold Arrow`/`of Cold Arrows`、`Cold Absorb`/`Cold Resist`/`Half Freeze Duration`/`ModStr3i`/`ModStr3k`/`strModColdDamage`、`Jewel`/`Ring`/`Worldstone Shard`/`Dragon Stone`）；`docs-terms.csv` 由 73 条增至 91 条，登记上述旧译拦截规则。
- **词缀前缀/后缀名称（已完成）**：`docs/zhCN/prefixes.htm`（7,717 行、302 个唯一前缀）与 `suffixes.htm`（14,947 行、307 个唯一后缀）按官方 `item-nameaffixes.json` 为主、ESR `item-nameaffixes.json` 为辅逐条统一；214 个前缀名、139 个后缀名目标发生变化，分别更新 5,091/5,218 行。`Eastern_Sun_Resurrected.mpq/data/local/lng/strings/item-nameaffixes.json` 同步修正 21 条（`Apprentice's`/`Death Master's` 及 19 条 `of ...`，含 `of Stun`→`击昏之`、`of Bone Spirit`→`骨灵之`、`of the Kraken`→`海怪之`）；`wiki-data.txt` 的 `item-affixes` 页同步 9,424 行名称，名称集合与 docs 一致。规则：普通形容词裸用、所有格加 `的`、`of ...` 后缀以 `之` 结尾；官方例外 `Lizard's`=蜥蜴及 `Acrobat's`/`Gymnast's`/`Athlete's`/`Nature's`/`Terra's`/`Gaea's` 的裸形容词官方值按官方保留；ESR 独有的 `Apprentice's`/`Death Master's` 改为 `学徒的`/`死亡大师的`。`of the Colossus`/`of the Kraken` 因官方同 enUS 条目 `of the Colossus1`/`of the Kraken1` 才给出“巨神之”/“海怪之”，ESR 按同 enUS 语义统一并登记 override；`docs-terms.csv` 的 `Emerald` 增加 `^Emerald$` 排除，避免官方词缀名 `翡翠` 被宝石术语规则误报。
- **验证**：`i18n_check.py` 0 error/95 warning；`i18n_terms.py` 0 违规；`i18n_docs_check.py` 0 error/17 warning（当时为 14 `link_anchor_missing` + 3 `link_target_missing`；3.4.02 合并后曾为 14 + 3 `extra_zh_file`，删除遗留页后为 0 error/14 warning，见下节）；`i18n_wiki_check.py` 0 error/0 warning；`wiki-data.txt` 112,923 行/17 PAGE/150 ENTRY/4627 BLOCK，控制符 `6,446/146,940`、颜色码 `112,057` 不变；`cube-wiki-data.txt` 981 行/628 条 `LINE R`，控制符 `2,164/728`、颜色码 `634` 不变；docs HTML 标签/行数不变。

## 2026-12-30 技能分页方案 B 与 To 残留

- **技能分页方案 B（界面完全统一）**：24 个 `StrSklTabItem*` 模板全部对齐官方 `SkillCategory*` 页签名（如 `标枪和长矛`、`被动和魔法`、`弓和十字弩`、`战斗精通`、`召唤`、`变形`、`元素`、`恶魔`、`邪术`、`混沌`）；`item-modifiers.json` 中 10 个值发生变化，`glossary.csv` 补齐 24 个条目，`overrides.csv` 登记 10 个偏离项。`docs/zhCN` 与插件同步技能分页名称；`Cold Skills` 的 docs 术语目标改为 `冰系法术`，旧译正则排除 `冰霜技能加成/伤害/法术`。
- **技能模板空格**：`ItemModifierClassSkill`/`ItemModifierNonClassSkill` 恢复官方 `%+d 至%s %s`/`%+d 至%s`，移除已无必要的旧空格 override。
- **To 与技能名残留**：`docs/zhCN` 中 `+X To <技能>` 与 `+(...) to <技能>` 统一为 `至<技能>`；`To Random <Class> Skill` 统一为 `随机<Class>技能`；保留 `To 符文` 符文标签。`召唤技能` 按语境统一为死灵法师 `召唤术`、德鲁伊 `召唤`；`钢铁魔像` 在物品/技能语境改为 `钢铁傀儡`，`drop-finder.html` 的怪物列表保留。
- **验证**：`i18n_check.py` 0 error/95 warning；`i18n_terms.py` 0 违规；`i18n_docs_check.py` 0 error/17 warning（合并 3.4.02 前为 14 `link_anchor_missing` + 3 `link_target_missing`；合并后曾为 14 + 3 `extra_zh_file`，删除遗留页后为 14 `link_anchor_missing`，见下节）；`i18n_wiki_check.py` 0 error/0 warning；`wiki-data.txt` 112,923 行/17 PAGE/150 ENTRY/4627 BLOCK，`cube-wiki-data.txt` 981 行/628 条 `LINE R`；docs HTML 标签/行数不变。

## 2026-12-30 吸收上游 3.4.02

- **合并范围**：`upstream/main` 的 `556c6ddb`（3.4.02）、`92224528`（插件 DLL 重建）、`6eae0284`（wiki overlay 元数据）以 merge commit `d6e0e684` 吸收；合并基线为 `fe15d22c`（3.4.01），本分支此前 139 个提交保留。
- **冲突解决**：`docs/zhCN/runewords.htm`、`docs/zhCN/unique_others.htm`、`docs/zhCN/unique_weapons.htm` 三文件保留本分支译文与术语，吸收上游 `Unknown Skill` 移除、`Headstriker` 昏迷固定 2 秒与 `Lady's Leather Collar` 远程多重箭触发文案；`skills.json`（`abyssknightpoisonnovadamage` 改为 `Average Poison Burst Damage`/`平均毒素爆发伤害`）与 `docs/zhCN/drop-finder.html`（`dropfinder-data.js` 版本哈希）自动合并。同步 `wiki-data.txt` 的 `女主人的皮革项圈` 行为 `有 10% 几率在远程攻击时施放 45 级的 多重箭`。
- **验证**：`i18n_check.py` 0 error/95 warning；`i18n_terms.py` 0 违规；`i18n_docs_check.py` 0 error/17 warning（14 `link_anchor_missing`、3 `extra_zh_file`，删除三个简中遗留页后为 0 error/14 warning）；`i18n_wiki_check.py` 0 error/0 warning；21 个 JSON 可解析；`git diff --check` 通过。

### 上游删除的三个 docs 页面调查

- `docs/anointments.htm`、`docs/corruptions.htm`：旧版独立页面（最后更新 `ac046b55` 3.2.19），结构与新版 docs 不同，引用缺失的 `../styles.css`；其内容已由 `docs/special_crafting_outcomes.htm` 的 `#corruptions`/`#anointments` 章节承载，`Eastern Sun Resurrected Cube Recipes.html` 的链接也指向该页锚点。英文根目录页面无任何当前页面链接，仅旧页之间互相引用，属于已被合并页面取代的遗留页。
- `docs/changelogs.html`：旧版更新日志（最后更新 `306ded8c` 3.2.02），内容停留在旧版本；上游改以 `patchnotes/*.md`（含 `patchnotes/3.4.02.md`）维护更新说明，docs 首页未链接该页。
- **简中侧现状**：`docs/zhCN/anointments.htm`、`docs/zhCN/corruptions.htm` 在 `upstream/main` 中仍存在但同样停留在旧版；`docs/zhCN/changelogs.html` 为本分支 `3f63e56f` 补译的页面，上游无对应中文页。合并后英文根目录页面缺失，审计将三者计为 3 条 `extra_zh_file` warning。
- **处理结果**：经用户确认，已删除 `docs/zhCN/anointments.htm`、`docs/zhCN/corruptions.htm`、`docs/zhCN/changelogs.html`；`docs/zhCN` 内无残留指向这三个页面的链接，`docs/zhCN/special_crafting_outcomes.htm` 保留“腐化结果”“涂油结果”章节。`i18n_docs_check.py` 由 0 error/17 warning 降为 0 error/14 warning（仅剩 14 条 `link_anchor_missing`）。

## 未完成 / 待确认

### docs/zhCN 剩余审计项（删除三个简中遗留页后：0 error / 14 warning）

- `unique_weapons.htm`：14 条 `link_anchor_missing`（`weapons.htm#aq2` 7 条、`#cq2` 7 条）。2026-12-30 深入复核：`docs/zhCN/weapons.htm` 与 `upstream/main:docs/weapons.htm` 均无 `aq2`/`cq2` 锚点，也没有 Bow/Crossbow Quiver 底材段；`unique_weapons.htm` 的 Bow Quiver 7 条与 Crossbow Quiver 7 条仍链接到这两个锚点。属英文上游结构缺口，无法仅改简中文本修复；建议上游补充箭袋底材段/锚点，或经授权同步修改链接目标。

### 底材用词与插件重跑

- `docs/zhCN/unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 的历史底材旧称已清理；`wiki-data.txt` 的 4 处 `平衡斧` 赌博提示已按英文 `Balanced Axe`/`bal` 统一为 `平衡飞斧`（`0b6` 为 `平衡小斧`，不受影响）。
- `d2rloader/` 为指向仓库的 NTFS junction；插件文件保存后已同步到游戏目录，仍需重启游戏并在离线模式检查 `welcome`、`runes`、`cube`、`uniques` 页面，以及词缀筛选/描述、术士装备提示（`%+d 术士技能等级`）、`item-nameaffixes` 修正后的名称与 3.4.02 物品触发文案。

## 处理约定

- 游戏内文本以本仓库 `Eastern_Sun_Resurrected.mpq/data/local/lng/strings/` 为准。
- 文档更新时需逐项替换，并保持与 `i18n/glossary.csv` 的术语一致。
