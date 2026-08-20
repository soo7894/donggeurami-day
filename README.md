# 동그라미의 하루

손그림 원작의 분위기를 살려 만든 모바일 세로 스크롤 4컷 만화입니다.

## 로컬에서 보기

별도 설치나 빌드 없이 `index.html`을 열면 됩니다. 로컬 서버를 쓰려면:

```powershell
python -m http.server 4173
```

브라우저에서 `http://localhost:4173`을 엽니다.

## GitHub Pages

정적 파일만 사용하므로 저장소의 **Settings → Pages → Deploy from a branch**에서 배포할 수 있습니다. 브랜치를 `main`, 폴더를 `/ (root)`로 선택합니다.

## 파일

- `assets/episode-01-v2.png`: 현재 공개용 4컷 선화
- `assets/episode-01.png`: 수정 전 공개용 4컷 선화
- `assets/original-sketch.png`: 최초 손그림 원작 보관본
- `assets/original-sketch-faithful.png`: 원본 픽셀만 사용한 무변형 복원본
- `assets/original-sketch-ai-restored.png`: 생성형 복원 참고본
- `assets/episode-01-original-traced-v2.png`: 원작 표정과 빠른 손동작을 반영한 현재 선화본
- `assets/episode-01-original-captioned.png`: 무료 Gaegu 글꼴로 멘트를 합성한 공유용 완성 이미지
- `assets/font-samples.png`: SIL OFL 1.1 무료 한글 글씨체 5종 비교표
- `assets/font-samples/`: 비교표에 사용한 공식 글꼴 파일과 각 라이선스 원문
- `assets/ssoo-smile-signature.png`: 작가가 선택한 원본 손그림 서명
- `assets/ssoo-smile-signature-mark.png`: 모든 컷 오른쪽 아래에 넣는 투명 서명 마크
- `assets/instatoon/warm/`: 밝은 크림 질감의 정사각형 인스타툰 업로드용 4장
- `assets/instatoon/sage/`: 세이지 질감의 정사각형 인스타툰 비교용 4장
- `assets/instatoon/preview-warm.jpg`: 밝은 크림 버전 4장 미리보기
- `assets/episode-01-original-traced.png`: 수정 전 원작 선화본
- `assets/episode-01-original-pixels.png`: 원본 픽셀을 직접 추출한 보존용 네 컷
- `index.html`: GitHub Pages 첫 화면에서 원작 선화본으로 연결
- `digital.html`, `styles.css`, `script.js`: 디지털 연출본 웹툰 뷰어
- `original.html`: 원작 멘트를 손글씨체로 배치한 선화본 및 원본 아카이브 페이지
- `THIRD_PARTY_NOTICES.md`: 사용한 무료 글꼴의 출처와 라이선스 안내
