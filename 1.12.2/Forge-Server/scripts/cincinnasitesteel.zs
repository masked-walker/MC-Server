#loader contenttweaker

import mods.contenttweaker.VanillaFactory;
import mods.contenttweaker.Block;

var cincinnasteel as Block = VanillaFactory.createBlock("cincinnasite_steel_block",<blockmaterial:iron>);
cincinnasteel.blockHardness = 5.0;
cincinnasteel.blockResistance = 5.0;
cincinnasteel.toolClass = "pickaxe";
cincinnasteel.toolLevel = 2;
cincinnasteel.blockSoundType = <soundtype:metal>;
cincinnasteel.slipperiness = 0.6;
cincinnasteel.creativeTab = <creativetab:buildingBlocks>;
cincinnasteel.register();