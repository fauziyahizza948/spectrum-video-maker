export interface ExportOptions {
  canvas: HTMLCanvasElement;
  audioStream: MediaStream | null;
  fps: number;
  bitsPerSecond: number;
  mimeType: string;
  filename: string;
  durationMs: number;
  onProgress?: (ratio: number) => void;
  onStart?: () => void;
}

export interface ExportController {
  promise: Promise<Blob>;
  cancel: () => void;
}

export function pickSupportedMimeType(preferred: "webm" | "mp4"): string {
  const candidates =
    preferred === "mp4"
      ? [
          "video/mp4;codecs=avc1.42E01E",
          "video/mp4",
          "video/webm;codecs=vp9,opus",
          "video/webm;codecs=vp8,opus",
          "video/webm",
        ]
      : [
          "video/webm;codecs=vp9,opus",
          "video/webm;codecs=vp8,opus",
          "video/webm",
          "video/mp4",
        ];
  for (const m of candidates) {
    if (MediaRecorder.isTypeSupported(m)) return m;
  }
  return "";
}

export function recordCanvas(opts: ExportOptions): ExportController {
  const { canvas, audioStream, fps, bitsPerSecond, mimeType, durationMs, onProgress } =
    opts;
  const stream = canvas.captureStream(fps);
  if (audioStream) {
    audioStream.getAudioTracks().forEach((tr) => stream.addTrack(tr));
  }
  const recorder = new MediaRecorder(stream, {
    mimeType,
    videoBitsPerSecond: bitsPerSecond,
  });
  const chunks: BlobPart[] = [];
  recorder.ondataavailable = (e) => {
    if (e.data && e.data.size > 0) chunks.push(e.data);
  };

  let cancelled = false;
  let timer: number | null = null;
  const start = performance.now();

  const promise = new Promise<Blob>((resolve, reject) => {
    recorder.onstop = () => {
      if (cancelled) return reject(new Error("cancelled"));
      const blob = new Blob(chunks, { type: mimeType.split(";")[0] });
      resolve(blob);
    };
    recorder.onerror = (e: any) => reject(e.error || new Error("MediaRecorder error"));
    try {
      recorder.start(250);
      opts.onStart?.();
    } catch (err) {
      reject(err);
      return;
    }
    timer = window.setInterval(() => {
      const elapsed = performance.now() - start;
      onProgress?.(Math.min(1, elapsed / durationMs));
      if (elapsed >= durationMs) {
        if (timer) window.clearInterval(timer);
        if (recorder.state !== "inactive") recorder.stop();
      }
    }, 100);
  });

  return {
    promise,
    cancel: () => {
      cancelled = true;
      if (timer) window.clearInterval(timer);
      if (recorder.state !== "inactive") recorder.stop();
    },
  };
}

export function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
