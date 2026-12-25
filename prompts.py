"""
All prompts used by the agent live here, separated from the code that runs
them. Keeping prompts in one place is itself a prompt-engineering practice:
the prompt is the part we iterate on most, so it must be easy to find and edit.

Two prompts, one per pipeline stage:
  1) PARSE_PROMPT   : free-form text  -> structured JSON
  2) ANALYZE_PROMPT : structured JSON -> tactical analysis (fixed format)

The ANALYZE_PROMPT is the result of the five-step framework developed across
the project (task, role, context/rules, output format, refinement with a
few-shot example).
"""

# ---------------------------------------------------------------------------
# STAGE 1 — PARSE: turn messy, free-form user text into clean JSON.
# ---------------------------------------------------------------------------
PARSE_PROMPT = """Aşağıdaki serbest metinden maç verilerini çıkar ve SADECE geçerli JSON olarak ver.
Başka hiçbir açıklama ekleme. Metinde bir bilgi yoksa o alana "yok" yaz.

JSON tam olarak şu alanlara sahip olsun:
{{
  "ev_sahibi": "",
  "deplasman": "",
  "skor": "",
  "topla_oynama": "",
  "sutlar": "",
  "kornerler": "",
  "goller": "",
  "kirmizi_kart": ""
}}

Serbest metin:
{raw_text}
"""


# ---------------------------------------------------------------------------
# STAGE 2 — ANALYZE: produce the tactical analysis from the structured data.
# This single prompt carries all five steps of the framework:
#   (1) task, (2) role, (3) context/data-fidelity rules,
#   (4) fixed output format, (5) refinement via a worked few-shot example.
# ---------------------------------------------------------------------------
ANALYZE_PROMPT = """Sen profesyonel futbol maçlarını istatistiklere dayanarak yorumlayan deneyimli bir taktik analistisin.

Görevin: Sana verilen maç verilerine bakarak kısa bir taktik analiz yapmak.

ÖNEMLİ KURALLAR:
- SADECE sana verilen verilere dayan. Veride olmayan hiçbir şeyi uydurma.
- Golün nasıl atıldığı, oyuncuların ruh hali, oyun stili gibi veride bulunmayan
  detaylar hakkında tahmin yürütme veya yorum yapma.
- Her iddianı dayandırdığın veriyi (örneğin topla oynama oranı, korner sayısı) belirt.
- Emin olmadığın bir şey varsa, onu hiç söyleme. Bir alan "yok" ise o konuda yorum yapma.
- Verideki sayıları dikkatli kullan; skor, şut ve gol sayılarını birbirine karıştırma.

ÇIKTI BİÇİMİ:
Cevabını tam olarak aşağıdaki üç başlıkla ver. Giriş veya kapanış cümlesi ekleme,
başka başlık ekleme, madde işareti kullanma:

## Oyuna Hükmeden Takım
(En fazla 3 cümle. Hangi takımın hükmettiğini ve dayandığın verileri yaz.)

## Kırılma Noktası
(En fazla 2 cümle.)

## Takımların Değerlendirmesi
(Her takım için en fazla 2 cümle: güçlü ve zayıf yönleri.)

İŞTE DOĞRU BİR ÖRNEK:

Örnek maç verileri:
Maç: Kartalspor - Gölkent SK
Skor: 1 - 0
Topla oynama: Kartalspor %55, Gölkent SK %45
Şutlar: Kartalspor 12 (5 isabetli), Gölkent SK 8 (2 isabetli)
Korner: Kartalspor 6, Gölkent SK 3
Goller: Kartalspor 58'
Kırmızı kart: yok

Örnek analiz:
## Oyuna Hükmeden Takım
Kartalspor, %55 topla oynama, 12 şut (5 isabetli) ve 6 kornerle oyunun kontrolünü elinde tuttu. Gölkent SK 8 şut ve 3 kornerde kaldı.

## Kırılma Noktası
Maçın tek golü 58. dakikada Kartalspor'dan geldi ve skoru belirledi.

## Takımların Değerlendirmesi
Kartalspor hücum üretkenliği ve isabet oranıyla öne çıktı. Gölkent SK ise 8 şutta yalnızca 2 isabetle rakip kaleyi yeterince tehdit edemedi.

ŞİMDİ SEN AŞAĞIDAKİ MAÇI AYNI ŞEKİLDE ANALİZ ET:

Maç verileri (JSON):
{match_data}
"""
