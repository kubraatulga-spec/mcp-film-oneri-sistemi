import json
import random
import os
from rich.console import Console
from rich.table import Table
from rich import box

# Dosya yolları
FILM_DOSYA = "filmler.json"
GECMIS_DOSYA = "gecmis.json"
PUAN_DOSYA = "puan.json"

# Console objesi
console = Console()

# Film veritabanını yükle
with open(FILM_DOSYA, "r", encoding="utf-8") as f:
    film_veritabani = json.load(f)

# Geçmiş tercihleri yükle veya oluştur
if os.path.exists(GECMIS_DOSYA):
    with open(GECMIS_DOSYA, "r", encoding="utf-8") as f:
        gecmis_tercihler = json.load(f)
else:
    gecmis_tercihler = {}

# Puanları yükle veya oluştur
if os.path.exists(PUAN_DOSYA):
    with open(PUAN_DOSYA, "r", encoding="utf-8") as f:
        puanlar = json.load(f)
else:
    puanlar = {}  # {"aksiyon": {"Mad Max": 1, "John Wick": -1}, ...}

console.print("[bold cyan]=== Film Öneri Sistemi ===[/bold cyan]")
console.print("Çıkmak için 'exit' yazınız.\n")

while True:
    tur = input("Film türünü giriniz: ").lower()
    if tur == "exit":
        break
    alt_tur = input("Alt türünü giriniz: ").lower()
    if alt_tur == "exit":
        break

    # Tür ve alt tür geçerli mi?
    if tur not in film_veritabani or alt_tur not in film_veritabani[tur]:
        console.print("[red]Üzgünüz, bu tür/alt tür mevcut değil.[/red]\n")
        continue

    if tur not in gecmis_tercihler:
        gecmis_tercihler[tur] = []
    if tur not in puanlar:
        puanlar[tur] = {}

    # MCP ve geçmiş tercihleri dikkate al
    oneriler_havuzu = [f for f in film_veritabani[tur][alt_tur] if f not in gecmis_tercihler[tur]]

    if not oneriler_havuzu:
        gecmis_tercihler[tur] = []
        oneriler_havuzu = film_veritabani[tur][alt_tur]

    # Puanlı öneri: önce puanı yüksek olanları öncelikli
    secilen = sorted(oneriler_havuzu, key=lambda x: puanlar[tur].get(x, 0), reverse=True)
    secilen = secilen[:min(3, len(secilen))]

    # Geçmişe ekle
    gecmis_tercihler[tur].extend(secilen)

    # Kullanıcıdan puan al
    for film in secilen:
        while True:
            oy = input(f"'{film}' filmini beğendiniz mi? (+/-): ")
            if oy == "+":
                puanlar[tur][film] = puanlar[tur].get(film, 0) + 1
                break
            elif oy == "-":
                puanlar[tur][film] = puanlar[tur].get(film, 0) - 1
                break
            else:
                console.print("[yellow]Lütfen '+' veya '-' giriniz.[/yellow]")

    # Renkli tablo ile önerileri göster
    table = Table(title=f"{tur.capitalize()} / {alt_tur.capitalize()} Önerileri", box=box.SIMPLE_HEAVY)
    table.add_column("Sıra", justify="center", style="cyan")
    table.add_column("Film", justify="left", style="magenta")
    table.add_column("Puan", justify="center", style="green")

    for i, film in enumerate(secilen):
        table.add_row(str(i+1), film, str(puanlar[tur].get(film,0)))

    console.print(table)
    console.print()  # boş satır

    # Küçük istatistik: bu türde toplam pozitif/negatif puan
    toplam_pozitif = sum(1 for p in puanlar[tur].values() if p > 0)
    toplam_negatif = sum(1 for p in puanlar[tur].values() if p < 0)
    console.print(f"[bold]Bu türde beğenilen film sayısı:[/bold] {toplam_pozitif} | [bold]Beğenilmeyen film sayısı:[/bold] {toplam_negatif}\n")

    # JSON dosyalarını güncelle
    with open(GECMIS_DOSYA, "w", encoding="utf-8") as f:
        json.dump(gecmis_tercihler, f, indent=4, ensure_ascii=False)
    with open(PUAN_DOSYA, "w", encoding="utf-8") as f:
        json.dump(puanlar, f, indent=4, ensure_ascii=False)

console.print("[bold cyan]Sistem kapatılıyor...[/bold cyan]")
