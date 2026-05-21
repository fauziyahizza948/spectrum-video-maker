import type { ReactNode } from "react";

export function Slider({
  label,
  value,
  min,
  max,
  step,
  onChange,
  suffix,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  onChange: (v: number) => void;
  suffix?: string;
}) {
  return (
    <div>
      <div className="flex justify-between items-center mb-1">
        <span className="label !mb-0">{label}</span>
        <span className="text-[11px] text-muted tabular-nums">
          {Number(value.toFixed(2))}
          {suffix ?? ""}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step ?? 0.01}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
      />
    </div>
  );
}

export function ColorField({
  label,
  value,
  onChange,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="flex items-center gap-2">
      <input
        type="color"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
      <span className="label !mb-0 flex-1">{label}</span>
      <span className="text-[11px] text-muted tabular-nums">{value}</span>
    </div>
  );
}

export function Field({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <div>
      <span className="label">{label}</span>
      {children}
    </div>
  );
}

export function Toggle({
  label,
  value,
  onChange,
}: {
  label: string;
  value: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <label className="flex items-center justify-between gap-2 cursor-pointer select-none">
      <span className="label !mb-0">{label}</span>
      <button
        onClick={() => onChange(!value)}
        type="button"
        className="relative"
        style={{
          width: 36,
          height: 20,
          background: value ? "#7c5cff" : "#2a2f3a",
          borderRadius: 999,
          transition: "background 0.15s",
        }}
      >
        <span
          style={{
            position: "absolute",
            top: 2,
            left: value ? 18 : 2,
            width: 16,
            height: 16,
            background: "white",
            borderRadius: 999,
            transition: "left 0.15s",
          }}
        />
      </button>
    </label>
  );
}

export function FontPicker({
  label,
  family,
  size,
  weight,
  italic,
  onFamily,
  onSize,
  onWeight,
  onItalic,
  fonts,
}: {
  label?: string;
  family: string;
  size: number;
  weight: number;
  italic: boolean;
  onFamily: (v: string) => void;
  onSize: (v: number) => void;
  onWeight: (v: number) => void;
  onItalic: (v: boolean) => void;
  fonts: string[];
}) {
  return (
    <div className="space-y-2">
      {label && <span className="label">{label}</span>}
      <Field label="Font Family">
        <select
          value={family}
          onChange={(e) => onFamily(e.target.value)}
          className="w-full"
          style={{ fontFamily: family }}
        >
          {fonts.map((f) => (
            <option key={f} value={f} style={{ fontFamily: f }}>
              {f}
            </option>
          ))}
        </select>
      </Field>
      <div className="grid grid-cols-2 gap-2">
        <Field label="Ukuran (px)">
          <input
            type="number"
            min={6}
            max={400}
            value={size}
            onChange={(e) => onSize(parseInt(e.target.value) || 0)}
            className="w-full"
          />
        </Field>
        <Field label="Weight">
          <select
            value={weight}
            onChange={(e) => onWeight(parseInt(e.target.value))}
            className="w-full"
          >
            <option value={300}>Light</option>
            <option value={400}>Regular</option>
            <option value={500}>Medium</option>
            <option value={600}>Semibold</option>
            <option value={700}>Bold</option>
            <option value={800}>Extrabold</option>
          </select>
        </Field>
      </div>
      <Toggle label="Italic" value={italic} onChange={onItalic} />
    </div>
  );
}
