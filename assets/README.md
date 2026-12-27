# 战锤塔防 · 第一关素材包：普罗斯佩罗之焚（Burning of Prospero）

整理日期：2026-12-26
画风目标：《王国保卫战》式手绘卡通 2D 塔防；背景设定在荷鲁斯叛乱早期。

目录分两块：

- `original/` —— 网上找不到合法免费的对应素材，**原创生成**的同人风素材（统一画风、粗黑描边、Q 版比例）。
- `cc0/` —— 网上找到并下载的**免费 CC0** 2D 素材（可商用、无需署名，拿来当占位/底座/UI）。

---

## 1. original/ 原创素材（第一关可用）

### 背景与界面

| 文件 | 尺寸 | 说明 |
|---|---|---|
| `original/backgrounds/bg_level01_prospero_siege.png` | 1792×1024 | 第一关俯视战场地图：右上为千子的金色城市 Tizca（金字塔、尖塔、城门、大火），左下为冰原海岸 + 维京长船 + 空降舱（太空野狼登陆点），中间一条土路直通城门；路上/路旁已画好 **7 个金色圆台**作塔位 |
| `original/backgrounds/banner_title_prospero.png` | 1792×1024 | 标题画面主视觉：太空野狼军团冲锋、千子巫师在金字塔城墙上放灵能火焰；上方天空较空，适合叠标题文字 |

### 单位精灵（透明底 PNG，可直接拖进 Godot）

| 文件 | 尺寸 | 阵营/定位 | 说明 |
|---|---|---|---|
| `original/sprites/enemy_sw_blood_claw.png` | 959×793 | 太空野狼 · 近战小兵 | 血爪：冰蓝动力甲 + 狼皮 + 冰霜链锯剑，朝右冲锋 |
| `original/sprites/enemy_sw_grey_hunter.png` | 956×845 | 太空野狼 · 远程兵 | 灰猎手：冰蓝动力甲 + 狼皮 + 爆弹枪，朝右开火 |
| `original/sprites/enemy_sw_thunderwolf_rider.png` | 909×934 | 太空野狼 · 快速单位 | 雷霆狼骑兵：骑巨狼冲锋，举冰霜战斧 |
| `original/sprites/enemy_sw_wolf_guard_terminator.png` | 1012×827 | 太空野狼 · 重装/精英 | 狼卫终结者：狼头盾 + 雷锤，血厚走得慢 |
| `original/sprites/enemy_sw_rune_priest.png` | 857×994 | 太空野狼 · 辅助兵 | 符文牧师：深蓝符文甲 + 兜帽 + 狼头法杖，冷蓝闪电，反灵能光环 |
| `original/sprites/enemy_sw_leman_russ_boss.png` | 977×1049 | 太空野狼 · Boss | 黎曼·鲁斯（狼王原体）：白鬃长须 + 双狼肩甲 + 冰霜巨剑 + 爆弹枪 |
| `original/sprites/tower_ts_sorcerer.png` | 745×960 | 千子 · 巫师塔 | 红金动力甲巫师，手托蓝粉灵能火焰，持弯刀法杖（已重画去底座，可直接站在圆台上） |
| `original/sprites/tower_ts_rubric_marine.png` | 816×960 | 千子 · 红字战士塔 | 红字战士：符文动力甲 + 爆弹枪 + 弯刀，带青色尘埃（同上，无底座） |
| `original/sprites/tower_ts_pyramid_nexus.png` | 771×929 | 千子 · 金字塔奥术塔 | 金色阶梯金字塔 + 悬浮水晶 + 符文环，自带基座 |
| `original/sprites/magnus_sitting.png` | 989×1238 | 马格努斯 · 坐姿（剧情叠层） | 悔恨垂首坐在石座上的原体，用于常规波次期间叠在背景右上金字塔处 |
| `original/sprites/magnus_awakened.png` | 1002×1265 | 马格努斯 · 觉醒（剧情叠层） | 起身怒吼、双手托蓝粉灵能与金色闪电、法杖悬浮；觉醒条满时切换 |

- `original/sprites/_contact_sheet.png`：9 个单位（6 野狼 + 3 塔）的预览拼图；`_magnus_preview.png`：坐/醒两张预览。
- `original/raw/`：未抠图的**洋红底原图**。想自己重新抠图、改色、或扩图时从这里开始。
- `original/projectiles/`、`original/ui/`、`original/fx/explosion_arcane.png`、`fx/nova_ring.png`：弹道/图标/特效（由另一会话的素材助手补齐）。
- 生成方式：AI 图像生成，统一提示词风格为 “Kingdom Rush 式手绘卡通、粗描边、Q 版比例”。

### 序章漫画（`original/comic/`，1536 宽，已裁掉底部标题条）

| 文件 | 尺寸 | 画面 | 旁白（在 Godot 里叠字） |
|---|---|---|---|
| `prologue_01_vision.png` | 1536×894 | 马格努斯打坐预言：荷鲁斯击碎金鹰、金色王座起火 | 他看见了未来——战帅荷鲁斯将要背叛帝皇。 |
| `prologue_02_forbidden_sorcery.png` | 1536×948 | 马格努斯在金字塔顶向星空放出灵能光束 | 为了警告帝皇，他打破了尼凯亚禁令，施下巫术。 |
| `prologue_03_the_order.png` | 1536×919 | 黄金王座前，荷鲁斯向鲁斯低语；鲁斯握冰霜剑 | 帝皇震怒。荷鲁斯在狼王耳边低语——把“带回”改成了“杀”。 |
| `prologue_04_silence.png` | 1536×876 | 马格努斯垂首坐在金字塔台阶上，子嗣在台阶下仰望 | 马格努斯下令不得迎战，独自坐在金字塔顶，悔恨不语。 |
| `prologue_05_the_wolves_come.png` | 1536×925 | 炮火中的普罗斯佩罗：空降舱、巨龙船首星舰、城头的千子 | 但狼群不会等待。普罗斯佩罗，陷落了第一夜。 |
| `_contact_sheet.png` | — | 5 格总览 | — |

### 原体觉醒（结局高潮）资源

- `original/sprites/magnus_sitting.png` → `magnus_awakened.png`：两张同角色透明叠层（建议锚点 bottom_center，位置约在背景右上大金字塔顶，参考 `level01_design.json` 的 `magnus_overlay`，数值需微调）。
- `original/fx/fx_magnus_awakening_blast_additive.png`（1792×1024，纯黑底，**加色混合**）/ `fx_magnus_awakening_blast_alpha.png`（同图带透明通道，普通混合）：右上亮心 → 全屏蓝粉金冲击波。

### 第一关地图与设计数据

- **v2（当前定稿，2026-12-26 用户拍板）**：
  - `original/backgrounds/bg_level01_prospero_siege_v2.png`：新背景——左上新增北侧土路支路，中上新增大型“金字塔圣所”固定特殊塔位圆台（约 910,360）
  - `original/level01_map_meta_v2.json`：`lanes.main`（21 点）+ `lanes.north`（29 点，第 5 波开启，600,805 汇流）+ 6 个常规塔位 + `special_slots`（圣所，固定不可拆不可卖）
  - `original/level01_design.json`：v2 完整设计数据——玩家身份、序章漫画与旁白、马格努斯叠层锚点、觉醒条（8 波增量）、经济数值、**8 波**敌人编成（含 `lane` 与第 5 波北侧开入口）、6 种敌人特性、Boss 鲁斯技能（冰封塔连点解冻/半血二阶段/冰霜光环）、圣所光束规则。供主开发会话直接接入。
- v1（回退用）：`original/backgrounds/bg_level01_prospero_siege.png` + `original/level01_map_meta.json`（7 塔位 + 18 点单路径），保留不动。
- `original/_style_pixel_test/`：像素化画风样张（2 个精灵 + 2 档背景），供确认新画风方向用，未进 manifest。

### 关卡设定（与原著一致）

- 普罗斯佩罗之焚：太空野狼军团（鲁斯）奉帝皇之命讨伐千子（马格努斯），千子守城。所以塔防默认：**玩家用千子三座塔守城，敌人波次是太空野狼**（血爪 → 灰猎手 → 雷霆狼骑 → 终结者 → 符文牧师 → 鲁斯），敌人从左下冰原出发，沿土路走到右上城门则扣血。
- 已确认的关卡设定：玩家是**违令守城的千子连长（阿里曼视角）**；**胜利条件 = 第六波结束前城门不破、把觉醒条撑满**，触发“原体之怒”全屏清场后过关（而非全灭敌人）；城门先破则失败。
- 如果你想让玩家扮演太空野狼（塔位改成防御工事、敌人换成千子），可以把 `tower_ts_*` 和 `enemy_sw_*` 对调，精灵朝向是右，向右走/向左走用 `flip_h` 翻转即可。

---

## 2. cc0/ 免费下载素材（全部 CC0 1.0，可商用、无需署名）

### `cc0/opengameart/tower-defense-top-down/` —— Kenney《Tower Defense (Top-Down)》

- 来源：https://opengameart.org/content/tower-defense-top-down
- 作者：Kenney（kenney.nl）；许可：CC0 1.0（见包内 `License.txt`）
- 内容：**299 个独立 PNG** + 图集（`Tilesheet/`，含 @2 高清版）+ SVG 矢量源（`Vector/`）+ 预览图。包含地块、道路、炮塔、敌人、子弹、粒子、HUD 数字。
- 画风：扁平卡通俯视角，和《王国保卫战》的粗描边手绘不同，但**结构完整**：拿来做原型、做塔位网格、做 HUD 数字、做粒子/爆炸都合适。

### `cc0/opengameart/tower-defense-assets/` —— Kenney《Tower Defense (Isometric)》

- 来源：https://opengameart.org/content/tower-defense-2
- 作者：Kenney；许可：CC0 1.0（包内 `License.txt`）
- 内容：**235 个 PNG** + 图集（`Spritesheet/` 带 XML 帧信息）+ `Preview.png` / `Sample.png`。等距视角的地形块、城堡塔楼、装饰（树、水晶、岩石）。
- 画风：等距扁平矢量，可做地形占位或参考，不适合直接当第一关主美术。

### `cc0/opengameart/backgrounds/` —— 塔防空背景模板 ×3

| 文件 | 尺寸 | 来源 |
|---|---|---|
| `tower-defense-grass-background.jpg` | 1280×720 | https://opengameart.org/content/tower-defense-grass-background |
| `tower-defense-snow-background.jpg` | 1280×720 | https://opengameart.org/content/tower-defense-snow-background |
| `tower-defense-sand-background.jpg` | 1280×720 | https://opengameart.org/content/tower-defense-sand-background |

- 许可：CC0 1.0。俯视空地背景，上面留出路径/塔位线，可用于快速搭关卡或当 UI/图鉴底板。
- 这三个页面在 OpenGameArt 上署名是上传者，原始作者为 Kenney 系列素材，CC0 无需署名。

### 看了但没下载的（备选，需要时再说）

- **Kenney Tower Defense Kit**（3D 低模 160 件，CC0）：https://kenney.nl/assets/tower-defense-kit —— 是 3D 包不是 2D；如果以后想做 2.5D（3D 渲染成序列帧）可以用。
- **CraftPix 免费《Tower Defense 2D Game Kit》**：画风最接近《王国保卫战》，但站点要注册才能下，且授权是 CraftPix 自有免费协议（可商用、不可转售/再分发素材本身），不是 CC0；需要的话可以再帮你弄。
- Kenney 其余 2D 包（UI Pack、Fantasy UI Borders、Toon Characters 等）：kenney.nl/assets 均有 CC0 版本，适合补 UI 与图标。

---

## 3. 版权与合规提醒（重要）

- Warhammer 40,000 / 荷鲁斯叛乱 / 太空野狼 / 千子 均为 **Games Workshop** 的知识产权。网上没有合法免费的“战锤官方 2D 素材”；Steam 上《Horus Heresy: Legions》等游戏的卡图、立绘有版权，**不能拿来用**。所以这部分是原创生成的同人风素材。
- 按 GW 的 **Fan Content Policy**：免费发布的同人作品（不商用、注明“非官方”、不使用 GW 官方 logo）通常允许；**商业发行需要授权**。自己学习、本地玩、免费分享完全没问题，发布时记得标一句 “Unofficial fan-made content, not affiliated with Games Workshop”。
- `cc0/` 里的素材是 CC0 1.0，没有任何使用限制，商用也可以（署名 Kenney 是礼貌但非必须）。

## 4. 在 Godot 里的用法建议

1. 新建 Godot 工程后，把 `assets/original/` 整个拖进工程（`res://assets/original/`），背景作为 `Sprite2D` 或 `TextureRect`。
2. 背景按 1920 宽展示时缩放约 1.07 倍，`level01_map_meta.json` 里的坐标乘同一个缩放系数即可。
3. 单位精灵保持默认 `Filter = Linear`，缩放用 `scale`，不要把导入尺寸固定死。
4. 先跑通“1 张图 + 2 座塔 + 3 种敌人 + 1 波”的垂直切片，再考虑给单位画待机/攻击/死亡帧。
