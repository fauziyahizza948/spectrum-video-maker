import { useEffect, useMemo, useRef, useState } from "react";
import { useProjectStore } from "../store/useProjectStore";
import { renderFrame, resetRenderTime } from "../engine/render";
import { useAudio } from "../hooks/AudioEngineContext";
import { Play, Pause } from "lucide-react";

const ASPECT_MAP: Record<string, [number, number]> = {
  "16:9": [16, 9],
  "9:16": [9, 16],
  "1:1": [1, 1],
  "4:5": [4, 5],
  "21:9": [21, 9],
  "4:3": [4, 3],
};

interface DragHandle {
  type: "image" | "text" | "lyrics" | "visualizer";
  id: string;
  startMouseX: number;
  startMouseY: number;
  startX: number;
  startY: number;
}

export function PreviewCanvas() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const overlayRef = useRef<HTMLDivElement | null>(null);

  const aspectRatio = useProjectStore((s) => s.aspectRatio);
  const visualizer = useProjectStore((s) => s.visualizer);
  const setVisualizer = useProjectStore((s) => s.setVisualizer);
  const visualizerEnabled = useProjectStore((s) => s.visualizerEnabled);
  const images = useProjectStore((s) => s.images);
  const updateImage = useProjectStore((s) => s.updateImage);
  const texts = useProjectStore((s) => s.texts);
  const updateText = useProjectStore((s) => s.updateText);
  const effects = useProjectStore((s) => s.effects);
  const background = useProjectStore((s) => s.background);
  const lyrics = useProjectStore((s) => s.lyrics);
  const setLyrics = useProjectStore((s) => s.setLyrics);
  const layerOrder = useProjectStore((s) => s.layerOrder);
  const exportCfg = useProjectStore((s) => s.exportCfg);
  const setSelected = useProjectStore((s) => s.setSelectedLayerId);
  const selectedId = useProjectStore((s) => s.selectedLayerId);

  const tracks = useProjectStore((s) => s.tracks);
  const { analyser, isPlaying, currentTime, duration, toggle, seek } = useAudio();

  const [previewSize, setPreviewSize] = useState({ w: 0, h: 0 });
  const [canvasDims, setCanvasDims] = useState({ w: 1920, h: 1080 });
  const [drag, setDrag] = useState<DragHandle | null>(null);

  const imageElsRef = useRef(new Map<string, HTMLImageElement>());
  const bgElsRef = useRef(new Map<string, HTMLImageElement | HTMLVideoElement>());
  const bgIndexRef = useRef(0);
  const bgChangedAtRef = useRef(performance.now() / 1000);

  const [aspectW, aspectH] = ASPECT_MAP[aspectRatio] ?? [16, 9];

  // Compute canvas internal dims (match aspect using exportCfg if matched, else default)
  useEffect(() => {
    let w = exportCfg.width;
    let h = exportCfg.height;
    const ratio = aspectW / aspectH;
    const exportRatio = w / h;
    if (Math.abs(ratio - exportRatio) > 0.01) {
      const base = 1080;
      if (ratio >= 1) {
        h = base;
        w = Math.round(base * ratio);
      } else {
        w = base;
        h = Math.round(base / ratio);
      }
    }
    setCanvasDims({ w, h });
  }, [aspectW, aspectH, exportCfg.width, exportCfg.height]);

  // Fit container
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const obs = new ResizeObserver(() => {
      const rect = el.getBoundingClientRect();
      const padding = 20;
      const availW = rect.width - padding * 2;
      const availH = rect.height - 80;
      const ratio = aspectW / aspectH;
      let w = availW;
      let h = availW / ratio;
      if (h > availH) {
        h = availH;
        w = availH * ratio;
      }
      setPreviewSize({ w: Math.max(0, w), h: Math.max(0, h) });
    });
    obs.observe(el);
    return () => obs.disconnect();
  }, [aspectW, aspectH]);

  // Preload images
  useEffect(() => {
    const map = imageElsRef.current;
    const urls = new Set(images.map((i) => i.src));
    for (const url of urls) {
      if (!map.has(url)) {
        const im = new Image();
        im.crossOrigin = "anonymous";
        im.src = url;
        map.set(url, im);
      }
    }
    for (const url of Array.from(map.keys())) {
      if (!urls.has(url)) map.delete(url);
    }
  }, [images]);

  // Preload background media
  useEffect(() => {
    const map = bgElsRef.current;
    const ids = new Set(background.media.map((m) => m.id));
    for (const m of background.media) {
      if (!map.has(m.id)) {
        if (m.type === "image") {
          const im = new Image();
          im.crossOrigin = "anonymous";
          im.src = m.src;
          map.set(m.id, im);
        } else {
          const v = document.createElement("video");
          v.crossOrigin = "anonymous";
          v.src = m.src;
          v.muted = true;
          v.loop = true;
          v.playsInline = true;
          v.autoplay = true;
          v.play().catch(() => {});
          map.set(m.id, v);
        }
      }
    }
    for (const id of Array.from(map.keys())) {
      if (!ids.has(id)) {
        const el = map.get(id);
        if (el && "pause" in el) (el as HTMLVideoElement).pause();
        map.delete(id);
      }
    }
  }, [background.media]);

  // Render loop
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.width = canvasDims.w;
    canvas.height = canvasDims.h;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let raf = 0;
    const freq = new Uint8Array(analyser?.frequencyBinCount ?? 1024);
    const time = new Uint8Array(analyser?.frequencyBinCount ?? 1024);
    resetRenderTime();

    const loop = () => {
      if (analyser) {
        analyser.getByteFrequencyData(freq);
        analyser.getByteTimeDomainData(time);
      } else {
        freq.fill(0);
        time.fill(128);
      }

      // Background slide management
      const t = performance.now() / 1000;
      const media = background.media;
      const cur = media[bgIndexRef.current % media.length];
      const onScreen = cur?.durationOnScreen ?? 4;
      const sinceChange = t - bgChangedAtRef.current;
      let bgT = 0;
      if (media.length > 1) {
        const fadeStart = onScreen;
        const fadeEnd = onScreen + background.transitionDurationSec;
        if (sinceChange >= fadeStart && sinceChange < fadeEnd) {
          bgT = (sinceChange - fadeStart) / Math.max(0.0001, background.transitionDurationSec);
        }
        if (sinceChange >= fadeEnd) {
          bgIndexRef.current += 1;
          bgChangedAtRef.current = t;
          bgT = 0;
        }
      }

      renderFrame(ctx, canvas.width, canvas.height, {
        freq,
        time,
        audioTime: currentTimeRef.current,
        audioPlaying: isPlayingRef.current,
        background,
        bgIndex: bgIndexRef.current,
        bgT,
        visualizer,
        visualizerEnabled,
        images,
        imageEls: imageElsRef.current,
        bgEls: bgElsRef.current,
        effects,
        texts,
        lyrics,
        layerOrder,
      });
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [
    canvasDims,
    analyser,
    background,
    visualizer,
    visualizerEnabled,
    images,
    effects,
    texts,
    lyrics,
    layerOrder,
  ]);

  // Keep current values for renderer outside effect deps to avoid recreating loop
  const currentTimeRef = useRef(0);
  const isPlayingRef = useRef(false);
  useEffect(() => {
    currentTimeRef.current = currentTime;
  }, [currentTime]);
  useEffect(() => {
    isPlayingRef.current = isPlaying;
  }, [isPlaying]);

  // Drag handling - translate page coords to canvas coords
  const toCanvas = (clientX: number, clientY: number) => {
    const rect = overlayRef.current!.getBoundingClientRect();
    const nx = (clientX - rect.left) / rect.width;
    const ny = (clientY - rect.top) / rect.height;
    return { nx, ny, cx: nx * canvasDims.w, cy: ny * canvasDims.h };
  };

  const onMouseMove = (e: MouseEvent) => {
    if (!drag) return;
    const { nx, ny, cx, cy } = toCanvas(e.clientX, e.clientY);
    const dx = nx - drag.startMouseX;
    const dy = ny - drag.startMouseY;
    const cdx = cx - drag.startMouseX * canvasDims.w;
    const cdy = cy - drag.startMouseY * canvasDims.h;
    if (drag.type === "image") {
      updateImage(drag.id, { x: drag.startX + cdx, y: drag.startY + cdy });
    } else if (drag.type === "text") {
      updateText(drag.id, { x: drag.startX + dx, y: drag.startY + dy });
    } else if (drag.type === "lyrics") {
      setLyrics({ x: drag.startX + dx, y: drag.startY + dy });
    } else if (drag.type === "visualizer") {
      setVisualizer({ x: drag.startX + dx, y: drag.startY + dy });
    }
  };
  const onMouseUp = () => setDrag(null);

  useEffect(() => {
    if (!drag) return;
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseup", onMouseUp);
    return () => {
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseup", onMouseUp);
    };
  }, [drag]);

  const startDrag = (
    e: React.MouseEvent,
    handle: Omit<DragHandle, "startMouseX" | "startMouseY">
  ) => {
    e.stopPropagation();
    const { nx, ny } = toCanvas(e.clientX, e.clientY);
    setDrag({
      ...handle,
      startMouseX: nx,
      startMouseY: ny,
    });
  };

  const fmt = (t: number) => {
    if (!isFinite(t)) return "0:00";
    const m = Math.floor(t / 60);
    const s = Math.floor(t % 60);
    return `${m}:${s.toString().padStart(2, "0")}`;
  };

  // Image handles list (use canvas coords scaled to preview)
  const previewScale = useMemo(() => {
    return previewSize.w > 0 ? previewSize.w / canvasDims.w : 1;
  }, [previewSize.w, canvasDims.w]);

  return (
    <div ref={containerRef} className="flex-1 flex flex-col items-center justify-center bg-[#0a0c10] relative">
      <div
        className="relative"
        style={{
          width: previewSize.w,
          height: previewSize.h,
          boxShadow: "0 12px 60px rgba(0,0,0,0.5)",
          borderRadius: 8,
          overflow: "hidden",
          background: "#000",
        }}
      >
        <canvas
          ref={canvasRef}
          style={{ width: "100%", height: "100%", display: "block" }}
        />
        {tracks.length === 0 && (
          <div
            className="absolute inset-0 flex items-center justify-center pointer-events-none"
            style={{ color: "#3a4151" }}
          >
            <div className="text-center">
              <div className="text-lg font-medium">Mulai dengan menambah audio</div>
              <div className="text-xs mt-1">Klik ikon 🎵 di kanan atas → + Add</div>
            </div>
          </div>
        )}
        <div
          ref={overlayRef}
          className="absolute inset-0"
          onClick={() => setSelected(null)}
        >
          {/* visualizer drag area */}
          {visualizerEnabled && (
            <div
              onMouseDown={(e) =>
                startDrag(e, {
                  type: "visualizer",
                  id: "__visualizer",
                  startX: visualizer.x,
                  startY: visualizer.y,
                })
              }
              onClick={(e) => {
                e.stopPropagation();
                setSelected("__visualizer");
              }}
              style={{
                position: "absolute",
                left: `${visualizer.x * 100}%`,
                top: `${visualizer.y * 100}%`,
                width: `${visualizer.width * 100}%`,
                height: `${visualizer.height * 100}%`,
                border:
                  selectedId === "__visualizer"
                    ? "1.5px dashed #7c5cff"
                    : "1.5px dashed rgba(124,92,255,0)",
                cursor: "move",
              }}
            />
          )}
          {/* Image handles */}
          {images.map((img) => (
            <div
              key={img.id}
              onMouseDown={(e) =>
                startDrag(e, {
                  type: "image",
                  id: img.id,
                  startX: img.x,
                  startY: img.y,
                })
              }
              onClick={(e) => {
                e.stopPropagation();
                setSelected(img.id);
              }}
              style={{
                position: "absolute",
                left: img.x * previewScale,
                top: img.y * previewScale,
                width: img.width * previewScale,
                height: img.height * previewScale,
                border:
                  selectedId === img.id
                    ? "1.5px solid #22d3ee"
                    : "1.5px solid transparent",
                cursor: "move",
                pointerEvents: img.locked ? "none" : "auto",
              }}
            >
              {selectedId === img.id && (
                <ResizeHandle
                  onResize={(dxn, dyn) => {
                    const dx = dxn * canvasDims.w;
                    const dy = dyn * canvasDims.h;
                    updateImage(img.id, {
                      width: Math.max(20, img.width + dx),
                      height: Math.max(20, img.height + dy),
                    });
                  }}
                />
              )}
            </div>
          ))}
          {/* Text handles */}
          {texts.map((t) => (
            <div
              key={t.id}
              onMouseDown={(e) =>
                startDrag(e, {
                  type: "text",
                  id: t.id,
                  startX: t.x,
                  startY: t.y,
                })
              }
              onClick={(e) => {
                e.stopPropagation();
                setSelected(t.id);
              }}
              style={{
                position: "absolute",
                left: `${t.x * 100}%`,
                top: `${t.y * 100}%`,
                transform: "translate(-50%, -50%)",
                padding: "8px 16px",
                border:
                  selectedId === t.id
                    ? "1.5px dashed #22d3ee"
                    : "1.5px dashed rgba(34,211,238,0)",
                cursor: "move",
                color: "transparent",
              }}
            >
              {t.text || "Text"}
            </div>
          ))}
          {/* Lyrics handle */}
          <div
            onMouseDown={(e) =>
              startDrag(e, {
                type: "lyrics",
                id: "__lyrics",
                startX: lyrics.x,
                startY: lyrics.y,
              })
            }
            onClick={(e) => {
              e.stopPropagation();
              setSelected("__lyrics");
            }}
            style={{
              position: "absolute",
              left: `${lyrics.x * 100}%`,
              top: `${lyrics.y * 100}%`,
              transform: "translate(-50%, -50%)",
              padding: "10px 20px",
              border:
                selectedId === "__lyrics"
                  ? "1.5px dashed #fbbf24"
                  : "1.5px dashed rgba(251,191,36,0)",
              cursor: "move",
              minWidth: 60,
              minHeight: 24,
            }}
          />
        </div>
      </div>

      {/* Transport */}
      <div className="mt-4 w-full max-w-3xl px-6 flex items-center gap-3 text-xs text-muted">
        <button
          onClick={toggle}
          className="btn btn-primary rounded-full !p-2"
          aria-label={isPlaying ? "Pause" : "Play"}
        >
          {isPlaying ? <Pause size={16} /> : <Play size={16} />}
        </button>
        <span className="tabular-nums w-12 text-right">{fmt(currentTime)}</span>
        <input
          type="range"
          min={0}
          max={duration || 0}
          step={0.01}
          value={currentTime}
          onChange={(e) => seek(parseFloat(e.target.value))}
          className="flex-1"
        />
        <span className="tabular-nums w-12">{fmt(duration)}</span>
      </div>
      <div className="mt-1 text-[11px] text-muted">
        {canvasDims.w} × {canvasDims.h} · {aspectRatio}
      </div>
    </div>
  );
}

function ResizeHandle({
  onResize,
}: {
  onResize: (dx: number, dy: number) => void;
}) {
  const startRef = useRef<{ x: number; y: number } | null>(null);
  useEffect(() => {
    const move = (e: MouseEvent) => {
      if (!startRef.current) return;
      const dx = (e.clientX - startRef.current.x) / window.innerWidth;
      const dy = (e.clientY - startRef.current.y) / window.innerHeight;
      onResize(dx, dy);
      startRef.current = { x: e.clientX, y: e.clientY };
    };
    const up = () => (startRef.current = null);
    window.addEventListener("mousemove", move);
    window.addEventListener("mouseup", up);
    return () => {
      window.removeEventListener("mousemove", move);
      window.removeEventListener("mouseup", up);
    };
  }, [onResize]);
  return (
    <div
      onMouseDown={(e) => {
        e.stopPropagation();
        startRef.current = { x: e.clientX, y: e.clientY };
      }}
      style={{
        position: "absolute",
        right: -6,
        bottom: -6,
        width: 12,
        height: 12,
        background: "#22d3ee",
        borderRadius: 2,
        cursor: "nwse-resize",
        border: "1px solid white",
      }}
    />
  );
}
