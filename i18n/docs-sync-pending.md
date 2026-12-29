# 文档与 Wiki 同步记录

Phase 4 收尾状态（2026-12-29）：`docs/zhCN/` 已完成 Phase 1 结构同步与 Phase 2 D1（Cube Recipes、gems、unique_armors、unique_weapons、runewords、sets）、D2（weapons、armors、prefixes、suffixes、quality_affixes、unique_mythicals、unique_others、special_crafting_outcomes、corruptions、anointments、vessel_of_souls）及 D3（index、installation_guide、ias-calculator、skill_information、weapon_mastery、kill_ledger、endgame_maps、Eastern Sun Resurrected Maps、ascendancies、specializations、drop-finder），并同步 sets、unique_armors、unique_weapons、unique_mythicals 的底材链接文本及 drop-finder 的 DF_NAMES 物品名。插件 `esr-wiki-overlay` 三个简中文件已完成 W1/W2/W3；`docs/zhCN/gemwords.htm` 已在 Phase 4 复查中修复。各节标示 D1/D2/D3/W1/W2/W3 的条目均已修正；未完成项仅剩既有上游链接缺口与部分历史底材用词待确认，见文末“未完成 / 待确认”。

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

## 赫拉迪姆魔盒（`docs/zhCN/` 多处；D1 已修正 Cube Recipes、unique_armors、unique_weapons，D2 已修正 anointments、special_crafting_outcomes，D3 已修正 drop-finder）

| 文档文本 | 游戏内文本 | 位置示例 |
|---|---|---|
| 赫拉迪姆方块配方 | 赫拉迪姆魔盒配方 | `unique_armors.htm` |
| 方块材料、方块试剂、放入方块 | 魔盒材料、魔盒试剂、放入魔盒 | `Eastern Sun Resurrected Cube Recipes.html`、`anointments.htm`、`special_crafting_outcomes.htm` |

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

### 新增底材与神话底材（游戏文本与底材页已完成；历史底材用词待确认）

`docs/zhCN/` 的 `armors.htm`、`weapons.htm` 已在 Phase 2 D2 按游戏文本同步底材名与分类标签，并同步 `sets.htm`、`unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 中指向底材页的链接文本；下表为 2026-12-28 的对照记录，表内 wiki 列是当时计数，不是 W3 后最终计数。W3 已按 `docs/zhCN` 重建 `wiki-data.txt`；`unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 中仍有部分旧底材名或底材提示文本残留（如 `斗蓬`、`游侠靴子`、`黄铜拳套` 等），列为待确认项，需先在 `docs/zhCN` 修正后再重跑 W3 同步。

| Key | enUS | wiki 旧文本 | 游戏内新文本 | wiki-data | cube-wiki | ui-strings |
|---|---|---|---|---:|---:|---:|
| `yap` | Hood | 兜帽 | 头罩 | 3 | 0 | 0 |
| `ykp` | Fedora | 费多拉 | 费多拉帽 | 3 | 0 | 0 |
| `yrn` | Royal Crown | 皇家皇冠 | 皇家王冠 | 3 | 0 | 0 |
| `ysk` | Devil Mask | 魔鬼面具 | 魔鬼面甲 | 3 | 0 | 0 |
| `yui` | Padded Armor | 衬垫盔甲 | 衬垫甲 | 3 | 0 | 0 |
| `ytu` | Gemstoned Armor | 宝石铸造的盔甲 | 宝石铸甲 | 3 | 0 | 0 |
| `ycl` | Dragon Scale | 龙鳞 | 龙鳞甲 | 4 | 0 | 0 |
| `yhn` | Chain Shirt | 链甲衫 | 锁链甲衫 | 3 | 0 | 0 |
| `ypl` | Demon Fleece | 恶魔羊毛 | 恶魔羊绒皮甲 | 3 | 0 | 0 |
| `ylt` | Plated Cuirass | 铠甲胸甲 | 板甲胸甲 | 3 | 0 | 0 |
| `yld` | Combat Plate | 战斗铠甲 | 战斗板甲 | 3 | 0 | 0 |
| `yth` | Royal Armor | 皇家盔甲 | 皇家铠甲 | 3 | 0 | 0 |
| `yul` | Ceremonial Armor | 仪式盔甲 | 仪式铠甲 | 3 | 0 | 0 |
| `yar` | Archaic Armor | 古代盔甲 | 远古甲 | 10 | 0 | 0 |
| `ytp` | Archmage Plate | 大法师铠甲 | 大法师板甲 | 3 | 0 | 0 |
| `yml` | Desert Shield | 沙漠之盾 | 沙漠盾 | 3 | 0 | 0 |
| `yit` | Military Shield | 军用盾牌 | 军用盾 | 3 | 0 | 0 |
| `yow` | Royal Guard | 皇家卫队 | 皇家卫盾 | 5 | 0 | 0 |
| `yts` | Body Shield | 身体护盾 | 身体盾 | 2 | 0 | 0 |
| `ylg` | Spellcaster Gloves | 法术施展者手套 | 施法者手套 | 3 | 0 | 0 |
| `yvg` | Viper Hands | 毒蛇之手 | 毒蛇护手 | 3 | 0 | 0 |
| `ylb` | Rogue Boots | 游侠靴子 | 游侠靴 | 3 | 0 | 0 |
| `yhb` | Titan Boots | 泰坦靴子 | 泰坦靴 | 3 | 0 | 0 |
| `alb` | Hemp Band | 麻带 | 麻腰带 | 3 | 0 | 0 |
| `yh9` | Demon Skull | 恶魔头骨 | 恶魔颅骨 | 3 | 0 | 0 |
| `ysh` | Demon Shield | 恶魔之盾 | 恶魔盾 | 2 | 0 | 0 |
| `ypk` | Thorned Shield | 荆棘盾牌 | 荆棘盾 | 2 | 0 | 0 |
| `cix` | Hachigane | 哈奇甘 | 额甲 | 6 | 0 | 0 |
| `eht` | Spirit Crown | 灵魂之冠 | 灵魂王冠 | 24 | 0 | 0 |
| `xht` | Ethereal Crown | 虚无之冠 | 虚无王冠 | 2 | 0 | 0 |
| `xdw` | Dwarven Faceguard | 矮人面甲 | 矮人护面甲 | 2 | 0 | 0 |
| `clk` | Cloak | 斗蓬 | 披风 | 64 | 0 | 0 |
| `xlk` | Summoner's Cloak | 召唤者的斗篷 | 召唤者的披风 | 3 | 0 | 0 |
| `ylk` | Enchanted Cloak | 魔法斗篷 | 魔法披风 | 3 | 0 | 0 |
| `xhh` | Thorned Armor | 荆棘盔甲 | 荆棘甲 | 3 | 0 | 0 |
| `yhh` | Spiked Armor | 尖刺盔甲 | 尖刺甲 | 3 | 0 | 0 |
| `0ax` | Precision Cleaver | 精准切割者 | 精准剁肉斧 | 2 | 0 | 0 |
| `0ba` | Heavy Axe | 重斧 | 重型斧 | 2 | 0 | 0 |
| `0yw` | Sepulcher Wand | 墓穴法杖 | 墓穴魔杖 | 5 | 0 | 0 |
| `0bw` | Callous Wand | 冷酷法杖 | 冷酷魔杖 | 2 | 0 | 0 |
| `0qs` | Holy Scepter | 神圣权杖 | 圣洁权杖 | 7 | 0 | 0 |
| `0sp` | Thorned Club | 荆棘权杖 | 荆棘木棒 | 2 | 0 | 0 |
| `0fl` | Dire Flail | 恐怖钉锤 | 恐怖连枷 | 2 | 0 | 0 |
| `9sh` | Shaman Wand | 萨满法杖 | 萨满魔杖 | 2 | 0 | 0 |
| `0sh` | Shillelagh | 木棍 | 橡木棍 | 3 | 0 | 0 |
| `nrd` | Ritualistic Dagger | 仪式匕首 | 仪礼匕首 | 13 | 1 | 0 |
| `9rd` | Sacrificial Dagger | 祭祀匕首 | 献祭匕首 | 3 | 0 | 0 |
| `nsy` | Wretched Scythe | 可怜的镰刀 | 卑劣镰刀 | 8 | 2 | 0 |
| `kkl` | Brass Knuckle | 黄铜拳套 | 黄铜指拳 | 5 | 1 | 0 |
| `9kl` | Tekko | 铁手 | 铁手甲 | 2 | 1 | 0 |
| `0kl` | Raging Knuckle | 狂怒之拳 | 狂怒指拳 | 2 | 0 | 0 |
| `0cr` | Jeweled Edge | 宝石边缘 | 宝石之刃 | 2 | 0 | 0 |
| `0ls` | Arcane Sword | 秘法剑 | 奥术剑 | 2 | 0 | 0 |
| `0cm` | Titan's Dagger | 泰坦之匕 | 泰坦匕首 | 3 | 0 | 0 |
| `0dg` | Carved Bone | 雕刻的骨头 | 雕骨刀 | 2 | 0 | 0 |
| `0bl` | Ancient Spike | 古老的尖刺 | 古代尖刺 | 2 | 0 | 0 |
| `0ta` | Throwing Hatchet | 投掷斧头 | 投掷小斧 | 2 | 0 | 0 |
| `0b6` | Balanced Hatchet | 平衡斧 | 平衡小斧 | 9 | 2 | 0 |
| `0pi` | Dire Pilum | 恐怖长矛 | 恐怖重标枪 | 2 | 0 | 0 |
| `0s9` | Lissom Spear | 灵活之矛 | 灵活矛 | 2 | 0 | 0 |
| `0gl` | Ahab Spear | 亚哈布之矛 | 亚哈布矛 | 2 | 0 | 0 |
| `0vo` | Pole Gauche | 左杆 | 左长柄斧 | 2 | 0 | 0 |
| `0s8` | Shadow Scythe | 影之镰 | 暗影镰刀 | 2 | 0 | 0 |
| `1ss` | Elder Cane | 长者之杖 | 长者杖 | 2 | 0 | 0 |
| `1bs` | Mage Staff | 法师杖 | 法师法杖 | 2 | 0 | 0 |
| `1hb` | Sharp Bow | 锋利的弓 | 锋利弓 | 2 | 0 | 0 |
| `1cb` | Dark Bow | 黑暗之弓 | 黑暗弓 | 2 | 0 | 0 |
| `1s8` | Rogue Bow | 游侠之弓 | 游侠弓 | 2 | 0 | 0 |
| `1l8` | Marksman Bow | 神射手之弓 | 神射手弓 | 2 | 0 | 0 |
| `1lw` | Ancient Bow | 古老的弓 | 古代弓 | 2 | 0 | 0 |
| `gsp` | Great Scepter | 伟大的权杖 | 重权杖 | 5 | 0 | 0 |
| `9gp` | Consecrated Scepter | 神圣权杖 | 圣化权杖 | 7 | 0 | 0 |
| `0gp` | Seraphic Scepter | 天使权杖 | 炽天使权杖 | 4 | 1 | 0 |
| `0nn` | Katana | 刀剑 | 武士刀 | 3 | 2 | 0 |
| `bts` | Tribal Hatchet | 部落斧 | 部落小斧 | 7 | 0 | 0 |
| `9xb` | Highland Hatchet | 高地斧 | 高地小斧 | 2 | 0 | 0 |
| `0xb` | Arreat's Hatchet | 阿瑞特的斧头 | 亚瑞特的手斧 | 2 | 0 | 0 |
| `elv` | Elven Chain | 精灵链甲 | 精灵锁甲 | 6 | 0 | 0 |
| `ylv` | Sylvan Chain | 林间锁链 | 林间锁甲 | 3 | 0 | 0 |
| `fts` | Fortress Shield | 堡垒盾牌 | 堡垒盾 | 5 | 0 | 0 |
| `xft` | Reflection Shield | 反射护盾 | 反射盾 | 2 | 0 | 0 |
| `yft` | Ceremonial Shield | 仪式盾牌 | 仪式盾 | 2 | 0 | 0 |
| `irg` | Iron Guards | 铁卫 | 铁护臂 | 7 | 0 | 0 |
| `xig` | Military Guards | 军事卫兵 | 军用护臂 | 3 | 0 | 0 |
| `yig` | Royal Guards | 皇家卫队 | 皇家护臂 | 5 | 0 | 0 |
| `xbt` | Dimensional Boots | 维度靴 | 次元靴 | 3 | 0 | 0 |
| `msb` | Muscle Wrap | 肌肉包裹 | 肌肉束带 | 6 | 0 | 0 |
| `yms` | Herculean Wrap | 赫拉克勒斯之裹 | 赫拉克勒斯束带 | 3 | 0 | 0 |
| `ci4` | Faceguard | 面甲 | 护面甲 | 6 | 0 | 0 |
| `m01` | Mythical Marksman Bow | 神话射手弓 | 神话神射手弓 | 2 | 0 | 0 |
| `m02` | Mythical Odysseus Crossbow | 神话奥德修斯十字弓 | 神话奥德修斯弩 | 2 | 0 | 0 |
| `m06` | Mythical Gemstoned Armor | 神话宝石盔甲 | 神话宝石铸甲 | 2 | 0 | 0 |
| `m09` | Mythical Magic Blade | 神话魔法之刃 | 神话魔法刀刃 | 2 | 0 | 0 |
| `m10` | Mythical Hemp Band | 神话麻绳腰带 | 神话麻腰带 | 2 | 0 | 0 |
| `m15` | Mythical Dream Spirit | 神话梦魇之灵 | 神话梦境之灵 | 2 | 0 | 0 |
| `m16` | Mythical Rapier | 神话刺剑 | 神话细剑 | 2 | 0 | 0 |
| `m20` | Mythical Diadem | 神话头冠 | 神话权冠 | 4 | 0 | 0 |
| `m03` | Mythical Titan's Maul | 神话泰坦之槌 | 神话泰坦之锤 | 2 | 0 | 0 |
| `m13` | Mythical Scissors Suwayyah | 神话剪刃苏维亚 | 神话剪咬手推剑 | 2 | 0 | 0 |
| `9nn` | Wakizashi | 脇差 | 胁差 | 3 | 0 | 0 |
| `m40` | Mythical Slayer Axe | 神话弑杀者之斧 | 神话屠杀斧 | 2 | 0 | 0 |
| `m41` | Mythical Thorned Club | 神话棘刺之锤 | 神话荆棘木棒 | 2 | 0 | 0 |
| `m44` | Mythical Military Hammer | 神话破军战锤 | 神话军用锤 | 2 | 0 | 0 |
| `m45` | Mythical Ancient Maul | 神话太古碎地锤 | 神话古代巨锤 | 2 | 0 | 0 |
| `m46` | Mythical Jeweled Edge | 神话璀璨宝锋 | 神话宝石之刃 | 2 | 0 | 0 |
| `m47` | Mythical Ancient Spike | 神话上古殒刺 | 神话古代尖刺 | 2 | 0 | 0 |
| `m48` | Mythical Impaler | 神话噬魂穿刺 | 神话刺戟 | 2 | 0 | 0 |
| `m51` | Mythical Raging Knuckle | 神话狂暴指虎 | 神话狂怒指拳 | 2 | 0 | 0 |
| `m52` | Mythical Wrecking Arm | 神话破坏之臂 | 神话毁灭之臂 | 2 | 0 | 0 |
| `m53` | Mythical Matriarchal Bow | 神话主母之弓 | 神话女族长弓 | 2 | 0 | 0 |
| `m54` | Mythical Grand Matron Bow | 神话大院长之弓 | 神话仕女长之弓 | 2 | 0 | 0 |
| `m55` | Mythical Elven Bow | 神话精灵之弓 | 神话精灵弓 | 2 | 0 | 0 |
| `m56` | Mythical Matriarchal Spear | 神话主母之矛 | 神话女族长矛 | 2 | 0 | 0 |
| `m57` | Mythical Matriarchal Pike | 神话主母长矛 | 神话女族长尖枪 | 2 | 0 | 0 |
| `m58` | Mythical Runic Talons | 神话符文爪 | 神话符文刃爪 | 2 | 0 | 0 |
| `m59` | Mythical Demonic Scythe | 神话恶魔之镰 | 神话恶魔镰刀 | 2 | 0 | 0 |
| `m60` | Mythical Light Plate | 神话轻型铠甲 | 神话轻板甲 | 2 | 0 | 0 |
| `m26` | Mythical Balanced Hatchet | 神话平衡斧 | 神话平衡小斧 | 2 | 0 | 0 |
| `m33` | Mythical Ancient Shards | 神话古代碎片长矛 | 神话古代碎片 | 2 | 0 | 0 |
| `m34` | Mythical Shillelagh | 神话古橡灵杖 | 神话橡木棍 | 2 | 0 | 0 |
| `m35` | Mythical Celestial Sword | 神话天界之剑 | 神话天界之刃 | 2 | 0 | 0 |
| `m22` | Mythical Hellfire Sword | 神话地狱之火剑 | 神话地狱火剑 | 2 | 0 | 0 |
| `m24` | Mythical Shade Bow | 神话阴影之弓 | 神话阴影弓 | 2 | 0 | 0 |
| `nsw` | Nether Sword | 地狱之剑 | 幽冥剑 | 3 | 2 | 0 |
| `m38` | Mythical Arreat's Hatchet | 神话亚瑞特之斧 | 神话亚瑞特的手斧 | 2 | 0 | 0 |

### Phase 4 复查（已完成）

- `docs/zhCN/gemwords.htm`：原 3419 条 warning（`old_term` 3329、`number_mismatch` 73）已全部修复；宝石品级/宝石名按官方 `item-gems`/`item-names`，属性术语按 `i18n/docs-terms.csv`，毒素伤害行按英文 `Adds X-Y Poison Damage to Attacks over N Seconds` 恢复数字顺序与持续时间。
- `wiki-data.txt`：修复 W3 重建时 `BLOCK` 字段 6（“类型”筛选标签）回退为英文的问题；除国家名由 `ui-strings.txt` 本地化外，类型标签均为简中，17 PAGE/150 ENTRY/4627 BLOCK 及控制符/颜色码/行结构保持不变；`gemwords` 页面已按修正后的 `docs/zhCN/gemwords.htm` 重建。

## 未完成 / 待确认

### docs/zhCN 剩余审计项（Phase 4 修复后：0 error / 17 warning）

- `anointments.htm`、`changelogs.html`、`corruptions.htm`：各 1 条 `link_target_missing`，引用 `../styles.css`；英文上游同名页面同样缺失该目标，属既有结构缺口。
- `unique_weapons.htm`：14 条 `link_anchor_missing`（`weapons.htm#aq2` 7 条、`#cq2` 7 条）；英文上游同样缺少对应锚点，保留为既有结构缺口。

### 底材用词与插件重跑

- `docs/zhCN/unique_armors.htm`、`unique_weapons.htm`、`unique_mythicals.htm` 的部分底材链接/赌博提示仍使用旧称（如 `斗蓬`、`游侠靴子`、`黄铜拳套`）；本次 W3 以 `docs/zhCN` 为源重建 `wiki-data.txt`，未修改这些文档文本。修复 `docs/zhCN` 后需按 W3 流程重新生成插件文本。
- `d2rloader/` 为指向仓库的 NTFS junction；插件文件保存后已同步到游戏目录，仍需重启游戏并在离线模式检查 `welcome`、`runes`、`cube`、`uniques` 页面。

## 处理约定

- 游戏内文本以本仓库 `Eastern_Sun_Resurrected.mpq/data/local/lng/strings/` 为准。
- 文档更新时需逐项替换，并保持与 `i18n/glossary.csv` 的术语一致。
