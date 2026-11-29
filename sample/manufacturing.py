# # 강판 표면 결함의 검사 유형 분류
# 오명섭 · 한국사이버리터러시연구원 | 제조 데이터 분석 사례 실습
# 
# 한 행은 결함이 이미 확인된 관측 한 건이다. 원본 CSV와 스크립트를 같은 폴더에 둔 뒤 해당 폴더에서 python manufacturing.py 를 실행한다. 표와 그림은 단일 분할의 재현 결과이다. 주조 논문에서 사용한 자료와는 별개이다.
# 
# 데이터 출처 ・ M. Buscema, S. Terzi & W. Tastle (2010), *Steel Plates Faults*. UCI Machine Learning Repository. https://doi.org/10.24432/C5J88N (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). CSV 배포본은 https://github.com/iamMPAI/Steel-plates-faults/blob/main/stell-faults.csv 에서 받았다. 데이터 값은 그대로 두고 배포 파일명만 바꾸었다. 원자료의 K_Scatch 철자를 유지한다.

from pathlib import Path
import hashlib
import sys
import numpy as np
import pandas as pd
import sklearn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, classification_report
def display(*frames):
    for frame in frames:
        print(frame.to_string())

print("Python", sys.version.split()[0], "| pandas", pd.__version__, "| numpy", np.__version__,
      "| scikit-learn", sklearn.__version__, "| matplotlib", matplotlib.__version__)
file = Path("steel_faults.csv")
digest = hashlib.sha256(file.read_bytes()).hexdigest()
assert digest == "315b45ecd2b7ab441335dc83efa0daed49eb97e6eee59f9612b4b7a1048aeb03"
df = pd.read_csv(file)
labels = ["Pastry", "Z_Scratch", "K_Scatch", "Stains", "Dirtiness", "Bumps", "Other_Faults"]
Y = df[labels]
X = df.drop(columns=labels)
assert X.shape == (1941, 27)
assert np.isfinite(X.to_numpy()).all() and not X.duplicated().any()
assert Y.isin([0, 1]).all().all() and Y.sum(axis=1).eq(1).all()
assert X["Pixels_Areas"].gt(0).all()
y = Y.idxmax(axis=1)
print("X", X.shape, "| labels", Y.shape, "| missing", df.isna().sum().sum(),
      "| duplicate rows", df.duplicated().sum())
display(y.value_counts().rename("n").to_frame())

# ## 탐색과 시험 표본 격리
# 클래스별 비율을 유지해 학습·시험을 나눈다. 형상 분포와 모델 개발에는 학습 부분을 사용한다. 절대 Y 좌표는 코일 내 위치와 생산 배치를 대리할 수 있어 제외한다. 두 Y 좌표의 차이는 형상 변수 Y_Perimeter 등과 구분해 두고 여기서는 추가하지 않는다.

seed = 42
X = X.drop(columns=["Y_Minimum", "Y_Maximum"])
xa, xt, ya, yt = train_test_split(X, y, test_size=0.20, stratify=y, random_state=seed)
support = pd.DataFrame({"train": ya.value_counts(), "test": yt.value_counts()}).loc[labels]
area = xa["Pixels_Areas"].groupby(ya).quantile([0.25, 0.5, 0.75]).unstack().loc[labels]
print("train", len(xa), "test", len(xt), "features", xa.shape[1])
display(support, area)

plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10, "axes.spines.top":False,
                     "axes.spines.right":False, "figure.facecolor":"white"})
colors = ["#26495e" if name != "Dirtiness" else "#ad542b" for name in labels]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.0, 3.25), gridspec_kw={"width_ratios":[1.1, 1]})
positions = np.arange(len(labels))
bars = ax.barh(positions, support["train"], color=colors, height=0.55)
ax.bar_label(bars, padding=3, fontsize=9)
ax.set_yticks(positions, labels); ax.invert_yaxis()
ax.set_xlabel("Training records"); ax.set_xlim(0, support["train"].max()*1.19)
bx.hlines(positions, area[0.25], area[0.75], linewidth=3.5, color="#75a6a1")
bx.scatter(area[0.5], positions, s=22, color="#163e4d", zorder=3, label="Median")
bx.set_xscale("log"); bx.set_ylim(ax.get_ylim()); bx.set_yticks(positions, [])
bx.set_xlabel("Area (pixels, log scale)"); bx.legend(frameon=False, loc="upper right", fontsize=8)
for a in (ax, bx):
    a.grid(axis="x", linewidth=0.45, color="#d2d9de"); a.set_axisbelow(True)
fig.tight_layout(w_pad=1.5)
fig.savefig("class_area.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ## 학습과 독립 평가
# 최빈 클래스 기준모형과 난수 시드가 고정된 랜덤 포레스트를 비교한다. 학습 부분에서만 층화 5겹 교차검증을 수행하고, 설정을 바꾸지 않은 채 시험 표본을 한 번 평가한다. 예측점수 0.65 미만을 추가 검토 대상으로 삼는 규칙은 성능 확인 전 정한 설명용 규칙이다.

base = DummyClassifier(strategy="most_frequent")
forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=2,
                                max_features="sqrt", class_weight="balanced_subsample",
                                random_state=seed, n_jobs=1)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
scores = cross_val_score(forest, xa, ya, cv=cv, scoring="f1_macro")
print("CV macro-F1 folds", scores.round(3), "mean", round(scores.mean(), 3),
      "sample SD", round(scores.std(ddof=1), 3))
models = {"Most frequent": base, "Random forest": forest}
rows = []
for name, model in models.items():
    model.fit(xa, ya)
    pred = model.predict(xt)
    rows.append((name, accuracy_score(yt, pred), f1_score(yt, pred, average="macro")))
summary = pd.DataFrame(rows, columns=["model", "accuracy", "macro_F1"]).set_index("model")
display(summary.round(4))
pred = forest.predict(xt)
cm = confusion_matrix(yt, pred, labels=labels)
report = pd.DataFrame(classification_report(yt, pred, labels=labels, output_dict=True, zero_division=0)).T
display(report.loc[labels].round(3))

fig, ax = plt.subplots(figsize=(6.4, 4.25))
fractions = cm / cm.sum(axis=1, keepdims=True)
cmap = LinearSegmentedColormap.from_list("steel", ["#f3f6f6", "#87b4ae", "#154753"])
ax.imshow(fractions, cmap=cmap, vmin=0, vmax=1, aspect="auto")
short = ["Pastry", "Z_Scratch", "K_Scatch", "Stains", "Dirtiness", "Bumps", "Other"]
ax.set_xticks(range(7), short, rotation=28, ha="right", rotation_mode="anchor")
ax.set_yticks(range(7), short)
ax.set(xlabel="Predicted class", ylabel="Observed class")
for i, j in np.ndindex(cm.shape):
    ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=11,
            color="white" if fractions[i,j] > 0.58 else "#172e39")
for sp in ax.spines.values(): sp.set_visible(False)
ax.tick_params(length=0)
fig.tight_layout()
fig.savefig("confusion.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ## 검사자의 추가 검토
# 나무들이 계산한 최고 클래스 점수를 기준으로 시험 표본을 두 집단으로 나눈다. 이 점수를 개별 예측의 정답 확률로 보장할 수 없다. 추가 검토군의 모형 오답 수는 검사자가 모두 바로잡았다는 의미가 아니다.

score = forest.predict_proba(xt).max(axis=1)
review = score < 0.65
correct = pred == yt.to_numpy()
decision = pd.DataFrame({"group":np.where(review, "Review", "Retain"),
                         "correct":correct})
routing = decision.groupby("group").correct.agg(["size", "sum", "mean"])
routing["errors"] = routing["size"] - routing["sum"]
display(routing)
assert len(yt) == cm.sum() and correct.sum() == cm.trace()
assert routing["errors"].sum() == (~correct).sum()
print("Confusion matrix (rows = observed, columns = predicted)")
print(pd.DataFrame(cm, index=labels, columns=labels).to_string())
