package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.gameplay.Bestiary.Affix;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/** Orbit the torso so floor tells, eyes and the soul carrier's outline stay clear. */
final class EliteAura {
    private EliteAura() {}

    static void draw(VertexConsumer out, PoseStack stack, Quaternionf camera, Affix affix, float age) {
        if (affix == Affix.NONE) return;
        float speed = affix == Affix.HASTE ? .105f : .052f;
        for (int i = 0; i < 3; i++) {
            float angle = age * speed + i * Mth.TWO_PI / 3;
            float pulse = Mth.sin(age * .14f + i * Mth.TWO_PI / 3);
            float radius = .72f + (affix == Affix.REPULSE ? .1f * pulse : 0);
            stack.pushPose();
            stack.translate(radius * Mth.cos(angle), 1.06f + .2f * pulse, radius * Mth.sin(angle));
            stack.mulPose(camera);
            stack.scale(.039f, .039f, .039f);
            rune(out, stack.last().pose(), affix);
            stack.popPose();
        }
    }

    /** A stationary fletched arrow above the nameplate, separate from the three orbiting runes. */
    static void order(VertexConsumer out, Matrix4f matrix) {
        var ink = new Ink(out,matrix);
        ink.stroke(0,3,0,-4,0xffdbffff);
        for (int side : new int[]{-1,1}) {
            ink.stroke(0,1,side*2,3,0xff8ddcff);
            ink.stroke(0,-4,side*3,-1,0xffffda83);
        }
    }

    static void control(VertexConsumer out, Matrix4f matrix, boolean frost) {
        var ink = new Ink(out,matrix);
        if (frost) {
            ink.stroke(0,-4,0,4,0xffa5f8ff);
            ink.stroke(-3,-2,3,2,0xffa5f8ff);
            ink.stroke(-3,2,3,-2,0xffa5f8ff);
        } else {
            ink.stroke(1,4,-2,0,0xffffbf63);
            ink.stroke(-2,0,2,0,0xffffdf93);
            ink.stroke(2,0,-1,-4,0xffffbf63);
        }
    }

    static void rune(VertexConsumer out, Matrix4f matrix, Affix affix) {
        var ink = new Ink(out, matrix);
        switch (affix) {
            case HASTE -> {
                for (int y=-2; y<=1; y+=3) {
                    ink.stroke(-3,y,0,y+2,0xffffcd4f);
                    ink.stroke(0,y+2,3,y,0xffffcd4f);
                }
            }
            case SIPHON -> {
                ink.stroke(0,4,2,-1,0xffff5684);
                ink.stroke(2,-1,0,-3,0xffff5684);
                ink.stroke(0,-3,-2,-1,0xffff5684);
                ink.stroke(-2,-1,0,4,0xffff5684);
            }
            case REPULSE -> {
                for (int side=-1; side<=1; side+=2) {
                    ink.stroke(side,2,side*3,0,0xffc9a0ff);
                    ink.stroke(side*3,0,side,-2,0xffc9a0ff);
                }
            }
            case NONE -> { }
        }
    }

    private record Ink(VertexConsumer out, Matrix4f matrix) {
        void stroke(float x, float y, float u, float v, int color) {
            float length = Mth.sqrt((v-y)*(v-y) + (u-x)*(u-x));
            float dx = (y-v)/length, dy = (u-x)/length;
            quad(x,y,u,v,dx,dy,-.2f,0xeb21122c);
            quad(x,y,u,v,dx*.56f,dy*.56f,0,color);
        }

        void quad(float x, float y, float u, float v, float dx, float dy, float z, int color) {
            out.addVertex(matrix,x-dx,y-dy,z).setColor(color);
            out.addVertex(matrix,u-dx,v-dy,z).setColor(color);
            out.addVertex(matrix,u+dx,v+dy,z).setColor(color);
            out.addVertex(matrix,x+dx,y+dy,z).setColor(color);
        }
    }
}
