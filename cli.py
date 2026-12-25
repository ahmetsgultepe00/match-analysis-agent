"""
Command-line runner — the terminal version of the agent.

Usage:
    python cli.py           # analyzes the built-in sample match
    python cli.py --stdin   # reads free-form match text from standard input

This is handy for quick testing without starting the web server.
"""

import sys

import agent

SAMPLE = """
Bugünkü maçta Yıldızspor, Deniz FK'yı 2-1 yendi. Yıldızspor topla daha çok oynadı,
yaklaşık yüzde 62. Ev sahibi 15 şut çekti, 6'sı isabetliydi; konuklar 7 şut, 3 isabet.
Kornerlerde 8'e 2 Yıldızspor öndeydi. Goller 23 ve 71. dakikalarda Yıldızspor'dan,
82'de Deniz FK'dan geldi. Deniz FK 65. dakikada bir oyuncusunu kırmızı kartla kaybetti.
"""


def main():
    if "--stdin" in sys.argv:
        raw_text = sys.stdin.read()
    else:
        raw_text = SAMPLE

    result = agent.run_pipeline(raw_text)

    if not result["ok"]:
        print("HATA:", result["error"])
        sys.exit(1)

    print("=== Ayrıştırılmış veri (JSON) ===")
    print(result["parsed"])
    print("\n=== Taktik Analiz ===")
    print(result["analysis"])


if __name__ == "__main__":
    main()
