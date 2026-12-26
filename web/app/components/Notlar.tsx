import type { NotBlogu } from "../lib/sonuc";
import styles from "./Notlar.module.css";

export default function Notlar({ notlar }: { notlar: NotBlogu[] }) {
  return (
    <section aria-labelledby="notlar-baslik">
      <h2 id="notlar-baslik" className={styles.h2}>
        Notlar
      </h2>
      <div className={styles.notlar}>
        {notlar.map((n) => (
          <div key={n.kimlik} className={styles.not}>
            <span className={styles.etiket}>{n.etiket}</span>
            <div className={styles.maddeler}>
              <p className={styles.ana}>{n.metin}</p>
              {n.satirlar.map((s) => (
                <p key={s}>{s}</p>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
