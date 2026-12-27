import type { FormEvent } from "react";
import type { ApiSonuc, DerivedResponse } from "../lib/api";
import {
  gruplar,
  type AlanAdi,
  type AlbuminBirimi,
  type Cihaz,
  type MineralBirimi,
  type Degerler,
  type Hatalar,
  type Mod,
  type OrnekTuru,
} from "../lib/form";
import ArteriyelNotu from "./ArteriyelNotu";
import CihazNotu from "./CihazNotu";
import dugme from "./Button.module.css";
import styles from "./GirisPaneli.module.css";
import SayiAlani from "./SayiAlani";
import TuretilmisDegerler from "./TuretilmisDegerler";

interface Props {
  mod: Mod;
  /** Seçilen kan örneği türü; hiçbiri seçilmediyse null */
  ornekTuru: OrnekTuru | null;
  degerler: Degerler;
  albuminBirimi: AlbuminBirimi;
  /** Gelişmiş moddaki Mg²⁺ ve fosfatın birimi */
  mineralBirimi: MineralBirimi;
  cihaz: Cihaz;
  /** Yalnızca kullanıcının dokunduğu alanların hataları (yazarken uyarı çıkmasın) */
  hatalar: Hatalar;
  hesaplanabilir: boolean;
  turetilmis: ApiSonuc<DerivedResponse> | null;
  analizEtkin: boolean;
  analizYapildi: boolean;
  analizSuruyor: boolean;
  yardimMetni: string;
  onDeger: (ad: AlanAdi, deger: string) => void;
  onAlanAyrildi: (ad: AlanAdi | "cihazHco3" | "cihazBe") => void;
  onBirim: (birim: AlbuminBirimi) => void;
  onMineralBirim: (birim: MineralBirimi) => void;
  onCihaz: (cihaz: Cihaz) => void;
  onOrnekTuru: (tur: OrnekTuru) => void;
  onGonder: () => void;
  onTemizle: () => void;
}

const BIRIMLER: AlbuminBirimi[] = ["g/L", "g/dL"];
const MINERAL_BIRIMLERI: MineralBirimi[] = ["mmol/L", "mg/dL"];
const ORNEK_TURLERI: { tur: OrnekTuru; etiket: string }[] = [
  { tur: "arterial", etiket: "Arteriyel" },
  { tur: "venous", etiket: "Venöz" },
];

function alanBirimi(ad: AlanAdi, varsayilan: string, albumin: AlbuminBirimi, mineral: MineralBirimi): string {
  if (ad === "albumin") return albumin;
  if (ad === "mg" || ad === "po4") return mineral;
  return varsayilan;
}

export default function GirisPaneli(p: Props) {
  function gonder(e: FormEvent) {
    e.preventDefault();
    if (p.analizEtkin) p.onGonder();
  }

  return (
    <form className={`${styles.panel} ${p.analizYapildi ? styles.sonucVar : ""}`} aria-label="Girilen değerler" noValidate onSubmit={gonder}>
      {/* Seçim zorunlu ve varsayılansız: biri seçilene kadar analiz düğmesi etkin olmaz */}
      <div className={styles.ornekSecici}>
        <span className={styles.ornekEtiketi}>Kan örneği</span>
        <div className={styles.birimSecici} role="group" aria-label="Kan örneği">
          {ORNEK_TURLERI.map((o) => (
            <button
              key={o.tur}
              type="button"
              className={o.tur === p.ornekTuru ? styles.secili : ""}
              aria-pressed={o.tur === p.ornekTuru}
              onClick={() => p.onOrnekTuru(o.tur)}
            >
              {o.etiket}
            </button>
          ))}
        </div>
      </div>
      <ArteriyelNotu ornekTuru={p.ornekTuru} />
      {gruplar(p.mod).map((grup) => {
        const albuminGrubu = grup.alanlar.some((a) => a.ad === "albumin");
        const mineralGrubu = grup.alanlar.some((a) => a.ad === "mg" || a.ad === "po4");
        return (
          <section key={grup.baslik} className={styles.grup}>
            <div className={styles.grupBasligi}>
              <h2 className={styles.baslik}>{grup.baslik}</h2>
              {albuminGrubu && (
                <div className={styles.birimSecici} role="group" aria-label="Albümin birimi">
                  {BIRIMLER.map((birim) => (
                    <button
                      key={birim}
                      type="button"
                      className={birim === p.albuminBirimi ? styles.secili : ""}
                      aria-pressed={birim === p.albuminBirimi}
                      onClick={() => p.onBirim(birim)}
                    >
                      {birim}
                    </button>
                  ))}
                </div>
              )}
              {mineralGrubu && (
                <div className={styles.birimSecici} role="group" aria-label="Mg²⁺ ve fosfat birimi">
                  {MINERAL_BIRIMLERI.map((birim) => (
                    <button
                      key={birim}
                      type="button"
                      className={birim === p.mineralBirimi ? styles.secili : ""}
                      aria-pressed={birim === p.mineralBirimi}
                      onClick={() => p.onMineralBirim(birim)}
                    >
                      {birim}
                    </button>
                  ))}
                </div>
              )}
            </div>
            {grup.not && <p className={styles.grupNotu}>{grup.not}</p>}
            {grup.alanlar.some((a) => a.ad === "na") && <CihazNotu className={styles.grupNotu} />}
            <div className={styles.alanlar}>
              {grup.alanlar.map((alan) => (
                <SayiAlani
                  key={alan.ad}
                  alanAdi={alan.ad}
                  ileri={alan.ileri}
                  etiket={alan.etiket}
                  birim={alanBirimi(alan.ad, alan.birim, p.albuminBirimi, p.mineralBirimi)}
                  deger={p.degerler[alan.ad]}
                  hata={p.hatalar[alan.ad]}
                  tamGenislik={alan.tam}
                  etiketGizli={alan.etiket === grup.baslik}
                  onDegisti={(d) => p.onDeger(alan.ad, d)}
                  onAyrildi={() => p.onAlanAyrildi(alan.ad)}
                />
              ))}
            </div>
          </section>
        );
      })}

      <TuretilmisDegerler
        hesaplanabilir={p.hesaplanabilir}
        sonuc={p.turetilmis}
        cihaz={p.cihaz}
        hatalar={p.hatalar}
        onCihazDegisti={p.onCihaz}
        onAlanAyrildi={p.onAlanAyrildi}
      />

      {/* Uzun formda ve uzun sonuçta görünür kalsın diye ekranın altına yapışır */}
      <div className={styles.eylem}>
        {/* disabled yerine aria-disabled: düğme odaklanabilir kalır, yardım metni klavye ve ekran okuyucuyla duyulur.
            Etkin değilken gönderme gonder() içinde engellenir. */}
        <div className={styles.dugmeler}>
          <button
            type="submit"
            className={dugme.birincil}
            aria-disabled={!p.analizEtkin}
            aria-describedby="analiz-yardim"
          >
            {p.analizSuruyor ? "Analiz ediliyor…" : "Analiz et"}
          </button>
          <button type="button" className={dugme.ghost} onClick={p.onTemizle}>
            Temizle
          </button>
        </div>
        <p id="analiz-yardim" className={styles.yardim}>
          {p.yardimMetni}
        </p>
      </div>
    </form>
  );
}
