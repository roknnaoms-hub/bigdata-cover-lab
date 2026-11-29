# 빅데이터분석기사 필기·실기 통합교재 — 표지 그래프 직접 재현하기

오명섭 지음 · 한국사이버리터러시연구원(KCLI) · 2027년 시험 대비

**[표지 그래프 실습 사이트](https://roknnaoms-hub.github.io/bigdata-cover-lab/)** · **[실습 ZIP 내려받기](https://roknnaoms-hub.github.io/bigdata-cover-lab/cover-lab.zip)**

강판 표면에서 이미 확인된 결함을 일곱 유형으로 분류합니다. 교재 316~325쪽의 제조공정 사례를 실행해 표지에 실린 면적 분포와 혼동행렬을 재현할 수 있습니다.

[![두 그래프가 실린 2027년 대비 교재 앞표지](assets/book-cover.webp)](https://roknnaoms-hub.github.io/bigdata-cover-lab/)

## 실행

실습 ZIP의 압축을 모두 푼 뒤 `cover_figures.py`가 있는 폴더에서 실행하세요. 이 저장소 전체를 내려받은 경우 `sample` 폴더에서 실행하세요. 재현 환경은 Python 3.12.14입니다.

```sh
python -m pip install -r requirements.txt
python cover_figures.py
```

입력 CSV가 들어 있어 패키지 설치 후에는 오프라인으로 실행할 수 있습니다.

| 결과 파일 | 읽는 방법 |
| --- | --- |
| `class_area.png` | 학습 1,552건의 유형별 건수와 면적 분포. 점은 중앙값, 선은 25~75백분위입니다. |
| `confusion.png` | 시험 389건에 대한 실제 유형(행)과 예측 유형(열). 대각선 합은 정분류 307건입니다. |
| `cover_figures.svg` | 면적 분포와 혼동행렬을 한 장으로 묶은 벡터 그림입니다. |

시험 표본에서 정확도 78.92%, macro-F1 0.8079를 얻습니다. 전체 콘솔 출력은 [기준 실행결과](sample/expected-results.txt)와 대조할 수 있습니다.

## 출처와 이용 안내

강판 데이터는 Buscema, Terzi & Tastle(2010)의 [Steel Plates Faults](https://doi.org/10.24432/C5J88N)이며 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)이 적용됩니다. [CSV 배포본](https://github.com/iamMPAI/Steel-plates-faults/blob/main/stell-faults.csv)의 파일명만 변경했습니다. 표지·교재 설명·코드의 저작권은 각 권리자에게 있습니다. 공개 예제 코드는 개인 학습을 위해 내려받아 실행할 수 있습니다. [실습 파일 안내](sample/읽어보기.txt)
