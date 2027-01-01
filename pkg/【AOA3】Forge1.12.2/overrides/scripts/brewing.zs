//brewing.addBrew(IIngredient input, IIngredient ingredient, IItemStack output, @Optional boolean hidden);
//brewing.addBrew(<ore:blockGlass>, <ore:logWood>, <minecraft:beacon>);
//brewing.addBrew(<ore:ingotGold>, <minecraft:obsidian>, <minecraft:wool:3>, true);


//brewing.addBrew(IIngredient input, IIngredient[] ingredients, IItemStack output, @Optional boolean hidden);
//brewing.addBrew(<minecraft:bedrock>, [<minecraft:lapis_ore>], <minecraft:sponge:1>);
//brewing.addBrew(<minecraft:gold_block>, [<minecraft:iron_block>, <minecraft:lapis_block>], <minecraft:sponge:1>, true);
//炸裂
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<aoa3:unstable_gunpowder>], <minecraft:potion>.withTag({Potion: "potioncore:burst"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:burst"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_burst"}));
 
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:burst"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:burst"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_burst"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_burst"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:burst"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:burst"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_burst"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_burst"}));
//魔力聚焦
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:thick"}),
 [<contenttweaker:nightmare_gel>], <minecraft:potion>.withTag({Potion: "potioncore:magic_focus"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:magic_focus"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_magic_focus"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:magic_focus"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_magic_focus"}));
 
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:magic_focus"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:magic_focus"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_magic_focus"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_magic_focus"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_magic_focus"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_magic_focus"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:magic_focus"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:magic_focus"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_magic_focus"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_magic_focus"}));
 brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_magic_focus"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_magic_focus"}));
//修补
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<tconstruct:materials:19>], <minecraft:potion>.withTag({Potion: "potioncore:repair"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:repair"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_repair"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:repair"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_repair"}));
 
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:repair"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:repair"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_repair"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_repair"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_repair"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_repair"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:repair"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:repair"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_repair"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_repair"}));
 brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_repair"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_repair"}));
//铁皮
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<minecraft:iron_block>], <minecraft:potion>.withTag({Potion: "potioncore:iron_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:iron_skin"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_iron_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:iron_skin"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_iron_skin"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:iron_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:iron_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_iron_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_iron_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_iron_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_iron_skin"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:iron_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:iron_skin"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_iron_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_iron_skin"}));
 brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_iron_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_iron_skin"}));
 //钻肤
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<minecraft:diamond_block>], <minecraft:potion>.withTag({Potion: "potioncore:diamond_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:diamond_skin"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_diamond_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:diamond_skin"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_diamond_skin"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:diamond_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:diamond_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_diamond_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_diamond_skin"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_diamond_skin"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_diamond_skin"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:diamond_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:diamond_skin"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_diamond_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_diamond_skin"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_diamond_skin"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_diamond_skin"}));
 //解毒
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<aoa3:tea_shreddings>], <minecraft:potion>.withTag({Potion: "potioncore:antidote"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:antidote"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_antidote"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:antidote"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:antidote"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_antidote"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_antidote"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:antidote"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:antidote"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_antidote"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_antidote"}));
//精准
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<betternether:eye_seed>], <minecraft:potion>.withTag({Potion: "potioncore:archery"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:diamond_skin"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_archery"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:archery"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_archery"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:archery"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:archery"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_archery"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_archery"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_archery"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_archery"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:archery"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:archery"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_archery"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_archery"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_archery"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_archery"}));
//生命提升
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<scalinghealth:heartcontainer>], <minecraft:potion>.withTag({Potion: "potioncore:health_boost"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:health_boost"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_health_boost"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:health_boost"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_health_boost"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:health_boost"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:health_boost"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_health_boost"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_health_boost"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_health_boost"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_health_boost"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:health_boost"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:health_boost"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_health_boost"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_health_boost"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_health_boost"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_health_boost"}));
//凋零抵抗
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<scalinghealth:difficultychanger>], <minecraft:potion>.withTag({Potion: "potioncore:purity"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:purity"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_purity"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:purity"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:purity"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_purity"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_purity"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:purity"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:purity"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_purity"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_purity"}));
 //反甲
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<ore:blockCactus>], <minecraft:potion>.withTag({Potion: "potioncore:recoil"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:recoil"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_recoil"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:recoil"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_recoil"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:recoil"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:recoil"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_recoil"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_recoil"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_recoil"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_recoil"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:recoil"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:recoil"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_recoil"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_recoil"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_recoil"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_recoil"})); 
 //魔抗
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<bountifulbaubles:trinketblackdragonscale>], <minecraft:potion>.withTag({Potion: "potioncore:magic_shield"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:magic_shield"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_magic_shield"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:magic_shield"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_magic_shield"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:magic_shield"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:magic_shield"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_magic_shield"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_magic_shield"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_magic_shield"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_magic_shield"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:magic_shield"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:magic_shield"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_magic_shield"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_magic_shield"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_magic_shield"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_magic_shield"})); 
 //复生（什么太乙大招
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<aoa3:lunaver_coin>], <minecraft:potion>.withTag({Potion: "potioncore:revivial"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:revivial"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_revivial"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:revivial"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_revivial"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:revivial"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:revivial"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_revivial"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:revivial"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_revivial"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_revivial"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:revivial"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:revivial"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_revivial"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_revivial"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_revivial"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_revivial"})); 
//延时
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<contenttweaker:mixed_clock>], <minecraft:potion>.withTag({Potion: "potioncore:extension"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:extension"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_extension"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:extension"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_extension"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:extension"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:extension"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_extension"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_extension"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_extension"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_extension"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:extension"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:extension"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_extension"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_extension"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_extension"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_extension"})); 
//治愈（真·净化
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:thick"}),
 [<minecraft:golden_carrot>], <minecraft:potion>.withTag({Potion: "potioncore:cure"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:cure"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:cure"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:cure"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:cure"}));
//爱情（x） 催产（√）
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:thick"}),
 [<aoa3:floracle_sticks>], <minecraft:potion>.withTag({Potion: "potioncore:love"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:love"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:love"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:love"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:love"}));
//攀爬
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<minecraft:web>], <minecraft:potion>.withTag({Potion: "potioncore:climb"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:climb"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_climb"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:climb"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:climb"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_climb"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_climb"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:climb"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:climb"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_climb"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_climb"}));
 //伤害吸收
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<minecraft:golden_apple>], <minecraft:potion>.withTag({Potion: "potioncore:absorption"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:absorption"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_absorptionn"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:absorption"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_absorption"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:absorption"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:absorption"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_absorption"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_absorption"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_absorption"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_absorption"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:absorption"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:absorption"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_absorption"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_absorption"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_absorption"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_absorption"})); 
 //缓降
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:awkward"}),
 [<aoa3:arcbulb>], <minecraft:potion>.withTag({Potion: "potioncore:slow_fall"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:slow_fall"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_slow_fall"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:slow_fall"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_slow_fall"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:slow_fall"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:slow_fall"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_slow_fall"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_slow_fall"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_slow_fall"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_slow_fall"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:slow_fall"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:slow_fall"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_slow_fall"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_slow_fall"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_slow_fall"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_slow_fall"})); 
 //跨越
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:thick"}),
 [<aoa3:candy_cane>], <minecraft:potion>.withTag({Potion: "potioncore:step_up"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:step_up"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_step_up"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:step_up"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_step_up"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:step_up"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:step_up"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_step_up"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_step_up"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_step_up"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_step_up"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:step_up"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:step_up"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_step_up"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_step_up"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_step_up"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_step_up"})); 
 //延伸
brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:thick"}),
 [<contenttweaker:expander_core>], <minecraft:potion>.withTag({Potion: "potioncore:reach"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:reach"}),
 [<minecraft:glowstone_dust>], <minecraft:potion>.withTag({Potion: "potioncore:strong_reach"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:reach"}),
 [<minecraft:redstone>], <minecraft:potion>.withTag({Potion: "potioncore:long_reach"}));

brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:reach"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:reach"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:strong_reach"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:strong_reach"}));
brewing.addBrew(<minecraft:potion>.withTag({Potion: "potioncore:long_reach"}),
 [<ore:gunpowder>], <minecraft:splash_potion>.withTag({Potion: "potioncore:long_reach"}));

brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:reach"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:reach"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:strong_reach"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:strong_reach"}));
brewing.addBrew(<minecraft:splash_potion>.withTag({Potion: "potioncore:long_reach"}),
 [<minecraft:dragon_breath>], <minecraft:lingering_potion>.withTag({Potion: "potioncore:long_reach"})); 

 brewing.addBrew(<minecraft:potion>.withTag({Potion: "minecraft:mundane"}),
 [<minecraft:skull>], <deeperdepths:ominous_bottle>);
  brewing.addBrew(<deeperdepths:ominous_bottle>,
 [<betternether:black_apple>], <deeperdepths:ominous_bottle:1>);
  brewing.addBrew(<deeperdepths:ominous_bottle:1>,
 [<betternether:agave>], <deeperdepths:ominous_bottle:2>);
  brewing.addBrew(<deeperdepths:ominous_bottle:2>,
 [<betternether:magma_flower>], <deeperdepths:ominous_bottle:3>);
  brewing.addBrew(<deeperdepths:ominous_bottle:3>,
 [<aoa3:darkly_powder>], <deeperdepths:ominous_bottle:4>);