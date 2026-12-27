import type { AnalyzeRequest } from "../lib/api";
import { girdiOzeti } from "../lib/girdiOzeti";
import styles from "./GirdiOzeti.module.css";

/** Dar ekranda sonuç açıkken form gizlenir; sonucun altında hangi değerlerin girildiği yazar */
export default function GirdiOzeti({ istek }: { istek: AnalyzeRequest }) {
  return <p className={styles.ozet}>Girilen: {girdiOzeti(istek)}</p>;
}
