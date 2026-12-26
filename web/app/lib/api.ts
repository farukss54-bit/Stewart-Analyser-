import type { components } from "./api-types";

// Tipler api-types.ts'ten gelir (API şemasından üretilir); elle yazılmaz
export type Meta = components["schemas"]["MetaResponse"];
export type DerivedRequest = components["schemas"]["DerivedRequest"];
export type DerivedResponse = components["schemas"]["DerivedResponse"];
export type AnalyzeRequest = components["schemas"]["AnalyzeRequest"];
export type AnalyzeResponse = components["schemas"]["AnalyzeResponse"];
export type Vaka = components["schemas"]["Case"];
export type Referans = components["schemas"]["Reference"];
export type TopluYanit = components["schemas"]["BatchResponse"];
export type TopluSatir = components["schemas"]["BatchRow"];

// API yanıt vermezse istek sonsuza kadar beklemesin
const ZAMAN_ASIMI_MS = 8000;
// Toplu analiz binlerce satır içerebilir
const TOPLU_ZAMAN_ASIMI_MS = 60000;
// Vekil ile API arasındaki bağlantı arada bir kopup 500 döndürüyor (ECONNRESET). İstekler yalnız hesap
// yapar, yinelemek zararsızdır; kısa bir beklemeyle bir kez yinelenir.
const YINELEME_BEKLEMESI_MS = 200;

/**
 * İstek sonucu. Hata türleri ayrıdır çünkü kullanıcıya söylenecek şey farklıdır:
 * - ag: API'ye ulaşılamadı
 * - reddedildi: API isteği geçersiz buldu (422); arayüz sınır denetimini geçtiyse beklenmez
 * - sunucu: API hata verdi (5xx ya da beklenmeyen yanıt)
 */
export type ApiSonuc<T> =
  | { tur: "tamam"; veri: T }
  | { tur: "ag" }
  | { tur: "reddedildi" }
  | { tur: "sunucu" };

async function istek<T>(
  yol: string,
  init?: RequestInit,
  signal?: AbortSignal,
  oku: (yanit: Response) => Promise<T> = (yanit) => yanit.json() as Promise<T>,
  zamanAsimiMs: number = ZAMAN_ASIMI_MS,
): Promise<ApiSonuc<T>> {
  const zamanAsimi = AbortSignal.timeout(zamanAsimiMs);
  try {
    const secenekler = { ...init, signal: signal ? AbortSignal.any([signal, zamanAsimi]) : zamanAsimi };
    let yanit = await fetch(yol, secenekler);
    if (yanit.status >= 500) {
      await new Promise((bitti) => setTimeout(bitti, YINELEME_BEKLEMESI_MS));
      yanit = await fetch(yol, secenekler);
    }
    if (yanit.status === 422) return { tur: "reddedildi" };
    if (!yanit.ok) return { tur: "sunucu" };
    try {
      return { tur: "tamam", veri: await oku(yanit) };
    } catch (hata) {
      // Yanıt JSON değilse API'ye ulaşılmıştır ama doğru çalışmıyordur
      if (hata instanceof SyntaxError) return { tur: "sunucu" };
      throw hata;
    }
  } catch (hata) {
    // Çağıran vazgeçtiyse (örn. yeni değer yazıldı) bu bir hata değildir; çağıran sonucu yok sayar
    if (signal?.aborted) throw hata;
    return { tur: "ag" };
  }
}

function gonder(govde: unknown): RequestInit {
  return {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(govde),
  };
}

export const api = {
  meta: (signal?: AbortSignal) => istek<Meta>("/api/meta", undefined, signal),
  turetilmis: (govde: DerivedRequest, signal?: AbortSignal) =>
    istek<DerivedResponse>("/api/derived", gonder(govde), signal),
  analiz: (govde: AnalyzeRequest, signal?: AbortSignal) =>
    istek<AnalyzeResponse>("/api/analyze", gonder(govde), signal),
  vakalar: (signal?: AbortSignal) => istek<Vaka[]>("/api/cases", undefined, signal),
  referanslar: (signal?: AbortSignal) => istek<Referans[]>("/api/references", undefined, signal),
  // Tek analizin CSV dosyası; içeriği Streamlit'teki indirmeyle aynıdır
  csv: (govde: AnalyzeRequest, signal?: AbortSignal) =>
    istek<Blob>("/api/analyze/csv", gonder(govde), signal, (yanit) => yanit.blob()),
  // CSV metnindeki her satır ayrı analiz edilir
  toplu: (csv: string, mod: AnalyzeRequest["mode"], signal?: AbortSignal) =>
    istek<TopluYanit>(
      "/api/batch",
      gonder({ csv, mode: mod }),
      signal,
      (yanit) => yanit.json() as Promise<TopluYanit>,
      TOPLU_ZAMAN_ASIMI_MS,
    ),
};
