const averages = [
  { key: "turnaround", label: "Avg. turnaround" },
  { key: "response", label: "Avg. response" },
  { key: "wait", label: "Avg. wait" },
];
const columns = ["arrival", "burst", "priority", "start", "end", "turnaround", "response", "wait"];

const average = (processes, key) =>
  processes.reduce((sum, process) => sum + process[key], 0) / processes.length;

// Spreads the hues out so neighboring process numbers look different
const color = (pid) => (pid === -1 ? "#c3c8bc" : `hsl(${(pid * 137.5) % 360} 55% 75%)`);

// Joins neighboring ticks that ran the same process: [1, 1, 2] becomes P1 0–2, P2 2–3
function toSegments(timeline) {
  const segments = [];
  timeline.forEach((pid, tick) => {
    const last = segments.at(-1);
    if (last?.pid === pid) last.end = tick + 1;
    else segments.push({ pid, start: tick, end: tick + 1 });
  });
  return segments;
}

function ResultTimeline({ timeline }) {
  const label = (pid) => (pid === -1 ? "Idle" : `P${pid}`);
  return (
    <ol className="sim-timeline" tabIndex={0} aria-label="CPU timeline">
      {toSegments(timeline).map(({ pid, start, end }) => (
        <li key={start} style={{ flex: `${end - start} 0 auto` }} title={`${label(pid)} · ${start}–${end}`}>
          <strong style={{ background: color(pid) }}>{label(pid)}</strong>
          <span>{start}–{end}</span>
        </li>
      ))}
    </ol>
  );
}

export default function Results({ results }) {
  const rows = results.map((result) => ({
    ...result,
    averages: Object.fromEntries(averages.map(({ key }) => [key, average(result.processes, key)])),
  }));
  const best = Object.fromEntries(averages.map(({ key }) => [key, Math.min(...rows.map((row) => row.averages[key]))]));

  return (
    <div className="sim-results">
      <h2 role="status">Simulation results</h2>
      <div className="sim-scroll">
        <table className="sim-table">
          <caption>Lower is better. The best averages are green.</caption>
          <thead>
            <tr>
              <th scope="col">Scheduler</th>
              {averages.map(({ key, label }) => <th scope="col" key={key}>{label}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.name}>
                <th scope="row">{row.name}</th>
                {averages.map(({ key }) => (
                  <td key={key} className={row.averages[key] === best[key] ? "sim-best" : undefined}>
                    {row.averages[key].toFixed(2)}
                    {row.averages[key] === best[key] && <span className="sr-only"> (best)</span>}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.map((row) => (
        <section key={row.name}>
          <h3>{row.name}</h3>
          <ResultTimeline timeline={row.timeline} />
          <details>
            <summary>Process details</summary>
            <div className="sim-scroll">
              <table className="sim-table">
                <thead>
                  <tr>
                    <th scope="col">Process</th>
                    {columns.map((key) => <th scope="col" key={key}>{key[0].toUpperCase() + key.slice(1)}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {row.processes.map((process) => (
                    <tr key={process.pid}>
                      <th scope="row">P{process.pid}</th>
                      {columns.map((key) => <td key={key}>{process[key]}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </section>
      ))}
    </div>
  );
}
