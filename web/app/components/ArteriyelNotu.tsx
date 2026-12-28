import type { OrnekTuru } from "../lib/form";
import styles from "./ArteriyelNotu.module.css";
import { useMeta } from "./MetaProvider";

/**
 * Seçilen kan örneğine göre uyarı; metin API'den gelir (constants.UI_TEXTS), Streamlit ile aynıdır.
 * Tür seçilmediyse (null) hiçbir şey gösterilmez: hekim seçim yapmadan önce uyarı çıkmaz.
 */
export default function ArteriyelNotu({ ornekTuru }: { ornekTuru: OrnekTuru | null }) {
  const meta = useMeta();
  if (meta.tur !== "hazir" || ornekTuru === null) return null;
  return <p className={styles.not}>{ornekTuru === "venous" ? meta.meta.venous_notice : meta.meta.arterial_notice}</p>;
}
