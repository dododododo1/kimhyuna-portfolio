# 글쓰는 마케터, 김현아 — 포트폴리오

마케터·에디터 김현아의 공개 포트폴리오 사이트. 정적 HTML/CSS/JS로 만들었고 Vercel 무료 플랜으로 배포합니다.

- 운영 주소: https://kimhyuna-portfolio.vercel.app
- 원본: 공개 노션 페이지 `글쓰는 마케터, 김현아` (`3cf0fab23bb245cabde47b5f91b632f5`)의 소개·경력 21건·활동 7건·작업 사례·포트폴리오 18건(이미지 35장)·연결 링크 7개·연락처를 그대로 옮겼습니다.

## 구성

| 파일 | 역할 |
| --- | --- |
| `index.html` | 정적 페이지 (`build.py`가 `content.json`으로 생성) |
| `style.css` | 에디토리얼 디자인 스타일 (반응형·모달·필터) |
| `app.js` | 카테고리 필터, 포트폴리오 상세 모달, 모바일 메뉴, 스크롤 표시 |
| `content.json` | 노션에서 추출한 원본 콘텐츠 스냅샷 |
| `build.py` | `content.json` → `index.html` 생성 스크립트 |
| `assets/img/` | 최적화한 WebP 이미지(상세)와 썸네일(`thumb/`) |
| `assets/attachment5-jaco-wadiz.docx` | 노션 첨부파일(자코 친환경가방) |
| `vercel.json` | 캐시 헤더·clean URL 설정 |

## 수정 방법

1. `content.json`을 고치거나 `build.py`의 문구를 수정합니다.
2. `python3 build.py`로 `index.html`을 다시 만듭니다.
3. 커밋 후 `main`에 푸시하면 Vercel이 자동으로 배포합니다.

## 배포

GitHub `dododododo1/kimhyuna-portfolio` 저장소와 Vercel 프로젝트 `kimhyuna-portfolio`가 Git 연동되어 있습니다. 커밋 이메일은 `6444270@gmail.com`으로 맞춥니다.
