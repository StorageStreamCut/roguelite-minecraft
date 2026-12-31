package dev.lastcitadel.gameplay;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Mob;

/** Cosmetic cues follow the accepted server action. No client prediction or separate payload. */
final class CombatCues {
    private CombatCues() {}

    static void cast(ServerPlayer p, Hero hero, int slot) {
        boolean first = slot == 0;
        var cue = switch (hero) {
            case WARRIOR -> first ? SoundEvents.PLAYER_ATTACK_KNOCKBACK : SoundEvents.SHIELD_BLOCK;
            case RANGER -> first ? SoundEvents.ARROW_SHOOT : SoundEvents.PLAYER_ATTACK_SWEEP;
            case MAGE -> first ? SoundEvents.BLAZE_SHOOT : SoundEvents.GLASS_BREAK;
            case PRIEST -> first ? SoundEvents.TRIDENT_RETURN : SoundEvents.AMETHYST_BLOCK_CHIME;
        };
        p.serverLevel().playSound(null, p.blockPosition(), cue, SoundSource.PLAYERS, .85f, first ? .88f : 1.24f);
    }

    static void impact(ServerPlayer p, Mob mob, Hero hero, boolean critical) {
        var spark = switch (hero) {
            case WARRIOR -> ParticleTypes.CRIT;
            case RANGER -> ParticleTypes.ENCHANTED_HIT;
            case MAGE -> ParticleTypes.ELECTRIC_SPARK;
            case PRIEST -> ParticleTypes.END_ROD;
        };
        p.serverLevel().sendParticles(spark, mob.getX(), mob.getY()+.95, mob.getZ(),
                critical ? 12 : 4, .18, .24, .18, .08);
    }

    static void confirmed(ServerPlayer p, Hero hero, boolean critical) {
        var sound = switch (hero) {
            case WARRIOR -> SoundEvents.PLAYER_ATTACK_STRONG;
            case RANGER -> SoundEvents.ARROW_HIT_PLAYER;
            case MAGE -> SoundEvents.AMETHYST_BLOCK_CHIME;
            case PRIEST -> SoundEvents.AMETHYST_BLOCK_RESONATE;
        };
        p.playNotifySound(critical ? SoundEvents.PLAYER_ATTACK_CRIT : sound, SoundSource.PLAYERS, .45f, 1.3f);
    }

    static void revived(ServerPlayer p) {
        p.serverLevel().playSound(null,p.blockPosition(),SoundEvents.AMETHYST_BLOCK_CHIME,
                SoundSource.PLAYERS,.8f,.65f);
        p.serverLevel().sendParticles(ParticleTypes.END_ROD,p.getX(),p.getY()+.65,p.getZ(),
                18,.32,.5,.32,.055);
    }

    static void healed(ServerPlayer p) {
        p.serverLevel().sendParticles(ParticleTypes.HEART,p.getX(),p.getY()+1.8,p.getZ(),3,.24,.14,.24,.01);
    }
}
