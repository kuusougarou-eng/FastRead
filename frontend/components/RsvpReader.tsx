"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { RSVPDocument } from "../lib/mock-rsvp";

const speedOptions = [1, 1.5, 2, 2.5, 3, 4, 5];
const slowFlags = new Set(["number", "deadline", "risk", "condition", "negation", "important"]);

export function RsvpReader({ document }: { document: RSVPDocument }) {
  const [index, setIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState(2);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const segment = document.segments[index] ?? document.segments[0];
  const progress = document.segments.length <= 1 ? 100 : (index / (document.segments.length - 1)) * 100;
  const remainingMs = useMemo(
    () => document.segments.slice(index).reduce((sum, item) => sum + item.ms / speed, 0),
    [document.segments, index, speed]
  );

  useEffect(() => {
    if (!isPlaying || !segment) return;
    timerRef.current = setTimeout(() => {
      setIndex((current) => {
        if (current >= document.segments.length - 1) {
          setIsPlaying(false);
          return current;
        }
        return current + 1;
      });
    }, segment.ms / speed);

    return () => {
      if (timerRef.current) clearTimeout(timerRef.current);
    };
  }, [document.segments.length, isPlaying, segment, speed]);

  const move = (delta: number) => {
    setIndex((current) => Math.min(Math.max(current + delta, 0), document.segments.length - 1));
  };

  const hasSlowFlag = segment.flags.some((flag) => slowFlags.has(flag));
  const recognitionPoint = getRecognitionPoint(segment.text);
  const before = segment.text.slice(0, recognitionPoint);
  const pivot = segment.text.slice(recognitionPoint, recognitionPoint + 1);
  const after = segment.text.slice(recognitionPoint + 1);
  const wordSizeClass =
    segment.text.length > 18 ? "text-3xl md:text-5xl" : segment.text.length > 12 ? "text-4xl md:text-6xl" : "text-5xl md:text-7xl";

  return (
    <section className="rounded-lg border border-rs-line bg-rs-surface p-6 shadow-2xl shadow-black/30">
      <div className="mb-6 flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">RSVP Reader</p>
          <h2 className="mt-2 text-2xl font-semibold">{document.title}</h2>
          <p className="mt-1 text-sm text-rs-muted">
            {document.source_type.toUpperCase()} · 約{Math.ceil(document.estimated_seconds)}秒 · {document.segments.length}セグメント
          </p>
        </div>
        <div className="rounded-full border border-rs-line bg-rs-shell px-4 py-2 text-sm text-rs-muted">
          残り {Math.ceil(remainingMs / 1000)} 秒
        </div>
      </div>

      <div className="relative grid min-h-[340px] place-items-center overflow-hidden rounded-lg border border-rs-pageLine bg-rs-page p-8">
        <div className="absolute inset-y-8 left-1/2 w-px bg-rs-amber/35" />
        <div className="absolute inset-x-8 top-1/2 h-px bg-rs-pageLine/50" />
        <div className="text-center">
          <div className="mb-5 flex justify-center gap-2">
            {segment.flags.map((flag) => (
              <span key={flag} className="rounded-full border border-rs-amber/30 bg-rs-amber/10 px-3 py-1 text-xs text-rs-amberSoft">
                {flag}
              </span>
            ))}
          </div>
          <p className={`font-mono font-bold text-rs-ink ${wordSizeClass}`}>
            <span>{before}</span>
            <span className="text-rs-danger">{pivot}</span>
            <span>{after}</span>
          </p>
          {hasSlowFlag && <p className="mt-6 text-sm text-rs-dangerSoft">重要・注意フラグにより自動スロー</p>}
        </div>
      </div>

      <div className="mt-6 h-2 overflow-hidden rounded-full bg-rs-raised">
        <div className="h-full bg-rs-amber transition-all" style={{ width: `${progress}%` }} />
      </div>

      <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
        <button className="rounded-full bg-rs-raised px-4 py-2 text-rs-text hover:bg-rs-line" onClick={() => move(-5)}>
          -5
        </button>
        <button className="rounded-full bg-rs-raised px-4 py-2 text-rs-text hover:bg-rs-line" onClick={() => move(-1)}>
          戻る
        </button>
        <button
          className="rounded-full bg-rs-amber px-6 py-3 font-semibold text-rs-ink hover:bg-rs-text"
          onClick={() => setIsPlaying((value) => !value)}
        >
          {isPlaying ? "一時停止" : "再生"}
        </button>
        <button className="rounded-full bg-rs-raised px-4 py-2 text-rs-text hover:bg-rs-line" onClick={() => move(1)}>
          進む
        </button>
        <button className="rounded-full bg-rs-raised px-4 py-2 text-rs-text hover:bg-rs-line" onClick={() => move(5)}>
          +5
        </button>
        <select
          aria-label="速度"
          className="rounded-full border border-rs-line bg-rs-shell px-4 py-2 text-rs-text"
          value={speed}
          onChange={(event) => setSpeed(Number(event.target.value))}
        >
          {speedOptions.map((option) => (
            <option key={option} value={option}>
              {option}x
            </option>
          ))}
        </select>
      </div>
    </section>
  );
}

function getRecognitionPoint(text: string): number {
  const length = text.length;
  if (length <= 1) return 0;
  if (length <= 5) return 1;
  if (length <= 9) return 2;
  return Math.floor(length * 0.35);
}
