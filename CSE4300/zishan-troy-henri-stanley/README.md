# CSE4300 Final Project: Scheduler Lab

Scheduler Lab helps you learn how a computer decides which process gets the CPU next. Enter your own processes and compare five schedulers. The simulations run in C++.

## Run it

You need a C++17 compiler (`g++`) and Node.js (20.19+ in the 20.x series, or 22.12+).

Run these commands from the project folder on macOS or Linux:

```sh
g++ -std=c++17 -Wall -Iinclude src/*.cpp -o sim
npm install
npm run dev
```

Then open the address Vite prints. Run the `g++` command again whenever you change the C++ code.

Simulations only work while `npm run dev` is running. They do not work with `npm run build` or `npm run preview`.

To run the C++ demo without the website, use `./sim`.

## Schedulers

| Scheduler | What runs next | Can interrupt a running process? |
|---|---|---|
| FIFO | The process that arrived first | No |
| SJF | The process with the shortest total CPU time | No |
| SRTCF | The process with the least time left | Yes |
| Round Robin | The next process in line, for up to one time slice | Yes |
| Priority | The process with the highest priority number | No |

## Simulations

Enter 1 to 20 processes, using whole numbers:

| Input | Meaning | Allowed values |
|---|---|---|
| Arrival | When the process arrives | 0 to 1000 |
| Burst | How much CPU time it needs | 1 to 100 |
| Priority | Higher numbers run first | 0 to 100 |
| Round Robin time slice | The longest turn a process gets | 1 to 100 |

Time is measured in ticks. For each average below, lower is better:

- **Turnaround:** finish time minus arrival time
- **Response:** first start time minus arrival time
- **Wait:** turnaround minus burst

## Project files

| Location | Contents |
|---|---|
| `src/`, `include/` | C++ simulator and schedulers |
| `frontend/main.jsx`, `frontend/Header.jsx` | Page setup and header |
| `frontend/Simulator.jsx`, `frontend/Results.jsx` | Simulation form and results |
| `vite.config.js` | Connects the website to the C++ simulator through `/api/simulate` |
