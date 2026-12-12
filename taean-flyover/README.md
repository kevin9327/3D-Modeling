# 태안 진산 펜션마을 조감도 (Taean Jinsan seaside flyover)

충남 태안군 남면 몽산리 469-17 (진산2길 195, 하늬바람펜션) 일대 섬의 펜션들을
실제 위성사진 위에 3D로 올려 만든 시네마틱 드론 조감도 영상입니다.

- 하늬바람펜션 / 바다향기펜션 / 노을빛진산펜션 + 섬의 나머지 건물
- 서해 일몰(골든아워) 조명, 반사되는 바다·갯벌, 창문 불빛, 블룸·틸트시프트·컬러그레이딩
- 갈매기, 방조제 도로를 달리는 차
- 16:9 (X / 유튜브) + 9:16 (릴스 / 쇼츠 / 틱톡) 두 가지 버전

결과물: `out/taean_jinsan_flyover_16x9.mp4`, `out/taean_jinsan_flyover_9x16.mp4`

## 만드는 방법

```bash
pip install numpy pillow opencv-python-headless
npm install                      # three.js + Pretendard 폰트
python3 prep.py                  # 위성 타일 다운로드 → build/ (지면 텍스처, 바다 마스크, 메타데이터)
node render.mjs 1920 1080 out/taean_jinsan_flyover_16x9.mp4
node render.mjs 1080 1920 out/taean_jinsan_flyover_9x16.mp4
```

미리보기: `node server.mjs` 후 `http://localhost:8765/?play` (해당 시점: `?t=12`, 글자 없이: `?clean`).
`node snap.mjs 3,12,24 1280 720` 은 지정한 시점의 스틸 이미지를 `build/` 에 저장합니다.

## 구성

| 파일 | 역할 |
|---|---|
| `prep.py` | Esri World Imagery 타일(z17/z18) 다운로드·색보정, 바다/연못 마스크, 주변 농가 지붕 자동 검출 |
| `scene/main.js` | Three.js 장면: 지면, 바다 셰이더, 건물(위성사진에서 위치·방향을 따서 배치), 나무, 차, 갈매기, 카메라 경로, 후처리 |
| `scene/index.html` | 자막·핀 라벨(HTML 오버레이) |
| `render.mjs` | 헤드리스 Chromium에서 프레임을 결정적으로 렌더 → ffmpeg로 H.264 인코딩 |

건물 배치는 위성사진과 네이버 지도 항공사진을 보고 직접 잡은 것이라 실제 건물의 층수·지붕 모양과
다를 수 있습니다(`BUILDINGS` 배열에서 위치 `px/py`, 크기, 방향, 층수, 지붕색을 수정).

위성영상 © Esri, Maxar, Earthstar Geographics. 영상에 출처 표기가 들어가 있습니다.
