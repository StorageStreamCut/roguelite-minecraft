package dev.lastcitadel.exhibit;

import com.mojang.blaze3d.platform.NativeImage;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Path;
import java.util.concurrent.TimeUnit;

/** Consume unmodified Minecraft framebuffer captures. No audio, tweening or offline rendering. */
final class Movie implements AutoCloseable {
    static final int WIDTH = Review.ENABLED ? 1920 : 1600;
    static final int HEIGHT = Review.ENABLED ? 1080 : 900;
    static final int FPS = Review.ENABLED ? 60 : 48;
    private final ByteBuffer pixels = ByteBuffer.allocate(WIDTH * HEIGHT * 4).order(ByteOrder.LITTLE_ENDIAN);
    private final Process encoder;
    private final OutputStream pipe;

    Movie(Path root, String hero) throws IOException {
        var command = new ProcessBuilder(System.getenv("LC_FFMPEG"), "-nostdin", "-loglevel", "error",
                "-f", "rawvideo", "-pixel_format", "rgba", "-video_size", WIDTH + "x" + HEIGHT,
                "-framerate", String.valueOf(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264",
                "-threads", "4", "-preset", "fast", "-crf", Review.ENABLED && !Review.CLASSES ? "16" : "18", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-n", root.resolve(hero + ".mp4").toString());
        command.redirectError(root.resolve(hero + "-encoder.log").toFile());
        encoder = command.start();
        pipe = encoder.getOutputStream();
    }

    void capture(NativeImage frame) throws IOException {
        if (frame.getWidth() != WIDTH || frame.getHeight() != HEIGHT) {
            throw new IOException("Unexpected Minecraft framebuffer " + frame.getWidth() + "x" + frame.getHeight());
        }
        pixels.asIntBuffer().put(frame.getPixelsRGBA());
        pipe.write(pixels.array());
    }

    @Override public void close() throws IOException {
        try {
            pipe.close();
            if (!encoder.waitFor(45, TimeUnit.SECONDS) || encoder.exitValue() != 0) {
                throw new IOException("Check the encoder log for this film");
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new IOException(ex);
        } finally {
            if (encoder.isAlive()) encoder.destroy();
        }
    }
}
