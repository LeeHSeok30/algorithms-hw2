# 과제2 · 에이전트와 함께 만드는 URL 단축기

2026-2 **고급알고리즘**(SIT2001-01) 과제2 완성본입니다. 직접 구현한
개별 체이닝과 선형 탐지 해시 테이블을 같은 URL 단축기에 바꿔 끼우고,
같은 키와 같은 크기에서 탐색 비용을 비교합니다.

- 과제 안내: [lec-algorithm.github.io/lecture/article/hw2-2026](https://lec-algorithm.github.io/lecture/article/hw2-2026/)
- 수업 슬라이드: [lec-algorithm.github.io/lecture/slides/hw2-2026](https://lec-algorithm.github.io/lecture/slides/hw2-2026/)
- 해시 테이블 복습: [주제 08 해시 테이블](https://lec-algorithm.github.io/lecture/course/topic-08-hashing/)

## 실행하기

1. Codespaces 터미널에서 `make test`를 실행합니다.
2. `make experiment`로 비교 실험과 그래프를 다시 만듭니다.
3. `make serve`로 서버를 띄운 뒤 포트 8000을 엽니다.
4. 첫 화면의 **충돌 시연 데이터 넣기**를 누르고 `/table`에서 빨간 체인과
   주황 탐지 경로를 확인합니다.

## 실제 충돌 시연

![같은 시작 칸에서 개별 체이닝과 선형 탐지가 다르게 충돌을 처리하는 결과](docs/collision-demo.svg)

같은 URL 세 개가 같은 시작 칸에 도착합니다. 빨간색은 한 칸에 연결된 체인이고,
주황색은 선형 탐지가 다음 빈 칸으로 이동한 경로입니다. 각 URL의 **호너 계산**을
펼치면 마지막 값이 시작 칸과 같은지도 확인할 수 있습니다.

## 들어 있는 것

| 파일 | 하는 일 |
| --- | --- |
| `SPEC.md` | 명세 틀. 에이전트가 초안을 쓰고 **본인이 고칩니다** |
| `src/` | base62, 두 해시 테이블, 단축기, 웹 서버 |
| `tests/` | 경계 사례, 순환 탐지, 만석 테이블, 서버 테스트 |
| `experiments/` | 비교 실험, CSV 결과와 SVG 그래프 |
| `tools/catchup.sh` | 수업 중 놓친 단계를 따라잡는 스크립트 |
| `Makefile` | `make test` · `make serve` · `make experiment` |

웹 화면은 두 방식에 같은 URL을 넣습니다. `/table`은 호너 해시의 마지막 값,
체이닝의 연결 리스트, 선형 탐지의 시작 칸과 실제 탐지 경로를 함께 표시합니다.

## 명령

컨테이너 안(Codespaces 터미널)에서 실행합니다.

| 하고 싶은 것 | 명령 |
| --- | --- |
| 테스트 | `make test` |
| 웹 서버 (포트 8000) | `make serve` |
| 충돌 실험 | `make experiment` |
| 놓친 단계 따라잡기 | `sh tools/catchup.sh <단계 번호>` |

외부 라이브러리는 쓰지 않습니다. Python 표준 모듈만으로 충분합니다.

## 실험 조건

- 테이블 크기 M = 4096
- 적재율 0.1부터 0.9까지
- 같은 무작위 URL과 같은 삽입 순서
- 각 적재율 10회 반복 평균
- 체이닝은 비교한 노드 수, 선형 탐지는 들여다본 칸 수

결과 파일은 `experiments/results.csv`와
`experiments/comparison.svg`입니다.

수업 6단계의 개별 체이닝 기준 실험(α=0.25~4)은
`experiments/chaining_baseline.csv`와 `experiments/chaining_baseline.svg`에 따로
저장합니다.

## 로컬에서 하기

```sh
git clone https://github.com/LeeHSeok30/algorithms-hw2.git
cd algorithms-hw2
docker compose up -d
docker compose exec lab bash
```

**이후 모든 `docker compose` 명령은 이 폴더에서 칩니다.**

