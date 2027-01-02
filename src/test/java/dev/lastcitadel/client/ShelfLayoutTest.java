package dev.lastcitadel.client;

import org.joml.Matrix4f;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class ShelfLayoutTest {
    private static Matrix4f frame(float x, float y, float distance, float fov, float aspect) {
        return new Matrix4f().perspective((float) Math.toRadians(fov), aspect, .05f, 64)
                .translate(0, 0, -distance).scale(.012f, -.012f, .012f).translate(-x, -y, 0);
    }

    @Test void eachVisibleCellHasItsOwnTargetAtAnyDistanceAndFov() {
        for (int count : new int[]{1, 2, 3, 5, 6, 17, 51, 64}) {
            var shelf = new ShelfLayout(count);
            for (float fov : new float[]{30, 70, 110}) for (float distance : new float[]{.8f, 3, 4.5f}) {
                for (int i = 0; i < count; i++) {
                    int x = shelf.x(i) + ShelfLayout.SLOT / 2, y = shelf.y(i) + ShelfLayout.SLOT / 2;
                    assertEquals(i, shelf.aimed(frame(x, y, distance, fov, 16f / 9)).slot());
                    assertEquals(-1, shelf.aimed(frame(shelf.x(i) - 1, y, distance, fov, 4f / 3)).slot());
                    assertEquals(-1, shelf.aimed(frame(x, shelf.y(i) - 1, distance, fov, 21f / 9)).slot());
                }
            }
        }
    }

    @Test void occlusionUsesTheExactPixelUnderTheReticleEvenAtTheEdge() {
        assertThrows(IllegalArgumentException.class, () -> new ShelfLayout(0));
        var shelf = new ShelfLayout(2);
        var hit = shelf.aimed(frame(44.25f, 41.5f, 3, 70, 16f / 9));
        assertEquals(1, hit.slot());
        assertEquals(44.25f, hit.x(), .001);
        assertEquals(41.5f, hit.y(), .001);
        assertEquals(-1, shelf.aimed(frame(43.99f, 41.5f, 3, 70, 16f / 9)).slot());
    }

    @Test void motionAndRotationAreAppliedBeforePickingAndNeverClampOffScreen() {
        var shelf = new ShelfLayout(3);
        assertEquals(3, shelf.columns());
        assertEquals(1, shelf.rows());
        assertEquals(1, shelf.aimed(frame(64, 22, 3, 70, 2)).slot());
        assertEquals(0, shelf.aimed(new Matrix4f().perspective(1, 2, .05f, 16)
                .rotateZ(.27f).translate(.012f * 42, 0, -3).scale(.012f, -.012f, .012f).translate(-64, -22, 0)).slot());
        assertEquals(-1, shelf.aimed(frame(22, 22, -3, 70, 2)).slot());
        assertEquals(-1, shelf.aimed(frame(22, 22, .02f, 70, 2)).slot());
        assertEquals(-1, shelf.aimed(frame(22, 22, 65, 70, 2)).slot());
        assertEquals(-1, shelf.aimed(frame(-1, 22, 3, 70, 2)).slot());
        assertEquals(-1, shelf.aimed(new Matrix4f().zero()).slot());
        assertEquals(-1, new ShelfLayout(6).aimed(frame(64, 64, 3, 70, 2)).slot());
    }
}
