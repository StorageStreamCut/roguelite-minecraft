package dev.lastcitadel.fixture;

import dev.lastcitadel.api.Contract;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public class ContractGameTests {
    @GameTest(template = "fixture/empty")
    public static void templateMatchesManifest(GameTestHelper helper) {
        var manager = helper.getLevel().getStructureManager();
        var manifest = Fixtures.manifest();
        for (var room : manifest.rooms()) {
            var template = manager.get(room.structure()).orElseThrow();
            var size = template.getSize();
            helper.assertTrue(size.getX() == room.size().x() && size.getY() == room.size().y()
                    && size.getZ() == room.size().z(), "Fixture dimensions");
        }
        helper.succeed();
    }
}
