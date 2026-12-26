import { useEffect, useRef } from "react";
import type { AnalyzeRequest, Meta } from "../lib/api";
import { anyonAcigiYuksek, klasikKarsilastirma, notBloklari, ozetSatirlari, uyarilar, type Sonuc } from "../lib/sonuc";
import AnyonAcigi from "./AnyonAcigi";
import ArteriyelNotu from "./ArteriyelNotu";
import CsvIndir from "./CsvIndir";
import Grafikler from "./Grafikler";
import KlasikKarsilastirma from "./KlasikKarsilastirma";
import MekanizmaListesi from "./MekanizmaListesi";
import Notlar from "./Notlar";
import SidBolumu from "./SidBolumu";
import styles from "./SonucEkrani.module.css";
import TemelDegerler from "./TemelDegerler";

interface Props {
  /** Analizin yapıldığı girdiler (sonuçla birlikte tutulur; formdaki güncel değerler değil) */
  istek: AnalyzeRequest;
  sonuc: Sonuc;
  meta: Meta;
  /** "Eksik alanlara git": girilmeyen alana odaklanır */
  onAlanaGit: (alan: string) => void;
}

export default function SonucEkrani({ istek, sonuc, meta, onAlanaGit }: Props) {
  const baslik = useRef<HTMLHeadingElement>(null);

  // Sonuç göründüğünde odak başlığa geçer: ekran okuyucu sonucu okur, dar ekranda sayfa oraya kayar
  useEffect(() => {
    baslik.current?.focus();
  }, []);

  const ozet = ozetSatirlari(sonuc);
  const notlar = notBloklari(sonuc.cds_notes ?? []);
  const uyari = uyarilar(sonuc);
  const klasik = klasikKarsilastirma(sonuc);
  const desenNotu = sonuc.headline?.pattern_note;

  return (
    <div className={styles.sonuc}>
      <section className={styles.lead} aria-label="Sonuç özeti">
        {/* Başlık metni çekirdekten gelir (headline); arayüz klinik cümle kurmaz */}
        <h1 ref={baslik} tabIndex={-1} className={styles.baslik}>
          {sonuc.headline?.dominant_mechanism || "Sonuç özeti üretilemedi."}
        </h1>
        {desenNotu && <p className={styles.desen}>{desenNotu}</p>}
        <ArteriyelNotu />
        <dl className={styles.ozet}>
          {ozet.map((s) => (
            <div key={s.ad} className={styles.ozetSatiri}>
              <dt>{s.ad}</dt>
              <dd>{s.deger}</dd>
            </div>
          ))}
        </dl>
      </section>

      <TemelDegerler istek={istek} sonuc={sonuc} araliklar={meta.reference_ranges} />
      {/* SID katmanları ve SIG yalnızca gelişmiş modda; anyon açığı hızlı modda da, ama yalnız yüksekse */}
      {istek.mode === "advanced" && (
        <SidBolumu istek={istek} sonuc={sonuc} araliklar={meta.reference_ranges} onAlanaGit={onAlanaGit} />
      )}
      {(istek.mode === "advanced" || anyonAcigiYuksek(sonuc, meta.anion_gap_screening_threshold)) && (
        <AnyonAcigi sonuc={sonuc} esik={meta.anion_gap_screening_threshold} />
      )}
      <MekanizmaListesi
        sonuc={sonuc}
        esik={meta.clinical_significance_threshold}
        gelismis={istek.mode === "advanced"}
      />
      {notlar.length > 0 && <Notlar notlar={notlar} />}
      <Grafikler istek={istek} sonuc={sonuc} meta={meta} />
      {klasik && <KlasikKarsilastirma karsilastirma={klasik} />}

      {uyari.length > 0 && (
        <section aria-labelledby="uyarilar-baslik">
          <h2 id="uyarilar-baslik" className={styles.h2}>
            Uyarılar
          </h2>
          <ul className={styles.uyarilar}>
            {uyari.map((u) => (
              <li key={u}>{u}</li>
            ))}
          </ul>
        </section>
      )}

      <CsvIndir istek={istek} />
    </div>
  );
}
