import { Plus, Trash2 } from "lucide-react";
import { useProjectStore } from "../../store/useProjectStore";
import { Slider, ColorField, Field, Toggle, FontPicker } from "../ui";
import { FONT_LIST } from "../../data/fonts";

export function TextMenu() {
  const texts = useProjectStore((s) => s.texts);
  const addText = useProjectStore((s) => s.addText);
  const updateText = useProjectStore((s) => s.updateText);
  const removeText = useProjectStore((s) => s.removeText);

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="section-title !mb-0">Text Layer</div>
        <button
          className="btn btn-primary"
          onClick={() =>
            addText({
              id: crypto.randomUUID(),
              text: "Teks Baru",
              x: 0.5,
              y: 0.4,
              fontFamily: "Poppins",
              fontSize: 60,
              fontWeight: 700,
              italic: false,
              color: "#ffffff",
              strokeColor: "#000000",
              strokeWidth: 0,
              align: "center",
              shadow: true,
              shadowColor: "rgba(0,0,0,0.6)",
              shadowBlur: 6,
              opacity: 1,
              visible: true,
            })
          }
        >
          <Plus size={14} /> Add Text
        </button>
      </div>
      {texts.length === 0 && (
        <div className="card text-center text-xs text-muted py-6">
          Belum ada text. Klik <b>+ Add Text</b>.
        </div>
      )}
      <div className="space-y-2">
        {texts.map((t) => (
          <details key={t.id} className="card !p-2" open>
            <summary className="flex items-center gap-2 cursor-pointer">
              <div className="flex-1 truncate text-xs font-medium">
                {t.text || "Text"}
              </div>
              <button
                onClick={(e) => {
                  e.preventDefault();
                  removeText(t.id);
                }}
                className="btn btn-danger !p-1.5"
              >
                <Trash2 size={12} />
              </button>
            </summary>
            <div className="space-y-2 mt-2">
              <Field label="Isi Teks">
                <textarea
                  rows={2}
                  value={t.text}
                  onChange={(e) => updateText(t.id, { text: e.target.value })}
                  className="w-full"
                />
              </Field>
              <FontPicker
                family={t.fontFamily}
                size={t.fontSize}
                weight={t.fontWeight}
                italic={t.italic}
                onFamily={(v) => updateText(t.id, { fontFamily: v })}
                onSize={(v) => updateText(t.id, { fontSize: v })}
                onWeight={(v) => updateText(t.id, { fontWeight: v })}
                onItalic={(v) => updateText(t.id, { italic: v })}
                fonts={FONT_LIST}
              />
              <Field label="Align">
                <div className="grid grid-cols-3 gap-1">
                  {(["left", "center", "right"] as const).map((a) => (
                    <button
                      key={a}
                      onClick={() => updateText(t.id, { align: a })}
                      className={`btn !justify-center ${
                        t.align === a ? "!border-accent !bg-panel-3" : ""
                      }`}
                    >
                      {a}
                    </button>
                  ))}
                </div>
              </Field>
              <ColorField
                label="Warna"
                value={t.color}
                onChange={(v) => updateText(t.id, { color: v })}
              />
              <Slider
                label="Stroke Width"
                value={t.strokeWidth}
                min={0}
                max={12}
                step={0.5}
                onChange={(v) => updateText(t.id, { strokeWidth: v })}
              />
              {t.strokeWidth > 0 && (
                <ColorField
                  label="Stroke Color"
                  value={t.strokeColor}
                  onChange={(v) => updateText(t.id, { strokeColor: v })}
                />
              )}
              <Toggle
                label="Shadow"
                value={t.shadow}
                onChange={(v) => updateText(t.id, { shadow: v })}
              />
              {t.shadow && (
                <Slider
                  label="Shadow Blur"
                  value={t.shadowBlur}
                  min={0}
                  max={40}
                  step={1}
                  onChange={(v) => updateText(t.id, { shadowBlur: v })}
                />
              )}
              <Slider
                label="Opacity"
                value={t.opacity}
                min={0}
                max={1}
                step={0.01}
                onChange={(v) => updateText(t.id, { opacity: v })}
              />
            </div>
          </details>
        ))}
      </div>
    </div>
  );
}
