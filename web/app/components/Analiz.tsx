"use client";

import { useRef, useState } from "react";
import { api, type AnalyzeRequest, type AnalyzeResponse, type Meta, type Vaka } from "../lib/api";
import {
  alanlar,
  albuminCevir,
  analizIstegi,
  BOS_CIHAZ,
  BOS_DEGERLER,
  eksikZorunlular,
  hatalariBul,
  mineralCevir,
  turetilmisIstegi,
  vakaDegerleri,
  type AlanAdi,
  type AlbuminBirimi,
  type MineralBirimi,
  type Cihaz,
  type Degerler,
  type Gorunum,
  type Hatalar,
  type Mod,
  type OrnekTuru,
} from "../lib/form";
import { girilmeyenCumlesi, type Sonuc } from "../lib/sonuc";
import { useTuretilmis } from "../lib/useTuretilmis";
import styles from "./Analiz.module.css";
import BosEkran from "./BosEkran";
import dugme from "./Button.module.css";
import GirisPaneli from "./GirisPaneli";
import { useMeta } from "./MetaProvider";
import SonucEkrani from "./SonucEkrani";
import TopBar from "./TopBar";
import TopluAnaliz from "./TopluAnaliz";
import VakaPaneli from "./VakaPaneli";

type AnalizDurumu =
  | { tur: "bos" }
  /** Önceki sonuç gizlendi; nedeni ve sıradaki adım yazılır */
  | { tur: "bekliyor"; mesaj: string }
  | { tur: "suruyor" }
  | { tur: "hazir"; istek: AnalyzeRequest; sonuc: Sonuc }
  | { tur: "gecersiz"; hatalar: string[] }
  | { tur: "ag" }
  | { tur: "sunucu" }
  | { tur: "reddedildi" };

type AlanAnahtari = keyof Hatalar;

// "4 alandan 1’i" gibi sayı ekleri (0–4)
const SAYI_EKI = ["ı", "i", "si", "ü", "ü"];

// Zorunlu alanlar iki modda da aynıdır
const ZORUNLU_SAYISI = alanlar("hizli").filter((a) => a.zorunlu).length;

export default function Analiz() {
  const meta = useMeta();
  const sinirlar = meta.tur === "hazir" ? meta.meta.limits : undefined;

  const [mod, setMod] = useState<Mod>("hizli");
  const [ornekTuru, setOrnekTuru] = useState<OrnekTuru | null>(null);
  const [gorunum, setGorunum] = useState<Gorunum>("tekli");
  const [degerler, setDegerler] = useState<Degerler>(BOS_DEGERLER);
  const [albuminBirimi, setAlbuminBirimi] = useState<AlbuminBirimi>("g/L");
  const [mineralBirimi, setMineralBirimi] = useState<MineralBirimi>("mmol/L");
  const [cihaz, setCihaz] = useState<Cihaz>(BOS_CIHAZ);
  const [dokunulan, setDokunulan] = useState<Partial<Record<AlanAnahtari, true>>>({});
  const [analiz, setAnaliz] = useState<AnalizDurumu>({ tur: "bos" });
  // Forma en son yüklenen vaka: üstüne başka vaka yüklenirken silinecek bir giriş olup olmadığını anlamak için
  const [yuklenenVaka, setYuklenenVaka] = useState<Degerler | null>(null);
  const [vakaPaneliAcik, setVakaPaneliAcik] = useState(false);
  const sonIstek = useRef<AbortController | null>(null);

  const tumHatalar = hatalariBul(degerler, albuminBirimi, cihaz, sinirlar, mod, mineralBirimi);
  // Yazarken uyarı çıkmasın: bir alanın hatası, alandan ayrıldıktan sonra gösterilir
  const gorunenHatalar = Object.fromEntries(
    Object.entries(tumHatalar).filter(([ad]) => dokunulan[ad as AlanAnahtari]),
  ) as Hatalar;

  const turetilmisIstek = turetilmisIstegi(degerler, cihaz, sinirlar, ornekTuru);
  const turetilmis = useTuretilmis(turetilmisIstek);

  const cihazBeVar = turetilmisIstek?.be_device !== undefined;
  const cihazBekliyor = cihazBeVar && turetilmis === null;
  const cihazDenetlenemedi = cihazBeVar && turetilmis !== null && turetilmis.tur !== "tamam";

  const eksik = eksikZorunlular(degerler, mod);
  const hataVar = Object.keys(tumHatalar).length > 0;
  const analizEtkin =
    meta.tur === "hazir" &&
    ornekTuru !== null &&
    eksik.length === 0 &&
    !hataVar &&
    !cihazBekliyor &&
    !cihazDenetlenemedi &&
    analiz.tur !== "suruyor";

  // Girdiler değişince sonuç gizlenir: ekranda yalnızca şu anki değerlerin sonucu görünür.
  // Süren bir analiz de iptal edilir.
  function sonucuGizle(mesaj = "Değerler değişti. Yeniden analiz edin.") {
    sonIstek.current?.abort();
    setAnaliz((onceki) => (onceki.tur === "bos" ? onceki : { tur: "bekliyor", mesaj }));
  }

  // Yeni hasta: önceki hastanın hiçbir değeri formda kalmaz (seçili birimler korunur, tür sıfırlanır)
  function temizle() {
    sonIstek.current?.abort();
    setAnaliz({ tur: "bos" });
    setDegerler(BOS_DEGERLER);
    setCihaz(BOS_CIHAZ);
    setOrnekTuru(null);
    setDokunulan({});
    ilkAlanaGit();
  }

  function ilkAlanaGit() {
    requestAnimationFrame(() => document.querySelector<HTMLInputElement>('[data-alan="ph"]')?.focus());
  }

  // Mod değişince önceki sonuç gizlenir (başka modun sonucu başka alanlara dayanır); girilen değerler ve tür korunur
  function modDegisti(yeni: Mod) {
    if (yeni === mod) return;
    sonucuGizle("Mod değişti. Yeniden analiz edin.");
    setMod(yeni);
  }

  // Tür değişince önceki sonuç gizlenir ve süren istek iptal edilir; aynı türe yeniden basmak sonucu gizlemez
  function ornekDegisti(yeni: OrnekTuru) {
    if (yeni === ornekTuru) return;
    sonucuGizle("Kan örneği değişti. Yeniden analiz edin.");
    setOrnekTuru(yeni);
  }

  function degerDegisti(ad: AlanAdi, deger: string) {
    sonucuGizle();
    setDegerler((onceki) => ({ ...onceki, [ad]: deger }));
  }

  function cihazDegisti(yeni: Cihaz) {
    sonucuGizle();
    setCihaz(yeni);
  }

  // Hazır vakanın değerleri forma yüklenir; önceki sonuç gizlenir (değerler değişti)
  function vakaYukle(vaka: Vaka) {
    sonIstek.current?.abort();
    setAnaliz({ tur: "bekliyor", mesaj: "Hazır vaka yüklendi. Sonuç için Analiz et’e basın." });
    const yuklenen = vakaDegerleri(vaka.values);
    setDegerler(yuklenen.degerler);
    setYuklenenVaka(yuklenen.degerler);
    setAlbuminBirimi("g/L");
    setMineralBirimi("mmol/L");
    setCihaz(yuklenen.cihaz);
    // Hazır vakalar arteriyel değerlerdir; önceki seçim "Venöz" kalmışsa arteriyel olur
    setOrnekTuru("arterial");
    setDokunulan({});
    setGorunum("tekli");
    setVakaPaneliAcik(false);
  }

  // "Eksik alanlara git": girilmeyen alana odaklanır (dar ekranda sayfa oraya kayar)
  function alanaGit(ad: string) {
    const kutu = document.querySelector<HTMLInputElement>(`[data-alan="${ad}"]`);
    // Dar ekranda sonuç açıkken form gizlidir: önce formu açar (önceki sonuç gizlenir), sonra odaklanır
    if (kutu && kutu.offsetParent === null) {
      sonucuGizle();
      requestAnimationFrame(() => document.querySelector<HTMLInputElement>(`[data-alan="${ad}"]`)?.focus());
      return;
    }
    kutu?.focus();
  }

  // "Değerleri düzenle" (dar ekran): sonuç gizlenir, form açılır, ilk alana odaklanır
  function duzenle() {
    sonucuGizle("Değerleri düzenleyin, ardından yeniden analiz edin.");
    ilkAlanaGit();
  }

  function alanAyrildi(ad: AlanAnahtari) {
    setDokunulan((onceki) => ({ ...onceki, [ad]: true }));
  }

  function birimDegisti(yeni: AlbuminBirimi) {
    if (yeni === albuminBirimi) return;
    sonucuGizle();
    // Girilen değer yeni birime çevrilir; yoksa 25 g/L, g/dL olarak 25 sayılırdı
    setDegerler((onceki) => ({ ...onceki, albumin: albuminCevir(onceki.albumin, albuminBirimi, yeni) }));
    setAlbuminBirimi(yeni);
  }

  function mineralBirimiDegisti(yeni: MineralBirimi) {
    if (yeni === mineralBirimi) return;
    sonucuGizle();
    // Girilen Mg ve fosfat yeni birime çevrilir; yoksa 3.5 mg/dL, mmol/L olarak 3.5 sayılırdı
    setDegerler((onceki) => ({
      ...onceki,
      mg: mineralCevir(onceki.mg, "mg", mineralBirimi, yeni),
      po4: mineralCevir(onceki.po4, "po4", mineralBirimi, yeni),
    }));
    setMineralBirimi(yeni);
  }

  const girisVar =
    Object.values(degerler).some((d) => d.trim() !== "") && JSON.stringify(degerler) !== JSON.stringify(yuklenenVaka);

  async function gonder() {
    const istek = analizIstegi(degerler, albuminBirimi, cihaz, sinirlar, mod, mineralBirimi, ornekTuru);
    if (istek === null) return;

    sonIstek.current?.abort();
    const iptal = new AbortController();
    sonIstek.current = iptal;
    setAnaliz({ tur: "suruyor" });

    try {
      const sonuc = await api.analiz(istek, iptal.signal);
      if (sonuc.tur === "tamam") setAnaliz(analizDurumu(istek, sonuc.veri));
      else setAnaliz({ tur: sonuc.tur });
    } catch {
      // Yeni bir analiz başlatıldı; onun sonucu gösterilecek
    }
  }

  function yardimMetni(): string {
    if (meta.tur === "hata") return "API’ye ulaşılamadı. Sunucunun çalıştığından emin olun.";
    if (meta.tur === "yukleniyor") return "Sunucuya bağlanılıyor…";
    if (hataVar) return "Hata gösteren alanları düzeltin.";
    if (cihazDenetlenemedi) return "Cihaz değerleri denetlenemedi. API’ye ulaşılamıyor.";
    if (cihazBekliyor) return "Cihaz değerleri denetleniyor…";
    if (ornekTuru === null) return "Kan örneğinin türünü seçin.";
    if (eksik.length > 0) {
      const dolu = ZORUNLU_SAYISI - eksik.length;
      return `Zorunlu ${ZORUNLU_SAYISI} alandan ${dolu}’${SAYI_EKI[dolu]} dolu. Eksik: ${eksik.map((a) => a.etiket).join(", ")}.`;
    }
    if (mod === "gelismis") {
      // Girilmeyen isteğe bağlı değerler SIG'in kesinliğini azaltır
      const istek = analizIstegi(degerler, albuminBirimi, cihaz, sinirlar, mod, mineralBirimi, ornekTuru);
      const girilmeyen = istek && girilmeyenCumlesi(istek);
      if (girilmeyen) return `${girilmeyen}; SIG yaklaşık hesaplanacak.`;
      return "Fizyolojik mekanizmaları tanımlar; tanı veya tedavi önerisi değildir.";
    }
    const girilmeyen = [];
    if (degerler.lactate.trim() === "") girilmeyen.push("laktat");
    if (degerler.albumin.trim() === "") girilmeyen.push("albümin");
    if (girilmeyen.length > 0) {
      const metin = girilmeyen.join(" ve ");
      const buyuk = metin.charAt(0).toLocaleUpperCase("tr") + metin.slice(1);
      return `${buyuk} girilmedi; ${girilmeyen.length > 1 ? "etkileri" : "etkisi"} değerlendirilemeyecek.`;
    }
    return "Fizyolojik mekanizmaları tanımlar; tanı veya tedavi önerisi değildir.";
  }

  return (
    <>
      <TopBar
        mod={mod}
        onMod={modDegisti}
        gorunum={gorunum}
        onGorunum={setGorunum}
        onVakalar={() => setVakaPaneliAcik(true)}
      />
      <div className={styles.govde} hidden={gorunum !== "tekli"}>
        <GirisPaneli
          mod={mod}
          ornekTuru={ornekTuru}
          degerler={degerler}
          albuminBirimi={albuminBirimi}
          mineralBirimi={mineralBirimi}
          cihaz={cihaz}
          hatalar={gorunenHatalar}
          hesaplanabilir={turetilmisIstek !== null}
          turetilmis={turetilmis}
          analizEtkin={analizEtkin}
          analizYapildi={analiz.tur === "hazir"}
          analizSuruyor={analiz.tur === "suruyor"}
          yardimMetni={yardimMetni()}
          onDeger={degerDegisti}
          onAlanAyrildi={alanAyrildi}
          onBirim={birimDegisti}
          onMineralBirim={mineralBirimiDegisti}
          onCihaz={cihazDegisti}
          onOrnekTuru={ornekDegisti}
          onGonder={gonder}
          onTemizle={temizle}
        />
        <main className={styles.ana}>
          <AnaAlan
            durum={analiz}
            meta={meta.tur === "hazir" ? meta.meta : undefined}
            onVakalar={() => setVakaPaneliAcik(true)}
            onAlanaGit={alanaGit}
            onDuzenle={duzenle}
            onTemizle={temizle}
            onYenidenDene={gonder}
          />
        </main>
      </div>
      {/* Toplu görünüm açık kalır (gizlenir), böylece görünümler arası geçişte seçilen dosya ve sonuç kaybolmaz */}
      <main className={styles.ana} hidden={gorunum !== "toplu"}>
        <TopluAnaliz mod={mod} />
      </main>
      <VakaPaneli acik={vakaPaneliAcik} onKapat={() => setVakaPaneliAcik(false)} onYukle={vakaYukle} girisVar={girisVar} />
    </>
  );
}

function analizDurumu(istek: AnalyzeRequest, yanit: AnalyzeResponse): AnalizDurumu {
  if (!yanit.is_valid) return { tur: "gecersiz", hatalar: yanit.errors };
  // Geçerli bir analizde sonuç her zaman vardır; yoksa API beklenmedik bir yanıt vermiştir
  if (!yanit.result) return { tur: "sunucu" };
  return { tur: "hazir", istek, sonuc: yanit.result };
}

function Hata({ metin, onYenidenDene }: { metin: string; onYenidenDene: () => void }) {
  return (
    <div className={styles.durum} role="alert">
      <p className={styles.hata}>{metin}</p>
      <div>
        <button type="button" className={dugme.ghost} onClick={onYenidenDene}>
          Yeniden dene
        </button>
      </div>
    </div>
  );
}

// Ana alan: duruma göre boş ekran, süren analiz, sonuç ya da hata mesajı
function AnaAlan({
  durum,
  meta,
  onVakalar,
  onAlanaGit,
  onDuzenle,
  onTemizle,
  onYenidenDene,
}: {
  durum: AnalizDurumu;
  meta: Meta | undefined;
  onVakalar: () => void;
  onAlanaGit: (alan: string) => void;
  onDuzenle: () => void;
  onTemizle: () => void;
  onYenidenDene: () => void;
}) {
  switch (durum.tur) {
    case "bos":
      return <BosEkran onVakalar={onVakalar} />;
    case "bekliyor":
      return (
        <p className={styles.bekliyor} role="status">
          {durum.mesaj}
        </p>
      );
    case "suruyor":
      return <p role="status">Analiz ediliyor…</p>;
    case "hazir":
      // Sonuç yalnızca analizin yapıldığı girdilerle gösterilir; meta yoksa (olmaz) gösterilmez
      return meta ? (
        <>
          <SonucEkrani istek={durum.istek} sonuc={durum.sonuc} meta={meta} onAlanaGit={onAlanaGit} />
          {/* Yalnız telefonda: sonuç açıkken form gizlidir */}
          <div className={styles.sonucCubugu}>
            <button type="button" className={dugme.dolgun} onClick={onDuzenle}>
              Değerleri düzenle
            </button>
            <button type="button" className={dugme.ghost} onClick={onTemizle}>
              Temizle
            </button>
          </div>
        </>
      ) : null;
    case "gecersiz":
      return (
        <div className={styles.durum} role="alert">
          <h1 className={styles.baslik}>Değerler analiz edilemedi.</h1>
          <ul className={styles.hata}>
            {durum.hatalar.map((h) => (
              <li key={h}>{h}</li>
            ))}
          </ul>
        </div>
      );
    case "ag":
      return (
        <Hata metin="API’ye ulaşılamadı. Sunucunun çalıştığından emin olun ve yeniden deneyin." onYenidenDene={onYenidenDene} />
      );
    case "sunucu":
      return (
        <Hata metin="API beklenmeyen bir hata verdi. Yeniden deneyin." onYenidenDene={onYenidenDene} />
      );
    case "reddedildi":
      return (
        <p className={styles.hata} role="alert">
          API girilen değerleri kabul etmedi. Alanları kontrol edip yeniden deneyin.
        </p>
      );
  }
}
