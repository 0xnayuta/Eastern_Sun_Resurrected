# 已完成工作记录

本文件保存从 `i18n/README.md` 拆出的历史完成记录，便于保持 README 精简。当前规范、检查基线与待办见 `i18n/README.md`；文档/Wiki 同步细节见 `i18n/docs-sync-pending.md`；数据表引用遗留项见 `i18n/upstream-issues.md`。

> 以下数字与页面状态为对应阶段的历史记录；当前基线以 `i18n/README.md` 与各审计脚本实际输出为准。

## 1. 字符串与术语

| 项 | 结果 |
|---|---|
| 官方基线冻结 | 21 个 JSON、12260 条（去重 12254），`i18n/official/3.4.95041`，只读 |
| batch1 官方对齐 | `apply_official` 254 条（`item-modifiers` 146、`ui` 93、`ui-controller` 15）；自译 34 条；`banned_term` 7→0、`placeholder_mismatch` 30→0、error 37→0 |
| batch2 官方对齐 | `apply_official` 299 条（`skills.json`）；自译 30 条（28 keep、2 revise），6 条空值跳过 |
| batch3 官方对齐 | `apply_official` 1351 条（`item-names` 842、`item-nameaffixes` 509） |
| batch4 官方对齐 | `apply_official` 773 条（`bnet` 5、`chinese-overlay` 8、`commands` 11、`item-gems` 23、`levels` 242、`monsters` 388、`objects` 18、`quests` 6、`shrines` 26、`vo` 46）；`vo` 自译 86 条进入审查 |
| `enus_changed` | 当时 320 条按“语义重译 + 官方术语”处理：placeholder_only 17、minor 57（55 套官方、2 保留）、major 245 重译/保留、无官方 zhCN 1 条；全部登记 override |
| 固定值 `%%` | 20 个条目、39 处 `%%` 改为单 `%`（`enUS`/`zhCN` 同步）；`i18n_percent_audit.py` 复检 0 |
| N1–N4 规范化 | N1 标点全角 721、N2 空格 698、N3 术语 307、N4 新创词 11；四条规则复查 0 变更，可重复执行 |
| 重复 Key | 实验确认 D2R 取数组首条（与 `id` 无关）；清理 `commands.json` 的 `D2CommandFriendsRevokeDescription` 重复条目，`duplicate_key` 归零 |
| P1–P4 清理 | P1 明确错误 53 条（符文名 43、繁体 7、引号/误译/英文残留 3）；P2 格式 184 条（`+%d`→`%+d` 等）；P3 行尾空格 73 条；P4 抽样 20 条（OK 8、MINOR 7、ISSUE 4、NOTE 1） |
| 颜色码与错位重译 | 颜色码 36 条（符文前缀 20、PUA 转 ÿc 8、错位 8）；错位重译 13 条（`圣化（饰品）` 6、`巫妖王加成` 6、`eternalreigndesc` 1） |
| 外部引用 | 79 条（`s01`–`s30` 输出符文名 77、底材英文 2）；技能名引用统一 11 条 |
| 宝石与符文 | 宝石品级/旧称修正 44 条；东日符文 46 条改假名、原版符文 33 条加编号与英文、概念符文 15 条改图标单字；选择器与配方引用同步 82 条 |
| 插件文本 | `material-upgrade` 480 条写入 `item-modifiers.json`（仅简中校正），键位提示规范 3 条；参考提交 `1c02aa02` |
| UI 布局与插件文本 | `ui.json` 新增 8 条（储物箱标签/搜索/转移/魔盒配方）；4 个布局文本字段改 `@Key`；`esr-wiki-overlay` 3 条统一为“赫拉迪姆魔盒”，布局覆盖 `HoradricCubeButtonhd.json` |
| 术语表 | `glossary.csv` 最终 565 条（locked 565、provisional 0），覆盖技能、UI、状态名、底材、符文、职业名、进阶职业名、技能分页与文档确认术语 |
| `docs-terms.csv` | 91 条，覆盖 docs/zhCN 与 ESR Wiki 的多义词/旧译拦截规则 |

## 2. 文档与 Wiki（Phase 1—4）

| 阶段 | 结果 |
|---|---|
| Phase 0 审计工具 | 新增 `docs-terms.csv`、`i18n_docs_check.py`、`i18n_wiki_check.py`、`i18n_audit_common.py`；docs 基线 error 7，wiki error 0 |
| Phase 1 docs 结构同步 | 修复 `specializations.htm`、`unique_armors.htm`、`unique_weapons.htm`、`runewords.htm`、`sets.htm` 结构差异；docs error 7→0 |
| Phase 2 D1–D3 | 修正 docs/zhCN 全部页面的术语、底材名、数字、漏译、标点与空格；`drop-finder.html` 的 `DF_UI`/`DF_NAMES` 同步游戏 strings；docs warning 15336→3419，随后 Phase 4 修复 `gemwords.htm` 3419 条 |
| Phase 3 W1–W3 | 修正 `ui-strings.txt`（329 行）、`cube-wiki-data.txt`（981 行/628 条 `LINE R`）；重建 `wiki-data.txt`（112,923 行/17 页）；wiki warning 16681→0，三文件 0 error/0 warning |
| Phase 4 复查 | 修复职业名（巫师/猎法者）、全角标点、底材旧称、术语表 51 项 provisional 锁定、技能分页方案 B、`To/to` 残留、`钢铁傀儡`、词缀前缀/后缀名称与 `+X XXX技能等级` 描述；wiki 保持 0/0 |
| 3.4.02 上游合并 | merge `d6e0e684` 吸收 `556c6ddb`/`92224528`/`6eae0284`；解决 `runewords.htm`、`unique_others.htm`、`unique_weapons.htm` 冲突；同步 `wiki-data.txt` 远程多重箭触发文案 |
| 遗留页清理 | 删除已被 `special_crafting_outcomes.htm` 取代的 `anointments.htm`、`corruptions.htm` 及过期 `changelogs.html`；docs 审计由 0 error/17 warning 降为 0 error/14 warning（仅 `unique_weapons.htm` 14 条上游锚点缺失） |

当前基线：`i18n_check.py` 0 error/95 warning、`i18n_terms.py` 0 违规、`i18n_docs_check.py` 0 error/14 warning、`i18n_wiki_check.py` 0 error/0 warning；21 个 strings JSON 可解析；`i18n_data_audit.py` 184 条（`missing` 178、`official_only` 6）。

## 3. 相关记录

- 文档与 Wiki 逐项同步记录、历史底材表与当前待确认项：`i18n/docs-sync-pending.md`。
- 数据表引用与上游遗留项：`i18n/upstream-issues.md`。
- 术语与偏离登记：`i18n/glossary.csv`、`i18n/docs-terms.csv`、`i18n/overrides.csv`。
