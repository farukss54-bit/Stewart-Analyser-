"use client";

import { useState } from "react";
import { sayiYaz } from "../lib/bicim";
import { katkilar, type KatkiSatiri, type Sonuc } from "../lib/sonuc";
import styles from "./MekanizmaListesi.module.css";

interface Props {
  sonuc: Sonuc;
  /** Anlamlılık eşiği (mEq/L), API'den */
  esik: number;
  /** Gelişmiş mod: ölçülmemiş anyonlar SIG satırında ayrıca değerlendirilir */
  gelismis?: boolean;
  /** Örnek türünün BE normal aralığı; verilirse toplam bu aralıktayken asidoz/alkaloz denmez */
  beAraligi?: { low: number; high: number };
}

/** Katkı grafiği: bozukluğa katkıda bulunan ve onu hafif gösteren etkiler ayrı gruplarda */
export default function MekanizmaListesi({ sonuc, esik, gelismis, beAraligi }: Props) {
  // Yalnız telefonda kapalı gelir; bilgisayarda hep açıktır (CSS)
  const [acik, setAcik] = useState(false);
  const k = katkilar(sonuc, esik, gelismis, beAraligi);

  return (
    <section aria-labelledby="katki-baslik">
      <h2 id="katki-baslik" className={styles.h2}>
        {k.baslik}
      </h2>
      <button type="button" className={styles.dugme} aria-expanded={acik} onClick={() => setAcik(!acik)}>
        {acik ? "Grafiği gizle" : "Grafiği göster"}
      </button>
      <div className={`${styles.icerik} ${acik ? styles.acik : ""}`}>
        {k.gruplar.map((g) => (
          <div key={g.baslik ?? "katki"} className={styles.grup}>
            {g.baslik && <h3 className={styles.h3}>{g.baslik}</h3>}
            {g.satirlar.map((s) => (
              <Satir key={s.kimlik} satir={s} enBuyuk={k.enBuyuk} />
            ))}
          </div>
        ))}
        <p className={styles.toplam}>{k.toplam}</p>
      </div>
    </section>
  );
}

function Satir({ satir, enBuyuk }: { satir: KatkiSatiri; enBuyuk: number }) {
  return (
    <div className={satir.soluk ? styles.soluk : ""}>
      <div className={styles.satir}>
        <span>{satir.ad}</span>
        <span className={styles.iz} aria-hidden="true">
          <span className={`${styles.cubuk} ${styles[satir.yon]}`} style={{ width: `${(satir.buyukluk / enBuyuk) * 100}%` }} />
        </span>
        <span className={styles.sayi}>{sayiYaz(satir.buyukluk)}</span>
      </div>
      {satir.metin && <p className={styles.metin}>{satir.metin}</p>}
    </div>
  );
}
