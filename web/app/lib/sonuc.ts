import type { components } from "./api-types";
import type { Meta } from "./api";
import { sayiYaz } from "./bicim";
import type { OrnekTuru } from "./form";

export type Sonuc = components["schemas"]["StewartOutput"];
type CekirdekMekanizma = components["schemas"]["MechanismContribution"];
type KlinikNot = components["schemas"]["CDSNote"];

/** Renk anlamı: mercan = asit yönü, mavi = baz yönü */
export type Yon = "asit" | "baz";

// ---------------------------------------------------------------------------
// Mekanizma satırları
// ---------------------------------------------------------------------------

export type MekanizmaKimligi = "sid" | "albumin" | "lactate" | "residual";

export interface MekanizmaSatiri {
  kimlik: MekanizmaKimligi;
  ad: string;
  /** mEq/L; negatif = asit yönü, pozitif = baz yönü */
  etki: number;
  yon: Yon;
  metin: string;
  /** Etki anlamlılık eşiğini aşmıyor: varsayılan olarak gizlenir */
  kucuk: boolean;
  /**
   * Yalnızca artık satırında: laktat ya da albümin girilmedi, bu yüzden artık onların payını da
   * içeriyor. Satır soluk çizilir ve "açıklanamayan" diye yorumlanmaması söylenir.
   */
  soluk: boolean;
}

const AD: Record<MekanizmaKimligi, string> = {
  sid: "Güçlü iyon farkı (SID)",
  albumin: "Albümin",
  lactate: "Laktat",
  residual: "Açıklanamayan kalan",
};

// Çekirdeğin mekanizma kimlikleri; "unmeasured" burada "residual" satırıdır
const CEKIRDEK_KIMLIGI: Record<string, MekanizmaKimligi> = {
  sid: "sid",
  albumin: "albumin",
  lactate: "lactate",
  unmeasured: "residual",
};

/**
 * Baz açığına katkı satırları. Etkiler çekirdeğin ham alanlarından alınır (SID, albümin, laktat,
 * artık), mekanizma listesinden değil: liste yalnızca eşiği aşanları (artığı ise yalnızca belirli
 * koşullarda) içerir, oysa satırların toplamı baz fazlasını tutmalıdır.
 * Açıklama metni çekirdeğin mekanizma listesinden gelir.
 */
export function mekanizmaSatirlari(sonuc: Sonuc, esik: number, gelismis = false): MekanizmaSatiri[] {
  const cekirdek = new Map<MekanizmaKimligi, CekirdekMekanizma>();
  for (const m of sonuc.mechanism_analysis?.all_mechanisms ?? []) {
    const kimlik = CEKIRDEK_KIMLIGI[m.identifier];
    if (kimlik) cekirdek.set(kimlik, m);
  }

  const etkiler: [MekanizmaKimligi, number | null | undefined][] = [
    ["sid", sonuc.sid_effect],
    ["albumin", sonuc.albumin_effect],
    ["lactate", sonuc.lactate_effect],
    ["residual", sonuc.residual_effect],
  ];

  const satirlar: MekanizmaSatiri[] = [];
  for (const [kimlik, etki] of etkiler) {
    // Girilmeyen parametrenin etkisi hesaplanmaz (null); satır da gösterilmez
    if (etki === null || etki === undefined) continue;
    const m = cekirdek.get(kimlik);
    const kucuk = Math.abs(etki) <= esik;
    // Girilmeyen laktat/albümin payı çekirdekte artığa katılır; artık "açıklanamayan" olarak okunmamalı
    const girilmeyen = kimlik === "residual" ? girilmeyenler(sonuc) : [];
    const soluk = girilmeyen.length > 0;
    // Girilmeyen değer varken çekirdeğin açıklaması öne eklenmez; satır yalnız neyi içerdiğini söyler
    const metin = soluk
      ? `Girilmeyen ${girilmeyen.join(" ve ")} etkisini de içerir; ayrı yorumlanmamalıdır.`
      : (m?.description ?? varsayilanMetin(kimlik, kucuk, esik, gelismis));
    satirlar.push({
      kimlik,
      ad: AD[kimlik],
      etki,
      yon: etki < 0 ? "asit" : "baz",
      metin,
      kucuk,
      soluk,
    });
  }
  return satirlar;
}

/** Girilmediği için etkisi hesaplanamayan parametreler */
function girilmeyenler(sonuc: Sonuc): string[] {
  const liste: string[] = [];
  if (sonuc.lactate_effect === null || sonuc.lactate_effect === undefined) liste.push("laktat");
  if (sonuc.albumin_effect === null || sonuc.albumin_effect === undefined) liste.push("albümin");
  return liste;
}

function varsayilanMetin(kimlik: MekanizmaKimligi, kucuk: boolean, esik: number, gelismis: boolean): string {
  if (kucuk) return `Etkisi ${esik} mEq/L’nin altında.`;
  if (kimlik === "residual") {
    // Gelişmiş modda ölçülmemiş anyonlar zaten SIG satırında değerlendirilir
    return gelismis
      ? "Diğer mekanizmaların açıklamadığı pay. Ölçülmemiş anyonlar için SIG satırına bakın."
      : "Diğer mekanizmaların açıklamadığı pay.";
  }
  return "Bu mekanizmanın baz açığına katkısı.";
}

/** Mekanizmaların toplam etkisi = baz fazlası (çekirdeğin toplamı; yoksa kullanılan BE) */
export function toplamEtki(sonuc: Sonuc): number {
  return sonuc.mechanism_analysis?.total_metabolic_effect ?? sonuc.be_used;
}

export interface KatkiSatiri {
  kimlik: MekanizmaKimligi;
  ad: string;
  /** Etkinin büyüklüğü (mEq/L); yönü satırın grubu söyler, eksi işareti yazılmaz */
  buyukluk: number;
  yon: Yon;
  metin: string | null;
  soluk: boolean;
}

export interface Katkilar {
  baslik: string;
  gruplar: { baslik: string | null; satirlar: KatkiSatiri[] }[];
  toplam: string;
  /** Çubukların ortak ölçeği */
  enBuyuk: number;
}

/** Başlık değerlerin kontrolünü istiyorsa (Na/Cl takası, uyuşmayan BE, bağdaşmayan pH–pCO₂) etkiler yorumlanmaz */
function degerlerSupheli(sonuc: Sonuc): boolean {
  // Negatif anyon açığında da Na ve Cl doğrulanmadan klor etkisi yorumlanmaz (core ile aynı kural)
  return kontrolIsteniyor(sonuc) || (sonuc.anion_gap_corrected ?? sonuc.anion_gap ?? 0) < 0;
}

export function kontrolIsteniyor(sonuc: Sonuc): boolean {
  return sonuc.headline?.dominant_mechanism?.endsWith("kontrol edin.") ?? false;
}

/** Başlık "BE sınırda yüksek (…)" gibi tanı koymuyorsa katkı başlığı da asidoz/alkaloz demez */
function sinirdaBaslik(sonuc: Sonuc): boolean {
  return /^(BE|pCO₂) .*sınırda (yüksek|düşük)/.test(sonuc.headline?.dominant_mechanism ?? "");
}

/** Yön (asidoz/alkaloz) adının konmadığı venöz durumlar; venous_not_assessed bunlardan değildir */
const YON_SOYLENMEYEN_VENOZ = ["venous_acidemia", "venous_alkalemia", "venous_ambiguous"];

/** Primer solunumsal bozuklukta ya da yönü belirsiz venöz durumda katkı yönü söylenmez */
function yonSoylenmez(kod: Sonuc["compensation_code"]): boolean {
  return typeof kod === "string" && (kod.startsWith("primary_resp") || YON_SOYLENMEYEN_VENOZ.includes(kod));
}

/**
 * Katkı grafiği: bozukluğa katkıda bulunan ve onu hafif gösteren etkiler ayrı gruplarda (Faruk'un onayladığı
 * düzen, 2026-12-26). BE normalse, değerler şüpheliyse ya da tablo primer solunumsal/venöz belirsizse
 * asidoz/alkaloz denmez, yalnız yön söylenir.
 * beAraligi verilirse (venözde API'den gelen BE aralığı) toplam bu aralıktayken normal sayılır;
 * verilmezse bugünkü ±esik kuralı geçerlidir. Mekanizma satırlarının esik ölçütü değişmez.
 */
export function katkilar(
  sonuc: Sonuc,
  esik: number,
  gelismis = false,
  beAraligi?: { low: number; high: number },
): Katkilar {
  const toplam = toplamEtki(sonuc);
  const supheli = degerlerSupheli(sonuc);
  const beNormal = beAraligi ? toplam >= beAraligi.low && toplam <= beAraligi.high : Math.abs(toplam) <= esik;
  const bozukluk = supheli || beNormal || sinirdaBaslik(sonuc) || yonSoylenmez(sonuc.compensation_code) ? null : toplam < 0 ? "asit" : "baz";

  const satirlar = mekanizmaSatirlari(sonuc, esik, gelismis)
    .filter((s) => Math.abs(s.etki) >= 0.05)
    .map((s): KatkiSatiri => {
      const olculmemis = s.kimlik === "residual" && bozukluk === "asit" && s.yon === "asit" && !s.kucuk && !s.soluk;
      return {
        kimlik: s.kimlik,
        ad: katkiAdi(s, olculmemis),
        buyukluk: Math.abs(s.etki),
        yon: s.yon,
        metin: s.kimlik !== "residual" || olculmemis || supheli || (s.kucuk && !s.soluk) ? null : s.metin,
        soluk: s.soluk,
      };
    })
    .sort((a, b) => b.buyukluk - a.buyukluk);

  const asit = satirlar.filter((s) => s.yon === "asit");
  const baz = satirlar.filter((s) => s.yon === "baz");
  const enBuyuk = Math.max(0, ...satirlar.map((s) => s.buyukluk));
  const dolu = (gruplar: Katkilar["gruplar"]) => gruplar.filter((g) => g.satirlar.length > 0);

  if (bozukluk === null) {
    return {
      baslik: "Hangi etki ne yönde?",
      gruplar: dolu([
        { baslik: "Asit yönünde", satirlar: asit },
        { baslik: "Baz yönünde", satirlar: baz },
      ]),
      toplam: `Toplam baz fazlası ${sayiYaz(toplam, true)} mEq/L`,
      enBuyuk,
    };
  }
  const asidoz = bozukluk === "asit";
  const [katki, karsi] = asidoz ? [asit, baz] : [baz, asit];
  return {
    baslik: asidoz ? "Asidoza ne katkıda bulunuyor?" : "Alkaloza ne katkıda bulunuyor?",
    gruplar: dolu([
      { baslik: null, satirlar: katki },
      { baslik: asidoz ? "Asidozu hafif gösteren" : "Alkalozu hafif gösteren", satirlar: karsi },
    ]),
    toplam: `${toplamaMetni(katki, karsi, Math.abs(toplam))} mEq/L baz ${asidoz ? "açığı" : "fazlası"}`,
    enBuyuk,
  };
}

function katkiAdi(s: MekanizmaSatiri, olculmemis: boolean): string {
  if (s.kimlik === "sid") return "Klor (Na−Cl)";
  if (s.kimlik === "albumin") return s.yon === "baz" ? "Düşük albümin" : "Yüksek albümin";
  if (s.kimlik === "lactate") return "Laktat";
  return olculmemis ? "Ölçülmemiş anyon" : "Kalan fark";
}

/** "13.7 + 7.0 − 5.0 = 15.7"; tek satır varken eşitlik yazılmaz, yazılan sayılar toplamı tutmuyorsa "≈" */
function toplamaMetni(katki: KatkiSatiri[], karsi: KatkiSatiri[], toplam: number): string {
  // Tek katkı varken "12.7 = 12.7" yazılmaz
  if (katki.length + karsi.length === 1) return sayiYaz(toplam);
  const onda = (n: number) => Math.round(n * 10);
  const fark = katki.reduce((t, s) => t + onda(s.buyukluk), 0) - karsi.reduce((t, s) => t + onda(s.buyukluk), 0);
  const islem = [katki.map((s) => sayiYaz(s.buyukluk)).join(" + "), ...karsi.map((s) => sayiYaz(s.buyukluk))].join(" − ");
  return `${islem} ${fark === onda(toplam) ? "=" : "≈"} ${sayiYaz(toplam)}`;
}

// ---------------------------------------------------------------------------
// Temel değerler
// ---------------------------------------------------------------------------

export type DegerKodu = "ph" | "pco2" | "hco3" | "be";

export interface DegerTanimi {
  kod: DegerKodu;
  ad: string;
  birim: string;
  /** true: değer düşükken baz yönünde etki yapar (pCO₂) */
  ters: boolean;
  /** Gösterimde kaç ondalık basamak yazılır (yok: girilen değer olduğu gibi) */
  hane?: number;
  yaz: (deger: number) => string;
}

export const DEGERLER: DegerTanimi[] = [
  { kod: "ph", ad: "pH", birim: "", ters: false, hane: 2, yaz: (v) => v.toFixed(2) },
  { kod: "pco2", ad: "pCO₂", birim: "mmHg", ters: true, yaz: (v) => String(v) },
  { kod: "hco3", ad: "HCO₃⁻", birim: "mEq/L", ters: false, hane: 1, yaz: (v) => sayiYaz(v) },
  {
    kod: "be",
    ad: "Baz fazlası (BE)",
    birim: "mEq/L",
    ters: false,
    hane: 1,
    yaz: (v) => sayiYaz(v, true),
  },
];

/**
 * Ekranda yazılan değer. Normal/anormal durumu bu değerle hesaplanır: yoksa sınırda yuvarlanan bir
 * değer (örn. 7.346 → "7.35") "Normalin altında" denirken sınırın üzerinde görünürdü.
 */
export function gosterilenDeger(tanim: DegerTanimi, deger: number): number {
  return tanim.hane === undefined ? deger : Number(deger.toFixed(tanim.hane));
}

export interface DegerDurumu {
  metin: "Normalin altında" | "Normalin üstünde" | "Normal aralıkta";
  /** Normal aralıkta null */
  yon: Yon | null;
  simge: "▼" | "▲" | "";
}

export function degerDurumu(deger: number, aralik: { low: number; high: number }, ters: boolean): DegerDurumu {
  if (deger < aralik.low) return { metin: "Normalin altında", yon: ters ? "baz" : "asit", simge: "▼" };
  if (deger > aralik.high) return { metin: "Normalin üstünde", yon: ters ? "asit" : "baz", simge: "▲" };
  return { metin: "Normal aralıkta", yon: null, simge: "" };
}

/** Değerin çizim ölçeği üzerindeki konumu, yüzde (ölçek dışındaki değerler uca yapışır) */
export function yuzde(deger: number, olcek: { min: number; max: number }): number {
  const oran = ((deger - olcek.min) / (olcek.max - olcek.min)) * 100;
  return Math.max(0, Math.min(100, oran));
}

function isaretli(sayi: number, basamak?: number): string {
  const deger = basamak === undefined ? `${Math.abs(sayi)}` : Math.abs(sayi).toFixed(basamak);
  return sayi < 0 ? `−${deger}` : `+${deger}`;
}

/** basamak verilirse aralık uçları o ondalıkla yazılır (pH gibi); verilmezse sayının kendi yazımı korunur. */
export function normalMetni(aralik: { low: number; high: number }, basamak?: number): string {
  if (aralik.low < 0) return `Normal ${isaretli(aralik.low, basamak)}…${isaretli(aralik.high, basamak)}`;
  const yaz = (v: number) => (basamak === undefined ? `${v}` : v.toFixed(basamak));
  return `Normal ${yaz(aralik.low)}–${yaz(aralik.high)}`;
}

/**
 * Sonuç ekranında kullanılacak normal aralıklar. Venözde yalnız pH, pCO₂, HCO₃ ve BE venöz
 * aralıktan gelir; AG, K⁺, SID vb. iki türde aynıdır. Yeni nesne döner, meta yerinde değiştirilmez.
 */
export function araliklarSec(meta: Meta, tur: OrnekTuru): Meta["reference_ranges"] {
  if (tur === "arterial") return meta.reference_ranges;
  const araliklar = { ...meta.reference_ranges };
  for (const kod of ["ph", "pco2", "hco3", "be"] as const) {
    araliklar[kod] = meta.venous_reference_ranges[kod];
  }
  return araliklar;
}

// ---------------------------------------------------------------------------
// Notlar
// ---------------------------------------------------------------------------

export interface NotBlogu {
  kimlik: string;
  etiket: string;
  /** Ana cümle */
  metin: string;
  /** Olası nedenler, ayırt ettiren tetkikler ve uyarılar */
  satirlar: NotSatiri[];
}

export interface NotSatiri {
  metin: string;
  /** Tehlikeli neden: renkle ayrılır, hiçbir ekranda kapatılmaz */
  onemli: boolean;
  /** Telefonda "Devamı" ile açılır */
  kapaliTelefon: boolean;
  /** Bilgisayarda da "Devamı" ile açılır */
  kapaliHep: boolean;
}

const ONEMLI_BASLANGICLAR = ["Kaçırılmaması gereken:", "Bunlarla açıklanamıyorsa:"];
const EK_UYARILAR = ["Glukozun < 250", "Normal osmol açığı"];

/**
 * Kapalı gelebilecek satırların başlangıcı (constants.CDS_NOTES). Listede olmayan satır açık kalır: çekirdeğe
 * yeni bir uyarı eklenirse gözden kaçmaz, yalnızca ekran uzar.
 */
export const KAPALI_BASLANGICLAR = [
  "Ayırt ettirir:",
  ...EK_UYARILAR,
  "Laktat tekrarı seyri gösterir.",
  "Düzeltilmiş değere bakılmalı.",
  "Anksiyete bir dışlama tanısıdır.",
];

// Bundan kısa metni kapatmak yer kazandırmaz: düğmenin kendisi de bir satırdır
const KAPATMA_UZUNLUGU = 60;

/** Yorum notları çekirdekten hazır metin ve sırayla gelir; arayüz klinik cümle kurmaz. */
export function notBloklari(notlar: KlinikNot[]): NotBlogu[] {
  return notlar.map((n) => {
    const metinler = n.lines ?? [];
    const baslar = (metin: string, liste: string[]) => liste.some((b) => metin.startsWith(b));
    const kapanabilir = metinler.filter((m) => baslar(m, KAPALI_BASLANGICLAR));
    const telefon = kapanabilir.join(" ").length > KAPATMA_UZUNLUGU;
    const hep = metinler.filter((m) => baslar(m, EK_UYARILAR)).length > 1;
    return {
      kimlik: n.category,
      etiket: n.condition,
      metin: n.note,
      satirlar: metinler.map((metin) => ({
        metin,
        onemli: baslar(metin, ONEMLI_BASLANGICLAR),
        kapaliTelefon: telefon && baslar(metin, KAPALI_BASLANGICLAR),
        kapaliHep: hep && baslar(metin, EK_UYARILAR),
      })),
    };
  });
}

// ---------------------------------------------------------------------------
// Klasik yaklaşımla karşılaştırma
// ---------------------------------------------------------------------------

export interface KlasikKarsilastirma {
  farklar: string[];
  kacirilanlar: string[];
}

/**
 * Çekirdeğin klasik karşılaştırması. Fark yoksa null döner ve bölüm gösterilmez (Streamlit'teki gibi).
 * Çekirdeğin kapanış cümlesi (stewart_advantage) kasıtlı olarak alınmaz: "Stewart ortaya çıkardı" ya da
 * "yaklaşımlar benzer" gibi bir yargı ekranda yer almaz.
 */
export function klasikKarsilastirma(sonuc: Sonuc): KlasikKarsilastirma | null {
  const klasik = sonuc.classic_comparison;
  if (!klasik || klasik.differences.length === 0) return null;
  return { farklar: klasik.differences, kacirilanlar: klasik.missed_by_classic };
}

// ---------------------------------------------------------------------------
// Özet satırları
// ---------------------------------------------------------------------------

export interface OzetSatiri {
  ad: string;
  deger: string;
}

export function ozetSatirlari(sonuc: Sonuc): OzetSatiri[] {
  const satirlar: OzetSatiri[] = [];
  const baslik = sonuc.headline;

  // Sayılı mekanizmalar ("… (−7.0 mEq/L)") katkı grafiğinde zaten görünür. Primer solunumsal bozuklukta
  // çekirdek sayısız bir cümle verir ("Eşlik eden: …"); o yalnızca burada görünür.
  const sayisiz = (baslik?.significant_mechanisms ?? []).filter((m) => !m.endsWith("mEq/L)"));
  if (sayisiz.length > 0) satirlar.push({ ad: "Metabolik bileşen", deger: sayisiz.join("; ") });

  const solunum = baslik?.respiratory_status || sonuc.mechanism_analysis?.respiratory_status;
  if (solunum) {
    // Başlık solunum durumunu zaten söylüyorsa satırda yalnız beklenen değer kalır
    const ayrinti = sonuc.compensation_details ?? "";
    const yalnizAyrinti = ayrinti !== "" && (baslik?.dominant_mechanism?.startsWith(solunum) ?? false);
    const ham = yalnizAyrinti ? ayrinti : `${solunum}${ayrinti ? ` (${ayrinti})` : ""}`;
    // Çekirdek "HCO3-" yazar; ekranda kimyasal yazım
    satirlar.push({ ad: "Solunumsal yanıt", deger: ham.replace(/HCO3-/g, "HCO₃⁻") });
  }
  return satirlar;
}

/** Değer tablosunun altındaki kaynak cümlesi */
export function beKaynagi(sonuc: Sonuc): string {
  return sonuc.be_source === "manual" ? "BE: cihaz değeri." : "BE pH ve pCO₂’den hesaplandı.";
}

/** Uyarı listesi: çekirdeğin uyarıları ve yumuşak uyarıları, tekrarsız */
export function uyarilar(sonuc: Sonuc): string[] {
  return [...new Set([...(sonuc.warnings ?? []), ...(sonuc.soft_warnings ?? [])])];
}

// Ek hesapları ilgilendiren uyarılar sayfanın sonunda kalır; SIG hesaplandıysa SID bölümü aynı bilgiyi kutusunda verir
const AYRINTI_UYARILARI = ["Tam ve etkin SID", "SIG yorumlanmadı"];

/** Başlığın altında ve sayfanın sonunda yazılacak uyarılar. Tanınmayan uyarı üstte kalır (gözden kaçmasın). */
export function uyariGruplari(sonuc: Sonuc): { ust: string[]; alt: string[] } {
  const hepsi = uyarilar(sonuc);
  const ayrinti = (u: string) => AYRINTI_UYARILARI.some((a) => u.includes(a));
  const sigHesaplandi = sonuc.sig !== null && sonuc.sig !== undefined;
  return {
    ust: hepsi.filter((u) => !ayrinti(u)),
    alt: sigHesaplandi ? [] : hepsi.filter(ayrinti),
  };
}

/** SIG'in eksik değerlerle hesaplandığını söyleyen çekirdek uyarısı; yoksa null */
export function sigEksikCumlesi(sonuc: Sonuc): string | null {
  return uyarilar(sonuc).find((u) => u.includes("SIG yorumlanmadı")) ?? null;
}

// ---------------------------------------------------------------------------
// Gelişmiş mod: SID katmanları, SIG ve anyon açığı
// ---------------------------------------------------------------------------

/** Analizde girilmeyen isteğe bağlı değerler, ekrandaki sırayla */
const GIRILEBILEN: { alan: "lactate" | "albumin" | "k" | "ca" | "mg" | "po4"; ad: string; sembol: string }[] = [
  { alan: "lactate", ad: "laktat", sembol: "laktat" },
  { alan: "albumin", ad: "albümin", sembol: "albümin" },
  { alan: "k", ad: "K", sembol: "K⁺" },
  { alan: "ca", ad: "Ca", sembol: "Ca²⁺" },
  { alan: "mg", ad: "Mg", sembol: "Mg²⁺" },
  { alan: "po4", ad: "fosfat", sembol: "fosfat" },
];

type IstekDegerleri = Partial<Record<"lactate" | "albumin" | "k" | "ca" | "mg" | "po4", number | null>>;

/** Girilmeyen isteğe bağlı değerler (gelişmiş modda SIG'in kesinliğini belirler) */
export function girilmeyenDegerler(istek: IstekDegerleri): { alan: string; ad: string; sembol: string }[] {
  return GIRILEBILEN.filter((g) => istek[g.alan] === undefined || istek[g.alan] === null);
}

function listele(adlar: string[]): string {
  if (adlar.length <= 1) return adlar.join("");
  return `${adlar.slice(0, -1).join(", ")} ve ${adlar[adlar.length - 1]}`;
}

/** "Ca ve Mg girilmedi" gibi cümle; her şey girildiyse null. */
export function girilmeyenCumlesi(istek: IstekDegerleri): string | null {
  const eksik = girilmeyenDegerler(istek);
  if (eksik.length === 0) return null;
  const metin = `${listele(eksik.map((e) => e.ad))} girilmedi`;
  return metin.charAt(0).toLocaleUpperCase("tr") + metin.slice(1);
}

/**
 * SIG'in yanındaki etiket: hüküm vermez, veri durumunu söyler ("Tam veriyle hesaplandı",
 * "Ca ve Mg girilmedi"). Durum, çekirdeğin sig_reliability alanından değil girilen değerlerden
 * çıkarılır: çekirdek K⁺ ve fosfat eksikliğini güvenilirlik değerlendirmesine katmaz.
 */
export function sigEtiketi(istek: IstekDegerleri): { metin: string; tam: boolean } {
  const cumle = girilmeyenCumlesi(istek);
  return cumle === null ? { metin: "Tam veriyle hesaplandı", tam: true } : { metin: cumle, tam: false };
}

/** Çekirdeğin SIG yorumu yarı İngilizce gelir ("… (unmeasured anions likely)"); parantezli İngilizce kısım atılır. */
export function sigYorumu(sonuc: Sonuc): string {
  return (sonuc.sig_interpretation ?? "").replace(/\s*\([A-Za-z ,.'-]+\)\s*$/, "").trim();
}

/** Çekirdek SIG'i ölçülmemiş anyon lehine yorumladı mı ("Olası ek…", "Belirgin…"); değilse sayı renksiz yazılır */
export function sigArtmis(sonuc: Sonuc): boolean {
  return sigYorumu(sonuc).endsWith("ölçülmemiş anyon");
}

export interface SidBasamagi {
  kimlik: "simple" | "basic" | "full" | "effective";
  ad: string;
  alt: string;
  /** Hesaplanamadıysa null (örn. laktat girilmediği için temel katman) */
  deger: number | null;
  /** Bu katmanın normal değeri (referans bandının ortası); etkin SID için yok */
  normal: number | null;
  /** Eksik değerle hesaplandı: çubuk kesikli çizilir */
  eksik: boolean;
}

export interface SidMerdiveni {
  basamaklar: SidBasamagi[];
  sig: { deger: number; baslangic: number; bitis: number };
  /** Çubuk ölçeği (mmol/L): en az 15–45, değerler dışarı taşarsa genişler */
  olcek: { min: number; max: number };
}

const SID_ARALIGI = { simple: "sid_simple", basic: "sid_basic", full: "sid_full" } as const;

function ortasi(aralik: { low: number; high: number } | undefined): number | null {
  return aralik ? (aralik.low + aralik.high) / 2 : null;
}

/** Gelişmiş modun SID merdiveni; SIG hesaplanamadıysa (gelişmiş mod değilse) null. */
export function sidMerdiveni(
  sonuc: Sonuc,
  araliklar: Record<string, { low: number; high: number }>,
): SidMerdiveni | null {
  const sig = sonuc.sig;
  const etkin = sonuc.sid_effective;
  if (sig === null || sig === undefined || etkin === null || etkin === undefined) return null;
  const v = sonuc.sid_values;

  const basamaklar: SidBasamagi[] = [
    {
      kimlik: "simple",
      ad: "Na⁺ − Cl⁻",
      alt: "Basit",
      deger: v.sid_simple,
      normal: ortasi(araliklar[SID_ARALIGI.simple]),
      eksik: false,
    },
    {
      kimlik: "basic",
      ad: "… − laktat",
      alt: v.sid_basic === null ? "Laktat girilmedi" : "Temel",
      deger: v.sid_basic,
      normal: ortasi(araliklar[SID_ARALIGI.basic]),
      eksik: false,
    },
    {
      kimlik: "full",
      ad: v.sid_full_status === "complete" ? "… + K⁺ + Ca²⁺ + Mg²⁺" : "… + K⁺ + Ca²⁺ + Mg²⁺ (eksik)",
      alt: "Tam (SIDa)",
      deger: v.sid_full,
      normal: ortasi(araliklar[SID_ARALIGI.full]),
      eksik: v.sid_full_status !== "complete",
    },
    {
      kimlik: "effective",
      ad: "Etkin (SIDe)",
      alt: "albümin, fosfat, pH ve pCO₂ ile",
      deger: etkin,
      normal: null,
      eksik: false,
    },
  ];

  const noktalar = [
    ...basamaklar.flatMap((b) => [b.deger, b.normal]),
    etkin + sig,
  ].filter((n): n is number => n !== null);
  const olcek = {
    min: Math.min(15, Math.floor(Math.min(...noktalar) / 5) * 5),
    max: Math.max(45, Math.ceil(Math.max(...noktalar) / 5) * 5),
  };

  return {
    basamaklar,
    sig: { deger: sig, baslangic: Math.min(etkin, etkin + sig), bitis: Math.max(etkin, etkin + sig) },
    olcek,
  };
}

export interface AnyonAcigiDegerleri {
  olculen: number;
  /** Albümin girilmediyse null */
  duzeltilmis: number | null;
  /** Yorumlanan değer (düzeltilmiş, yoksa ölçülen) eşikte ya da üstünde mi? Kırmızı yalnız o zaman kullanılır */
  yuksek: boolean;
  esik: number;
  /** Çubuk ölçeği: en az 0–30 */
  olcek: { min: number; max: number };
  metin: string;
}

/**
 * Anyon açığı bölümü. Karşılaştırmalar ekranda yazılan (1 ondalık) değerle yapılır; yoksa sınırda
 * yuvarlanan bir değer eşiğin üstünde yazılı görünüp altında sayılırdı.
 */
export function anyonAcigi(
  sonuc: Sonuc,
  esik: number,
): AnyonAcigiDegerleri {
  const olculen = Number((sonuc.anion_gap ?? 0).toFixed(1));
  const duzeltilmis =
    sonuc.anion_gap_corrected === null || sonuc.anion_gap_corrected === undefined
      ? null
      : Number(sonuc.anion_gap_corrected.toFixed(1));
  const noktalar = [olculen, duzeltilmis ?? 0, esik];
  return {
    olculen,
    duzeltilmis,
    yuksek: (duzeltilmis ?? olculen) >= esik,
    esik,
    olcek: { min: 0, max: Math.max(30, Math.ceil((Math.max(...noktalar) + 3) / 5) * 5) },
    metin: anyonAcigiMetni(olculen, duzeltilmis, esik),
  };
}

/**
 * Hızlı modda anyon açığı tabloda görünsün mü? Normalken de görünür (hiperkloremiyi doğrular; Faruk,
 * 2026-12-27). Başlık değerlerin kontrolünü istiyorsa yalnız yüksekken: takas edilmiş Na/Cl'de sayı anlamsızdır.
 */
export function anyonAcigiGoster(sonuc: Sonuc, esik: number): boolean {
  if (!kontrolIsteniyor(sonuc)) return true;
  const { olculen, duzeltilmis } = anyonAcigi(sonuc, esik);
  return olculen >= esik || (duzeltilmis !== null && duzeltilmis >= esik);
}

/** Eşik değeri de yüksek sayılır: core.classify_anion_gap ve kaynağı (PMID 38478728) "≥ 15" der */
function anyonAcigiMetni(olculen: number, duzeltilmis: number | null, esik: number): string {
  if (duzeltilmis === null) {
    const durum = olculen >= esik ? "yüksek" : "yüksek değil";
    return `Ölçülen değer ${durum} (tarama eşiği ≥ ${esik}). Albümin girilmediği için düzeltilmiş değer hesaplanamadı.`;
  }
  const olculenYuksek = olculen >= esik;
  const duzeltilmisYuksek = duzeltilmis >= esik;
  if (olculenYuksek && duzeltilmisYuksek) return `İkisi de yüksek (tarama eşiği ≥ ${esik}).${duzeltmeYonu(olculen, duzeltilmis)}`;
  if (!olculenYuksek && !duzeltilmisYuksek) return `İkisi de yüksek değil (tarama eşiği ≥ ${esik}).${duzeltmeYonu(olculen, duzeltilmis)}`;
  if (duzeltilmisYuksek) {
    return `Ölçülen değer yüksek değil (tarama eşiği ≥ ${esik}); albümine göre düzeltilince yüksek.`;
  }
  return `Ölçülen değer yüksek (tarama eşiği ≥ ${esik}); albümine göre düzeltilince yüksek değil.`;
}

function duzeltmeYonu(olculen: number, duzeltilmis: number): string {
  if (duzeltilmis > olculen) return " Albümin düşük olduğu için düzeltilmiş değer ölçülenden büyük.";
  if (duzeltilmis < olculen) return " Albümin yüksek olduğu için düzeltilmiş değer ölçülenden küçük.";
  return "";
}
