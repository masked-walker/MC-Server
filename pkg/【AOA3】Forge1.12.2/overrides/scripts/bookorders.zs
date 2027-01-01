/*
mods.randomtweaker.tconstruct.IBook.setMaterialPriority(wood, 1);
mods.randomtweaker.tconstruct.IBook.setMaterialPriority("obsidian", 2);
mods.randomtweaker.tconstruct.IBook.setMaterialPriority(material as string, priority as int);
mods.randomtweaker.tconstruct.IBook.setMaterialPriority(material as string, priority as int);
mods.randomtweaker.tconstruct.IBook.setMaterialPriority(material as string, priority as int);
*/
val tcon as string[] =
[
"wood", 
"stone", 
"flint",
"cactus",
"bone",
"paper",
"sponge",
"obsidian",
"prismarine",
"charger",
"iron", 
"copper",
"limonite", 
"rosite_aoa3",
"pigiron",
"slime",
"blueslime",
"knightslime",
"jade",
"amethyst",
"emerald_plustic",
"sapphire_aoa",
"netherrack",
"fusewood",
"bloodwood",
"darkwood",
"ghostwood",
"firewood",
"cincinnasite_steel",
"magmaslime",
"emberstone",
"cobalt",
"ardite",
"manyullyn",
"netherite",
"endstone", 
"skeletal",
"baronyte",
"varsium",
"blazium_aoa", 
"lyon", 
"mystite", 
"sparklite", 
"ghastly",
"ghoulish", 
"lunar",
"elecanium", 
"shyregem", 
"shyrestone"
];

for i in 0 to tcon.length{
    var b as int = i;
    var a as int = -100000 + b;
    mods.randomtweaker.tconstruct.IBook.setMaterialPriority(tcon[i], a);
}

