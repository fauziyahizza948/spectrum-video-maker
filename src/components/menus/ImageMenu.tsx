import { useRef } from "react";
import { Plus, Trash2, ImageIcon } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { Slider, ColorField, Field, Toggle } from "../ui";
import type { ImageLayer } from "../../types";

export function ImageMenu() {
  const images = useProjectStore((s) => s.images);
  const addImage = useProjectStore((s) => s.addImage);
  const updateImage = useProjectStore((s) => s.updateImage);
  const removeImage = useProjectStore((s) => s.removeImage);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleFiles = async (files: FileList | null) => {
    if (!files) return;
    for (const f of Array.from(files)) {
      const url = URL.createObjectURL(f);
      const im = new Image();
      await new Promise<void>((res) => {
        im.onload = () => res();
        im.onerror = () => res();
        im.src = url;
      });
      const max = 480;
      const ratio = (im.naturalWidth || 1) / (im.naturalHeight || 1);
      const w = im.naturalWidth > im.naturalHeight ? max : max * ratio;
      const h = im.naturalWidth > im.naturalHeight ? max / ratio : max;
      addImage({
        id: crypto.randomUUID(),
        name: f.name,
        src: url,
        x: 200,
        y: 200,
        width: w,
        height: h,
        opacity: 1,
        rotation: 0,
        shapeMode: "rect",
        cornerRadius: 16,
        rotationDirection: "none",
        rotationSpeed: 0.1,
        beatZoom: false,
        beatZoomAmount: 0.4,
        beatSensitivity: 1,
        borderWidth: 0,
        borderColor: "#ffffff",
        visible: true,
        locked: false,
      });
    }
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="section-title !mb-0">Image / Logo</div>
        <button className="btn btn-primary" onClick={() => inputRef.current?.click()}>
          <Plus size={14} /> Add
        </button>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        multiple
        hidden
        onChange={(e) => handleFiles(e.target.files)}
      />
      {images.length === 0 && (
        <div className="card text-center text-xs text-muted py-6">
          <ImageIcon size={20} className="mx-auto mb-2 opacity-50" />
          Tambah gambar/logo. Setiap gambar punya settingan sendiri.
        </div>
      )}

      <div className="space-y-2">
        {images.map((img) => (
          <ImageSettings
            key={img.id}
            img={img}
            update={(p) => updateImage(img.id, p)}
            remove={() => removeImage(img.id)}
          />
        ))}
      </div>
    </div>
  );
}

function ImageSettings({
  img,
  update,
  remove,
}: {
  img: ImageLayer;
  update: (p: Partial<ImageLayer>) => void;
  remove: () => void;
}) {
  return (
    <details className="card !p-2" open>
      <summary className="flex items-center gap-2 cursor-pointer">
        <img
          src={img.src}
          alt=""
          style={{ width: 28, height: 28, objectFit: "cover", borderRadius: 4 }}
        />
        <div className="flex-1 truncate text-xs font-medium">{img.name}</div>
        <button
          onClick={(e) => {
            e.preventDefault();
            remove();
          }}
          className="btn btn-danger !p-1.5"
        >
          <Trash2 size={12} />
        </button>
      </summary>
      <div className="space-y-2.5 mt-3">
        <Field label="Shape Mode">
          <div className="grid grid-cols-3 gap-1">
            {(["rect", "rounded", "circle"] as const).map((m) => (
              <button
                key={m}
                onClick={() => update({ shapeMode: m })}
                className={`btn !justify-center ${
                  img.shapeMode === m ? "!border-accent !bg-panel-3" : ""
                }`}
              >
                {m === "rect" ? "Square" : m === "rounded" ? "Round" : "Circle"}
              </button>
            ))}
          </div>
        </Field>
        {img.shapeMode === "rounded" && (
          <Slider
            label="Corner Radius"
            value={img.cornerRadius}
            min={0}
            max={120}
            step={1}
            onChange={(v) => update({ cornerRadius: v })}
            suffix="px"
          />
        )}
        <Slider
          label="Opacity / Transparan"
          value={img.opacity}
          min={0}
          max={1}
          step={0.01}
          onChange={(v) => update({ opacity: v })}
        />

        <Field label="Image Mode (Rotasi)">
          <div className="grid grid-cols-3 gap-1">
            {(["none", "left", "right"] as const).map((d) => (
              <button
                key={d}
                onClick={() => update({ rotationDirection: d })}
                className={`btn !justify-center ${
                  img.rotationDirection === d ? "!border-accent !bg-panel-3" : ""
                }`}
              >
                {d === "none" ? "Diam" : d === "left" ? "Kiri" : "Kanan"}
              </button>
            ))}
          </div>
        </Field>
        {img.rotationDirection !== "none" && (
          <Slider
            label="Kecepatan Putar"
            value={img.rotationSpeed}
            min={0}
            max={1}
            step={0.01}
            onChange={(v) => update({ rotationSpeed: v })}
          />
        )}

        <Toggle
          label="Beat Zoom"
          value={img.beatZoom}
          onChange={(v) => update({ beatZoom: v })}
        />
        {img.beatZoom && (
          <>
            <Slider
              label="Beat Strength"
              value={img.beatZoomAmount}
              min={0}
              max={1.5}
              step={0.01}
              onChange={(v) => update({ beatZoomAmount: v })}
            />
            <Slider
              label="Beat Sensitivity"
              value={img.beatSensitivity}
              min={0.2}
              max={2}
              step={0.01}
              onChange={(v) => update({ beatSensitivity: v })}
            />
          </>
        )}

        <Slider
          label="Outline / Border Width"
          value={img.borderWidth}
          min={0}
          max={30}
          step={1}
          onChange={(v) => update({ borderWidth: v })}
          suffix="px"
        />
        {img.borderWidth > 0 && (
          <ColorField
            label="Border Color"
            value={img.borderColor}
            onChange={(v) => update({ borderColor: v })}
          />
        )}

        <div className="grid grid-cols-2 gap-2">
          <Field label="Width">
            <input
              type="number"
              value={Math.round(img.width)}
              onChange={(e) =>
                update({ width: Math.max(10, parseInt(e.target.value) || 10) })
              }
              className="w-full"
            />
          </Field>
          <Field label="Height">
            <input
              type="number"
              value={Math.round(img.height)}
              onChange={(e) =>
                update({ height: Math.max(10, parseInt(e.target.value) || 10) })
              }
              className="w-full"
            />
          </Field>
        </div>
      </div>
    </details>
  );
}
