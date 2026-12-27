class_name Combat
extends RefCounted
## 伤害类型与减伤公式集中在此，后续要加护甲穿透/易伤/元素抗性都从这里扩展。

enum DamageType { PHYSICAL, ENERGY, TRUE }

const TYPE_NAMES := {
	DamageType.PHYSICAL: "物理",
	DamageType.ENERGY: "能量",
	DamageType.TRUE: "真实",
}

## 结算一次伤害：
##   物理 = max(伤害 - 护甲, 1)          —— 高攻速低单发被护甲克制
##   能量 = max(伤害 × (1 - 能量抗性), 1) —— 无视护甲，被能量抗性克制
##   真实 = 原样伤害
## min_damage：单次命中保底伤害；持续伤害(DoT)按帧结算时应传 0，避免小 delta 被保底放大
static func resolve(amount: float, type: DamageType, armor: float, energy_resist: float, min_damage := 1.0) -> float:
	match type:
		DamageType.PHYSICAL:
			return maxf(amount - armor, min_damage)
		DamageType.ENERGY:
			return maxf(amount * (1.0 - clampf(energy_resist, 0.0, 0.95)), min_damage)
	return maxf(amount, min_damage)


static func type_name(type: DamageType) -> String:
	return TYPE_NAMES.get(type, "未知")
