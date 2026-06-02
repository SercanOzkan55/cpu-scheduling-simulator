import javax.swing.*;
import javax.swing.border.EmptyBorder;
import javax.swing.table.DefaultTableModel;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import javax.imageio.ImageIO;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.Queue;
import java.util.Set;

public class CpuSchedulingSimulator extends JFrame {
    private static final String[] PROCESS_COLUMNS = {"PID", "Arrival", "Burst Sequence"};
    private static final String[] METRIC_COLUMNS = {"PID", "Finish", "Turnaround", "Waiting"};
    private static final Color[] PALETTE = {
            new Color(46, 134, 171),
            new Color(242, 100, 48),
            new Color(125, 82, 199),
            new Color(39, 174, 96),
            new Color(231, 179, 55),
            new Color(199, 70, 92),
            new Color(20, 145, 160),
            new Color(105, 120, 130)
    };

    private final DefaultTableModel processModel = new DefaultTableModel(PROCESS_COLUMNS, 0);
    private final DefaultTableModel metricModel = new DefaultTableModel(METRIC_COLUMNS, 0);
    private final JTable processTable = new JTable(processModel);
    private final JTable metricTable = new JTable(metricModel);
    private final JComboBox<SchedulerAlgorithm> algorithmBox = new JComboBox<>(SchedulerAlgorithm.values());
    private final JSpinner quantumSpinner = new JSpinner(new SpinnerNumberModel(3, 1, 99, 1));
    private final JButton startButton = new JButton("Start");
    private final JButton pauseButton = new JButton("Pause");
    private final JButton runToEndButton = new JButton("Run to End");
    private final JButton resetButton = new JButton("Reset");
    private final JLabel clockLabel = new JLabel("t = 0");
    private final JLabel summaryLabel = new JLabel("Average Waiting: -    CPU Utilization: -");
    private final GanttPanel ganttPanel = new GanttPanel();
    private final Timer timer;

    private SimulationResult currentResult;
    private int visibleTime;

    public CpuSchedulingSimulator() {
        super("COE 302 CPU Scheduling Simulator");
        setDefaultCloseOperation(WindowConstants.EXIT_ON_CLOSE);
        setMinimumSize(new Dimension(1120, 760));
        setLocationByPlatform(true);

        seedDefaultProcesses();
        timer = new Timer(500, this::advancePlayback);

        setContentPane(buildContent());
        wireEvents();
        updateQuantumState();
        updateMetrics();
    }

    public static void main(String[] args) {
        if (args.length > 0 && "--sample".equalsIgnoreCase(args[0])) {
            printSampleReportData();
            return;
        }
        if (args.length > 0 && "--screenshots".equalsIgnoreCase(args[0])) {
            String outputDir = args.length > 1 ? args[1] : "screenshots";
            exportScreenshots(outputDir);
            return;
        }
        SwingUtilities.invokeLater(() -> new CpuSchedulingSimulator().setVisible(true));
    }

    private JPanel buildContent() {
        JPanel root = new JPanel(new BorderLayout(14, 14));
        root.setBorder(new EmptyBorder(14, 14, 14, 14));
        root.setBackground(new Color(245, 247, 250));

        JPanel inputPanel = buildInputPanel();
        JPanel visualizationPanel = buildVisualizationPanel();
        JPanel metricsPanel = buildMetricsPanel();

        JSplitPane verticalSplit = new JSplitPane(JSplitPane.VERTICAL_SPLIT, visualizationPanel, metricsPanel);
        verticalSplit.setResizeWeight(0.68);
        verticalSplit.setBorder(null);

        JSplitPane split = new JSplitPane(JSplitPane.HORIZONTAL_SPLIT, inputPanel, verticalSplit);
        split.setResizeWeight(0.28);
        split.setBorder(null);
        root.add(split, BorderLayout.CENTER);
        return root;
    }

    private JPanel buildInputPanel() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBackground(Color.WHITE);
        panel.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(218, 224, 232)),
                new EmptyBorder(12, 12, 12, 12)
        ));

        JLabel title = new JLabel("Input Configuration");
        title.setFont(title.getFont().deriveFont(Font.BOLD, 18f));
        panel.add(title, BorderLayout.NORTH);

        processTable.setRowHeight(28);
        processTable.getColumnModel().getColumn(0).setPreferredWidth(50);
        processTable.getColumnModel().getColumn(1).setPreferredWidth(60);
        processTable.getColumnModel().getColumn(2).setPreferredWidth(210);

        JPanel center = new JPanel(new BorderLayout(8, 8));
        center.setOpaque(false);
        center.add(new JScrollPane(processTable), BorderLayout.CENTER);

        JButton addButton = new JButton("Add Process");
        JButton removeButton = new JButton("Remove Selected");
        JButton loadSampleButton = new JButton("Load Sample");
        JPanel rowButtons = new JPanel(new GridLayout(1, 3, 8, 0));
        rowButtons.setOpaque(false);
        rowButtons.add(addButton);
        rowButtons.add(removeButton);
        rowButtons.add(loadSampleButton);
        center.add(rowButtons, BorderLayout.SOUTH);

        panel.add(center, BorderLayout.CENTER);

        JPanel controls = new JPanel();
        controls.setOpaque(false);
        controls.setLayout(new BoxLayout(controls, BoxLayout.Y_AXIS));
        controls.add(labeledRow("Algorithm", algorithmBox));
        controls.add(Box.createVerticalStrut(8));
        controls.add(labeledRow("RR Quantum", quantumSpinner));
        controls.add(Box.createVerticalStrut(12));

        JPanel controlButtons = new JPanel(new GridLayout(1, 4, 8, 0));
        controlButtons.setOpaque(false);
        controlButtons.add(startButton);
        controlButtons.add(pauseButton);
        controlButtons.add(runToEndButton);
        controlButtons.add(resetButton);
        controls.add(controlButtons);
        controls.add(Box.createVerticalStrut(12));

        JLabel help = new JLabel("<html>Use bursts like <b>CPU:6, IO:4, CPU:5</b> or <b>6,4,5</b>.</html>");
        help.setForeground(new Color(80, 89, 102));
        controls.add(help);

        panel.add(controls, BorderLayout.SOUTH);

        addButton.addActionListener(e -> processModel.addRow(new Object[]{
                "P" + (processModel.getRowCount() + 1), 0, "CPU:5, IO:3, CPU:4"
        }));
        removeButton.addActionListener(e -> {
            int row = processTable.getSelectedRow();
            if (row >= 0) {
                processModel.removeRow(processTable.convertRowIndexToModel(row));
            }
        });
        loadSampleButton.addActionListener(e -> loadSampleProcesses());
        return panel;
    }

    private JPanel buildVisualizationPanel() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBackground(Color.WHITE);
        panel.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(218, 224, 232)),
                new EmptyBorder(12, 12, 12, 12)
        ));

        JPanel top = new JPanel(new BorderLayout());
        top.setOpaque(false);
        JLabel title = new JLabel("Dual-Row Gantt Visualization");
        title.setFont(title.getFont().deriveFont(Font.BOLD, 18f));
        clockLabel.setFont(clockLabel.getFont().deriveFont(Font.BOLD, 16f));
        top.add(title, BorderLayout.WEST);
        top.add(clockLabel, BorderLayout.EAST);

        JScrollPane scroller = new JScrollPane(ganttPanel);
        scroller.setBorder(BorderFactory.createLineBorder(new Color(230, 234, 240)));
        panel.add(top, BorderLayout.NORTH);
        panel.add(scroller, BorderLayout.CENTER);
        return panel;
    }

    private JPanel buildMetricsPanel() {
        JPanel panel = new JPanel(new BorderLayout(10, 10));
        panel.setBackground(Color.WHITE);
        panel.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(218, 224, 232)),
                new EmptyBorder(12, 12, 12, 12)
        ));

        JLabel title = new JLabel("Statistics & Metrics");
        title.setFont(title.getFont().deriveFont(Font.BOLD, 18f));
        metricTable.setRowHeight(28);
        metricTable.setEnabled(false);

        JPanel header = new JPanel(new BorderLayout());
        header.setOpaque(false);
        header.add(title, BorderLayout.WEST);
        header.add(summaryLabel, BorderLayout.EAST);

        panel.add(header, BorderLayout.NORTH);
        panel.add(new JScrollPane(metricTable), BorderLayout.CENTER);
        return panel;
    }

    private JPanel labeledRow(String label, JComponent component) {
        JPanel row = new JPanel(new BorderLayout(8, 0));
        row.setOpaque(false);
        JLabel text = new JLabel(label);
        text.setPreferredSize(new Dimension(95, 26));
        row.add(text, BorderLayout.WEST);
        row.add(component, BorderLayout.CENTER);
        return row;
    }

    private void wireEvents() {
        algorithmBox.addActionListener(e -> updateQuantumState());
        startButton.addActionListener(e -> startSimulation());
        pauseButton.addActionListener(e -> timer.stop());
        runToEndButton.addActionListener(e -> runSimulationToEnd());
        resetButton.addActionListener(e -> resetSimulation());
    }

    private void seedDefaultProcesses() {
        loadSampleProcesses();
    }

    private void loadSampleProcesses() {
        processModel.setRowCount(0);
        processModel.addRow(new Object[]{"P1", 0, "CPU:6, IO:4, CPU:5"});
        processModel.addRow(new Object[]{"P2", 1, "CPU:3, IO:5, CPU:4"});
        processModel.addRow(new Object[]{"P3", 2, "CPU:8, IO:3, CPU:2"});
        processModel.addRow(new Object[]{"P4", 4, "CPU:4, IO:4, CPU:6"});
    }

    private void updateQuantumState() {
        quantumSpinner.setEnabled(algorithmBox.getSelectedItem() == SchedulerAlgorithm.RR);
    }

    private void startSimulation() {
        try {
            if (currentResult != null && visibleTime < currentResult.makespan) {
                timer.start();
                return;
            }
            List<ProcessSpec> specs = readProcessSpecsFromTable();
            SchedulerAlgorithm algorithm = (SchedulerAlgorithm) Objects.requireNonNull(algorithmBox.getSelectedItem());
            int quantum = (Integer) quantumSpinner.getValue();
            currentResult = SimulationEngine.run(specs, algorithm, quantum);
            visibleTime = 0;
            ganttPanel.setResult(currentResult, visibleTime);
            updateMetrics();
            timer.start();
        } catch (RuntimeException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Input Error", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void runSimulationToEnd() {
        if (currentResult == null) {
            startSimulation();
        }
        if (currentResult != null) {
            timer.stop();
            visibleTime = currentResult.makespan;
            clockLabel.setText("t = " + visibleTime);
            ganttPanel.setResult(currentResult, visibleTime);
            updateMetrics();
        }
    }

    private void resetSimulation() {
        timer.stop();
        visibleTime = 0;
        currentResult = null;
        ganttPanel.setResult(null, 0);
        clockLabel.setText("t = 0");
        updateMetrics();
    }

    private void advancePlayback(ActionEvent event) {
        if (currentResult == null) {
            timer.stop();
            return;
        }
        visibleTime++;
        if (visibleTime >= currentResult.makespan) {
            visibleTime = currentResult.makespan;
            timer.stop();
        }
        clockLabel.setText("t = " + visibleTime);
        ganttPanel.setResult(currentResult, visibleTime);
        updateMetrics();
    }

    private List<ProcessSpec> readProcessSpecsFromTable() {
        List<ProcessSpec> specs = new ArrayList<>();
        Set<String> seenPids = new HashSet<>();
        for (int i = 0; i < processModel.getRowCount(); i++) {
            String pid = String.valueOf(processModel.getValueAt(i, 0)).trim();
            String arrivalText = String.valueOf(processModel.getValueAt(i, 1)).trim();
            String burstText = String.valueOf(processModel.getValueAt(i, 2)).trim();
            if (pid.isEmpty()) {
                throw new IllegalArgumentException("Process ID cannot be empty in row " + (i + 1) + ".");
            }
            if (!seenPids.add(pid)) {
                throw new IllegalArgumentException("Process ID must be unique. Duplicate ID: " + pid + ".");
            }
            int arrival;
            try {
                arrival = Integer.parseInt(arrivalText);
            } catch (NumberFormatException ex) {
                throw new IllegalArgumentException("Arrival time must be numeric in row " + (i + 1) + ".");
            }
            specs.add(new ProcessSpec(pid, arrival, parseBursts(burstText)));
        }
        if (specs.isEmpty()) {
            throw new IllegalArgumentException("Add at least one process.");
        }
        return specs;
    }

    private void updateMetrics() {
        metricModel.setRowCount(0);
        if (currentResult == null) {
            summaryLabel.setText("Average Waiting: -    CPU Utilization: -");
            return;
        }
        for (ProcessMetrics metric : currentResult.metrics.values()) {
            boolean finished = visibleTime >= metric.finishTime;
            metricModel.addRow(new Object[]{
                    metric.pid,
                    finished ? metric.finishTime : "-",
                    finished ? metric.turnaroundTime : "-",
                    finished ? metric.waitingTime : "-"
            });
        }
        if (visibleTime >= currentResult.makespan) {
            summaryLabel.setText(String.format(Locale.US,
                    "Average Waiting: %.2f    CPU Utilization: %.2f%%",
                    currentResult.averageWaitingTime, currentResult.cpuUtilization * 100.0));
        } else {
            summaryLabel.setText("Average Waiting: -    CPU Utilization: -");
        }
    }

    private static List<Burst> parseBursts(String text) {
        String[] rawTokens = text.split("[,;]");
        List<Burst> bursts = new ArrayList<>();
        for (int i = 0; i < rawTokens.length; i++) {
            String token = rawTokens[i].trim();
            if (token.isEmpty()) {
                continue;
            }
            BurstType type;
            int duration;
            if (token.contains(":")) {
                String[] parts = token.split(":", 2);
                String label = parts[0].trim().toUpperCase(Locale.ROOT).replace("/", "").replace(" ", "");
                if (label.equals("CPU") || label.equals("C")) {
                    type = BurstType.CPU;
                } else if (label.equals("IO") || label.equals("I") || label.equals("O")) {
                    type = BurstType.IO;
                } else {
                    throw new IllegalArgumentException("Burst label must be CPU or IO: " + token);
                }
                duration = parsePositiveDuration(parts[1].trim(), token);
            } else {
                type = bursts.size() % 2 == 0 ? BurstType.CPU : BurstType.IO;
                duration = parsePositiveDuration(token, token);
            }
            bursts.add(new Burst(type, duration));
        }
        if (bursts.isEmpty()) {
            throw new IllegalArgumentException("Burst sequence cannot be empty.");
        }
        if (bursts.get(0).type != BurstType.CPU || bursts.get(bursts.size() - 1).type != BurstType.CPU) {
            throw new IllegalArgumentException("Burst sequence must start and end with a CPU burst.");
        }
        for (int i = 1; i < bursts.size(); i++) {
            if (bursts.get(i).type == bursts.get(i - 1).type) {
                throw new IllegalArgumentException("Burst sequence must alternate CPU and IO bursts.");
            }
        }
        return bursts;
    }

    private static int parsePositiveDuration(String text, String token) {
        try {
            int value = Integer.parseInt(text);
            if (value <= 0) {
                throw new IllegalArgumentException("Burst duration must be positive: " + token);
            }
            return value;
        } catch (NumberFormatException ex) {
            throw new IllegalArgumentException("Burst duration must be numeric: " + token);
        }
    }

    private static void printSampleReportData() {
        List<ProcessSpec> specs = sampleSpecs();
        for (SchedulerAlgorithm algorithm : SchedulerAlgorithm.values()) {
            int quantum = algorithm == SchedulerAlgorithm.RR ? 3 : 1;
            SimulationResult result = SimulationEngine.run(specs, algorithm, quantum);
            System.out.println();
            System.out.println("=== " + algorithm.displayName + (algorithm == SchedulerAlgorithm.RR ? " (q=3)" : "") + " ===");
            System.out.println("CPU: " + result.compactTimeline(result.cpuTimeline));
            System.out.println("I/O: " + result.compactTimeline(result.ioTimeline));
            for (ProcessMetrics metric : result.metrics.values()) {
                System.out.printf(Locale.US, "%s finish=%d turnaround=%d waiting=%d%n",
                        metric.pid, metric.finishTime, metric.turnaroundTime, metric.waitingTime);
            }
            System.out.printf(Locale.US, "Average waiting=%.2f, CPU utilization=%.2f%%%n",
                    result.averageWaitingTime, result.cpuUtilization * 100.0);
        }
        int[] quanta = {2, 3, 5, 8};
        System.out.println();
        System.out.println("=== RR Quantum Impact ===");
        for (int q : quanta) {
            SimulationResult result = SimulationEngine.run(specs, SchedulerAlgorithm.RR, q);
            System.out.printf(Locale.US, "q=%d makespan=%d avg_wait=%.2f cpu_util=%.2f%%%n",
                    q, result.makespan, result.averageWaitingTime, result.cpuUtilization * 100.0);
        }
    }

    private static void exportScreenshots(String outputDir) {
        try {
            SwingUtilities.invokeAndWait(() -> {
                try {
                    CpuSchedulingSimulator frame = new CpuSchedulingSimulator();
                    File directory = new File(outputDir);
                    if (!directory.exists() && !directory.mkdirs()) {
                        throw new IOException("Could not create screenshot directory: " + directory);
                    }

                    frame.setSize(1680, 860);
                    frame.ganttPanel.setUnitWidth(22);
                    frame.setLocationRelativeTo(null);
                    frame.setVisible(true);
                    prepareForCapture(frame);
                    saveWindowImage(frame, new File(directory, "01_main_input_configuration.png"));

                    frame.algorithmBox.setSelectedItem(SchedulerAlgorithm.RR);
                    frame.quantumSpinner.setValue(3);
                    frame.startSimulation();
                    frame.timer.stop();
                    frame.visibleTime = Math.min(12, frame.currentResult.makespan);
                    frame.clockLabel.setText("t = " + frame.visibleTime);
                    frame.ganttPanel.setResult(frame.currentResult, frame.visibleTime);
                    frame.updateMetrics();
                    prepareForCapture(frame);
                    saveWindowImage(frame, new File(directory, "02_round_robin_quantum_enabled.png"));

                    frame.runSimulationToEnd();
                    prepareForCapture(frame);
                    System.out.println("Metric rows: " + frame.metricModel.getRowCount());
                    saveWindowImage(frame, new File(directory, "03_completed_dual_row_gantt.png"));
                    saveWindowImage(frame, new File(directory, "04_completed_metrics_panel.png"));

                    frame.dispose();
                } catch (IOException ex) {
                    throw new RuntimeException(ex);
                }
            });
        } catch (Exception ex) {
            throw new RuntimeException("Screenshot export failed: " + ex.getMessage(), ex);
        }
    }

    private static void saveWindowImage(JFrame frame, File file) throws IOException {
        BufferedImage image = new BufferedImage(frame.getWidth(), frame.getHeight(), BufferedImage.TYPE_INT_RGB);
        Graphics2D graphics = image.createGraphics();
        graphics.setColor(frame.getBackground());
        graphics.fillRect(0, 0, image.getWidth(), image.getHeight());
        frame.paint(graphics);
        graphics.dispose();
        ImageIO.write(image, "png", file);
        System.out.println(file.getAbsolutePath());
    }

    private static void prepareForCapture(JFrame frame) {
        frame.validate();
        frame.doLayout();
        frame.getContentPane().doLayout();
        frame.repaint();
        frame.getRootPane().paintImmediately(0, 0, frame.getWidth(), frame.getHeight());
    }

    private static List<ProcessSpec> sampleSpecs() {
        return Arrays.asList(
                new ProcessSpec("P1", 0, parseBursts("CPU:6, IO:4, CPU:5")),
                new ProcessSpec("P2", 1, parseBursts("CPU:3, IO:5, CPU:4")),
                new ProcessSpec("P3", 2, parseBursts("CPU:8, IO:3, CPU:2")),
                new ProcessSpec("P4", 4, parseBursts("CPU:4, IO:4, CPU:6"))
        );
    }

    enum SchedulerAlgorithm {
        FCFS("FCFS"),
        RR("Round Robin"),
        STCF("STCF");

        private final String displayName;

        SchedulerAlgorithm(String displayName) {
            this.displayName = displayName;
        }

        @Override
        public String toString() {
            return displayName;
        }
    }

    enum BurstType {
        CPU,
        IO
    }

    static final class Burst {
        final BurstType type;
        final int duration;

        Burst(BurstType type, int duration) {
            this.type = type;
            this.duration = duration;
        }
    }

    static final class ProcessSpec {
        final String pid;
        final int arrivalTime;
        final List<Burst> bursts;

        ProcessSpec(String pid, int arrivalTime, List<Burst> bursts) {
            if (arrivalTime < 0) {
                throw new IllegalArgumentException("Arrival time cannot be negative for " + pid + ".");
            }
            this.pid = pid;
            this.arrivalTime = arrivalTime;
            this.bursts = List.copyOf(bursts);
        }
    }

    static final class ProcessState {
        final ProcessSpec spec;
        int burstIndex;
        int remaining;
        int waitingTime;
        int readySince = -1;
        int readyOrder;
        boolean arrived;
        boolean complete;
        int finishTime;

        ProcessState(ProcessSpec spec) {
            this.spec = spec;
        }

        Burst currentBurst() {
            return spec.bursts.get(burstIndex);
        }
    }

    static final class ProcessMetrics {
        final String pid;
        final int finishTime;
        final int turnaroundTime;
        final int waitingTime;

        ProcessMetrics(String pid, int finishTime, int turnaroundTime, int waitingTime) {
            this.pid = pid;
            this.finishTime = finishTime;
            this.turnaroundTime = turnaroundTime;
            this.waitingTime = waitingTime;
        }
    }

    static final class SimulationResult {
        final SchedulerAlgorithm algorithm;
        final int quantum;
        final List<String> cpuTimeline;
        final List<String> ioTimeline;
        final Map<String, ProcessMetrics> metrics;
        final Map<String, Color> colors;
        final int makespan;
        final double averageWaitingTime;
        final double cpuUtilization;

        SimulationResult(SchedulerAlgorithm algorithm, int quantum, List<String> cpuTimeline, List<String> ioTimeline,
                         Map<String, ProcessMetrics> metrics, Map<String, Color> colors, int cpuBusyTicks) {
            this.algorithm = algorithm;
            this.quantum = quantum;
            this.cpuTimeline = List.copyOf(cpuTimeline);
            this.ioTimeline = List.copyOf(ioTimeline);
            this.metrics = new LinkedHashMap<>(metrics);
            this.colors = new LinkedHashMap<>(colors);
            this.makespan = cpuTimeline.size();
            this.averageWaitingTime = metrics.values().stream().mapToInt(m -> m.waitingTime).average().orElse(0);
            this.cpuUtilization = makespan == 0 ? 0 : (double) cpuBusyTicks / makespan;
        }

        String compactTimeline(List<String> timeline) {
            if (timeline.isEmpty()) {
                return "";
            }
            StringBuilder builder = new StringBuilder();
            String previous = timeline.get(0);
            int start = 0;
            for (int i = 1; i <= timeline.size(); i++) {
                String current = i < timeline.size() ? timeline.get(i) : null;
                if (!Objects.equals(previous, current)) {
                    if (builder.length() > 0) {
                        builder.append(" | ");
                    }
                    builder.append(start).append("-").append(i).append(":").append(previous);
                    if (i < timeline.size()) {
                        previous = current;
                        start = i;
                    }
                }
            }
            return builder.toString();
        }
    }

    static final class SimulationEngine {
        private static final int MAX_TICKS = 100_000;

        static SimulationResult run(List<ProcessSpec> specs, SchedulerAlgorithm algorithm, int quantum) {
            if (algorithm == SchedulerAlgorithm.RR && quantum <= 0) {
                throw new IllegalArgumentException("Round Robin quantum must be positive.");
            }
            List<ProcessState> states = new ArrayList<>();
            for (ProcessSpec spec : specs) {
                states.add(new ProcessState(spec));
            }

            Queue<ProcessState> readyQueue = new ArrayDeque<>();
            List<ProcessState> stcfReady = new ArrayList<>();
            Queue<ProcessState> ioQueue = new ArrayDeque<>();
            List<String> cpuTimeline = new ArrayList<>();
            List<String> ioTimeline = new ArrayList<>();
            Map<String, Color> colors = new LinkedHashMap<>();
            for (int i = 0; i < specs.size(); i++) {
                colors.put(specs.get(i).pid, PALETTE[i % PALETTE.length]);
            }

            ProcessState cpu = null;
            ProcessState io = null;
            int time = 0;
            int completed = 0;
            int cpuBusyTicks = 0;
            int readyOrder = 0;
            int rrQuantumSpent = 0;

            while (completed < states.size()) {
                if (time > MAX_TICKS) {
                    throw new IllegalStateException("Simulation exceeded the maximum tick limit.");
                }

                for (ProcessState state : states) {
                    if (!state.arrived && state.spec.arrivalTime == time) {
                        state.arrived = true;
                        state.burstIndex = 0;
                        state.remaining = state.currentBurst().duration;
                        readyOrder = enqueueReady(state, algorithm, readyQueue, stcfReady, time, readyOrder);
                    }
                }

                if (io == null && !ioQueue.isEmpty()) {
                    io = ioQueue.poll();
                }

                if (algorithm == SchedulerAlgorithm.STCF) {
                    if (cpu != null && !stcfReady.isEmpty()) {
                        ProcessState shortestReady = shortest(stcfReady);
                        if (shortestReady.remaining < cpu.remaining) {
                            readyOrder = enqueueReady(cpu, algorithm, readyQueue, stcfReady, time, readyOrder);
                            cpu = null;
                        }
                    }
                    if (cpu == null && !stcfReady.isEmpty()) {
                        cpu = dequeueShortest(stcfReady, time);
                    }
                } else if (cpu == null && !readyQueue.isEmpty()) {
                    cpu = dequeueReady(readyQueue, time);
                    rrQuantumSpent = 0;
                }

                cpuTimeline.add(cpu == null ? "IDLE" : cpu.spec.pid);
                ioTimeline.add(io == null ? "IDLE" : io.spec.pid);

                if (cpu != null) {
                    cpu.remaining--;
                    cpuBusyTicks++;
                    if (algorithm == SchedulerAlgorithm.RR) {
                        rrQuantumSpent++;
                    }
                }
                if (io != null) {
                    io.remaining--;
                }

                time++;

                if (cpu != null && cpu.remaining == 0) {
                    cpu.burstIndex++;
                    if (cpu.burstIndex >= cpu.spec.bursts.size()) {
                        cpu.complete = true;
                        cpu.finishTime = time;
                        completed++;
                    } else {
                        Burst nextBurst = cpu.currentBurst();
                        if (nextBurst.type != BurstType.IO) {
                            throw new IllegalStateException("CPU burst must be followed by IO or completion.");
                        }
                        cpu.remaining = nextBurst.duration;
                        ioQueue.add(cpu);
                    }
                    cpu = null;
                    rrQuantumSpent = 0;
                } else if (cpu != null && algorithm == SchedulerAlgorithm.RR && rrQuantumSpent >= quantum) {
                    readyOrder = enqueueReady(cpu, algorithm, readyQueue, stcfReady, time, readyOrder);
                    cpu = null;
                    rrQuantumSpent = 0;
                }

                if (io != null && io.remaining == 0) {
                    io.burstIndex++;
                    if (io.burstIndex >= io.spec.bursts.size()) {
                        io.complete = true;
                        io.finishTime = time;
                        completed++;
                    } else {
                        Burst nextBurst = io.currentBurst();
                        if (nextBurst.type != BurstType.CPU) {
                            throw new IllegalStateException("IO burst must be followed by CPU.");
                        }
                        io.remaining = nextBurst.duration;
                        readyOrder = enqueueReady(io, algorithm, readyQueue, stcfReady, time, readyOrder);
                    }
                    io = null;
                }
            }

            Map<String, ProcessMetrics> metrics = new LinkedHashMap<>();
            for (ProcessState state : states) {
                int turnaround = state.finishTime - state.spec.arrivalTime;
                metrics.put(state.spec.pid, new ProcessMetrics(state.spec.pid, state.finishTime, turnaround, state.waitingTime));
            }
            return new SimulationResult(algorithm, quantum, cpuTimeline, ioTimeline, metrics, colors, cpuBusyTicks);
        }

        private static int enqueueReady(ProcessState state, SchedulerAlgorithm algorithm, Queue<ProcessState> readyQueue,
                                        List<ProcessState> stcfReady, int time, int readyOrder) {
            state.readySince = time;
            state.readyOrder = readyOrder++;
            if (algorithm == SchedulerAlgorithm.STCF) {
                stcfReady.add(state);
            } else {
                readyQueue.add(state);
            }
            return readyOrder;
        }

        private static ProcessState dequeueReady(Queue<ProcessState> readyQueue, int time) {
            ProcessState state = readyQueue.poll();
            state.waitingTime += time - state.readySince;
            state.readySince = -1;
            return state;
        }

        private static ProcessState dequeueShortest(List<ProcessState> ready, int time) {
            ProcessState state = shortest(ready);
            ready.remove(state);
            state.waitingTime += time - state.readySince;
            state.readySince = -1;
            return state;
        }

        private static ProcessState shortest(List<ProcessState> ready) {
            return ready.stream()
                    .min(Comparator.comparingInt((ProcessState s) -> s.remaining)
                            .thenComparingInt(s -> s.readyOrder)
                            .thenComparing(s -> s.spec.pid))
                    .orElseThrow();
        }
    }

    static final class GanttPanel extends JPanel {
        private static final int LEFT = 72;
        private static final int TOP = 46;
        private static final int ROW_HEIGHT = 52;
        private static final int GAP = 24;
        private static final int DEFAULT_UNIT = 34;
        private int unitWidth = DEFAULT_UNIT;
        private SimulationResult result;
        private int visibleTime;

        GanttPanel() {
            setBackground(Color.WHITE);
            setPreferredSize(new Dimension(900, 320));
        }

        void setResult(SimulationResult result, int visibleTime) {
            this.result = result;
            this.visibleTime = visibleTime;
            int ticks = result == null ? 20 : Math.max(20, Math.max(visibleTime, result.makespan));
            setPreferredSize(new Dimension(LEFT + ticks * unitWidth + 120, 330));
            revalidate();
            repaint();
        }

        void setUnitWidth(int unitWidth) {
            this.unitWidth = unitWidth;
            setResult(result, visibleTime);
        }

        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            Graphics2D g2 = (Graphics2D) g.create();
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            drawEmptyFrame(g2);
            if (result != null) {
                int ticks = Math.min(visibleTime, result.makespan);
                drawTimeline(g2, "CPU", result.cpuTimeline, ticks, TOP);
                drawTimeline(g2, "I/O", result.ioTimeline, ticks, TOP + ROW_HEIGHT + GAP);
                drawLegend(g2);
            }
            g2.dispose();
        }

        private void drawEmptyFrame(Graphics2D g2) {
            g2.setFont(getFont().deriveFont(Font.BOLD, 14f));
            g2.setColor(new Color(50, 58, 68));
            g2.drawString("CPU", 22, TOP + 31);
            g2.drawString("I/O", 22, TOP + ROW_HEIGHT + GAP + 31);
            g2.setColor(new Color(228, 232, 238));
            g2.drawRect(LEFT, TOP, unitWidth * 20, ROW_HEIGHT);
            g2.drawRect(LEFT, TOP + ROW_HEIGHT + GAP, unitWidth * 20, ROW_HEIGHT);
        }

        private void drawTimeline(Graphics2D g2, String label, List<String> timeline, int ticks, int y) {
            g2.setFont(getFont().deriveFont(Font.BOLD, 14f));
            g2.setColor(new Color(50, 58, 68));
            g2.drawString(label, 22, y + 31);

            for (int t = 0; t < ticks; t++) {
                String pid = timeline.get(t);
                int x = LEFT + t * unitWidth;
                Color fill = "IDLE".equals(pid) ? new Color(238, 241, 245) : result.colors.get(pid);
                g2.setColor(fill);
                g2.fillRoundRect(x + 1, y + 1, unitWidth - 2, ROW_HEIGHT - 2, 8, 8);
                g2.setColor(new Color(210, 216, 224));
                g2.drawRoundRect(x + 1, y + 1, unitWidth - 2, ROW_HEIGHT - 2, 8, 8);
                g2.setColor(colorForText(fill));
                drawCentered(g2, pid, x, y, unitWidth, ROW_HEIGHT);
            }

            g2.setColor(new Color(75, 83, 96));
            g2.setFont(getFont().deriveFont(11f));
            for (int t = 0; t <= ticks; t++) {
                int x = LEFT + t * unitWidth;
                g2.drawLine(x, y + ROW_HEIGHT + 4, x, y + ROW_HEIGHT + 9);
                g2.drawString(String.valueOf(t), x - 4, y + ROW_HEIGHT + 24);
            }
        }

        private void drawLegend(Graphics2D g2) {
            int x = LEFT;
            int y = TOP + (ROW_HEIGHT + GAP) * 2 + 18;
            g2.setFont(getFont().deriveFont(Font.PLAIN, 12f));
            for (Map.Entry<String, Color> entry : result.colors.entrySet()) {
                g2.setColor(entry.getValue());
                g2.fillRoundRect(x, y, 18, 18, 6, 6);
                g2.setColor(new Color(50, 58, 68));
                g2.drawString(entry.getKey(), x + 24, y + 14);
                x += 72;
            }
            g2.setColor(new Color(238, 241, 245));
            g2.fillRoundRect(x, y, 18, 18, 6, 6);
            g2.setColor(new Color(50, 58, 68));
            g2.drawString("IDLE", x + 24, y + 14);
        }

        private void drawCentered(Graphics2D g2, String text, int x, int y, int width, int height) {
            FontMetrics metrics = g2.getFontMetrics();
            int tx = x + (width - metrics.stringWidth(text)) / 2;
            int ty = y + ((height - metrics.getHeight()) / 2) + metrics.getAscent();
            g2.drawString(text, tx, ty);
        }

        private Color colorForText(Color color) {
            int brightness = (int) Math.round(color.getRed() * 0.299 + color.getGreen() * 0.587 + color.getBlue() * 0.114);
            return brightness < 130 ? Color.WHITE : new Color(35, 43, 52);
        }
    }
}
