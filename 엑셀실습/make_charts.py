import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import os

# 한글 폰트 설정
font_candidates = ["Malgun Gothic", "NanumGothic", "AppleGothic", "sans-serif"]
for font in font_candidates:
    if any(font.lower() in f.name.lower() for f in fm.fontManager.ttflist):
        plt.rcParams["font.family"] = font
        break
plt.rcParams["axes.unicode_minus"] = False

folder = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(folder, "전체매출통합.csv"), encoding="utf-8-sig")
df["매출액"] = pd.to_numeric(df["매출액"])
df["수량"]   = pd.to_numeric(df["수량"])
df["날짜"]   = pd.to_datetime(df["날짜"])

BLUE = "#2563EB"
BLUES = [
    "#1e3a8a","#1e40af","#1d4ed8","#2563eb","#3b82f6",
    "#60a5fa","#93c5fd","#bfdbfe","#dbeafe","#eff6ff"
]

# ── 1. 지점별 총 매출액 막대그래프 ──────────────────────────────
branch = (df.groupby("지점명")["매출액"].sum()
            .sort_values(ascending=False))
branch.index = branch.index.str.replace("_매출", "", regex=False)

BAR_BLUES = [
    "#1e40af","#1d4ed8","#2563eb","#3b82f6","#4f96f7",
    "#60a5fa","#74b3fb","#93c5fd","#a8d4fe","#bfdbfe"
]
fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.bar(branch.index, branch.values, color=BAR_BLUES, edgecolor="white", linewidth=0.8, width=0.6)
for bar in bars:
    val = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2, val + 1_500_000,
            f"{val:,.0f}원", ha="center", va="bottom", fontsize=8.5,
            color="#1e3a8a", fontweight="bold")
ax.set_title("2026년 지점별매출 현황", fontsize=17, fontweight="bold", pad=18)
ax.set_xlabel("지점", fontsize=12)
ax.set_ylabel("매출액 (원)", fontsize=12)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x/1e8:.1f}억"))
ax.set_facecolor("#f8fafc")
fig.patch.set_facecolor("white")
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.spines[["top","right"]].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(folder, "01_지점별_매출_막대그래프.png"), dpi=150, bbox_inches="tight")
plt.close()
print("01_지점별_매출_막대그래프.png 저장 완료")

# ── 2. 일별 전체 매출 추이 꺾은선그래프 ────────────────────────
daily = df.groupby("날짜")["매출액"].sum().reset_index()

fig, ax = plt.subplots(figsize=(13, 6))
ax.plot(daily["날짜"], daily["매출액"], color="#1d4ed8", linewidth=2.5,
        marker="o", markersize=6, markerfacecolor="white",
        markeredgecolor="#1d4ed8", markeredgewidth=2)
ax.fill_between(daily["날짜"], daily["매출액"], alpha=0.10, color="#2563eb")
ax.set_title("2026년 3월 일별 전체 매출 추이", fontsize=17, fontweight="bold", pad=18)
ax.set_xlabel("날짜", fontsize=12)
ax.set_ylabel("매출액 (원)", fontsize=12)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x/1e6:.0f}백만"))
ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%m/%d"))
ax.set_facecolor("#f8fafc")
fig.patch.set_facecolor("white")
ax.grid(linestyle="--", alpha=0.5)
ax.spines[["top","right"]].set_visible(False)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(folder, "02_일별_매출추이_꺾은선그래프.png"), dpi=150, bbox_inches="tight")
plt.close()
print("02_일별_매출추이_꺾은선그래프.png 저장 완료")

# ── 3. 상품별 판매 비율 파이차트 ────────────────────────────────
product = df.groupby("상품명")["수량"].sum().sort_values(ascending=False)

PIE_BLUES = [
    "#1e40af","#1d4ed8","#2563eb","#3b82f6","#4f96f7",
    "#60a5fa","#74b3fb","#93c5fd","#a8d4fe","#bfdbfe"
]

fig, ax = plt.subplots(figsize=(10, 8))
wedges, texts, autotexts = ax.pie(
    product.values,
    labels=product.index,
    autopct="%1.1f%%",
    colors=PIE_BLUES,
    startangle=90,
    pctdistance=0.78,
    wedgeprops=dict(edgecolor="white", linewidth=2)
)
for t in texts:     t.set_fontsize(11); t.set_color("#1e3a8a"); t.set_fontweight("bold")
for t in autotexts: t.set_fontsize(9);  t.set_color("white");   t.set_fontweight("bold")
ax.set_title("상품별 판매 비율 (수량 기준)", fontsize=17, fontweight="bold", pad=20)
fig.patch.set_facecolor("white")
plt.tight_layout()
plt.savefig(os.path.join(folder, "03_상품별_판매비율_파이차트.png"), dpi=150, bbox_inches="tight")
plt.close()
print("03_상품별_판매비율_파이차트.png 저장 완료")
