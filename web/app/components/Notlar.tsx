"use client";

import { useState } from "react";
import type { NotBlogu } from "../lib/sonuc";
import styles from "./Notlar.module.css";

export default function Notlar({ notlar }: { notlar: NotBlogu[] }) {
  return (
    <section className={styles.notlar} aria-label="Notlar">
      {notlar.map((n) => (
        <Not key={n.kimlik} not={n} />
      ))}
    </section>
  );
}

function Not({ not }: { not: NotBlogu }) {
  const [acik, setAcik] = useState(false);
  const hepKapali = not.satirlar.some((s) => s.kapaliHep);
  const telefonKapali = not.satirlar.some((s) => s.kapaliTelefon);

  // Hangi satırın kapanacağına lib/sonuc karar verir; ekran genişliğine göre gizleme CSS'tedir
  const gizleme = (s: NotBlogu["satirlar"][number]) => {
    if (acik) return "";
    if (s.kapaliHep) return styles.gizli;
    return s.kapaliTelefon ? styles.telefondaGizli : "";
  };

  return (
    <div className={styles.not} role="group" aria-label={not.etiket}>
      {/* Başlığın söylediğini yineleyen ana cümleyi çekirdek boş gönderir */}
      {not.metin && <p className={styles.ana}>{not.metin}</p>}
      {not.satirlar.map((s) => (
        <p key={s.metin} className={`${s.onemli ? styles.onemli : ""} ${gizleme(s)}`}>
          {s.metin}
        </p>
      ))}
      {(hepKapali || telefonKapali) && (
        <button
          type="button"
          className={`${styles.dugme} ${hepKapali ? "" : styles.yalnizTelefon}`}
          aria-expanded={acik}
          onClick={() => setAcik(!acik)}
        >
          {acik ? "Daha az göster" : "Devamını göster"}
        </button>
      )}
    </div>
  );
}
