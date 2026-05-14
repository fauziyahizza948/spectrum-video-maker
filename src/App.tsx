import { AudioEngineProvider } from "./hooks/AudioEngineContext";
import { LeftPanel } from "./components/LeftPanel";
import { PreviewCanvas } from "./components/PreviewCanvas";
import { RightPanel } from "./components/RightPanel";
import { Sparkles } from "lucide-react";

function App() {
  return (
    <AudioEngineProvider>
      <div className="h-full w-full flex flex-col bg-[#0a0c10] text-white">
        <header className="h-12 px-4 border-b border-border flex items-center justify-between bg-panel">
          <div className="flex items-center gap-2">
            <div
              style={{
                width: 28,
                height: 28,
                borderRadius: 8,
                background:
                  "linear-gradient(135deg, #7c5cff 0%, #22d3ee 100%)",
                display: "grid",
                placeItems: "center",
              }}
            >
              <Sparkles size={14} />
            </div>
            <div>
              <div className="text-sm font-semibold leading-tight">
                Spectrum Video Maker
              </div>
              <div className="text-[10px] text-muted leading-tight">
                Buat video musik spektrum & lirik dengan presisi
              </div>
            </div>
          </div>
        </header>
        <div className="flex-1 flex min-h-0">
          <LeftPanel />
          <PreviewCanvas />
          <RightPanel />
        </div>
      </div>
    </AudioEngineProvider>
  );
}

export default App;
