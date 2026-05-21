import type { LyricLine } from "../types";

export interface GenerateLyricsRequest {
  apiKey: string;
  model: string;
  prompt: string;
  durationSec: number;
}

export interface GroqLyricResponse {
  lines: LyricLine[];
  raw: string;
}

const SYSTEM_PROMPT = `Kamu adalah asisten penulis lirik lagu profesional.

Tugas: berdasarkan deskripsi/tema yang diberikan user dan durasi lagu (dalam detik), buatlah lirik lagu yang puitis, presisi, dan musikal.

ATURAN OUTPUT (WAJIB):
1. Output HARUS berupa JSON murni (tanpa code fence, tanpa markdown, tanpa penjelasan).
2. Struktur JSON: { "lines": [ { "start": number_detik, "end": number_detik, "text": "satu baris lirik" }, ... ] }
3. Setiap baris lirik harus singkat (4-12 kata) — cocok untuk satu baris di layar video.
4. start dan end dalam detik (number, boleh desimal). Pastikan end > start dan tidak overlap dengan baris berikut.
5. Total durasi tidak boleh melebihi durationSec yang diberikan. Sisakan jeda alami antar baris (0.2-0.6 detik).
6. Bagi durasi merata sebagai baseline, dengan variasi natural antar baris.
7. Bahasa lirik IKUTI bahasa prompt user. Default Bahasa Indonesia jika tidak jelas.
8. Buat lirik yang punya alur cerita / emosi yang kohesif dari awal hingga akhir.

Contoh output (durasi 12 detik):
{"lines":[{"start":0.5,"end":2.5,"text":"Di bawah bintang malam"},{"start":2.8,"end":5.0,"text":"Ku ingat senyummu"},{"start":5.3,"end":7.5,"text":"Hangat memeluk hatiku"},{"start":7.8,"end":11.5,"text":"Selamanya kau di sini"}]}`;

export async function generateLyrics(
  req: GenerateLyricsRequest
): Promise<GroqLyricResponse> {
  const userPrompt = `Tema/Deskripsi: ${req.prompt}\n\nDurasi lagu: ${req.durationSec.toFixed(
    1
  )} detik.\n\nBuat lirik sebagai JSON sesuai format.`;

  const res = await fetch(
    "https://api.groq.com/openai/v1/chat/completions",
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${req.apiKey}`,
      },
      body: JSON.stringify({
        model: req.model,
        temperature: 0.85,
        response_format: { type: "json_object" },
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: userPrompt },
        ],
      }),
    }
  );
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(`Groq API error ${res.status}: ${txt}`);
  }
  const data = await res.json();
  const raw = data.choices?.[0]?.message?.content ?? "{}";
  let parsed: { lines?: LyricLine[] } = {};
  try {
    parsed = JSON.parse(raw);
  } catch {
    // try to extract JSON
    const m = raw.match(/\{[\s\S]*\}/);
    if (m) parsed = JSON.parse(m[0]);
  }
  const lines: LyricLine[] = (parsed.lines ?? []).map((l) => ({
    start: Number(l.start) || 0,
    end: Number(l.end) || 0,
    text: String(l.text ?? "").trim(),
  }));
  return { lines, raw };
}

export const GROQ_MODELS = [
  {
    id: "llama-3.3-70b-versatile",
    label: "LLaMA 3.3 70B Versatile (Direkomendasikan)",
  },
  { id: "llama-3.1-70b-versatile", label: "LLaMA 3.1 70B Versatile" },
  { id: "llama-3.1-8b-instant", label: "LLaMA 3.1 8B Instant (Cepat)" },
  { id: "mixtral-8x7b-32768", label: "Mixtral 8x7B" },
  { id: "gemma2-9b-it", label: "Gemma 2 9B" },
];
