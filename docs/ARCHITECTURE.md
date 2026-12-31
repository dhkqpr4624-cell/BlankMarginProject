# 구조

TypeScript + Vite + Three.js. UI는 DOM으로 직접 그린다(React는 쓰지 않았다. 화면 수가 적고 첫 로딩을 줄이기 위해서다).

| 폴더 | 역할 |
|---|---|
| `src/core` | 상태, 저장, 소리, 공용 함수 |
| `src/render` | 렌더러, 후처리, 스프라이트, 입자 |
| `src/world` | 맵 빌더(명령형 DSL → 3D 메시, 충돌, 길 찾기), 탐험 장면 |
| `src/battle` | `logic.ts` 규칙(순수 함수, DOM 없음), `view.ts` 연출, `autoplay.ts` 시험용 |
| `src/edu` | 문제 선택, 채점, 기록, CSV |
| `src/ui` | 입력 층, 대화, 문답, 메뉴 |
| `src/data` | 지역, 맵, 인물, 기술, 적, 이야기, 부탁, 문제 |
| `src/game.ts` | 진행 관리와 장면 재생기 |
| `tools/art`, `tools/audio` | 모든 PNG와 MP3를 만드는 Python 코드 (`npm run assets`) |

## 전투 흐름
`Battle.advance()`가 다음 차례를 주고, `act / insight / foe`가 사건 목록(`Ev[]`)을 돌려준다. 화면은 그 목록을 재생할 뿐이라 같은 규칙으로 화면 없이 수천 판을 돌릴 수 있다.

## 장면 스크립트 (`src/data/story.ts`)
`인물:표정| 대사`, `인물?| 동료일 때만`, `인물!| 동료가 아닐 때만`, `*| 해설`, `@join`, `@battle`, `@battle!`(보스), `@music`, `@white`, `@time`, `@give` 등.

## 문제 원본 형식 (`tools/content/<과목>.txt`)
`학년|단원|학습 목표|난이도|유형|문제|보기;…|정답|풀이|힌트|태그|검산식|그림`
- 유형: `mc`(첫 보기가 정답, 화면에서 섞임), `num`, `tf`, `order`(바른 순서로 적기), `match`(`왼쪽=오른쪽`), `short`(정답을 `/`로 구분)
- 검산식을 적으면 빌드할 때 정답과 비교한다.
- 그림: `rect:가로,세로` `tri:밑변,높이` `circle:반지름` `box:가로,세로,높이` `circuit:ser|par`
- 태그는 문이나 인물 대화가 어울리는 문제를 고를 때 쓴다.

## 저장
`localStorage`의 `blankmargin.save.<칸>`과 `blankmargin.settings`. 불러올 때 구조를 검사하고, 모르는 아이템은 버린다.

## 개발용 주소
`?dev`를 붙이면 `window.__bm`으로 내부 상태에 접근할 수 있다. 자동 검사(`tests/*.mjs`)가 사용한다.
