import { useRef, useState } from "react";
import Results from "./Results.jsx";

// These limits match the checks in runJson() in src/main.cpp.
const maxProcesses = 20;
const fields = [
  { key: "arrival", label: "Arrival", min: 0, max: 1000 },
  { key: "burst", label: "Burst", min: 1, max: 100 },
  { key: "priority", label: "Priority", min: 0, max: 100 },
];

const starting = [
  { id: 1, arrival: "0", burst: "5", priority: "1" },
  { id: 2, arrival: "0", burst: "4", priority: "3" },
  { id: 3, arrival: "1", burst: "4", priority: "2" },
  { id: 4, arrival: "2", burst: "1", priority: "5" },
];

export default function Simulator() {
  const [processes, setProcesses] = useState(starting);
  const [quantum, setQuantum] = useState("2");
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const nextId = useRef(starting.length + 1);

  // Old results no longer match once the inputs change, so hide them
  function clearOutput() {
    setResults(null);
    setError("");
  }

  function updateProcess(id, key, value) {
    setProcesses(processes.map((p) => (p.id === id ? { ...p, [key]: value } : p)));
    clearOutput();
  }

  function addProcess() {
    setProcesses([...processes, { id: nextId.current++, arrival: "0", burst: "1", priority: "0" }]);
    clearOutput();
  }

  function removeProcess(id) {
    setProcesses(processes.filter((p) => p.id !== id));
    clearOutput();
  }

  // The browser checks the number limits before this runs
  async function simulate(event) {
    event.preventDefault();
    clearOutput();
    setRunning(true);
    try {
      const rows = processes.map((p) => [p.arrival, p.burst, p.priority].map(Number).join(" "));
      const response = await fetch("/api/simulate", {
        method: "POST",
        body: [Number(quantum), processes.length, ...rows].join("\n"),
      });
      const data = await response.json();
      if (response.ok) setResults(data);
      else setError(data.error);
    } catch {
      setError("Could not reach the simulator. Make sure npm run dev is running.");
    } finally {
      setRunning(false);
    }
  }

  return (
    <main className="shell simulator" aria-labelledby="simulator-heading">
      <h1 id="simulator-heading">Build your own simulation</h1>
      <p className="sim-intro">
        Enter up to {maxProcesses} processes and compare five schedulers. A higher priority number runs first.
      </p>
      <form onSubmit={simulate}>
        <fieldset disabled={running}>
          <table className="sim-table">
            <thead>
              <tr>
                <th scope="col">Process</th>
                {fields.map(({ key, label }) => <th scope="col" key={key}>{label}</th>)}
                <th scope="col"><span className="sr-only">Remove</span></th>
              </tr>
            </thead>
            <tbody>
              {processes.map((process, index) => (
                <tr key={process.id}>
                  <th scope="row">P{index + 1}</th>
                  {fields.map(({ key, label, min, max }) => (
                    <td key={key}>
                      <input
                        type="number"
                        required
                        step="1"
                        min={min}
                        max={max}
                        aria-label={`P${index + 1} ${label.toLowerCase()}`}
                        value={process[key]}
                        onChange={(event) => updateProcess(process.id, key, event.target.value)}
                      />
                    </td>
                  ))}
                  <td>
                    <button
                      className="utility"
                      type="button"
                      aria-label={`Remove P${index + 1}`}
                      disabled={processes.length === 1}
                      onClick={() => removeProcess(process.id)}
                    >
                      ×
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="sim-controls">
            <button className="utility" type="button" disabled={processes.length >= maxProcesses} onClick={addProcess}>
              Add process
            </button>
            <label>
              Round Robin time slice
              <input
                type="number"
                required
                step="1"
                min="1"
                max="100"
                value={quantum}
                onChange={(event) => {
                  setQuantum(event.target.value);
                  clearOutput();
                }}
              />
            </label>
            <button className="primary" type="submit">{running ? "Simulating…" : "Simulate"}</button>
          </div>
        </fieldset>
      </form>
      {error && <p className="feedback wrong" role="alert">{error}</p>}
      {results && <Results results={results} />}
    </main>
  );
}
