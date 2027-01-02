package dev.lastcitadel.client.combat.night;

import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.DimensionSpecialEffects;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterDimensionSpecialEffectsEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.api.Contract.id;

/** A opts the external lobby in with its dimension type's effects key. No global renderer replacement. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public class TideNight extends DimensionSpecialEffects.OverworldEffects {
    private static final ResourceLocation LOBBY = id("tidewatch");
    private static final Vec3 DISTANCE = new Vec3(31 / 255d, 35 / 255d, 37 / 255d);

    @SubscribeEvent
    public static void register(RegisterDimensionSpecialEffectsEvent event) {
        event.register(id("tide_night"), new TideNight());
    }

    private static boolean lobby(ClientLevel level) {
        return level != null && LOBBY.equals(level.dimension().location());
    }

    Palette palette() { return Palette.SILVER; }

    @Override public void adjustLightmapColors(ClientLevel level, float partialTick, float skyDarken,
            float flicker, float skyLight, int block, int sky, Vector3f color) {
        if (lobby(level)) palette().light(block, sky, flicker, color);
    }

    @Override public Vec3 getBrightnessDependentFogColor(Vec3 color, float daylight) {
        return lobby(Minecraft.getInstance().level) ? DISTANCE : super.getBrightnessDependentFogColor(color, daylight);
    }

    @Override public float getCloudHeight() {
        return lobby(Minecraft.getInstance().level) ? Float.NaN : super.getCloudHeight();
    }

    @Override public boolean renderSky(ClientLevel level, int ticks, float partialTick, Matrix4f view,
            Camera camera, Matrix4f projection, boolean foggy, Runnable setupFog) {
        if (!lobby(level) || foggy || camera.getFluidInCamera() != FogType.NONE) return false;
        if (camera.getEntity() instanceof LivingEntity eye
                && (eye.hasEffect(MobEffects.BLINDNESS) || eye.hasEffect(MobEffects.DARKNESS))) return false;
        setupFog.run();
        NightSky.draw(view);
        return true;
    }

    /** Values before vanilla night vision, darkness and the user's brightness transform. */
    record Palette(float floor, float moon, float falloff, float green, float blue) {
        static final Palette SILVER = new Palette(.043f, .111f, 1.10f, .86f, .70f);

        private static float power(int level) { return level / (60f - 3f * level); }

        void light(int block, int sky, float flicker, Vector3f color) {
            if (block == 15) return; // Keep engine values for fully emissive surfaces, including Tidegate VFX.
            float open = power(sky);
            float light = power(block);
            float bounce = floor + moon * open;
            float lamp = 1.27f * (float) Math.pow(light, falloff) * (1f - .43f * open * (1f - light));
            lamp *= 1f + .18f * (flicker - 1.5f);
            color.set(.94f * bounce + lamp, 1.025f * bounce + green * lamp, 1.07f * bounce + blue * lamp);
        }
    }
}
