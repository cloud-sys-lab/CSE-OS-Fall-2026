#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
#include "simulator.h"
#include "scheduler.h"
#include "process.h"

using std::vector;

static void runAndReport(const vector<Process>& workload, Scheduler& sched){
    Simulator s(workload, sched); // Simulator copies the workload, so each run starts fresh
    s.run();

    printf("== %s ==\n", sched.name());
    printf("Timeline (PIDs): ");
    for(int pid : s.getTimeline()){
        if(pid == -1) printf("- ");
        else printf("%d ", pid);
    }
    printf("\n");

    double totalTurnaround = 0, totalResponse = 0, totalWait = 0;
    printf("PID  Arrival  Burst  Priority  Start  End  Turnaround  Response  Wait\n");
    for(const Process& p : s.getProcesses()){
        int turnaround = p.getEnd() - p.getArrival();
        int response = p.getStart() - p.getArrival();
        int wait = turnaround - p.getBurst();
        totalTurnaround += turnaround;
        totalResponse += response;
        totalWait += wait;
        printf("%3d  %7d  %5d  %8d  %5d  %3d  %10d  %8d  %4d\n",
               p.getPid(), p.getArrival(), p.getBurst(), p.getPriority(),
               p.getStart(), p.getEnd(), turnaround, response, wait);
    }
    double n = s.getProcesses().size();
    printf("Avg turnaround: %.2f  Avg response: %.2f  Avg wait: %.2f\n\n",
           totalTurnaround / n, totalResponse / n, totalWait / n);
}

// Writes one scheduler's results as a JSON object.
static void writeJson(std::ostream& out, const vector<Process>& workload, Scheduler& sched){
    Simulator s(workload, sched);
    s.run();

    out << "{\"name\": \"" << sched.name() << "\", \"timeline\": [";
    bool first = true;
    for(int pid : s.getTimeline()){
        if(!first) out << ", ";
        out << pid;
        first = false;
    }

    out << "], \"processes\": [";
    first = true;
    for(const Process& p : s.getProcesses()){
        int turnaround = p.getEnd() - p.getArrival();
        if(!first) out << ", ";
        out << "{\"pid\": " << p.getPid()
            << ", \"arrival\": " << p.getArrival()
            << ", \"burst\": " << p.getBurst()
            << ", \"priority\": " << p.getPriority()
            << ", \"start\": " << p.getStart()
            << ", \"end\": " << p.getEnd()
            << ", \"turnaround\": " << turnaround
            << ", \"response\": " << p.getStart() - p.getArrival()
            << ", \"wait\": " << turnaround - p.getBurst() << "}";
        first = false;
    }
    out << "]}";
}

// Reads a workload from stdin and prints every scheduler's results as a JSON array. Returns 1 on invalid input.
static int runJson(){
    int quantum, n;
    if(!(std::cin >> quantum >> n)) return 1;
    if(quantum < 1 || quantum > 100 || n < 1 || n > 20) return 1;

    vector<Process> processes;
    for(int pid = 1; pid <= n; pid++){
        int arrival, burst, priority;
        if(!(std::cin >> arrival >> burst >> priority)) return 1;
        if(arrival < 0 || arrival > 1000 || burst < 1 || burst > 100) return 1;
        if(priority < 0 || priority > 100) return 1;
        processes.push_back(Process(pid, arrival, burst, priority));
    }

    FIFO fifo;
    SJF sjf;
    SRTCF srtcf;
    RR rr(quantum);
    PriorityScheduler priority;

    Scheduler* schedulers[] = {&fifo, &sjf, &srtcf, &rr, &priority};
    bool first = true;
    std::cout << "[";
    for(Scheduler* sched : schedulers){
        if(!first) std::cout << ",\n";
        writeJson(std::cout, processes, *sched);
        first = false;
    }
    std::cout << "]\n";
    return 0;
}

int main(int argc, char* argv[]){
    // "./sim --json" simulates a workload from stdin (used by the frontend);
    // plain "./sim" runs the demo workload below.
    if(argc > 1 && std::string(argv[1]) == "--json"){
        return runJson();
    }

    // Workload: each Process(pid, arrival, burst, priority) is one simulated process.
    // pid - process ID, used to label it in the timeline and stats table
    // arrival - tick at which the process enters the ready queue
    // burst - total CPU ticks it needs to finish (its workload);
    //      remaining time starts at this value and drops by 1 each tick it runs
    // priority - only used by PriorityScheduler; higher number = higher priority
    //      (optional, defaults to 0)
    // Every scheduler below runs its own copy of this same workload,
    // so the results can be compared directly.
    vector<Process> processes = {
        Process(1, 0, 5, 1),
        Process(2, 0, 4, 3),
        Process(3, 1, 4, 2),
        Process(4, 2, 1, 5),
    };

    FIFO fifo;
    SJF sjf;
    SRTCF srtcf;
    RR rr(2);
    PriorityScheduler priority;

    Scheduler* schedulers[] = {&fifo, &sjf, &srtcf, &rr, &priority};
    for(Scheduler* sched : schedulers){
        runAndReport(processes, *sched);
    }
}
