package lab12;

import java.nio.file.Path;
import java.util.*;
import org.cloudbus.cloudsim.*;
import org.cloudbus.cloudsim.core.CloudSim;
import org.cloudbus.cloudsim.provisioners.*;

public final class NetworkExample4 {
    static final int VM_MIPS = 1000;

    private static Datacenter datacenter() throws Exception {
        var cores = List.of(new Pe(0, new PeProvisionerSimple(1000)));
        var host = new Host(0, new RamProvisionerSimple(2048), new BwProvisionerSimple(10_000),
                1_000_000, cores, new VmSchedulerTimeShared(cores));
        var hosts = List.of(host);
        var spec = new DatacenterCharacteristics("x86", "Linux", "Xen", hosts, 10, 3, 0.05, 0.001, 0);
        return new Datacenter("Datacenter_0", spec, new VmAllocationPolicySimple(hosts), new LinkedList<>(), 0);
    }

    static synchronized List<Measurement> simulate(List<Job> jobs, Scheduler.Policy policy, double threshold)
            throws Exception {
        boolean disabled = Log.isDisabled();
        Log.disable();
        try {
            CloudSim.init(1, Calendar.getInstance(), false, 0.000001);
            var broker = new SchedulingBroker(datacenter().getId(), jobs, policy, threshold);
            var vm = new Vm(0, broker.getId(), VM_MIPS, 1, 512, 1000, 10_000, "Xen",
                    new CloudletSchedulerSpaceShared());
            broker.submitGuestList(List.of(vm));
            CloudSim.startSimulation();
            CloudSim.stopSimulation();
            return broker.results();
        } finally {
            Log.setDisabled(disabled);
        }
    }

    public static void main(String[] args) throws Exception {
        var directory = Path.of(args.length == 0 ? "results" : args[0]);
        double threshold = args.length > 1 ? Double.parseDouble(args[1]) : 2.0;
        System.out.print(Results.write(directory, threshold));
    }
}
