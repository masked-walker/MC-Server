#loader contenttweaker
import mods.contenttweaker.VanillaFactory;
import mods.contenttweaker.Item;

val ingot as Item = VanillaFactory.createItem("cincinnasite_steel_ingot");
ingot.rarity = "common";
ingot.creativeTab = <creativetab:misc>;
ingot.beaconPayment = false;
ingot.register();

val nugget as Item = VanillaFactory.createItem("cincinnasite_steel_nugget");
nugget.rarity = "common";
nugget.creativeTab = <creativetab:misc>;
nugget.beaconPayment = false;
nugget.register();

val gel as Item = VanillaFactory.createItem("nightmare_gel");
gel.rarity = "rare";
gel.creativeTab = <creativetab:brewing>;
gel.beaconPayment = false;
gel.register();

val clock as Item = VanillaFactory.createItem("mixed_clock");
clock.rarity = "rare";
clock.creativeTab = <creativetab:brewing>;
clock.beaconPayment = false;
clock.register();

val expander as Item = VanillaFactory.createItem("expander_core");
expander.rarity = "rare";
expander.creativeTab = <creativetab:brewing>;
expander.beaconPayment = false;
expander.register();

val sparklitei as Item = VanillaFactory.createItem("sparklite_ingot");
sparklitei.rarity = "common";
sparklitei.creativeTab = <creativetab:misc>;
sparklitei.beaconPayment = false;
sparklitei.register();

val sparkliten as Item = VanillaFactory.createItem("sparklite_nugget");
sparkliten.rarity = "common";
sparkliten.creativeTab = <creativetab:misc>;
sparkliten.beaconPayment = false;
sparkliten.register();