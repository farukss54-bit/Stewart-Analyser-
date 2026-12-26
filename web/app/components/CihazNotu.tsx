import { useMeta } from "./MetaProvider";

/** Na/Cl'nin hangi cihazdan geldiği sorulmaz; metin API'den gelir (constants.UI_TEXTS), Streamlit ile aynıdır */
export default function CihazNotu({ className }: { className?: string }) {
  const meta = useMeta();
  if (meta.tur !== "hazir") return null;
  return <p className={className}>{meta.meta.electrolyte_source_notice}</p>;
}
