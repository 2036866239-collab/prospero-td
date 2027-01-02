extends Node
## 全局事件总线（Autoload）。
## 约定：系统之间不互相持有节点引用，只通过这里的信号通信。
## 命名规则：陈述式 = 系统广播的状态变化；*_requested = UI/输入发出的玩家意图。
## 注意：连接 EventBus 必须用成员方法（不要用捕获 self 的 lambda），否则场景重载后旧 lambda 会残留。

# --- 经济 / 城门 ---
signal gold_changed(gold: int)
signal gate_changed(gate_hp: int)
signal gate_depleted

# --- 战斗 ---
signal enemy_spawned(enemy)
signal enemy_died(enemy, reward: int)
signal enemy_leaked(enemy, lives_cost: int)
signal tower_built(tower)
signal tower_upgraded(tower)
signal tower_sold(tower, refund: int)
signal tower_frozen(tower)              ## 塔被 Boss 冰封
signal tower_thaw_changed(tower)        ## 解冻连点进度变化
signal tower_destroyed(tower)           ## 预留（目前没有塔会被摧毁）
signal sanctuary_fired(target)          ## 圣所光柱发射
signal sanctuary_state_changed(ready: bool)

# --- 波次 / 流程 ---
signal wave_started(index: int, total: int, title: String)
signal wave_cleared(index: int)
signal wave_phase_changed(in_wave: bool)   ## 进入/离开战斗波次（HUD 空位圈降亮）
signal wave_plan_ready(total: int)   ## 波次总数（HUD 底部时间轴画几格）
signal lane_unlocked(lane_name: String)
signal wave_prep_tick(seconds_left: float, rush_bonus: int)
signal wave_preview_ready(index: int, preview: String, teach: String)   ## 下一波预告（HUD 准备面板显示）
signal awakening_changed(value: float, max_value: float)
signal awakening_full
signal awakening_ready                                    ## 觉醒条攒满，可供玩家提前发动
signal awakening_trigger_requested                        ## HUD 请求发动原体之怒
signal awakening_started
signal cutscene_line(text: String)   ## 演出字幕
signal victory
signal defeat
signal hint_requested(text: String)     ## 轻提示（toast）

# --- 手感反馈（Feel 配方 → HUD 表现层） ---
signal flash_requested(color: Color, alpha: float, duration: float)      ## 全屏闪色（白闪/受击红闪）
signal vignette_requested(color: Color, alpha: float, duration: float)   ## 屏幕边缘光晕（漏怪红晕/波次暗角）
signal boss_intro_requested(title: String)                               ## Boss 登场名条横幅
signal coin_fly_finished                                                 ## 击杀金币飞到 HUD 金币位

# --- 鼠标选择 ---
signal slot_clicked(slot)
signal tower_clicked(tower)
signal ground_clicked
signal selection_changed(kind: String, target)

# --- 玩家意图 ---
signal build_requested(tower_data)
signal upgrade_requested
signal sell_requested
signal reinforce_requested                     ## HUD 请求花金币立即补员
signal next_wave_requested
signal speed_requested(multiplier: float)
signal deselect_requested

# --- 可操控英雄（千子连长·阿里曼） ---
signal hero_spawned(hero)
signal hero_hp_changed(hp: float, max_hp: float)
signal hero_state_changed(alive: bool, revive_left: float)
signal hero_cd_changed(q_left: float, q_max: float, e_left: float, e_max: float)
signal hero_selected(selected: bool)
signal hero_mode_changed(mode: String)       ## "melee" 动力锯 / "ranged" 法球
signal hero_skill_requested(skill: String)   ## "q" 灵能风暴 / "e" 相位跃迁
