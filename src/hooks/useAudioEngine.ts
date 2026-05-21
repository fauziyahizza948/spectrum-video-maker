import { useEffect, useRef, useState } from "react";
import { useProjectStore } from "../store/useProjectStore";

export interface AudioEngine {
  audio: HTMLAudioElement | null;
  audioCtx: AudioContext | null;
  analyser: AnalyserNode | null;
  destination: MediaStreamAudioDestinationNode | null;
  isPlaying: boolean;
  currentTime: number;
  duration: number;
  play: () => void;
  pause: () => void;
  toggle: () => void;
  seek: (t: number) => void;
}

export function useAudioEngine(): AudioEngine {
  const tracks = useProjectStore((s) => s.tracks);
  const activeTrackId = useProjectStore((s) => s.activeTrackId);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const ctxRef = useRef<AudioContext | null>(null);
  const sourceRef = useRef<MediaElementAudioSourceNode | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const destRef = useRef<MediaStreamAudioDestinationNode | null>(null);

  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  const activeTrack = tracks.find((t) => t.id === activeTrackId);

  useEffect(() => {
    if (!audioRef.current) {
      const a = new Audio();
      a.crossOrigin = "anonymous";
      a.preload = "auto";
      audioRef.current = a;

      const update = () => setCurrentTime(a.currentTime);
      const onPlay = () => setIsPlaying(true);
      const onPause = () => setIsPlaying(false);
      const onLoaded = () => setDuration(a.duration || 0);

      a.addEventListener("timeupdate", update);
      a.addEventListener("play", onPlay);
      a.addEventListener("pause", onPause);
      a.addEventListener("ended", onPause);
      a.addEventListener("loadedmetadata", onLoaded);
    }
    return () => {
      // no-op; keep audio alive for the session
    };
  }, []);

  useEffect(() => {
    const a = audioRef.current;
    if (!a) return;
    if (!activeTrack) {
      a.pause();
      a.removeAttribute("src");
      a.load();
      setCurrentTime(0);
      setDuration(0);
      return;
    }
    a.src = activeTrack.url;
    a.load();
  }, [activeTrack?.url]);

  const ensureCtx = () => {
    if (!audioRef.current) return;
    if (!ctxRef.current) {
      const Ctx = window.AudioContext || (window as any).webkitAudioContext;
      const ctx = new Ctx();
      ctxRef.current = ctx;
      const src = ctx.createMediaElementSource(audioRef.current);
      sourceRef.current = src;
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 2048;
      analyser.smoothingTimeConstant = 0.8;
      analyserRef.current = analyser;
      const dest = ctx.createMediaStreamDestination();
      destRef.current = dest;
      src.connect(analyser);
      analyser.connect(ctx.destination);
      analyser.connect(dest);
    }
    if (ctxRef.current.state === "suspended") {
      ctxRef.current.resume();
    }
  };

  const play = () => {
    ensureCtx();
    audioRef.current?.play().catch((err) => {
      console.warn("Play failed:", err);
    });
  };
  const pause = () => audioRef.current?.pause();
  const toggle = () => {
    if (audioRef.current?.paused) play();
    else pause();
  };
  const seek = (t: number) => {
    if (audioRef.current) audioRef.current.currentTime = t;
  };

  return {
    audio: audioRef.current,
    audioCtx: ctxRef.current,
    analyser: analyserRef.current,
    destination: destRef.current,
    isPlaying,
    currentTime,
    duration,
    play,
    pause,
    toggle,
    seek,
  };
}
