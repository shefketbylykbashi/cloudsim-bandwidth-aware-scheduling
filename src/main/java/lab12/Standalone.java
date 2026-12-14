package lab12;

import java.nio.file.Path;
import java.util.Locale;

public final class Standalone {
    public static void main(String[] args) throws Exception {
        if (args.length > 2 || args.length == 1 && args[0].equals("--help")) {
            System.out.println("java -jar CloudSim-Lab2.jar [output-directory [aging-seconds]]");
            if (args.length > 2) System.exit(2);
            return;
        }
        Path output = Path.of(args.length == 0 ? "output" : args[0]);
        double threshold = args.length < 2 ? 2.0 : Double.parseDouble(args[1]);
        String summary = Results.write(output, threshold);
        System.out.println("CloudSim 7.0.1  |  NetworkExample4  |  Grupi 12");
        System.out.println("Pragu i pritjes = " + threshold + " s\n");
        System.out.printf("%-12s %-14s %5s %11s %11s %11s%n",
                "Skenari", "Politika", "Nr.", "Transferimi", "Mesatarja", "Fundi");
        for (String line : summary.lines().skip(1).toList()) {
            String[] row = line.split(",");
            System.out.printf(Locale.ROOT, "%-12s %-14s %5s %9.3f s %9.3f s %9.3f s%n",
                    row[0], row[1], row[2], Double.parseDouble(row[6]),
                    Double.parseDouble(row[9]), Double.parseDouble(row[10]));
        }
        System.out.println("\n" + output.toAbsolutePath().normalize());
        System.out.println("summary.csv  |  tasks.csv");
    }
}
