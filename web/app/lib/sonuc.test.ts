import { describe, expect, it } from "vitest";
import type { Meta } from "./api";
import {
  araliklarSec,
  beKaynagi,
  degerDurumu,
  DEGERLER,
  gosterilenDeger,
  katkilar,
  klasikKarsilastirma,
  mekanizmaSatirlari,
  normalMetni,
  anyonAcigiGoster,
  notBloklari,
  ozetSatirlari,
  toplamEtki,
  uyariGruplari,
  uyarilar,
  yuzde,
  type Sonuc,
} from "./sonuc";

const ESIK = 2;

function mekanizma(kimlik: string, etki: number, seviye: string, aciklama: string) {
  return {
    name: kimlik,
    identifier: kimlik,
    effect_meq: etki,
    contribution_percent: 0,
    level: seviye,
    direction: etki < 0 ? "acidosis" : "alkalosis",
    description: aciklama,
  };
}

// Tasarım örneği (pH 7.30, pCO₂ 31, Na 141, Cl 114, laktat 2.8, albümin 25): çekirdeğin gerçek çıktısından
const ORNEK = {
  be_used: -10.4,
  be_source: "calculated",
  sid_effect: -11.0,
  albumin_effect: 4.2,
  lactate_effect: -2.8,
  residual_effect: -0.8,
  compensation_details: "Beklenen pCO2: 30 ± 2",
  warnings: ["K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir."],
  soft_warnings: [],
  headline: {
    dominant_mechanism: "Hiperkloremik metabolik asidoz (−11.0 mEq/L)",
    significant_mechanisms: ["Zayıf asit azalması (hipoalbüminemi) etkisi (+4.2 mEq/L)"],
    contributing_mechanisms: ["Laktat aracılı etki (−2.8 mEq/L)"],
    respiratory_status: "Uygun solunumsal kompanzasyon",
  },
  mechanism_analysis: {
    total_metabolic_effect: -10.4,
    all_mechanisms: [
      mekanizma("sid", -11.0, "dominant", "Hiperkloremik metabolik asidoz"),
      mekanizma("albumin", 4.2, "significant", "Zayıf asit azalması (hipoalbüminemi) etkisi"),
      mekanizma("lactate", -2.8, "contributing", "Laktat aracılı metabolik asidoz mekanizması"),
    ],
  },
} as unknown as Sonuc;

function sonuc(degisiklik: Record<string, unknown>): Sonuc {
  return { ...(ORNEK as object), ...degisiklik } as Sonuc;
}

describe("mekanizmaSatirlari", () => {
  const satirlar = mekanizmaSatirlari(ORNEK, ESIK);

  it("dört satır verir ve etkilerin toplamı baz fazlasını tutar", () => {
    expect(satirlar.map((s) => s.kimlik)).toEqual(["sid", "albumin", "lactate", "residual"]);
    const toplam = satirlar.reduce((t, s) => t + s.etki, 0);
    expect(toplam).toBeCloseTo(-10.4, 5);
  });

  it("yönü etkinin işaretinden alır", () => {
    expect(satirlar.map((s) => s.yon)).toEqual(["asit", "baz", "asit", "asit"]);
  });

  it("açıklamayı çekirdeğin listesinden alır", () => {
    expect(satirlar[0].metin).toBe("Hiperkloremik metabolik asidoz");
  });

  it("eşiği aşmayan etkiyi küçük sayar (eşiğin kendisi de küçüktür)", () => {
    expect(satirlar.map((s) => s.kucuk)).toEqual([false, false, false, true]);
    const sinirda = mekanizmaSatirlari(sonuc({ sid_effect: 2.0 }), ESIK);
    expect(sinirda[0].kucuk).toBe(true);
  });

  it("çekirdeğin listesinde olmayan artığı da gösterir (toplam BE'yi tutsun)", () => {
    const dka = sonuc({
      be_used: -18,
      sid_effect: -4.0,
      albumin_effect: null,
      lactate_effect: -2.2,
      residual_effect: -11.8,
      mechanism_analysis: { total_metabolic_effect: -18, all_mechanisms: [] },
    });
    const s = mekanizmaSatirlari(dka, ESIK);
    expect(s.map((x) => x.kimlik)).toEqual(["sid", "lactate", "residual"]);
    const artik = s[2];
    expect(artik).toMatchObject({ etki: -11.8, kucuk: false });
    // Albümin girilmediği için artık onun payını da içerir: soluk çizilir ve bu söylenir
    expect(artik.soluk).toBe(true);
    expect(artik.metin).toBe("Girilmeyen albümin etkisini de içerir; ayrı yorumlanmamalıdır.");
    expect(s.reduce((t, x) => t + x.etki, 0)).toBeCloseTo(-18, 5);
  });

  it("çekirdek ölçülmemiş bileşeni yorumladıysa artık satırı onun metnini taşır", () => {
    const s = mekanizmaSatirlari(
      sonuc({
        residual_effect: -4.2,
        mechanism_analysis: {
          total_metabolic_effect: -8,
          all_mechanisms: [mekanizma("unmeasured", -4.2, "significant", "Kalan etki (ölçülmemiş anyon birikimi ile uyumlu olabilir)")],
        },
      }),
      ESIK,
    );
    expect(s.find((x) => x.kimlik === "residual")).toMatchObject({
      metin: "Kalan etki (ölçülmemiş anyon birikimi ile uyumlu olabilir)",
    });
  });

  it("girilmeyen parametrenin (null) satırını göstermez", () => {
    const s = mekanizmaSatirlari(sonuc({ albumin_effect: null, lactate_effect: null, residual_effect: null }), ESIK);
    expect(s.map((x) => x.kimlik)).toEqual(["sid"]);
  });

  it("küçük etkiye eşiği söyleyen metin verir", () => {
    expect(satirlar[3].metin).toBe("Etkisi 2 mEq/L’nin altında.");
  });
});

describe("artık satırı ve girilmeyen parametreler", () => {
  const artik = (s: Sonuc) => mekanizmaSatirlari(s, ESIK).find((x) => x.kimlik === "residual")!;

  it("laktat ve albümin girildiyse artık soluk değildir", () => {
    expect(artik(ORNEK).soluk).toBe(false);
  });

  it("laktat girilmediyse artık soluktur ve girilmeyeni söyler", () => {
    const s = artik(sonuc({ lactate_effect: null, residual_effect: -3.6 }));
    expect(s.soluk).toBe(true);
    expect(s.metin).toBe("Girilmeyen laktat etkisini de içerir; ayrı yorumlanmamalıdır.");
  });

  it("ikisi de girilmediyse ikisini de sayar", () => {
    const s = artik(sonuc({ lactate_effect: null, albumin_effect: null, residual_effect: 3.0 }));
    expect(s.metin).toBe("Girilmeyen laktat ve albümin etkisini de içerir; ayrı yorumlanmamalıdır.");
  });

  it("çekirdek artığı yorumladıysa onun açıklaması korunur, uyarı eklenir", () => {
    const s = artik(
      sonuc({
        albumin_effect: null,
        residual_effect: -4.0,
        mechanism_analysis: {
          total_metabolic_effect: -10.4,
          all_mechanisms: [mekanizma("unmeasured", -4.0, "significant", "Ölçülmemiş anyon aracılı etki")],
        },
      }),
    );
    expect(s.metin).toBe(
      "Ölçülmemiş anyon aracılı etki. Girilmeyen albümin etkisini de içerir; ayrı yorumlanmamalıdır.",
    );
  });

  it("diğer satırlar bundan etkilenmez", () => {
    const satirlar = mekanizmaSatirlari(sonuc({ lactate_effect: null, residual_effect: -3.6 }), ESIK);
    expect(satirlar.filter((x) => x.kimlik !== "residual").every((x) => !x.soluk)).toBe(true);
  });
});

describe("gosterilenDeger (durum, yazılan değerle hesaplanır)", () => {
  const tanim = (kod: string) => DEGERLER.find((d) => d.kod === kod)!;
  const ph = { low: 7.35, high: 7.45 };

  it("değeri ekrandaki basamak sayısına yuvarlar", () => {
    expect(gosterilenDeger(tanim("ph"), 7.346)).toBe(7.35);
    expect(gosterilenDeger(tanim("hco3"), 21.96)).toBe(22);
    expect(gosterilenDeger(tanim("be"), -2.04)).toBe(-2);
  });

  it("pCO₂ olduğu gibi yazıldığı için yuvarlanmaz", () => {
    expect(gosterilenDeger(tanim("pco2"), 31.25)).toBe(31.25);
  });

  it("sınırda yuvarlanan değer 'Normalin altında' denmez", () => {
    // Ham değerle: 7.346 < 7.35 → "altında", ama ekranda "7.35" yazar
    expect(degerDurumu(7.346, ph, false).metin).toBe("Normalin altında");
    expect(degerDurumu(gosterilenDeger(tanim("ph"), 7.346), ph, false).metin).toBe("Normal aralıkta");
  });
});

describe("degerDurumu", () => {
  const ph = { low: 7.35, high: 7.45 };
  const pco2 = { low: 35, high: 45 };

  it("pH düşükse asit yönü, yüksekse baz yönü", () => {
    expect(degerDurumu(7.3, ph, false)).toEqual({ metin: "Normalin altında", yon: "asit", simge: "▼" });
    expect(degerDurumu(7.5, ph, false)).toEqual({ metin: "Normalin üstünde", yon: "baz", simge: "▲" });
  });

  it("pCO₂ ters çalışır: düşükse baz yönü, yüksekse asit yönü", () => {
    expect(degerDurumu(31, pco2, true).yon).toBe("baz");
    expect(degerDurumu(60, pco2, true).yon).toBe("asit");
  });

  it("aralığın uç değerleri normaldir, yön yok", () => {
    expect(degerDurumu(7.35, ph, false)).toEqual({ metin: "Normal aralıkta", yon: null, simge: "" });
    expect(degerDurumu(45, pco2, true).yon).toBeNull();
  });
});

describe("yuzde ve normalMetni", () => {
  it("ölçek dışındaki değer uca yapışır", () => {
    expect(yuzde(7.3, { min: 7.0, max: 7.6 })).toBeCloseTo(50, 5);
    expect(yuzde(6.5, { min: 7.0, max: 7.6 })).toBe(0);
    expect(yuzde(9, { min: 7.0, max: 7.6 })).toBe(100);
  });

  it("normal aralık metni: pozitifte tire, BE'de işaretli", () => {
    expect(normalMetni({ low: 7.35, high: 7.45 })).toBe("Normal 7.35–7.45");
    expect(normalMetni({ low: -2, high: 2 })).toBe("Normal −2…+2");
  });

  it("pH aralığı iki ondalıkla yazılır; diğer aralıklar değişmez", () => {
    expect(normalMetni({ low: 7.3, high: 7.43 }, 2)).toBe("Normal 7.30–7.43");
    expect(normalMetni({ low: 7.35, high: 7.45 }, 2)).toBe("Normal 7.35–7.45");
    expect(normalMetni({ low: 7.3, high: 7.43 })).toBe("Normal 7.3–7.43");
    expect(normalMetni({ low: 38, high: 58 })).toBe("Normal 38–58");
    expect(normalMetni({ low: 22, high: 30 })).toBe("Normal 22–30");
    expect(normalMetni({ low: -2, high: 4.5 })).toBe("Normal −2…+4.5");
  });
});

describe("notBloklari", () => {
  it("çekirdeğin notlarını sırasıyla ve aynen aktarır", () => {
    const notlar = [
      { category: "laktat", condition: "Laktat", note: "Laktat hafif yüksek (3 mmol/L).", lines: ["a", "b"] },
      { category: "hiperkloremi", condition: "Hiperkloremi", note: "Klor", lines: [] },
    ];
    const satir = (metin: string) => ({ metin, onemli: false, kapaliTelefon: false, kapaliHep: false });
    expect(notBloklari(notlar)).toEqual([
      {
        kimlik: "laktat",
        etiket: "Laktat",
        metin: "Laktat hafif yüksek (3 mmol/L).",
        satirlar: [satir("a"), satir("b")],
      },
      { kimlik: "hiperkloremi", etiket: "Hiperkloremi", metin: "Klor", satirlar: [] },
    ]);
    expect(notBloklari([])).toEqual([]);
  });
});

describe("anyonAcigiGoster (hızlı modda tablodaki satır)", () => {
  it.each([
    ["Hiperkloremik metabolik asidoz (−14.0 mEq/L)", 8.6, 9.6, true],
    ["Normal asit-baz dengesi", 11, null, true],
    // Na/Cl takası ya da bağdaşmayan pH–pCO₂: hesap anlamsız
    ["Na ve Cl yer değiştirmiş olabilir; değerleri kontrol edin.", -64.5, null, false],
    ["pH ve pCO₂ değerlerini kontrol edin.", -78, null, false],
    // Negatif anyon açığı başlığın gerekçesidir, tabloda da görünür
    ["Anyon açığı negatif (−12.2); Na ve Cl'yi doğrulayın.", -12.7, -12.2, true],
    // Uyuşmayan BE anyon açığını bozmaz; yüksekse yine görünür
    ["Asidemi; girilen BE, pH ve pCO₂ ile uyuşmuyor, değerleri kontrol edin.", 11.2, 17.2, true],
  ])("%s, ölçülen %s, düzeltilmiş %s → %s", (baslik, olculen, duzeltilmis, beklenen) => {
    const s = sonuc({ anion_gap: olculen, anion_gap_corrected: duzeltilmis });
    s.headline = { ...ORNEK.headline!, dominant_mechanism: baslik };
    expect(anyonAcigiGoster(s, 15)).toBe(beklenen);
  });
});

describe("ozetSatirlari ve uyarilar", () => {
  it("özet çekirdeğin metinlerinden kurulur", () => {
    const o = Object.fromEntries(ozetSatirlari(ORNEK).map((s) => [s.ad, s.deger]));
    expect(o["Solunumsal yanıt"]).toBe("Uygun solunumsal kompanzasyon (Beklenen pCO2: 30 ± 2)");
    expect(beKaynagi(ORNEK)).toBe("BE pH ve pCO₂’den hesaplandı.");
  });

  it("cihaz BE'si kullanıldıysa bunu söyler", () => {
    expect(beKaynagi(sonuc({ be_source: "manual" }))).toBe("BE: cihaz değeri.");
  });

  it("uyarılar tekrarsız birleşir", () => {
    expect(uyarilar(sonuc({ warnings: ["a", "b"], soft_warnings: ["b", "c"] }))).toEqual(["a", "b", "c"]);
  });

  it("değer uyarıları üstte, ek hesap uyarıları altta; tanınmayan üstte kalır", () => {
    const olagandisi = "Hesaplanan HCO₃ (116.2 mEq/L) olağan dışı; pH ve pCO₂ değerlerini kontrol edin.";
    const mod = "K⁺, Ca²⁺ ve Mg²⁺ girilmedi; ileri analiz için Gelişmiş mod gerekir.";
    expect(uyariGruplari(sonuc({ warnings: [olagandisi, mod], soft_warnings: ["yeni uyarı"] }))).toEqual({
      ust: [olagandisi, "yeni uyarı"],
      alt: [mod],
    });
  });
});

describe("klasikKarsilastirma", () => {
  // Çekirdeğin gerçek çıktısı (pH 7.30, pCO₂ 31, Na 141, Cl 114, laktat 2.8, albümin 25)
  const FARKLI = {
    differences: [
      "Düşük albümin mevcut asidozu maskelemiş olabilir → klasik AG düzeltmesi gerekli.",
      "Karşıt etkiler birbirini dengelemiş → klasik tek parametre değerlendirmesi yetersiz kalabilir.",
    ],
    missed_by_classic: ["Hipoalbüminemi maskeleme etkisi", "Karşıt etkiler birbirini maskelemiş"],
    // Çekirdek artık bu cümleyi üretmiyor; arayüzün yine de almadığını eski yanıtla doğrularız
    stewart_advantage: "Stewart-Fencl yaklaşımı, klasik analizde gözden kaçabilecek bozuklukları ortaya çıkardı.",
  };

  it("farkları ve klasik analizde gözden kaçabilecekleri çekirdekten aynen alır", () => {
    const k = klasikKarsilastirma(sonuc({ classic_comparison: FARKLI }));
    expect(k).toEqual({ farklar: FARKLI.differences, kacirilanlar: FARKLI.missed_by_classic });
  });

  it("çekirdeğin kapanış cümlesini (stewart_advantage) almaz", () => {
    const k = klasikKarsilastirma(sonuc({ classic_comparison: FARKLI }));
    expect(JSON.stringify(k)).not.toContain("ortaya çıkardı");
  });

  it("fark yoksa null döner; 'benzer sonuç veriyor' cümlesi de gösterilmez", () => {
    const benzer = {
      differences: [],
      missed_by_classic: [],
      stewart_advantage: "Bu vakada klasik ve Stewart yaklaşımları benzer sonuç veriyor.",
    };
    expect(klasikKarsilastirma(sonuc({ classic_comparison: benzer }))).toBeNull();
  });

  it("karşılaştırma hiç yoksa null döner", () => {
    expect(klasikKarsilastirma(sonuc({ classic_comparison: null }))).toBeNull();
    expect(klasikKarsilastirma(sonuc({}))).toBeNull();
  });
});

describe("toplamEtki", () => {
  it("çekirdeğin toplam metabolik etkisini verir", () => {
    expect(toplamEtki(ORNEK)).toBe(-10.4);
  });

  it("mekanizma analizi yoksa kullanılan BE'ye döner", () => {
    expect(toplamEtki(sonuc({ mechanism_analysis: null }))).toBe(-10.4);
  });
});

// /api/meta yanıtının bir kısmı (venöz değerler constants.SAMPLE_RANGES["venous"] ile aynı)
const META: Meta = {
  version: "4.0.0",
  limits: { ph: { min: 6.5, max: 7.9 } },
  reference_ranges: {
    ph: { low: 7.35, high: 7.45 },
    pco2: { low: 35, high: 45 },
    hco3: { low: 22, high: 28 },
    be: { low: -2, high: 2 },
    k: { low: 3.5, high: 5 },
    sid_simple: { low: 38, high: 42 },
  },
  venous_reference_ranges: {
    ph: { low: 7.3, high: 7.43 },
    pco2: { low: 38, high: 58 },
    hco3: { low: 22, high: 30 },
    be: { low: -2, high: 4.5 },
  },
  clinical_significance_threshold: 2,
  anion_gap_screening_threshold: 15,
  arterial_notice: "arteriyel bildirim",
  venous_notice: "venöz bildirim",
  batch_sample_type_notice: "toplu bildirim",
  electrolyte_source_notice: "elektrolit bildirimi",
};

describe("araliklarSec", () => {
  it("arteriyelde aralıkları aynen verir", () => {
    expect(araliklarSec(META, "arterial")).toEqual(META.reference_ranges);
  });

  it("venözde pH, pCO₂, HCO₃ ve BE'yi venöz aralıktan alır, kalanına dokunmaz", () => {
    const a = araliklarSec(META, "venous");
    expect(a.ph).toEqual({ low: 7.3, high: 7.43 });
    expect(a.pco2).toEqual({ low: 38, high: 58 });
    expect(a.hco3).toEqual({ low: 22, high: 30 });
    expect(a.be).toEqual({ low: -2, high: 4.5 });
    expect(a.k).toEqual(META.reference_ranges.k);
    expect(a.sid_simple).toEqual(META.reference_ranges.sid_simple);
    expect(a).not.toBe(META.reference_ranges);
  });

  it("meta nesnesini yerinde değiştirmez", () => {
    araliklarSec(META, "venous");
    expect(META.reference_ranges.be).toEqual({ low: -2, high: 2 });
    expect(META.reference_ranges.ph).toEqual({ low: 7.35, high: 7.45 });
    expect(META.reference_ranges.pco2).toEqual({ low: 35, high: 45 });
    expect(META.reference_ranges.hco3).toEqual({ low: 22, high: 28 });
  });
});

describe("katkilar: venöz BE aralığı", () => {
  const BE_ARALIGI = { low: -2, high: 4.5 };
  const toplamli = (t: number): Sonuc => sonuc({ be_used: t, mechanism_analysis: null });
  const baslik = (t: number, aralik = BE_ARALIGI) => katkilar(toplamli(t), ESIK, false, aralik).baslik;

  it("aralık verilmezse bugünkü ±esik kuralı geçerlidir", () => {
    expect(katkilar(toplamli(3.3), ESIK).baslik).toBe("Alkaloza ne katkıda bulunuyor?");
  });

  it("venöz aralıkta toplam +3.3 iken asidoz/alkaloz denmez", () => {
    expect(baslik(3.3)).toBe("Hangi etki ne yönde?");
  });

  it("sınır değerler (−2 ve +4.5) dahil normal sayılır", () => {
    expect(baslik(-2)).toBe("Hangi etki ne yönde?");
    expect(baslik(4.5)).toBe("Hangi etki ne yönde?");
  });

  it("aralığın dışında alkaloz/asidoz adlandırılır", () => {
    expect(baslik(4.6)).toBe("Alkaloza ne katkıda bulunuyor?");
    expect(baslik(-2.1)).toBe("Asidoza ne katkıda bulunuyor?");
  });
});
