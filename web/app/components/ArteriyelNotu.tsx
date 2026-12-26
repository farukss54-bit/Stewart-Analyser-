import styles from "./ArteriyelNotu.module.css";
import { useMeta } from "./MetaProvider";

/** Uygulama kanın türünü sormaz; metin API'den gelir (constants.UI_TEXTS), Streamlit ile aynıdır */
export default function ArteriyelNotu() {
  const meta = useMeta();
  if (meta.tur !== "hazir") return null;
  return <p className={styles.not}>{meta.meta.arterial_notice}</p>;
}
