import { createContext, useContext, type ReactNode } from "react";
import { useAudioEngine, type AudioEngine } from "./useAudioEngine";

const AudioEngineContext = createContext<AudioEngine | null>(null);

export function AudioEngineProvider({ children }: { children: ReactNode }) {
  const engine = useAudioEngine();
  return (
    <AudioEngineContext.Provider value={engine}>
      {children}
    </AudioEngineContext.Provider>
  );
}

export function useAudio(): AudioEngine {
  const ctx = useContext(AudioEngineContext);
  if (!ctx) throw new Error("AudioEngine context missing");
  return ctx;
}
