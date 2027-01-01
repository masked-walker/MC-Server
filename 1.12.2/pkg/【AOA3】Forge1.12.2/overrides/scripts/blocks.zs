#loader contenttweaker

import mods.contenttweaker.VanillaFactory;
import mods.contenttweaker.Block;

var sparklite as Block = VanillaFactory.createBlock("sparklite_block",<blockmaterial:iron>);
sparklite.blockHardness = 5.0;
sparklite.blockResistance = 5.0;
sparklite.toolClass = "pickaxe";
sparklite.toolLevel = 4;
sparklite.blockSoundType = <soundtype:metal>;
sparklite.slipperiness = 0.6;
sparklite.creativeTab = <creativetab:buildingBlocks>;
sparklite.lightValue = 1;
sparklite.register();

var sparkliteo as Block = VanillaFactory.createBlock("sparklite_ore",<blockmaterial:rock>);
sparkliteo.blockHardness = 5.0;
sparkliteo.blockResistance = 5.0;
sparkliteo.toolClass = "pickaxe";
sparkliteo.toolLevel = 4;
sparkliteo.blockSoundType = <soundtype:stone>;
sparkliteo.slipperiness = 0.6;
sparkliteo.creativeTab = <creativetab:buildingBlocks>;
sparkliteo.register();