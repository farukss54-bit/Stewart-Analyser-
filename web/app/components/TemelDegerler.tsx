import type { AnalyzeRequest, Meta } from "../lib/api";
import { sayiYaz } from "../lib/bicim";
import {
  anyonAcigi,
  beKaynagi,
  DEGERLER,
  degerDurumu,
  gosterilenDeger,
  normalMetni,
  type DegerKodu,
  type Sonuc,
  type Yon,
} from "../lib/sonuc";
import styles from "./TemelDegerler.module.css";

interface Props {
  istek: AnalyzeRequest;
  sonuc: Sonuc;
  araliklar: Meta["reference_ranges"];
  /** Anyon açığı bu tabloda gösterilecekse tarama eşiği; gelişmiş modda kendi bölümü vardır */
  anyonAcigiEsigi?: number;
}

interface Satir {
  ad: string;
  deger: string;
  simge: string;
  durum: string;
  yon: Yon | null;
  normal: string;
}

export default function TemelDegerler({ istek, sonuc, araliklar, anyonAcigiEsigi }: Props) {
  const degerler: Record<DegerKodu, number> = {
    ph: istek.ph,
    pco2: istek.pco2,
    hco3: sonuc.hco3_used,
    be: sonuc.be_used,
  };

  const satirlar: Satir[] = DEGERLER.map((d) => {
    const aralik = araliklar[d.kod];
    // Durum, ekranda yazılan (yuvarlanmış) değerle hesaplanır; yazılan değer sınırdaysa çelişki olmaz
    const deger = gosterilenDeger(d, degerler[d.kod]);
    // Aralık API'den gelir; bilinmiyorsa değer yine gösterilir, durum yazılmaz
    const durum = aralik ? degerDurumu(deger, aralik, d.ters) : null;
    return {
      ad: d.ad,
      deger: d.yaz(deger),
      simge: durum?.simge ?? "",
      durum: durum?.metin ?? "",
      yon: durum?.yon ?? null,
      normal: aralik ? normalMetni(aralik, d.kod === "ph" ? 2 : undefined).replace("Normal ", "") : "",
    };
  });

  // K⁺ asidoz/alkaloz yönü göstermez; renksiz, yalnız oklu yazılır
  if (istek.k != null) {
    const durum = araliklar.k ? degerDurumu(istek.k, araliklar.k, false) : null;
    satirlar.push({
      ad: "K⁺",
      deger: sayiYaz(istek.k),
      simge: durum?.simge ?? "",
      durum: durum?.metin ?? "",
      yon: null,
      normal: araliklar.k ? normalMetni(araliklar.k).replace("Normal ", "") : "",
    });
  }

  let agNotu = "";
  if (anyonAcigiEsigi !== undefined) {
    const ag = anyonAcigi(sonuc, anyonAcigiEsigi);
    const satir = (ad: string, deger: number): Satir => {
      const yuksek = deger >= anyonAcigiEsigi;
      return {
        ad,
        deger: sayiYaz(deger),
        simge: yuksek ? "▲" : "",
        durum: yuksek ? "Yüksek" : "Yüksek değil",
        yon: yuksek ? "asit" : null,
        normal: `< ${anyonAcigiEsigi}`,
      };
    };
    satirlar.push(satir("Anyon açığı", ag.olculen));
    if (ag.duzeltilmis !== null) satirlar.push(satir("Düzeltilmiş AG", ag.duzeltilmis));
    agNotu = ` Anyon açığının normali laboratuvara göre değişir.${
      ag.duzeltilmis === null ? " Albümin girilmediği için düzeltilmiş değer hesaplanamadı." : ""
    }`;
  }

  return (
    <section aria-labelledby="degerler-baslik">
      <h2 id="degerler-baslik" className={styles.h2}>
        Değerler
      </h2>
      <dl className={styles.tablo}>
        {satirlar.map((s) => (
          <div key={s.ad} className={styles.satir}>
            <dt>{s.ad}</dt>
            <dd className={`${styles.deger} ${s.yon ? styles[s.yon] : ""}`}>
              {s.deger}
              {s.simge && <span aria-hidden="true"> {s.simge}</span>}
              {s.durum && <span className={styles.okuyucu}> {s.durum}</span>}
            </dd>
            <dd className={styles.normal}>
              <span className={styles.okuyucu}>Normal </span>
              {s.normal}
            </dd>
          </div>
        ))}
      </dl>
      <p className={styles.dipnot}>
        {beKaynagi(sonuc)}
        {agNotu}
      </p>
    </section>
  );
}
