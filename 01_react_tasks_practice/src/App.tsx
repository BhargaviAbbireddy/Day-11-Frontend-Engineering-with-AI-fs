import { StateCounterDemo } from "./components/StateCounterDemo";
import { TasksWorkspace } from "./components/TasksWorkspace";
import { useTasks } from "./hooks/useTasks";

export function App() {
  const tasksHook = useTasks();
  const { simulateApiDown, setSimulateApiDown, reload } = tasksHook;

  return (
    <div className="app-shell">
      <header className="top-header">
        <div className="header-inner">
          <div>
            <p className="eyebrow">Day 11 (FS03) • Practice Workspace</p>
            <h1>React Fundamentals &amp; FastAPI Tasks Integration</h1>
          </div>
          <div className="header-actions">
            <button
              type="button"
              className={
                simulateApiDown ? "btn btn-danger-outline" : "btn btn-secondary"
              }
              aria-pressed={simulateApiDown}
              onClick={() => setSimulateApiDown(!simulateApiDown)}
            >
              {simulateApiDown ? "Restore Live API" : "Simulate API Down"}
            </button>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => void reload()}
            >
              Refresh /tasks
            </button>
          </div>
        </div>
      </header>

      <main className="main-content">
        <StateCounterDemo />
        <TasksWorkspace tasksHook={tasksHook} />
      </main>
    </div>
  );
}

export default App;
