import java.nio.file.Path;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;
import java.util.zip.ZipFile;

/** Parse both archives with the pinned Iris 1.8.12 code, without starting Minecraft or creating a window. */
final class CheckIris {
    private static Map<String, String> routes(String file) throws Exception {
        var properties = new Properties();
        try (var zip = new ZipFile(Path.of(file).toFile());
             var input = zip.getInputStream(zip.getEntry("shaders/dimension.properties"))) {
            properties.load(input);
        }
        var pack = Class.forName("net.irisshaders.iris.shaderpack.ShaderPack");
        var parse = pack.getDeclaredMethod("parseDimensionMap", Properties.class, String.class, String.class);
        parse.setAccessible(true);
        var map = (Map<?, ?>) parse.invoke(null, properties, "dimension.", "dimension.properties");
        var result = new TreeMap<String, String>();
        map.forEach((key, value) -> result.put(key.toString(), value.toString()));
        return result;
    }

    public static void main(String[] args) throws Exception {
        var base = routes(args[0]);
        var routed = routes(args[1]);
        System.out.println("Grey Noon " + base);
        System.out.println("TideNight " + routed);
        if (!base.equals(Map.of("minecraft:overworld", "world0",
                "minecraft:the_nether", "world-1", "minecraft:the_end", "world1"))) {
            throw new IllegalStateException("Unexpected Grey Noon mappings");
        }
        var expected = new TreeMap<>(base);
        expected.put("lastcitadel:tidewatch", "tidewatch");
        if (!routed.equals(expected)) throw new IllegalStateException("Unexpected Iris mapping");
        for (String id : new String[]{"lastcitadel:arena", "lastcitadel:twilight", "other:tidewatch",
                "lastcitadel:tidewatch_extra", "lastcitadel:tide_night", "*:*"}) {
            if (routed.containsKey(id)) throw new IllegalStateException(id);
        }
        System.out.println("PASS Iris dimension map, only lastcitadel:tidewatch added. Arena uses base.");
    }
}
