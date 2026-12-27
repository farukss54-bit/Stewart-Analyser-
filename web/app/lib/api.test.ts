import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "./api";

function yanitla(durum: number, govde: string): Response {
  return new Response(govde, { status: durum });
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("api istemcisi", () => {
  it("başarılı yanıtı çözer", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(yanitla(200, '{"version":"3.5.0"}')));
    expect(await api.meta()).toEqual({ tur: "tamam", veri: { version: "3.5.0" } });
  });

  it("422'yi 'reddedildi' olarak ayırır", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(yanitla(422, '{"detail":[]}')));
    expect(await api.turetilmis({ ph: 7.3, pco2: 31 })).toEqual({ tur: "reddedildi" });
  });

  it("5xx'i 'sunucu' hatası sayar", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(yanitla(500, "hata")));
    expect(await api.meta()).toEqual({ tur: "sunucu" });
  });

  it("tek seferlik 5xx'te isteği bir kez yineler", async () => {
    const sahteFetch = vi
      .fn()
      .mockResolvedValueOnce(yanitla(500, "Internal Server Error"))
      .mockResolvedValueOnce(yanitla(200, '{"version":"3.5.0"}'));
    vi.stubGlobal("fetch", sahteFetch);
    expect(await api.meta()).toEqual({ tur: "tamam", veri: { version: "3.5.0" } });
    expect(sahteFetch).toHaveBeenCalledTimes(2);
  });

  it.each([
    [500, "sunucu", 2],
    [422, "reddedildi", 1],
  ])("%i sürerse '%s' der ve en çok %i istek gönderir", async (durum, tur, kez) => {
    const sahteFetch = vi.fn().mockImplementation(async () => yanitla(durum, "x"));
    vi.stubGlobal("fetch", sahteFetch);
    expect(await api.meta()).toEqual({ tur });
    expect(sahteFetch).toHaveBeenCalledTimes(kez);
  });

  it("JSON olmayan yanıtı 'sunucu' hatası sayar, ağ hatası saymaz", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(yanitla(200, "<html>proxy hatası</html>")));
    expect(await api.meta()).toEqual({ tur: "sunucu" });
  });

  it("ağ hatasını 'ag' olarak bildirir", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    expect(await api.meta()).toEqual({ tur: "ag" });
  });

  it("çağıran vazgeçtiyse hata olarak bildirmez, fırlatır", async () => {
    const iptal = new AbortController();
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation(async () => {
        iptal.abort();
        throw new DOMException("iptal", "AbortError");
      }),
    );
    await expect(api.meta(iptal.signal)).rejects.toThrow();
  });

  it("analiz isteğini JSON olarak gönderir", async () => {
    const sahteFetch = vi.fn().mockResolvedValue(yanitla(200, '{"is_valid":true}'));
    vi.stubGlobal("fetch", sahteFetch);
    await api.analiz({ ph: 7.3, pco2: 31, na: 141, cl: 114 });
    const [yol, init] = sahteFetch.mock.calls[0];
    expect(yol).toBe("/api/analyze");
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ ph: 7.3, pco2: 31, na: 141, cl: 114 });
  });

  it("CSV isteğini JSON olarak gönderir ve dosyayı Blob olarak döndürür", async () => {
    const csv = ["ph,pco2", "7.3,31.0", ""].join("\n");
    const sahteFetch = vi
      .fn()
      .mockResolvedValue(new Response(csv, { status: 200, headers: { "Content-Type": "text/csv" } }));
    vi.stubGlobal("fetch", sahteFetch);
    const sonuc = await api.csv({ ph: 7.3, pco2: 31, na: 141, cl: 114 });
    const [yol, init] = sahteFetch.mock.calls[0];
    expect(yol).toBe("/api/analyze/csv");
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ ph: 7.3, pco2: 31, na: 141, cl: 114 });
    expect(sonuc.tur).toBe("tamam");
    if (sonuc.tur === "tamam") expect(await sonuc.veri.text()).toBe(csv);
  });

  it("CSV'de 422'yi 'reddedildi', ağ hatasını 'ag' olarak ayırır", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(yanitla(422, '{"detail":["pH"]}')));
    expect(await api.csv({ ph: 9.5, pco2: 31, na: 141, cl: 114 })).toEqual({ tur: "reddedildi" });
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    expect(await api.csv({ ph: 7.3, pco2: 31, na: 141, cl: 114 })).toEqual({ tur: "ag" });
  });

  it("toplu analiz isteğinde CSV metnini ve modu JSON olarak gönderir", async () => {
    const sahteFetch = vi.fn().mockResolvedValue(yanitla(200, '{"is_valid":true,"total":1}'));
    vi.stubGlobal("fetch", sahteFetch);
    const sonuc = await api.toplu("ph,pco2,na,cl", "advanced");
    const [yol, init] = sahteFetch.mock.calls[0];
    expect(yol).toBe("/api/batch");
    expect(init.method).toBe("POST");
    expect(JSON.parse(init.body)).toEqual({ csv: "ph,pco2,na,cl", mode: "advanced" });
    expect(sonuc).toEqual({ tur: "tamam", veri: { is_valid: true, total: 1 } });
  });

  it("referansları listeler", async () => {
    const liste = [{ id: "stewart_1983", text: "Stewart PA. 1983" }];
    const sahteFetch = vi.fn().mockResolvedValue(yanitla(200, JSON.stringify(liste)));
    vi.stubGlobal("fetch", sahteFetch);
    expect(await api.referanslar()).toEqual({ tur: "tamam", veri: liste });
    expect(sahteFetch.mock.calls[0][0]).toBe("/api/references");
  });
});
