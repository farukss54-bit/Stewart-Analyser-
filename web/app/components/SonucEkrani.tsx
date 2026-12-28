import { useEffect, useRef } from "react";
import type { AnalyzeRequest, Meta } from "../lib/api";
import type { OrnekTuru } from "../lib/form";
import {
  anyonAcigiGoster,
  araliklarSec,
  klasikKarsilastirma,
  kontrolIsteniyor,
  notBloklari,
  ozetSatirlari,
  uyariGruplari,
  type Sonuc,
} from "../lib/sonuc";
import AnyonAcigi from "./AnyonAcigi";
import CsvIndir from "./CsvIndir";
import GirdiOzeti from "./GirdiOzeti";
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

  const gelismis = istek.mode === "advanced";
  // Tür formdaki güncel seçimden değil, sonuçla birlikte saklanan istekten okunur; alan yoksa arteriyel
  const ornekTuru: OrnekTuru = istek.sample_type === "venous" ? "venous" : "arterial";
  const venoz = ornekTuru === "venous";
  const araliklar = araliklarSec(meta, ornekTuru);
  const agEsigi = meta.anion_gap_screening_threshold;
  const ozet = ozetSatirlari(sonuc);
  const notlar = notBloklari(sonuc.cds_notes ?? []);
  const uyari = uyariGruplari(sonuc);
  const klasik = klasikKarsilastirma(sonuc);
  const desenNotu = sonuc.headline?.pattern_note;
  const grafikGoster = !kontrolIsteniyor(sonuc);
  const temelDegerler = (
    <TemelDegerler
      istek={istek}
      sonuc={sonuc}
      araliklar={araliklar}
      // Gelişmiş modda anyon açığı kendi bölümünde
      anyonAcigiEsigi={!gelismis && anyonAcigiGoster(sonuc, agEsigi) ? agEsigi : undefined}
    />
  );

  return (
    <div className={styles.sonuc}>
      <section className={styles.lead} aria-label="Sonuç özeti">
        {/* Başlık metni çekirdekten gelir (headline); arayüz klinik cümle kurmaz */}
        <h1 ref={baslik} tabIndex={-1} className={styles.baslik}>
          {sonuc.headline?.dominant_mechanism || "Sonuç özeti üretilemedi."}
        </h1>
        {/* Venöz uyarısı sonuçta da görünür: dar ekranda form gizlenir, hekim türü ve sınırını buradan okur */}
        {venoz && <p className={styles.ornekNotu}>{meta.venous_notice}</p>}
        {desenNotu && <p className={styles.desen}>{desenNotu}</p>}
        {ozet.length > 0 && (
          <dl className={styles.ozet}>
            {ozet.map((s) => (
              <div key={s.ad} className={styles.ozetSatiri}>
                <dt>{s.ad}</dt>
                <dd>{s.deger}</dd>
              </div>
            ))}
          </dl>
        )}
        {uyari.ust.length > 0 && (
          <ul className={styles.ustUyari} aria-label="Değer uyarıları">
            {uyari.ust.map((u) => (
              <li key={u}>{u}</li>
            ))}
          </ul>
        )}
      </section>

      {/* Sıra: ne var (başlık), ne düşünmeli (notlar), sayılar ve katkılar, ayrıntı (Faruk'un onayı, 2026-12-26) */}
      {notlar.length > 0 && <Notlar notlar={notlar} />}
      {/* Grafik gizliyken ikili düzen kullanılmaz: tek sütunlu ızgarada boş sütun kalmaz */}
      {grafikGoster ? (
        <div className={styles.ikili}>
          {temelDegerler}
          <MekanizmaListesi
            sonuc={sonuc}
            esik={meta.clinical_significance_threshold}
            gelismis={gelismis}
            beAraligi={venoz ? araliklar.be : undefined}
          />
        </div>
      ) : (
        temelDegerler
      )}
      {gelismis && (
        <>
          <SidBolumu istek={istek} sonuc={sonuc} araliklar={meta.reference_ranges} onAlanaGit={onAlanaGit} />
          <AnyonAcigi sonuc={sonuc} esik={agEsigi} />
          <Grafikler istek={istek} sonuc={sonuc} meta={meta} />
        </>
      )}
      {klasik && <KlasikKarsilastirma karsilastirma={klasik} />}

      {uyari.alt.length > 0 && (
        <section aria-labelledby="uyarilar-baslik">
          <h2 id="uyarilar-baslik" className={styles.h2}>
            Uyarılar
          </h2>
          <ul className={styles.uyarilar}>
            {uyari.alt.map((u) => (
              <li key={u}>{u}</li>
            ))}
          </ul>
        </section>
      )}

      <GirdiOzeti istek={istek} />
      <CsvIndir istek={istek} />
    </div>
  );
}
