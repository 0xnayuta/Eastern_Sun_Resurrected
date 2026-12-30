# 简体中文（zhCN）翻译规范与官方对照

本目录服务于以下简体中文（`zhCN`）文本：

- **ESR 模组翻译文本（主）**：`Eastern_Sun_Resurrected.mpq/data/local/lng/strings/*.json` 的 `zhCN` 字段，以及 UI 布局文件的文本字段引用（`@Key` / `@d2r:Key`）。
- **文档翻译文本（次）**：`docs/zhCN/` 的 `.html`、`.htm`（仅简体中文文本；结构/新增/删除按 `AGENTS.md` §3.3 授权）。
- **Wiki 翻译文本（次）**：`d2rloader/plugins/esr-wiki-overlay/locales/zhCN/` 的 `ui-strings.txt`、`wiki-data.txt`、`cube-wiki-data.txt`。
- **其他插件**：`d2rloader/plugins/` 下当前没有其他可直接修改的翻译文本。遇到插件翻译错误时，到 `G:\source\repos\d2rloader_plugins` 定位源文本，按 `material-upgrade` 方式把需要校正的文本键加入既有 `strings/*.json`（如 `item-modifiers.json`），不新增文件；参考提交 `1c02aa0288a82a7f39de85a7ba6f2cb81727eac1`。

约束：

- 仅处理简体中文；不修改其他语言、`Key`、`id`（新增插件覆盖条目按 `AGENTS.md` §3.1）、布局非文本字段、插件英文基础数据或插件代码。
- 官方基线只读，**仅参考 `enUS` 与 `zhCN` 键内容**；先对齐官方，再记录“官方待改进”项。
- 详细范围、合并策略与验证基线见仓库根目录 `AGENTS.md`；历史完成记录见 `i18n/completed.md`。

## 1. 官方基线

| 项 | 值 |
|---|---|
| 游戏版本 | Diablo II: Resurrected **3.4.95041**（`D2R.exe` FileVersion） |
| 来源 | `E:\SteamLibrary\steamapps\common\Diablo II Resurrected`（只读，未修改） |
| 路径 | `data/local/lng/strings` |
| 文件 | 21 个 JSON，共 12260 条（去重后 12254 条） |
| 提取 | `D2RTextExtractor`（修改版）+ CascLib master（支持 Steam 3.2.1+ 新 CASC 格式） |
| 清单 | `i18n/official/3.4.95041/MANIFEST.json`（逐文件 sha256、字节数、条目数） |

基线目录是**只读快照**：

- 不直接编辑 `i18n/official/` 下的文件。
- 只参考其中 `enUS` 与 `zhCN` 字段，不参考或修改其他语言字段。
- D2R 升级后按新 build 新建目录（如 `i18n/official/3.5.xxxxx/`），保留旧目录以便追溯。
- `MANIFEST.json` 用于校验复制完整性，不作为字符串表参与对照。

## 2. 目录

```text
i18n/
├─ official/3.4.95041/   官方基线（21 个 json + MANIFEST.json，只读）
├─ glossary.csv          术语表（游戏字符串唯一术语权威）
├─ docs-terms.csv        docs/zhCN 与 ESR Wiki 简中术语映射（多义词/旧译）
├─ overrides.csv         有意偏离官方的条目登记
├─ term-ignore.csv       术语校验忽略清单
├─ completed.md          已完成工作记录（历史批次、规范化与审计摘要）
├─ docs-sync-pending.md  文档与 Wiki 同步记录、当前待确认项
├─ upstream-issues.md    数据表与字符串 Key 引用的上游遗留项
├─ reports/              本地生成产物（已 gitignore，不入库）
└─ README.md             本文件
tools/
├─ i18n_report.py        台账生成脚本
├─ i18n_check.py         校验脚本
├─ i18n_todo.py          分批次待改清单生成
├─ i18n_apply.py         按清单批量替换指定字段（保留编码/换行/缩进）
├─ i18n_percent_audit.py 固定值 %% 审计
├─ i18n_normalize.py     按规范规范化 zhCN（标点/空格/术语）
├─ i18n_terms.py         按 glossary 作用域校验术语
├─ i18n_review.py        生成人工审阅表
├─ i18n_data_audit.py    审计数据表引用的字符串 Key
├─ i18n_docs_check.py    docs/zhCN 结构/链接/术语只读审计
├─ i18n_wiki_check.py    ESR Wiki 简中文本只读审计
├─ i18n_audit_common.py  上述审计脚本共用辅助
└─ i18n_*.py             其余辅助脚本见文件头注释
```

`i18n/reports/` 下全部为脚本输出或一次性审阅产物，**不纳入版本控制**，需要时按第 7 节工作流重新生成；历史产物可从 git 历史中查看。`i18n_todo.py` 依赖 `official-vs-esr.csv`，运行前先执行 `i18n_report.py`。

## 3. 台账

生成：

```bash
python tools/i18n_report.py
```

输出 `i18n/reports/official-vs-esr.csv`，列：

`file,key,status,enUS,official_zhCN,esr_zhCN`

`status`：

| 值 | 含义 | 处理 |
|---|---|---|
| `same` | 同 Key、同 enUS、同 zhCN | 无需处理 |
| `translation_diff` | 同 Key、同 enUS、zhCN 不同 | **主要修正对象** |
| `enus_changed` | 同 Key、enUS 被 mod 改动 | 不能直接套官方文本，按术语重译并登记 overrides |
| `esr_only` | 仅 ESR 有 | 官方无基线，按术语表/参考译法处理 |
| `official_only` | 仅官方有（ESR 删除或改名） | 评审是否为有意删除 |

当前统计（2026-12-30，21 文件）：官方 12260 条（去重后 12254）、ESR 15815 条、共用 Key 9381：

```text
same             8262
translation_diff  798
enus_changed      321
esr_only         6434
official_only    2873
```

注意：

- `official_zhCN`/`esr_zhCN` 字段可能包含换行，CSV 的物理行数大于记录数。
- 台账按 `Key` 去重；官方有 6 个重复 Key。修改前需确认游戏实际取哪一条：**D2R 取数组首条，与 `id` 大小无关**；同一 Key 多次出现时只有最先出现的条目生效。

## 4. 裁定规则

1. **官方优先**：Key 存在于官方且 `enUS` 相同 → 采用官方 `zhCN`。ESR 现行文本若需保留，必须在 `overrides.csv` 登记理由。
2. **enUS 被改动**：`enus_changed` 条目以官方同术语为基础重译，登记 overrides，注明原 enUS 与 ESR enUS 的差异。
3. **官方无 zhCN 或仅 ESR 有**：使用 `glossary.csv` 术语；官方缺失时可参考 d2r-reimagined 同 Key 文本（仅作风格参考，不作基线），并在 overrides 记录来源。
4. **占位符**：`zhCN` 与 `enUS` 的 `%d/%i/%s/%%` 集合必须一致；数字格式、顺序按 enUS。
5. **标点**：中文语境全部使用全角（`：`、`，`、`？`、`。`、`、`、`（）`、`……`），不使用“半角 + 空格”。
6. **空格**：数字或不译英文与中文之间加空格（`分裂成 6 道`、`每 2 秒`、`Doomhammer 想要`）；数字与 `%` 之间不加空格（`25%`）；`%` 后接中文加空格（`25% 生命`）；占位符与中文之间同样加空格（`回复 %d 生命`）。
7. **术语**：官方简中原版优先；官方没有的 ESR 新创词按统一表：Sigil 符徽、Maul 猛槌、Feral Rage 野性狂暴、Eldritch 邪术、Abyss 深渊、Miasma 瘴气、Goatman 羊头人、Primal Savagery 原始狂暴、Charm Inventory 神符物品栏、Endgame 终局、Warlock 术士、Soft Vitality/Energy 软性体能/软性能量。docs/zhCN 与 ESR Wiki 的跨语境术语见 `i18n/docs-terms.csv`。
8. **官方疑点**：官方译法可疑时先对齐（保持 `same`），在 `glossary.csv` 的 `note` 标 `official-issue`，另行评审。
9. **重复 Key**：修改前确认游戏取首条还是末条；台账以最后出现的条目为准，与 Python 字典语义一致。
10. **符文命名**：东日符文（`r01`–`r46`，图标为平假名）用假名，如 `い 符文`；原版符文（`r51`–`r83`）用“编号 + 英文 + 中文”，如 `1# El 艾尔符文`；概念符文（`r50`、`r84`–`r97`，图标为汉字）用图标单字，如 `月 符文`、`火 符文`、`空 符文`。单字后加空格，其余不加。

规范与官方不一致之处（标点为全角、数字与单位加空格）属有意偏离，已在 `overrides.csv` 中按批次登记，校验时不视为错误。

## 5. 术语表 `glossary.csv`

字段：`key,enUS,official_zhCN,esr_zhCN,match,decision,status,scope,note`

`scope` 决定校验范围，避免术语词与技能名、词缀同形时误报：

| 值 | 范围 | 例 |
|---|---|---|
| `key` | 只校验 glossary.key 指定条目 | `Block`、`strGoldLabel` |
| `stat` | 属性类条目（`ModStr`/`ItemStats`/`Moditem` 等前缀） | `Vitality`、`Mana` |
| `skill` | 仅 `skills.json` | 技能名 |
| `all` | 全库 | 无同形冲突的术语 |

校验命令：

```bash
python tools/i18n_terms.py
```

输出 `i18n/reports/term-violations.csv`。同形不同技能无法用 key 区分时，登记到 `i18n/term-ignore.csv`（`term_en,file,key,reason`）。

| 列 | 含义 |
|---|---|
| `match` | 现状：`SAME` 当前值与官方一致；`DIFF` 不一致 |
| `decision` | 取舍：`official` 采用官方；`esr` 有意保留现值；`retranslate` mod 新增/改名自译；`pending` 待决策 |
| `status` | `locked` 已定必须遵守；`provisional` 待评审 |

刷新命令（从当前字符串回填 `esr_zhCN`、`match`、`decision`）：

```bash
python tools/i18n_glossary_sync.py --apply
```

`decision` 判定规则：`SAME` → `official`；mod 新增/改名 → `retranslate`；`DIFF` 且条目级已在 `overrides.csv` 登记 → `esr`；其余 `pending`。

`overrides.csv` 与 `glossary.csv` 分工：前者是条目级证据（file + key + reason），后者是术语级决策，一个术语影响多条时只记一次。

当前 565 条：`match` 为 NEW 308、SAME 215、DIFF 42；`decision` 为 esr 297、official 237、retranslate 31；`status` 为 locked 565、provisional 0。

禁用词（除非 overrides 登记）：

- 非 Life 的“生命值”；
- 非 Mana 的“魔法值”；
- 非 Light Radius 的“光照半径”；
- 非官方概念的“攻击评级”（官方为“命中值”）。

## 6. 偏离登记 `overrides.csv`

字段：`file,key,reason,status,owner,date`

- `status`：`pending`（待批）或 `accepted`（已批准）。
- 所有与官方不一致且需要保留的 `zhCN` 都必须有行记录；校验脚本将以此判定。

## 7. 工作流

1. **更新基线**：D2R 升级 → 重新提取 → 新 build 目录 → 更新 MANIFEST。
2. **生成台账**：`python tools/i18n_report.py`。
3. **分类评审**：按 `status` 分桶；先处理 `translation_diff`。
4. **修改**：只改 `strings/*.json` 的 `zhCN`，不碰 `Key`/`id`/其他语言。
   - 批量应用官方译文：`python tools/i18n_apply.py --changes i18n/reports/todo-batch1.csv --only-apply`
   - 应用自译清单：`python tools/i18n_apply.py --changes i18n/reports/manual-fix-batch1.csv --escape-newlines`
   - 加 `--dry-run` 只统计不改文件。
5. **docs / wiki 审计**：修改 `docs/zhCN/` 或插件 `locales/zhCN/` 前先运行 `python tools/i18n_docs_check.py` / `python tools/i18n_wiki_check.py`，查看 `i18n/reports/docs-check.csv`、`wiki-check.csv` 与 summary；按英文节点/上下文修正，不做全局中文词替换。
6. **校验**：`python tools/i18n_check.py`（JSON、占位符、禁用词、锁定术语、override）。
7. **游戏内抽查**：实际掉落/面板/技能说明截图确认。
8. **提交**：按文件拆分提交，术语类与内容类分开。

## 8. 修正优先级

1. `ItemStats*`、`ModStr*`、`ui.json`/`ui-controller.json` 固定文本；
2. 技能名与技能描述（`skills.json`）；
3. 物品名、词缀名（`item-names.json`、`item-nameaffixes.json`）；
4. 怪物、关卡、任务、对话、VO。

## 9. 检查与待改清单

### 检查

```bash
python tools/i18n_check.py
```

输出 `i18n/reports/check-report.csv`、`check-summary.csv`。检查项：

| code | severity | 说明 |
|---|---|---|
| `json_parse_error` | error | 文件无法解析 |
| `duplicate_key` | warning | 文件内重复 Key |
| `missing_key` | error | Key 缺失 |
| `missing_zhCN` | warning | 缺简中，回退英文 |
| `placeholder_mismatch` | error | 占位符与官方/enUS 不一致 |
| `official_placeholder_divergence` | warning | 官方 zhCN 与 enUS 占位符不同，ESR 采用 enUS 格式 |
| `official_mismatch` | warning | 与官方简中不同，待评审 |
| `banned_term` | error | 命中禁用词 |
| `color_mismatch` | error | enUS 与 zhCN 的 `ÿc` 颜色码多重集不同 |
| `glossary_lock_violation` | error | 违反锁定术语 |
| `override_target_missing` | error | override 指向不存在条目 |
| `override_unused` | warning | override 已无必要 |
| `cross_file_conflict` | warning | 同 Key 在多个文件取值不同（`chinese-overlay.json` 除外） |
| `cross_file_miss` | warning | 官方把该 Key 放在别的文件，简中与官方不同 |

当前基线：error 0，warning 95（`missing_zhCN` 90、`official_placeholder_divergence` 5）。

### docs / wiki 审计

```bash
python tools/i18n_docs_check.py
python tools/i18n_wiki_check.py
```

- `i18n_docs_check.py` 输出 `i18n/reports/docs-check.csv`、`docs-summary.csv`；检查缺失文件、编码、HTML 标签与块级文本结构（含块内标签签名）、本地链接/锚点与归一化引用、内联 `script`/`style` 主体、可见属性（`alt`/`title`/`placeholder`/`aria-label`）的未译/旧术语/占位符、`drop-finder.html` 的 `DF_LANG`/`DF_UI`/`DF_NAMES`、术语旧译、符文名格式、未译英文、数字与占位符差异。
- `i18n_wiki_check.py` 输出 `i18n/reports/wiki-check.csv`、`wiki-summary.csv`；检查 `wiki-data.txt`、`cube-wiki-data.txt`、`ui-strings.txt` 的编码、行/列结构、行类型计数、`\x1e`/`\x1f`、`ÿcX` 颜色码、`ENTRY` 标记、`cube-wiki-data.txt` 的 `LINE R` 配方数量与格式、术语旧译、符文名格式与未译英文；布局指令（`split`、`splitflip`、`sortable`、`socketsort`、`fiveacross`、`rowsort`、`wide`）不计入未译。
- 术语映射见 `i18n/docs-terms.csv`（`enUS,zhCN,old_zhCN,en_regex,en_exclude,status,note`）；`en_regex`/`en_exclude` 按英文上下文匹配多义词，`status` 区分 `locked` 与 `provisional`，`note` 记录游戏 Key 与依据；禁止对中文做全局替换。
- 需记录文件哈希/行数/编码基线时，加 `--write-baseline <csv>`，例如 `python tools/i18n_docs_check.py --write-baseline i18n/reports/docs-baseline.csv` 与 `python tools/i18n_wiki_check.py --write-baseline i18n/reports/wiki-baseline.csv`；基线 CSV 为生成产物，不入库。
- `cube-wiki-data.txt` 来自插件在线配方页解析（628 条 `LINE R`），不是 `cubemain.txt` 全量；审计以英文基准逐行校验结构、控制符、配方数量与格式。628 条英文/中文逐行一致，控制符、颜色码与组件数一致；按输入材料族可自动匹配 `cubemain.txt` 407/628，其余为网站汇总型/带条件或替代输入的展示条目。
- 当前基线（2026-12-30，吸收上游 3.4.02 后）：docs **error 0 / warning 14**（仅 `unique_weapons.htm` 的 14 条 `link_anchor_missing`，英文上游同样缺少对应锚点；三个旧页面已删除），wiki **error 0 / warning 0**；`wiki-data.txt` 112,923 行/17 页、`cube-wiki-data.txt` 981 行/628 条 `LINE R`、`ui-strings.txt` 329 行，结构/控制符/颜色码与英文基准一致。历史 Phase 1—4 复查细节见 `i18n/completed.md` 与 `i18n/docs-sync-pending.md`。

### 数据表引用审计

```bash
python tools/i18n_data_audit.py
```

输出 `i18n/reports/data-audit.csv`，检查 `data/global/excel/*.txt` 的显示文本字段是否在 ESR strings 中存在对应 Key，区分 `missing`（ESR 与官方均无）与 `official_only`（官方有、ESR 无）。当前 184 条（`missing` 178、`official_only` 6），结果与已知上游遗留项记录在 `i18n/upstream-issues.md`。

### 待改清单

```bash
python tools/i18n_todo.py
```

只收录 `translation_diff`，按优先级分四批（`ItemStats`/`ModStr` 与 UI 固定文本、技能、物品名/词缀、其余文件）；`action` 列为 `apply_official`（可直接采用官方简中）或 `retranslate`（官方缺 `zhCN`，需自译）。当前四批均为 0 条。历史批次与规范化记录见 `i18n/completed.md`。

## 10. 待办

已完成工作见 `i18n/completed.md`。当前剩余：

- 可选：`glossary.csv` 继续扩充怪物名、关卡名、词缀名。
- 已核对：`official_only` 6 条均为 `disabled=1` 的 Sunder 护符，上游未启用前不补文本。
- 已核对：`D2CommandFriendsRevokeDescription` 重复条目已删除，`commands.json` 仅保留官方首条；单机取首条已确认，无需再处理（如需可复核战网聊天）。
- P4 语义审阅：`p4-sample-review.csv` 抽样 20 条（OK 8、MINOR 7、ISSUE 4、NOTE 1）；当前 `enUS` 不少于 120 字符的条目 1098 条，未逐条复核。
- 外部引用扫描已覆盖 `s01`–`s96`；`item-names` 中 `NM`、`II`、`TP` 等底材英文属缩写，保留。
- 审阅表 6899 行（item-modifiers 1504、item-names 3628、skills 1767），其中带标记 84 行（num 54、short 29、ph 1）；优先处理带标记行，其余可按抽样。
- 文档 `unique_weapons.htm` 14 条上游锚点缺失（`weapons.htm` 无 `aq2`/`cq2` 锚点及箭袋底材段，英文上游同样缺失）；`wiki-data.txt` 4 处 `平衡斧` 已按英文 `Balanced Axe`/`bal` 统一为 `平衡飞斧`；离线游戏验证待用户重启后复核 `welcome`、`runes`、`cube`、`uniques` 页面及职业名、全角标点、词缀名称、技能分页、术士 `技能等级` 提示与 3.4.02 物品触发文案。

## 11. 相关文档

- `AGENTS.md`：范围、合并策略、验证与提交约束。
- `i18n/completed.md`：已完成批次、规范化、Phase 1—4 与上游合并记录摘要。
- `i18n/docs-sync-pending.md`：文档与 Wiki 同步记录及当前待确认项。
- `i18n/upstream-issues.md`：数据表引用与上游遗留项。
- `i18n/glossary.csv`、`i18n/docs-terms.csv`、`i18n/overrides.csv`：术语与偏离登记。
