# AGENTS.md

本文件约束在本仓库本分支工作的自动化代理与协作者。范围之外的内容一律视为上游代码，**只读**。

## 1. 分支定位与目标

- 分支：`i18n/zh-cn`，跟踪 `origin/i18n/zh-cn`（复刻仓库 `0xnayuta/Eastern_Sun_Resurrected`）。
- 上游：`upstream` = `CelestialRayOne/Eastern_Sun_Resurrected`，基准分支 `main`（当前 `3.4.02`）；`upstream/3.4` 为历史分支，仅作追溯。
- 唯一目标：**Eastern Sun Resurrected（ESR）模组、文档与插件文本的简体中文（`zhCN`）校正与优化**。
- 文本范围与优先级：
  1. **ESR 模组翻译文本（主）**：`Eastern_Sun_Resurrected.mpq/data/local/lng/strings/*.json` 的 `zhCN` 字段，以及 UI 布局文件的文本字段引用。
  2. **文档翻译文本（次）**：`docs/zhCN/*.html`、`docs/zhCN/*.htm`。
  3. **Wiki 翻译文本（次）**：`d2rloader/plugins/esr-wiki-overlay/locales/zhCN/` 下的 `ui-strings.txt`、`wiki-data.txt`、`cube-wiki-data.txt`。
- 官方基线 `i18n/official/3.4.95041/` 是只读快照：**仅参考其中的 `enUS` 与 `zhCN` 键内容，不做任何修改**；D2R 升级时新建 build 目录，不覆盖旧目录。
- 其他插件：`d2rloader/plugins/` 下当前没有其他可直接修改的翻译文本。遇到插件翻译错误时，到 `G:\source\repos\d2rloader_plugins` 定位插件源文本，按 `material-upgrade` 等插件的处理方式，把需要校正的文本键加入既有 `strings/*.json`（如 `item-modifiers.json`）或其他既有字符串文件，**不新增单独翻译文件**；参考提交 `1c02aa0288a82a7f39de85a7ba6f2cb81727eac1`。
- 翻译原则：优先参考官方简体中文文本；少部分依据游戏背景和内容优化；ESR 新创词按 `i18n/glossary.csv` 统一。
- 不做：其他语言（`enUS`、`zhTW`、`deDE` 等）、legacy 原版 D2、`docs/` 非简体中文内容、`LootFilters/`、插件代码逻辑、游戏本体。

## 2. 可修改范围

允许修改：

```text
Eastern_Sun_Resurrected.mpq/data/local/lng/strings/*.json                       # 仅 zhCN 值；可新增插件覆盖条目（见 3.1）
Eastern_Sun_Resurrected.mpq/data/global/ui/layouts/*.json                       # 仅文本字段的 @Key / @d2r:Key 引用
Eastern_Sun_Resurrected.mpq/data/global/ui/layouts/controller/*.json            # 同上
Eastern_Sun_Resurrected.mpq/data/global/ui/layouts/esr-wiki-overlay/*.json      # 插件布局覆盖，仅文本字段
i18n/                                                                           # 术语表、override、同步记录、已完成记录、报告（生成产物不入库）
tools/                                                                          # i18n 相关脚本
d2rloader/plugins/esr-wiki-overlay/locales/zhCN/*.txt                           # 仅简中文本值
docs/zhCN/*.html                                                                # 仅简体中文文本；结构/新增/删除需 3.3 授权
docs/zhCN/*.htm                                                                 # 同上
AGENTS.md                                                                       # 仅在明确要求时
```

严禁修改（保持与上游一致）：

```text
上述以外的任何 Eastern_Sun_Resurrected.mpq 内容（data/hd/、data/global/excel/ 等）
Eastern_Sun_Resurrected.mpq/data/global/ui/layouts/ 下除文本字段以外的任何字段
docs/ 下除 docs/zhCN/*.html、docs/zhCN/*.htm 的简体中文文本外的任何内容（含 docs/zhTW、docs/ 根目录、data-guide、字体、图片、脚本、样式；经 3.3 授权的结构同步除外）
LootFilters/、patchnotes/、.github/、d2rloader-install/
d2rloader/ 除第 3 节例外外的任何内容
README.md 等根目录文件（除本文件）
G:\source\repos\d2rloader_plugins（外部插件仓库，仅只读定位）
```

`i18n/official/` 是官方只读快照，禁止编辑。

## 3. 插件文本、UI 布局与文档文本的例外

### 3.1 插件文本

- **esr-wiki-overlay**：仅在用户明确指示时执行；只改 `d2rloader/plugins/esr-wiki-overlay/locales/zhCN/` 下三个文件的简体中文文本值。
- 不改键名、其他语言、英文基础数据（插件根目录的 `wiki-data.txt`、`cube-wiki-data.txt`）、插件 C++、构建脚本与加载逻辑。
- `cube-wiki-data.txt` 保留行内 `\x1e`（材料分隔）、`\x1f`（输出分隔）控制符与 `ÿcX` 颜色码；不得改行结构、配方对应关系或非中文内容。
- **其他插件**：不新增 `strings/` 文件（D2R 只加载固定文件名），不新建 `strings/d2rloader/` 目录。将需要覆盖的文本键按 `material-upgrade` 的既有做法加入 `Eastern_Sun_Resurrected.mpq/data/local/lng/strings/item-modifiers.json` 或其他既有 `strings/*.json`：保留来源条目的 `Key`、`id`、`enUS` 与其他语言字段，仅调整 `zhCN`。
- 插件文本覆盖机制：游戏优先查 `d2r:<Key>`（本模组 `strings/*.json`），再回退插件内置文本。插件命名空间文本用完整 Key 覆盖，例如 `celestialrayone.transfer-to-stash:TransferButtonTooltip`；这类覆盖条目不需要 `id`。

### 3.2 UI 布局文本引用

- 布局文件只允许改文本字段：`text`、`textString`、`buttonLegendString`、`tooltipString`、`textStrings`、`hint.text`。
- 不得改坐标、尺寸、动画、导航、消息名、脚本逻辑、资源路径。
- 布局文本不得硬编码中文；必须通过 `@Key`（模组字符串）或 `@d2r:Key`（原生/模组字符串）引用。
- 插件布局中的引用必须是完整命名空间引用，如 `@d2r:CubeRecipes`；不得写未限定的 `@CubeRecipes`。
- 允许在 `Eastern_Sun_Resurrected.mpq/data/global/ui/layouts/esr-wiki-overlay/` 新增覆盖插件内嵌布局的文件；仅改文本字段，其余字段与插件版本保持一致。
- 允许在 `ui.json` 新增文本条目，必须提供唯一 `id`、`Key`、`enUS`、`zhCN`；新增 `id` 前扫描全库占用，避免与上游冲突。

### 3.3 文档简中文本（`docs/zhCN/`）

- 默认仅允许修改 `docs/zhCN/` 下 `.html`、`.htm` 文件中的简体中文文本内容（含 `drop-finder.html` 的中文物品名称等文本数据）。
- 新增、删除页面或同步 HTML 结构（标签、属性、链接目标、资源路径、脚本/样式引用）属于结构同步，需用户明确授权；复制英文上游结构时仅替换或保留简体中文文本，不得修改脚本/样式内容或资源文件本身。提交说明必须列出结构差异文件与差异点。
- 未经授权不得修改 HTML 结构、标签、属性、链接目标、CSS、JavaScript 逻辑、图片/字体等资源路径与文件名；不得修改 `docs/` 其他语言目录或 `docs/` 根目录文件。
- 保留原文件编码（当前均为无 BOM UTF-8）、LF 换行与末尾换行；结构同步时保持与英文源相同的结构，文本节点仅保留简体中文译文。
- 术语与标点遵循第 6 节及 `i18n/docs-terms.csv`；文档与游戏内文本不一致但暂未同步的条目继续记录在 `i18n/docs-sync-pending.md`。
- 修改前、后运行 `python tools/i18n_docs_check.py`，报告写入 `i18n/reports/docs-check.csv` 与 `docs-summary.csv`；已知基线见第 8 节。

## 4. 上游同步

- 定期 `git fetch upstream`，对比 `upstream/main` 与当前分支；`upstream/3.4` 为历史分支，仅作追溯。
- 上游改动了本分支也改过的文件时，**必须拉取并解决冲突**，不得丢弃上游改动。
- 冲突处理原则：非 `zhCN` 字段、`Key`、`id`、结构一律取上游；`zhCN` 取本分支译文；若上游同时改了 `enUS`，按新 `enUS` 重新核对译文与占位符。
- 布局文件合并：坐标、尺寸、动画、导航、消息名等非文本字段取上游；文本字段保留本分支引用。
- 插件布局覆盖文件合并：与插件新版 `kCubeButtonLayout` 对比，非文本字段取插件新版，仅保留 `tooltipString` 的 `@d2r:Key` 引用。
- 插件本地化文本合并（`locales/zhCN/*.txt`）：控制分隔符、行结构、新增条目与英文基础数据取上游；本分支已有的简中文本修正保留，若上游同步修改了对应英文/中文，按新英文与官方术语重新核对。
- 文档简中文本合并（`docs/zhCN/*.html`、`*.htm`）：HTML 结构、链接、脚本、样式与资源路径取上游；本分支的简中译文保留，上游更新中文文本时按新版英文与术语表核对合并。
- 插件命名空间 Key 覆盖：插件升级后确认仍定义该 Key，否则覆盖会静默失效。
- 上游同步后必须检查：布局文本引用是否仍存在、`ui.json` 新增 `id` 是否与上游冲突、21 个 JSON 可解析、`i18n_check.py` 与 `i18n_terms.py` 通过；涉及 docs/wiki 时运行对应审计。
- 禁止 `git push --force` 覆盖他人提交；禁止改写已推送历史。
- 推送目标为 `origin`（复刻仓库）。上游仓库无写权限。

## 5. 文本修改不变量

修改 `strings/*.json` 时：

1. 只改目标条目的 `zhCN` 值。`Key`、`id`、`enUS`、`zhTW` 及其他语言、条目顺序、数组结构不动（新增插件覆盖条目按 3.1 例外）。
2. 保留文件原有的 BOM、LF 换行、缩进宽度与末尾换行状态；各文件不统一（多数 4 空格，`item-modifiers.json` 为 8 空格；部分文件无末尾换行；`item-names.json` 无 BOM），不要统一改写。
3. 保留颜色码 `ÿcX`（含 `ÿc;`、`ÿc0`–`ÿc9` 等）与 enUS 的多重集一致；不得手写译文覆盖带颜色前缀的原文。
4. 占位符 `%d`、`%+d`、`%s`、`%%`、`%0`、`%1` 必须与 enUS 一致；`enUS` 写 `+%d`、`zhCN` 写 `%+d` 属官方惯例。
5. 删除条目必须有两项证据：重复 Key 解析规则（D2R 取数组首条）或明确的 mod 数据调整；不得凭推测删除。
6. 批量替换优先用 `tools/i18n_apply.py`（按 `file,key,value` 精确替换），不要用全局正则替换。
7. 修改后必须通过第 8 节校验；非 `zhCN` 行变更数必须为 0。

## 6. 翻译规范

完整规则见 `i18n/README.md`，核心：

- **官方简体中文是权威基线**：先对齐官方，再记录“官方待改进”项，不擅自改官方既有译名；官方快照仅参考 `enUS` 与 `zhCN`。
- 游戏内字符串术语以 `i18n/glossary.csv` 为唯一权威；锁定术语（`status=locked`）不得违反。新增术语同步更新 glossary。
- `docs/zhCN/` 与 ESR Wiki 简中文本的跨语境术语（含多义词、旧译）以 `i18n/docs-terms.csv` 为补充权威；与 glossary 冲突时以游戏内已锁定术语为准。
- 与官方不一致且需保留的条目，必须登记 `i18n/overrides.csv`（`file,key,reason,status,owner,date`）。
- 标点：中文全角（`：`、`，`、`？`、`。`、`、`、`（）`、`……`），不用“半角 + 空格”。
- 空格：数字、不译英文、占位符与中文之间加空格（`每 2 秒`、`回复 25% 生命值`）；数字与 `%` 之间不加空格。
- ESR 新创词无官方依据时，按游戏语境给出统一译名并登记 glossary，避免同概念多译名。

## 7. 工具职责

| 工具 | 用途 |
|---|---|
| `tools/i18n_report.py` | 生成官方 vs ESR 全量台账（`i18n/reports/official-vs-esr.csv`） |
| `tools/i18n_check.py` | JSON、占位符、颜色码、禁用词、锁定术语、override、跨文件冲突校验 |
| `tools/i18n_todo.py` | 按 `translation_diff` 生成分批待改清单 |
| `tools/i18n_apply.py` | 按清单精确替换 `enUS`/`zhCN`，保留编码与格式；支持 `--dry-run` |
| `tools/i18n_normalize.py` | 标点、空格、术语规范化（幂等，可重复执行） |
| `tools/i18n_terms.py` | 按 glossary `scope` 校验术语一致性 |
| `tools/i18n_percent_audit.py` | 审计固定值误用 `%%` |
| `tools/i18n_review.py` | 生成人工审阅表（按文件，带标记） |
| `tools/i18n_glossary_sync.py` | 从当前字符串回填 glossary 的 `esr_zhCN`/`match`/`decision` |
| `tools/i18n_dedup.py` | 删除重复 Key（按首条优先或指定 id） |
| `tools/i18n_plugin_strings.py` | 生成 `material-upgrade` 插件文本覆盖 |
| `tools/i18n_data_audit.py` | 审计数据表引用的字符串 Key（`missing` / `official_only`） |
| `tools/i18n_docs_check.py` | 只读审计 `docs/zhCN/` 与英文源的结构、链接、术语、符文名、未译与 `drop-finder.html` 数据；输出 `i18n/reports/docs-*.csv` |
| `tools/i18n_wiki_check.py` | 只读审计 ESR Wiki 插件 `locales/zhCN/` 三文件的编码、行结构、列数、控制符、颜色码、术语、符文名与未译；输出 `i18n/reports/wiki-*.csv` |
| `tools/i18n_audit_common.py` | 上述两个审计脚本共用的术语加载、代码白名单与文本工具（不单独运行） |

`i18n/reports/` 下的 CSV 均为脚本输出或一次性审阅产物，已被 `.gitignore` 忽略，不入库，不要手工编辑结果列；`i18n_todo.py` 依赖 `official-vs-esr.csv`，运行前先执行 `i18n_report.py`。`i18n/docs-terms.csv` 为 docs/wiki 审计的术语映射，多义词按英文上下文匹配，禁止对中文做全局替换。

## 8. 验证基线

提交前必须执行：

```bash
python tools/i18n_check.py
python tools/i18n_terms.py
python tools/i18n_docs_check.py
python tools/i18n_wiki_check.py
```

- 当前基线（上游 3.4.02 合并后）：`i18n_check.py` **error 0，warning 95**（`missing_zhCN` 90、`official_placeholder_divergence` 5）。
- `i18n_terms.py` 违规必须为 0。
- warning 数量变化需在提交说明中解释原因，不得用新增 override 掩盖真实错误。
- 21 个 JSON 必须全部可解析。
- `i18n_docs_check.py`：**error 0，warning 14**（`unique_weapons.htm` 的 14 条 `link_anchor_missing`，英文上游同样缺少对应锚点）；三个旧页面 `anointments.htm`、`changelogs.html`、`corruptions.htm` 已于 2026-12-30 删除。审计脚本默认不因 error 返回非零，`--strict` 可在需要时启用。
- `i18n_wiki_check.py`：**error 0，warning 0**；`wiki-data.txt` 112,923 行、17 PAGE/150 ENTRY/4627 BLOCK，`cube-wiki-data.txt` 981 行/628 条 `LINE R`，`ui-strings.txt` 329 条。
- 修改插件 `locales/zhCN/*.txt` 后，运行 `python tools/i18n_wiki_check.py` 并核对 `\x1e`/`\x1f` 分隔符、`ÿcX` 颜色码与行结构未变；修改 `docs/zhCN/` 后，运行 `python tools/i18n_docs_check.py` 并核对 HTML 结构、链接、脚本与样式未变（经授权的结构同步除外）；`git diff --check` 通过。
- 数据表引用审计：`python tools/i18n_data_audit.py`；当前基线 184 条（`missing` 178、`official_only` 6），详见 `i18n/upstream-issues.md`。

游戏内验证由用户执行；游戏安装目录（`E:\SteamLibrary\steamapps\common\Diablo II Resurrected`）**只读**，禁止修改、禁止自动化写入。

### 本地目录联接（开发环境）

- 本机将 `E:\SteamLibrary\steamapps\common\Diablo II Resurrected\mods\Eastern_Sun_Resurrected\{d2rloader,Eastern_Sun_Resurrected.mpq,LootFilters}` 通过 NTFS 目录联接（junction）指向仓库同名目录；修改仓库文件后重启游戏即生效，无需手动复制。
- 游戏安装目录仍只读：不得通过游戏目录路径写入、修改、删除或替换文件；不得删除、重建或替换上述联接（除非用户明确要求）。编辑目标始终是仓库路径。
- 游戏运行会通过联接向仓库写入 `d2rloader/logs/`（已由 `.gitignore` 忽略）及可能的 `Eastern_Sun_Resurrected.mpq/esr_launcher_manifest.json`（已忽略）；不得提交这些运行产物。切换分支、`git pull` 或批量改写仓库文件前先关闭游戏。

## 9. 临时文件与探测

- 探针、试译、验证用临时文件一律放 `G:\tmp\`，不得提交，不得留在工作区。
- 探针需可还原：先备份目标文件，验证后提示用户还原。
- 不提交 `__pycache__`、编辑器临时文件、截图等。

## 10. 提交规范

- 遵循 Conventional Commits（`type(scope): subject`），subject 用中文，一行说明改了什么。
- 正文列要点：影响文件、条数、术语依据、验证结果。示例：

```text
fix(i18n): 统一掉宝率与金币获取量等 P3 属性短语

- Magic Find → 掉宝率、Gold Find → 金币获取量（官方 UI 术语）。
- 15 处 zhCN 短语修正（item-modifiers 10、skills 5）。
- glossary 新增 4 条锁定术语。
```

- 按主题拆分提交：术语统一、错译修正、格式规范化、工具/文档分开。
- 只提交本分支允许路径；提交前 `git status` 确认无范围外改动。
- 提交后默认不推送，除非用户明确要求。

## 11. 禁止事项

- 修改任何非 `zhCN` 文本、其他语言、`Key`、`id`（新增插件覆盖条目按 3.1 例外）。
- 修改 `docs/`（`docs/zhCN/*.html`、`docs/zhCN/*.htm` 的简体中文文本除外）、`LootFilters/`、`d2rloader/`（第 3 节例外除外）、`patchnotes/`。
- 未经用户明确授权新增/删除 `docs/zhCN` 页面或修改 HTML 结构、标签属性、链接目标、CSS/JS 逻辑或资源路径（授权结构同步按 3.3 执行）；不得修改插件英文基础数据。
- 在文本层修补游戏引擎逻辑缺陷（如 tooltip 分隔符），应报告并记录，不改文本绕过。
- 修改布局文件除文本字段以外的任何字段，或硬编码中文。
- 在 `strings/` 下新建 D2R 不会加载的字符串文件名，或新建 `strings/d2rloader/` 目录。
- 修改插件 C++、构建脚本、加载逻辑，或修改外部插件仓库 `G:\source\repos\d2rloader_plugins`。
- 掩盖校验错误：删除检查项、放宽规则、批量加 override 而无逐条理由。
- 使用游戏内文件作为编辑目标；游戏目录只读（本机 `mods` 下三个目录为指向仓库的 junction，编辑走仓库路径，不得删除/替换联接或经游戏路径写入）。
- 提交探针、临时脚本、截图、`G:\tmp` 内容。
- 强制推送或改写已推送历史。
