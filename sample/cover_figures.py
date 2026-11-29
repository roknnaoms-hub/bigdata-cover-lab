"""제조공정 사례의 학습 면적 분포와 시험 혼동행렬을 표지용 SVG로 저장한다.

이 파일과 manufacturing.py, steel_faults.csv를 같은 폴더에 두고 실행한다.
출력은 이 파일이 있는 폴더에 저장한다. 모형 훈련과 본문 그래프 생성도 함께 수행된다.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import math
import os
import runpy

BACKGROUND = "#102d38"
MINT = "#7de1c7"
WHITE = "#f4f7ee"
LIGHT = "#c0d6d4"
GRID = "#32515a"
FONT = "'Noto Sans CJK KR','Malgun Gothic','Apple SD Gothic Neo',sans-serif"

def text(x, y, label, size=8, fill=WHITE, weight=400, anchor="start"):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(str(label))}</text>')

def line(x1, y1, x2, y2, color=GRID, width=0.65):
    return (f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width}"/>')

def rect(x,y,w,h,color):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}"/>'

def dot(x,y,r,color):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}"/>'

def tile_color(fraction):
    lo=(34,64,75)
    hi=(125,225,199)
    return "#" + "".join(f"{round(a+(b-a)*fraction):02x}" for a,b in zip(lo,hi))

def chart_pair(labels, area, cm):
    """면적 분위수는 학습 부분에서, 오분류 건수는 보관한 시험 부분에서 계산한 값을 받는다."""
    cell=22.0
    ys=[68+cell*i for i in range(len(labels))]
    x_area=94
    x_heat=305
    keys=list("ABCDEFG")
    def map_area(value):
        return x_area+(math.log10(float(value))-1)/3.2*146
    parts=[rect(0,0,461,262,BACKGROUND),
           text(0,14,"결함 면적 분포",14,WHITE,700),
           text(0,32,"학습 1,552건  ·  단위 픽셀",8.5,LIGHT),
           text(272,14,"실제 유형과 예측 유형",14,WHITE,700),
           text(272,32,"시험 389건  ·  단위 건",8.5,LIGHT),
           line(254,0,254,244)]
    for val in [10,100,1000,10000]:
        x=map_area(val)
        parts.extend([line(x,53,x,ys[-1]+11),text(x,ys[-1]+29,f"{val:,}",7.8,LIGHT,anchor="middle")])
    for i,(name,key,y) in enumerate(zip(labels,keys,ys)):
        parts.extend([text(0,y+3,key,8.1,MINT,700),text(12,y+3,name,9.2,WHITE),
                      line(x_area,y,242,y,"#294753",0.6)])
        low,mid,high=(map_area(area.loc[name,q]) for q in [0.25,0.5,0.75])
        parts.extend([line(low,y,high,y,MINT,3.2),dot(mid,y,3.4,"#ffd68a"),
                      text(x_heat-10,y+3,key,8.3,LIGHT,700,"middle")])
        total=cm[i,:].sum()
        for j,count in enumerate(cm[i,:]):
            x=x_heat+j*cell
            frac=count/total
            parts.extend([rect(x,y-cell/2,cell-1.15,cell-1.15,tile_color(frac)),
                          text(x+cell/2-0.5,y+3,int(count),8.7,
                               BACKGROUND if frac>0.42 else WHITE,
                               700 if i==j else 400,"middle")])
    for j,key in enumerate(keys):
        parts.append(text(x_heat+j*cell+cell/2-0.5,ys[-1]+29,key,8.2,LIGHT,700,"middle"))
    parts.extend([text(0,251,"점 중앙값  ·  선 25~75백분위  ·  로그 눈금",8.2,LIGHT),
                  text(272,251,"행 실제  ·  열 예측  ·  밝기 행 내 비율",8.2,LIGHT)])
    return "\n".join(parts)

if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    os.chdir(folder)
    analysis=runpy.run_path(str(folder/"manufacturing.py"))
    diagram=chart_pair(analysis["labels"], analysis["area"], analysis["cm"])
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="161mm" height="91.5mm" '
         f'viewBox="0 0 461 262">\n{diagram}\n</svg>')
    (folder/"cover_figures.svg").write_text(svg,encoding="utf-8")
    print("표지 그래프 저장",folder/"cover_figures.svg")
