
import crafttweaker.item.IItemStack;
import loottweaker.LootTweaker;


/*
val aircraft = loottweaker.LootTweaker.newTable("foa:aircraft");

val sparklite = aircraft.addPool("sparklite", 3, 5, 2, 3);
sparklite.addItemEntry(<contenttweaker:sparklite_block>, 0.05, 3 );
sparklite.addItemEntry(<contenttweaker:sparklite_ore>, 0.2, 0 );
sparklite.addItemEntry(<contenttweaker:sparklite_ingot>, 0.35, 3 );
sparklite.addItemEntry(<contenttweaker:sparklite_nugget>, 0.4, 3 );

val debris = aircraft.addPool("debris",2,2,0,1);
debris.addItemEntry(<futuremc:ancient_debris>,0.1,9);

val misc = aircraft.addPool("misc",3,5,0,1);
misc.addItemEntry(<aoa3:dustopia_tokens>,0.2,9);
misc.addItemEntry(<aoa3:dawnwood_sapling>,0.2,9);
misc.addItemEntry(<aoa3:darkly_powder>,0.2,9);
misc.addItemEntry(<aoa3:darkly_upgrade_kit>,0.01,0);*/

// 通过 LootTable 注册名获取牛的 LootTable, 并将其储存到临时变量 cow 中, 以供之后调用.
var ovault = LootTweaker.getTable("deeperdepths:ominous_vault");

/*在牛的 LootTable 中, 添加一个名为 steve 的 pool, 并将此 pool 储存到临时变量 foa1 中, 以供之后调用.
  第一个 string 为 pool 的注册名, 后四个 int 分别为最小被抽取量, 最大被抽取量, 最小额外被抽取量, 最大额外被抽取量.
*/
var ofoa1 = ovault.addPool("oaoa3", 1, 4, 2, 6);

// 向名为 steve 的 pool 中添加 entry <minecraft:apple>, 权重为 5.
ofoa1.addItemEntry(<aoa3:magic_repair_dust>*3, 8);
ofoa1.addItemEntry(<aoa3:void_sword>, 4);
ofoa1.addItemEntry(<aoa3:ancient_upgrade_kit>, 1);
ofoa1.addItemEntry(<aoa3:metal_slug>, 12);
ofoa1.addItemEntry(<aoa3:tommy>.withTag({HideFlags: 2 as byte}), 4);
ofoa1.addItemEntry(<aoa3:bolt_rifle>.withTag({HideFlags: 2 as byte}), 4);
ofoa1.addItemEntry(<aoa3:limonite_bullet>, 12);
ofoa1.addItemEntry(<aoa3:vulkram>.withTag({HideFlags: 2 as byte}), 6);
ofoa1.addItemEntry(<aoa3:goo_ball>.withTag({HideFlags: 2 as byte}), 6);
ofoa1.addItemEntry(<aoa3:slice_star>.withTag({HideFlags: 2 as byte}), 6);
ofoa1.addItemEntry(<aoa3:grenade>.withTag({HideFlags: 2 as byte}), 6);

var obaubles = ovault.addPool("obaubles",1,1,0,0);
obaubles.addItemEntry(<artifacts:lucky_clover>,1);
obaubles.addItemEntry(<artifacts:power_glove>,1);
obaubles.addItemEntry(<artifacts:sacrificial_amulet>,1);
obaubles.addItemEntry(<artifacts:bubble_wrap>,1);
obaubles.addItemEntry(<artifacts:antidote_vessel>,1);
obaubles.addItemEntry(<artifacts:pocket_piston>,1);
obaubles.addItemEntry(<artifacts:star_cloak>,1);
obaubles.addItemEntry(<artifacts:drinking_hat>,1);
obaubles.addItemEntry(<artifacts:feral_claws>,1);
obaubles.addItemEntry(<artifacts:magma_stone>,1);
obaubles.addItemEntry(<artifacts:bottled_fart>,1);
obaubles.addItemEntry(<artifacts:bottled_cloud>,1);
obaubles.addItemEntry(<artifacts:whoopie_cushion>,1);
obaubles.addItemEntry(<artifacts:panic_necklace>,1);
obaubles.addItemEntry(<artifacts:thorn_pendant>,1);
obaubles.addItemEntry(<artifacts:flame_pendant>,1);
obaubles.addItemEntry(<artifacts:mechanical_glove>,1);
obaubles.addItemEntry(<artifacts:shock_pendant>,1);
obaubles.addItemEntry(<bountifulbaubles:trinketballoon>,1);
obaubles.addItemEntry(<bountifulbaubles:shieldcobalt>.withTag({HideFlags: 2}),1);
obaubles.addItemEntry(<bountifulbaubles:trinketmagiclenses>,1);
obaubles.addItemEntry(<bountifulbaubles:trinketbrokenheart>,1);
obaubles.addItemEntry(<bountifulbaubles:trinketluckyhorseshoe>,1);
obaubles.addItemEntry(<bountifulbaubles:crowngold>,1);
obaubles.addItemEntry(<bountifulbaubles:amuletsinempty>,1);
obaubles.addItemEntry(<bountifulbaubles:amuletcross>,1);
obaubles.addItemEntry(<bountifulbaubles:magicmirror>,1);
obaubles.addItemEntry(<bountifulbaubles:wormholemirror>,1);

var vault = LootTweaker.getTable("deeperdepths:vault");
var baubles = vault.addPool("baubles",0,1,0,0);
baubles.addItemEntry(<artifacts:lucky_clover>,1);
baubles.addItemEntry(<artifacts:power_glove>,1);
baubles.addItemEntry(<artifacts:sacrificial_amulet>,1);
baubles.addItemEntry(<artifacts:bubble_wrap>,1);
baubles.addItemEntry(<artifacts:antidote_vessel>,1);
baubles.addItemEntry(<artifacts:pocket_piston>,1);
baubles.addItemEntry(<artifacts:star_cloak>,1);
baubles.addItemEntry(<artifacts:drinking_hat>,1);
baubles.addItemEntry(<artifacts:fire_gauntlet>,1);
baubles.addItemEntry(<artifacts:feral_claws>,1);
baubles.addItemEntry(<artifacts:magma_stone>,1);
baubles.addItemEntry(<artifacts:bottled_fart>,1);
baubles.addItemEntry(<artifacts:bottled_cloud>,1);
baubles.addItemEntry(<artifacts:whoopie_cushion>,1);
baubles.addItemEntry(<artifacts:panic_necklace>,1);
baubles.addItemEntry(<artifacts:thorn_pendant>,1);
baubles.addItemEntry(<artifacts:flame_pendant>,1);
baubles.addItemEntry(<artifacts:mechanical_glove>,1);
baubles.addItemEntry(<artifacts:shock_pendant>,1);
baubles.addItemEntry(<bountifulbaubles:trinketballoon>,1);
baubles.addItemEntry(<bountifulbaubles:shieldcobalt>.withTag({HideFlags: 2}),1);
baubles.addItemEntry(<bountifulbaubles:trinketmagiclenses>,1);
baubles.addItemEntry(<bountifulbaubles:trinketbrokenheart>,1);
baubles.addItemEntry(<bountifulbaubles:trinketluckyhorseshoe>,1);
baubles.addItemEntry(<bountifulbaubles:crowngold>,1);
baubles.addItemEntry(<bountifulbaubles:amuletsinempty>,1);
baubles.addItemEntry(<bountifulbaubles:amuletcross>,1);
baubles.addItemEntry(<bountifulbaubles:magicmirror>,1);
baubles.addItemEntry(<bountifulbaubles:wormholemirror>,1);

var foa1 = vault.addPool("aoa3", 1, 4, 2, 6);

// 向名为 steve 的 pool 中添加 entry <minecraft:apple>, 权重为 5.
foa1.addItemEntry(<aoa3:magic_repair_dust>*3, 4);
foa1.addItemEntry(<aoa3:void_sword>, 2);
foa1.addItemEntry(<aoa3:metal_slug>, 12);
foa1.addItemEntry(<aoa3:tommy>.withTag({HideFlags: 2 as byte}), 4);
foa1.addItemEntry(<aoa3:bolt_rifle>.withTag({HideFlags: 2 as byte}), 4);
foa1.addItemEntry(<aoa3:limonite_bullet>, 12);
foa1.addItemEntry(<aoa3:vulkram>.withTag({HideFlags: 2 as byte}), 6);
foa1.addItemEntry(<aoa3:goo_ball>.withTag({HideFlags: 2 as byte}), 6);
foa1.addItemEntry(<aoa3:slice_star>.withTag({HideFlags: 2 as byte}), 6);
foa1.addItemEntry(<aoa3:grenade>.withTag({HideFlags: 2 as byte}), 6);
foa1.addItemEntry(<aoa3:sapphire>*3, 6);
foa1.addItemEntry(<aoa3:rosite_ingot>*4, 6);
foa1.addItemEntry(<aoa3:jade>*4, 6);
foa1.addItemEntry(<aoa3:limonite_ingot>*4, 6);
foa1.addItemEntry(<aoa3:amethyst>*4, 6);
foa1.addItemEntry(<aoa3:runium_chunk>*4, 6);





