package dev.lastcitadel.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import static dev.lastcitadel.api.Contract.*;

/** Draw the live skin and equipped layers. Rotate the GUI pose only, never the player or the camera. */
final class PlayerPreview {
    static final float FACING = 18;

    private PlayerPreview() {}

    static void draw(CitadelUi ui, int x, int feet, float angle) {
        draw(ui, x, feet, 113, angle, EMPTY);
    }

    static void draw(CitadelUi ui, int x, int feet, int scale, float angle, ResourceLocation effect) {
        draw(ui, x, feet, scale, angle, 0, effect);
    }

    static void draw(CitadelUi ui, int x, int feet, int scale, float angle, float pitch, ResourceLocation effect) {
        var player = Minecraft.getInstance().player;
        if (player == null) return;
        if (scale > 40) MenuSurface.dais(ui, x, feet + 3, 92, ui.theme.key);
        var pose = new Quaternionf().rotateZ((float)Math.PI)
                .rotateX((float)Math.toRadians(pitch))
                .rotateY((float)Math.toRadians(player.yHeadRot - 180 + FACING + angle));
        ui.g.flush();
        // Vanilla can leave the torso 75 degrees behind the head after a turn. Align only
        // the two render interpolation fields. Neither look angle nor the camera changes.
        float body = player.yBodyRot, previous = player.yBodyRotO;
        try {
            player.yBodyRot = player.yHeadRot;
            player.yBodyRotO = player.yHeadRotO;
            InventoryScreen.renderEntityInInventory(ui.g, x, feet, scale / player.getScale(), new Vector3f(), pose, null, player);
        } finally {
            player.yBodyRot = body;
            player.yBodyRotO = previous;
        }
        sparks(ui, effect, x, feet, scale, angle);
    }

    /** The two existing Regalia rewards are particle effects, not accessories with a solid mesh.
     * Project their three emission points into the same local space as the inspected player. */
    static void sparks(CitadelUi ui, ResourceLocation key, int x, int feet, int scale, float angle) {
        boolean dawn = key.equals(id("dawn_wreath"));
        if (!dawn && !key.equals(id("pilgrim_trail"))) return;
        int color = dawn ? 0xfffdb03b : 0xff36e6c6;
        var stack = ui.g.pose();
        stack.pushPose();
        stack.translate(x, feet, 50);
        stack.scale(scale, -scale, scale);
        stack.mulPose(Axis.YP.rotationDegrees(FACING + angle));
        var vertices = ui.g.bufferSource().getBuffer(RenderType.gui());
        var matrix = stack.last().pose();
        float radius = dawn ? .34f : .18f;
        double phase = (Util.getMillis() % 60000) * Math.PI * 17 / 30000;
        for (int i = 0; i < 3; i++) {
            for (int step = 0; step < 7; step++) {
                double a = phase + 2 * Math.PI * i / 3 - step * .14;
                float px = radius * (float)Math.cos(a);
                float py = (dawn ? 2.08f : .1f + i * .08f) + step * .012f;
                float pz = radius * (float)Math.sin(a) - (dawn ? 0 : .5f);
                float size = .024f - step * .0024f;
                int tint = MenuSurface.alpha(step == 0 ? 0xfffff8da : color, 255 - step * 30);
                mote(vertices, matrix, px, py, pz, size, tint);
            }
        }
        ui.g.flush();
        stack.popPose();
    }

    private static void mote(VertexConsumer out, Matrix4f m, float x, float y, float z, float size, int tint) {
        // Two crossed particle planes stay legible through a full turn.
        for (int axis = 0; axis < 2; axis++) {
            float dx = axis == 0 ? size : 0, dz = axis == 1 ? size : 0;
            for (int side = -1; side <= 1; side += 2) {
                out.addVertex(m, x - dx * side, y - size, z - dz * side).setColor(tint);
                out.addVertex(m, x + dx * side, y - size, z + dz * side).setColor(tint);
                out.addVertex(m, x + dx * side, y + size, z + dz * side).setColor(tint);
                out.addVertex(m, x - dx * side, y + size, z - dz * side).setColor(tint);
            }
        }
    }
}
