package dev.lastcitadel.client.combat;

import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class EncounterDecorTest {
    @Test void onlyApprovedStationsReceiveProps() {
        for (String id : List.of("market","evt_01","evt_02","evt_03","evt_04","evt_05","evt_08","evt_10","evt_11","evt_12")) {
            String name=EncounterDecor.model(id);
            assertNotNull(name,id);
            assertNotNull(getClass().getResource("/assets/lastcitadel/figures/"+name+".json"));
            assertNotNull(getClass().getResource("/assets/lastcitadel/textures/entity/"+name+".png"));
        }
        assertEquals("chest_bronze",EncounterDecor.model("evt_12"));
        for (String id : List.of("evt_06","evt_07","evt_09","king","clearance","none"))
            assertNull(EncounterDecor.model(id));
    }
}
