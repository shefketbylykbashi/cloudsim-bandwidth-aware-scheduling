# CloudSim Lab 2 · Group 12

Muhamed Zahiri and Shefket Bylykbashi

This is a Java extension of the [CloudSim 7.0.1 NetworkExample4](https://github.com/Cloudslab/cloudsim/blob/7.0.1/modules/cloudsim-examples/src/main/java/org/cloudbus/cloudsim/examples/network/NetworkExample4.java) experiment. One datacenter, one host and one VM receive input files over two independent links defined in Java. All times are simulated seconds.

The full report is [`docs/Raporti.pdf`](docs/Raporti.pdf) (Albanian). All figures are in [`docs/figurat/`](docs/figurat/) as vector PDF and 300-dpi PNG files.

## Research summary

**Problem.** Each job (cloudlet) must first send its input file to the datacenter over one of two links, then run on a single FIFO CPU. The links pull in opposite directions:

| Link | Bandwidth $B_\ell$ | Propagation $\lambda_\ell$ | Transfer time $D_{j\ell}$ |
|---|---|---|---|
| A | 20 Mb/s | 10 ms | $8S_j/(20\cdot10^6) + 0.010$ |
| B | 100 Mb/s | 90 ms | $8S_j/(100\cdot10^6) + 0.090$ |

When both links are idle, they break even at $S^* = (\lambda_B-\lambda_A)\cdot10^6 / \bigl(8(1/B_A - 1/B_B)\bigr) = 250$ kB. Below $S^*$ link A is faster; above it, link B. A job's completion time splits into four parts:

$$F_j = C_j - a_j = W^L_j + (\tau_{j\ell} + \lambda_\ell) + W^C_j + p_j$$

These are the wait for a link, the transfer, the wait for the CPU and the execution. With release dates and two links, the offline problem is NP-hard: it contains $1|r_j|\sum C_j$ and $Q2||C_{\max}$.

**Algorithm (BA-EFT).** At each `DISPATCH` event, the scheduler predicts the finish time $\hat C_{j\ell}$ of every pair of a waiting job and a free link. It does so by replaying the CPU's FIFO queue of jobs already sent. It then sends the pair with the earliest predicted finish, breaking ties by the earlier arrival at the datacenter. The prediction is a lower bound on the real finish. It is exact unless a job sent later overtakes the job at the datacenter. With aging, once the oldest waiting job has waited $\theta$ seconds ($\theta = 2$ s by default), it alone is sent on its best free link.

**Architecture.** The upper two layers are the group's code; CloudSim is unchanged:

```mermaid
flowchart TB
  subgraph Experiment["Experiment layer (lab12)"]
    W[Workloads / Job] --> N[NetworkExample4] --> R[Results / Measurement]
  end
  subgraph Policy["Policy layer (lab12)"]
    B[SchedulingBroker extends DatacenterBroker] --> S[Scheduler: RR / BA-EFT / aging]
    B --> IA[Ingress_A extends SimEntity]
    B --> IB[Ingress_B extends SimEntity]
  end
  subgraph CloudSim["CloudSim 7.0.1 (unchanged)"]
    T[NetworkTopology: adds latency only] --> DC[Datacenter_0] --> H[Host_0: 1 PE x 1000 MIPS] --> V[Vm_0: CloudletSchedulerSpaceShared]
  end
  IA -- "after serialization: CLOUDLET_SUBMIT" --> T
  IB -- "after serialization: CLOUDLET_SUBMIT" --> T
  V -- CLOUDLET_RETURN --> B
```

CloudSim's `SimEntity.send` adds only the propagation latency from the topology; it stores the link bandwidth but does not use it to time events. The broker therefore holds a link busy for the serialization time $\tau$. After that, it hands the job to that link's `Ingress` entity, and CloudSim adds $\lambda$ exactly once.

### Main results

The table shows mean completion time $\bar F$ and makespan $C_{\max}$ in seconds, from `results/summary.csv`:

| Scenario | RR | BA-EFT | BA-EFT + aging | Best change vs RR |
|---|---|---|---|---|
| Small files | 4.470 / 9.618 | 3.836 / 9.617 | 3.836 / 9.617 | −14.19% $\bar F$ |
| Large files | 10.622 / 31.810 | 5.727 / 12.448 | 5.919 / 11.910 | −46.09% $\bar F$, −62.56% $C_{\max}$ |
| Mixed | 7.190 / 22.360 | 3.691 / 9.619 | 3.691 / 9.618 | −58.85% transfer, −48.67% $\bar F$ |
| Stream | 5.384 / 17.710 | 2.082 / 8.943 | 3.217 / 8.942 | −61.33% $\bar F$ |

Key findings:

- **Near-optimal results.** The lower bounds use SRPT on the CPU, an assignment bound on the network, and an exact two-link partition for makespan. Against them, BA-EFT is optimal for mean completion time in the stream scenario under the nominal model, and optimal for makespan in the small, mixed and stream scenarios. Its largest gap is 12.0% for $\bar F$ and 18.5% for $C_{\max}$. Round-robin is up to 156.7% and 202.7% away ([figure](docs/figurat/fig09-hendeku.pdf)).
- **The cost of aging.** With $\theta = 2$ s, the 12 MB stream job waits at most 2.00 s for a link instead of 4.24 s. The mean completion time rises by 54.50%.
- **Threshold sweep.** The sweep ran the unchanged JAR at 17 values of $\theta$. In the stream scenario it traces a monotone trade-off (Pareto frontier); in the large and mixed scenarios the effect is not monotone, in line with Graham's scheduling anomalies ([figure](docs/figurat/fig10-ndjeshmeria.pdf), `results/threshold-sweep.csv`).
- **Prediction errors.** Every prediction error comes from overtaking: a small file sent later on the 10 ms link reaches the CPU before a file sent earlier on the 90 ms link. Jobs that are not overtaken stay within 27 ms of the prediction. That gap comes from CloudSim rounding the remaining work down to whole MI.

### Verification

- The code compiles with `-Xlint:all` with no warnings. All 9 JUnit tests pass on Java 21 and Java 25.
- Two builds reproduce the results bit for bit: the committed JAR and a fresh build from source. SHA-256 of `summary.csv`: `01cf2719822a2326a4d1dd50a094df87e60bbfa15f49cf621321d6a131e7b530`. SHA-256 of `tasks.csv`: `bd96ac0b5f21b150797c789918f8ff274e221e77245ffcc7e1bd6dedb033f9e2`.
- An independent Python re-implementation of the three policies, `analysis/oracle.py`, matches all 411 CloudSim decisions. It agrees on the link, the dispatch time, the predicted finish, the arrival time at the datacenter and the CPU order.

### Analysis tools

These scripts only read results. The main experiment is never re-run. `sweep.py` calls the unchanged JAR once for each threshold.

```sh
pip install -r analysis/requirements.txt
python analysis/oracle.py results   # independent re-implementation, checked against results/
python analysis/metrics.py results/tasks.csv   # percentiles, slowdown, Jain index, lower bounds, gaps
python analysis/sweep.py       # threshold sweep → results/threshold-sweep.csv
python analysis/figures.py     # every figure → docs/figurat/
```

## Nisja e shpejtë

### Nga repoja e klonuar

Repoja përmban `CloudSim-Lab2.jar`, i cili përfshin simulatorin dhe bibliotekën CloudSim 7.0.1. Mjafton Java 21 e instaluar. Nuk nevojitet Maven ose internet.

```sh
git clone <url-e-repos>
cd CloudSim-Lab2
java -jar CloudSim-Lab2.jar
java -jar CloudSim-Lab2.jar output-1s 1.0
```

Komanda e parë krijon ose zëvendëson `output/summary.csv` dhe `output/tasks.csv` me pragun 2 sekonda. Komanda e dytë përdor pragun 1 sekondë dhe ruan rezultatet në dosjen `output-1s`. Dosja `results` përmban të dhënat e raportit. Rezultatet e komandës së parë duhet të jenë identike me `results/summary.csv` dhe `results/tasks.csv`.

Në Windows mund të klikoni dy herë edhe mbi `run.bat`. Ai përdor Java 21 nga `JAVA_HOME` ose `PATH`. Kontrolloni versionin me `java -version`.

Për ta ndërtuar projektin nga kodi burimor, shihni [Build and run from source](#build-and-run-from-source).

### Nga arkivi ZIP

Arkivi `CloudSim-Lab2-Grupi12-Final.zip` përfshin Java 21 dhe punon pa internet. Ky arkiv nuk është në repo, sepse runtime-i i Java-s është rreth 100 MB. Nxirrni të gjithë përmbajtjen e arkivit dhe hapni dosjen `CloudSim-Lab2`.

- **Windows x64** — Klikoni dy herë mbi `run.bat`. Mbajeni dosjen `runtime` pranë tij. Rezultatet ruhen në `output`.
- **Mac me Apple silicon, macOS 15 ose më i ri** — Hapni `CloudSim Lab.app` për të parë simulimin në ndërfaqen SwiftUI. Përdorni menynë e eksportit për të ruajtur rezultatet.

## Build and run from source

From this directory on macOS or Linux, use a JDK 21, a POSIX shell, curl, tar and shasum. On Windows use WSL with a Linux JDK. Select a JDK with JAVA_HOME if needed. The prepared Mac workspace already includes a private JDK in the ignored .tools directory. The portable archive excludes that cache.

```sh
./lab original
./lab test
./lab jar
./lab run
./lab run target/threshold-1 1.0
```

If an extractor drops the executable bit, use `sh lab run`. The first build needs network access. The launcher checks the Maven 3.9.11 and CloudSim 7.0.1 source archives by SHA-256, builds the upstream Maven modules and stores dependencies under `.tools/repository`. It leaves system settings untouched. After setup, Maven users can run `mvn -Dmaven.repo.local="$PWD/.tools/repository" test` or `mvn -Dmaven.repo.local="$PWD/.tools/repository" compile exec:java` with JDK 21.

`./lab jar` tests the project and builds the standalone JAR using the JDK jar tool. It packages the simulator, the CloudSim core classes, their source archive and the upstream license. The Windows package also includes Eclipse Temurin 21 for Windows x64 with its license files in `runtime/legal`. The launcher checks the bundled runtime first, then JAVA_HOME and finally PATH.

Run the upstream example in a separate invocation because CloudSim keeps the network graph in static state. Its original one-cloudlet result is in [original.txt](results/original.txt). The 160 CPU seconds are a setup check. The comparison uses the same new topology and workload for every policy.

## Model

- The host has one 1,000 MIPS core, 2,048 MB RAM and 1,000,000 MB storage. The single 1,000 MIPS VM has 512 MB RAM and a 10,000 MB image. CloudletSchedulerSpaceShared serves one job at a time in order of arrival at the datacenter. The original example used a 250 MIPS VM and time sharing.
- Time zero is the VM creation acknowledgement. Each link releases the sender after 8 × bytes / (Mbps × 1,000,000) seconds. An ingress entity then sends the cloudlet to the datacenter over a NetworkTopology link. CloudSim adds one-way propagation once. Link A has 20 Mbps and 10 ms, link B has 100 Mbps and 90 ms. Transmission and propagation can overlap across jobs. Control messages and output transfer are outside the measured interval.
- Round-robin assigns jobs in arrival and ID order to A, B, A, B, with independent FIFO queues. Bandwidth-aware scheduling picks the free link and waiting job with the earliest estimated finish. For each candidate it replays previously assigned jobs due at the CPU before that candidate, then adds its own MI / VM MIPS. Ties favor earlier input delivery, then arrival, ID and link order. The estimate cannot foresee new jobs overtaking a transfer.
- Aging gives the oldest waiting job priority at the next dispatch once its link wait reaches 2 seconds by default. It still picks the better free link. Running transfers continue. The threshold is a trigger, not a maximum wait. The priority flag records use of this rule even if the normal choice would match.
- Workloads.java defines the exact arrivals, decimal file sizes and lengths. The three batches contain 24 jobs each. The stream contains one 12 MB job and 64 smaller jobs. No random inputs or live network measurements are used.

## Output and interpretation

[summary.csv](results/summary.csv) contains 12 scenario/policy rows. [tasks.csv](results/tasks.csv) contains 411 completed jobs in completion order. The default run replaces both CSV files. Use a different output directory to keep an experiment separate. The optional third argument is a positive aging threshold in seconds.

For each task, completion time is the sum of link wait, input transfer including propagation, CPU wait and CPU execution. Makespan is the last finish timestamp relative to VM readiness. Max link wait excludes the CPU queue. CSV values use six decimal places. CloudSim accounts for remaining work in whole MI, so CPU times may differ from MI / 1,000 MIPS by about 1 ms. The tests allow for this resolution.

The report and slides describe the default run. To demonstrate aging, filter the task CSV to scenario `stream` and ID 0. Compare the dispatch time and finish time under BANDWIDTH and AGING, then compare the mean completion time for all 65 jobs. A shorter maximum link wait can come at a cost to short jobs.

## Source guide

- [NetworkExample4.java](src/main/java/lab12/NetworkExample4.java) creates the simulation, datacenter, host and VM.
- [SchedulingBroker.java](src/main/java/lab12/SchedulingBroker.java) handles arrivals, ingress events and cloudlet returns.
- [Scheduler.java](src/main/java/lab12/Scheduler.java) implements the policies. [Link.java](src/main/java/lab12/Link.java) defines link settings.
- [Workloads.java](src/main/java/lab12/Workloads.java) and [Job.java](src/main/java/lab12/Job.java) define the inputs.
- [Measurement.java](src/main/java/lab12/Measurement.java) and [Results.java](src/main/java/lab12/Results.java) produce the metrics.
- [SchedulingTest.java](src/test/java/lab12/SchedulingTest.java) checks dispatch decisions, fairness, transfer timing, CPU use, job uniqueness and invalid inputs.

The [CloudSim toolkit](https://github.com/Cloudslab/cloudsim/releases/tag/7.0.1) and original example remain upstream dependencies. See [SimEntity.send](https://github.com/Cloudslab/cloudsim/blob/7.0.1/modules/cloudsim/src/main/java/org/cloudbus/cloudsim/core/SimEntity.java#L532-L557) and [NetworkTopology](https://github.com/Cloudslab/cloudsim/blob/7.0.1/modules/cloudsim/src/main/java/org/cloudbus/cloudsim/NetworkTopology.java) for event routing.

## CloudSim Lab for macOS

Open **CloudSim Lab.app** to run the same Java implementation locally. The packaged Apple silicon build includes a Java 21 runtime and the CloudSim library. It needs no Maven installation or network connection to run. The native interface uses SwiftUI and Swift Charts for macOS 15 or later.

- Select a workload in the sidebar. Select a scheduling policy beside the chart to see its timing and cloudlets. Hover over the timeline to count completions by that time.
- Set the aging threshold in seconds and press **Run simulation** (Command-R). All 12 runs use the same inputs as the CLI. The report uses 2.00 seconds.
- Filter by link or priority. Double-click a cloudlet to inspect its waiting, transmission, propagation and CPU times and compare it across all policies.
- Use the globe menu for English or Shqip. Use the export menu to save the complete summary or task CSV. Runs use temporary output and leave the reference results untouched.

### Replay a simulation

Choose **Replay** to follow the last Java run. Press Space to play or pause. Drag the slider, change the speed or use the arrow buttons to step between events. Click a link or CPU bar to inspect that cloudlet. The six timestamps below jump to its milestones. Opening Replay from a cloudlet's details starts at its dispatch time.

The link bars end when the sender is free. The file continues to propagate until it reaches the VM. The queue counts exclude work in progress. The outlined bars mark the selected cloudlet, and the labels beside each lane show what is running at the cursor.

For a classroom demo, use the default 2.00 s threshold and choose **Continuous stream → Replay → With aging → First priority dispatch**. Job 0 starts transmitting at 2.00 s. Select **Bandwidth-aware** at the same instant to see it still waiting until 4.24 s. The table compares the selected job's state at the cursor, its full-run timings and the mean completion time for all 65 jobs.

### Demonstrimi në shqip

Nga menyja me glob zgjidhni **Shqip**. Me pragun 2,00 s, zgjidhni **Fluks i vazhdueshëm → Riluaj → Me përparësi → Puna e parë me përparësi**. Në sekondën e dytë puna nr. 0 fillon transmetimin në rrugën B. Me politikën **Sipas brezit** ajo pret deri në sekondën 4,24. Në tabelë krahasoni kohën e punës nr. 0 me mesataren e të gjitha punëve. Përparësia shkurton pritjen e punës së madhe, por rrit kohën mesatare të përfundimit nga 2,082 s në 3,217 s.

### Krahasimi i pragjeve

Te **Pragjet**, aplikacioni ekzekuton simulimet për 0,25, 0,50, 1, 1,50, 2, 3, 4 dhe 5 sekonda. Rreshti **Pa prag** tregon politikën sipas brezit pa përparësi. Grafiku krahason pritjen e punës nr. 0 për lidhje me kohën mesatare të përfundimit për të gjitha punët. Puna nr. 0 është skedari prej 12 MB në skenarin e fluksit të vazhdueshëm.

Për të shtuar një prag tjetër, ndryshoni vlerën në anën e majtë dhe zgjidhni **Nis simulimin**. Te kolona **Riluaj nr. 0**, butoni hap simulimin përkatës në çastin e dërgimit. Rezultatet ruhen në kujtesë derisa të mbyllni aplikacionin. Për të ruajtur krahasimin për të katër skenarët, zgjidhni **Krahasimi i pragjeve CSV** në menynë e eksportit.

### Build the macOS app from source

Use a Mac with Xcode, Swift 6.2 or later and JDK 21. Run `./macOS/build-app.sh` from the project directory. The script builds the Java engine, creates the local Java runtime with jlink, runs the Java and Swift tests, builds the app and signs it locally. Open `macOS/Package.swift` in Xcode after this first build. Run the script again after Java changes or cleaning Swift build products. The Swift integration tests compare the default outputs with the checked-in CSVs, so use a separate directory for custom CLI experiments.
