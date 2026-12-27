import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { anyonAcigi, KAPALI_BASLANGICLAR, katkilar, notBloklari, ozetSatirlari, type Sonuc } from "./sonuc";

// Uydurma hastalar; etkiler çekirdeğin gerçek çıktısından
function hasta(be: number, sid: number, albumin: number | null, laktat: number | null, kalan: number, baslik = ""): Sonuc {
  return {
    be_used: be,
    sid_effect: sid,
    albumin_effect: albumin,
    lactate_effect: laktat,
    residual_effect: kalan,
    headline: { dominant_mechanism: baslik, significant_mechanisms: [], contributing_mechanisms: [] },
  } as unknown as Sonuc;
}
const ozet = (s: Sonuc) =>
  katkilar(s, 2).gruplar.map((g) => [g.baslik, ...g.satirlar.map((x) => `${x.ad} ${x.buyukluk.toFixed(1)}`)]);

describe("katkilar (katkı grafiği)", () => {
  it("asidozda katkıda bulunanı ve hafif göstereni ayırır, büyükten küçüğe sıralar", () => {
    const s = hasta(-17.7, -2, 5, -7, -13.7);
    expect(katkilar(s, 2).baslik).toBe("Asidoza ne katkıda bulunuyor?");
    expect(ozet(s)).toEqual([
      [null, "Ölçülmemiş anyon 13.7", "Laktat 7.0", "Klor (Na−Cl) 2.0"],
      ["Asidozu hafif gösteren", "Düşük albümin 5.0"],
    ]);
    expect(katkilar(s, 2).toplam).toBe("13.7 + 7.0 + 2.0 − 5.0 = 17.7 mEq/L baz açığı");
  });

  it("alkalozda başlıklar alkaloza döner ve kalan 'ölçülmemiş anyon' sayılmaz", () => {
    const s = hasta(6.2, 3, 1, -1, 3.2);
    expect(katkilar(s, 2).baslik).toBe("Alkaloza ne katkıda bulunuyor?");
    expect(ozet(s)).toEqual([
      [null, "Kalan fark 3.2", "Klor (Na−Cl) 3.0", "Düşük albümin 1.0"],
      ["Alkalozu hafif gösteren", "Laktat 1.0"],
    ]);
    expect(katkilar(s, 2).toplam).toBe("3.2 + 3.0 + 1.0 − 1.0 = 6.2 mEq/L baz fazlası");
  });

  it("BE normalken asidoz ya da alkaloz demez; sıfır etkiyi yazmaz", () => {
    const k = katkilar(hasta(0.1, -3, 0, -1, 4.1), 2);
    expect(k.baslik).toBe("Hangi etki ne yönde?");
    expect(k.gruplar.map((g) => g.baslik)).toEqual(["Asit yönünde", "Baz yönünde"]);
    expect(k.gruplar.flatMap((g) => g.satirlar)).toHaveLength(3);
    expect(k.toplam).toBe("Toplam baz fazlası +0.1 mEq/L");
  });

  it("değerler şüpheliyse BE bozuk olsa da asidoz/alkaloz ve ölçülmemiş anyon demez", () => {
    const k = katkilar(hasta(-22, -76, 0, -2, 56, "Na ve Cl yer değiştirmiş olabilir; değerleri kontrol edin."), 2);
    const gaz = katkilar(hasta(92, 0, 0, 0, 92, "pH ve pCO₂ değerlerini kontrol edin."), 2);
    expect(gaz!.baslik).not.toMatch(/asidoz|alkaloz/i);
    expect(JSON.stringify(k)).not.toMatch(/sidoz|lkaloz|anyon/);
  });

  it("laktat ya da albümin girilmediyse kalan ayrı yorumlanmaz", () => {
    const satir = katkilar(hasta(-14.6, -2, null, null, -12.6), 2).gruplar[0].satirlar[0];
    expect(satir).toMatchObject({ ad: "Kalan fark", soluk: true });
    expect(satir.metin).toBe("Girilmeyen laktat ve albümin etkisini de içerir; ayrı yorumlanmamalıdır.");
  });

  it("yuvarlanan sayılar toplamı tutmuyorsa ≈ yazar", () => {
    expect(katkilar(hasta(-10.4, -6, 0, -2, -2.5), 2).toplam).toContain("≈ 10.4");
  });

  it("çubuklar iki grupta aynı ölçektedir", () => {
    expect(katkilar(hasta(-17.7, -2, 5, -7, -13.7), 2).enBuyuk).toBe(13.7);
  });
});

describe("notBloklari: hangi satır kapalı gelir", () => {
  const blok = (lines: string[]) => notBloklari([{ category: "x", condition: "X", note: "Ana.", lines }] as never)[0];
  const UREMI = [
    "Olası nedenler: böbrek yetmezliği, ketoasidoz (diyabet, alkol, açlık).",
    "Bunlarla açıklanamıyorsa: metanol, etilen glikol, salisilat.",
    "Ayırt ettirir: kreatinin, kan ketonu; açıklanamıyorsa osmol açığı ve salisilat düzeyi.",
    "Glukozun < 250 mg/dL olması ketoasidozu dışlamaz: SGLT2 inhibitörü, açlık, gebelik, alkol, karaciğer hastalığı. Kan ketonuna bakılmalı.",
    "Normal osmol açığı toksik alkolü dışlamaz.",
  ];

  it("telefonda nedenler ve tehlikeli nedenler açık, tetkik ve ek uyarılar kapalıdır", () => {
    expect(blok(UREMI).satirlar.map((s) => s.kapaliTelefon)).toEqual([false, false, true, true, true]);
  });

  it("bilgisayarda yalnız iki ek uyarı kapalıdır", () => {
    expect(blok(UREMI).satirlar.map((s) => s.kapaliHep)).toEqual([false, false, false, true, true]);
  });

  it("tehlikeli neden satırlarını işaretler", () => {
    const s = blok([...UREMI, "Kaçırılmaması gereken: pulmoner emboli."]).satirlar;
    expect(s.map((x) => x.onemli)).toEqual([false, true, false, false, false, true]);
  });

  it("tanımadığı satırı açık bırakır", () => {
    expect(blok([...UREMI, "Ağır alkalemi; aritmi riski artar."]).satirlar[5]).toMatchObject({
      kapaliTelefon: false,
      kapaliHep: false,
    });
  });

  it("kapatmak yer kazandırmıyorsa (tek kısa satır) açık bırakır", () => {
    expect(blok(["Laktat tekrarı seyri gösterir."]).satirlar[0].kapaliTelefon).toBe(false);
  });

  it("kapatılan başlangıçların hepsi çekirdeğin metinlerinde vardır", () => {
    const sabitler = readFileSync(new URL("../../../constants.py", import.meta.url), "utf-8");
    for (const b of KAPALI_BASLANGICLAR) expect(sabitler).toContain(`"${b}`);
  });
});

describe("negatif anyon açığı", () => {
  it("Na ve Cl doğrulanmadan klor etkisi asidoz diye adlandırılmaz", () => {
    const s = { ...hasta(-2.3, -28, 0, -1, 26.7), anion_gap: -12.7, anion_gap_corrected: -12.2 } as Sonuc;
    expect(katkilar(s, 2).baslik).toBe("Hangi etki ne yönde?");
  });
});

describe("ozetSatirlari", () => {
  it("katkı grafiğindeki sayıları yinelemez, solunumsal bozukluğa eşlik edeni korur", () => {
    const s = hasta(-5, -6, 0, -1, 2);
    s.headline!.significant_mechanisms = ["Laktat aracılı asidoz (−7.0 mEq/L)", "Eşlik eden: Laktat aracılı asidoz"];
    s.headline!.contributing_mechanisms = ["Albümin etkisi (+5.0 mEq/L)"];
    s.headline!.respiratory_status = "Uygun solunumsal kompanzasyon";
    expect(ozetSatirlari(s)).toEqual([
      { ad: "Metabolik bileşen", deger: "Eşlik eden: Laktat aracılı asidoz" },
      { ad: "Solunumsal yanıt", deger: "Uygun solunumsal kompanzasyon" },
    ]);
  });
});

describe("anyonAcigi.yuksek (kırmızı renk)", () => {
  it.each([
    [8.6, 10.1, false],
    [10, 15, true],
    [22, null, true],
  ])("ölçülen %s, düzeltilmiş %s → %s", (olculen, duzeltilmis, beklenen) => {
    const s = { ...hasta(-5, -5, 0, 0, 0), anion_gap: olculen, anion_gap_corrected: duzeltilmis } as Sonuc;
    expect(anyonAcigi(s, 15).yuksek).toBe(beklenen);
  });
});
