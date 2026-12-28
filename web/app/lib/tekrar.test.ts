import { describe, expect, it } from "vitest";
import { katkilar, kontrolIsteniyor, ozetSatirlari, sigEksikCumlesi, uyariGruplari, type Sonuc } from "./sonuc";

// Uydurma hastalar; alanlar çekirdeğin gerçek çıktısından
function hasta(ek: object, baslik = "", solunum = ""): Sonuc {
  return {
    be_used: 6.8,
    sid_effect: 4,
    albumin_effect: 0,
    lactate_effect: -1,
    residual_effect: 3.8,
    headline: {
      dominant_mechanism: baslik,
      significant_mechanisms: [],
      contributing_mechanisms: [],
      respiratory_status: solunum,
    },
    ...ek,
  } as unknown as Sonuc;
}

describe("katkı başlığı solunumsal tabloda yön söylemez", () => {
  it.each(["venous_acidemia", "venous_alkalemia", "venous_ambiguous", "primary_resp_acidosis_chronic"])("%s", (kod) => {
    expect(katkilar(hasta({ compensation_code: kod }), 2).baslik).toBe("Hangi etki ne yönde?");
  });

  it.each([
    "BE sınırda düşük (−2.2 mEq/L); klinikle birlikte değerlendirilmeli.",
    "BE (+3.0 mEq/L) ve pCO₂ (46.4 mmHg) sınırda yüksek; klinikle birlikte değerlendirilmeli.",
  ])("sınırda başlıkta yön söylenmez: %s", (baslik) => {
    expect(katkilar(hasta({ compensation_code: "appropriate" }, baslik), 2).baslik).toBe("Hangi etki ne yönde?");
  });

  it("metabolik tabloda yön söylenir", () => {
    expect(katkilar(hasta({ compensation_code: "appropriate" }), 2).baslik).toBe("Alkaloza ne katkıda bulunuyor?");
  });
});

describe("tekrar eden metinler", () => {
  it("başlık primer solunumsal bozukluğu söylüyorsa satırda yalnız beklenen değer kalır", () => {
    const s = hasta(
      { compensation_details: "Beklenen HCO3- (akut): 26.8" },
      "Primer respiratuvar asidoz ile uyumlu (akut)",
      "Primer respiratuvar asidoz ile uyumlu",
    );
    expect(ozetSatirlari(s)).toEqual([{ ad: "Solunumsal yanıt", deger: "Beklenen HCO₃⁻ (akut): 26.8" }]);
  });

  it("tek katkı varken '12.7 = 12.7' yazılmaz", () => {
    const s = hasta({ be_used: -12.7, sid_effect: 0, albumin_effect: null, lactate_effect: null, residual_effect: -12.7 });
    expect(katkilar(s, 2).toplam).toBe("12.7 mEq/L baz açığı");
  });

  it("SIG hesaplandıysa eksik uyarısı yalnız SID bölümünde yazılır, hesaplanamadıysa sayfa sonunda kalır", () => {
    const sig = "SIG yorumlanmadı: Ca²⁺ girilmediği için SIG olduğundan düşük çıkabilir.";
    const sid = "Tam ve etkin SID, Ca²⁺ olmadan yaklaşık hesaplandı.";
    const uyari = { warnings: [sig], soft_warnings: [sid] };
    expect(uyariGruplari(hasta({ ...uyari, sig: 4.2 }))).toEqual({ ust: [], alt: [] });
    expect(sigEksikCumlesi(hasta({ ...uyari, sig: 4.2 }))).toBe(sig);
    expect(uyariGruplari(hasta({ ...uyari, sig: null })).alt).toEqual([sig, sid]);
  });

  it("başlık 'kontrol edin' diyorsa katkı grafiği gizlenir", () => {
    expect(kontrolIsteniyor(hasta({}, "Asidemi; girilen BE, pH ve pCO₂ ile uyuşmuyor, değerleri kontrol edin."))).toBe(true);
    expect(kontrolIsteniyor(hasta({}, "Normal asit-baz dengesi"))).toBe(false);
  });
});
