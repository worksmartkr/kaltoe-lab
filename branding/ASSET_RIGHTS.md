# 디자인 자산 기록

2026-12-10 개편. 법적 무위험 또는 독점 저작권을 보증하는 문서가 아니다.

- `editorial/*.png`: OpenAI 내장 이미지 생성 도구로 제작한 가상 인물/업무 장면. 특정 인물의 사진이나 유명인 참조를 입력하지 않았다. 생성 프롬프트는 `editorial/assets.json`에 보관한다. 생성물의 이용은 적용되는 서비스 약관 및 제3자 권리에 따른다. https://openai.com/policies/terms-of-use/
- `fonts/Pretendard-*.woff2`: Pretendard v1.3.9 원본, SIL Open Font License 1.1. 원본 라이선스를 `fonts/OFL.txt`에 포함했다. https://github.com/orioncactus/pretendard/tree/v1.3.9
- 레이아웃, 제목, 표/코드 예시는 이 프로젝트의 HTML/CSS 및 JSON으로 구성한다. 생성된 사진에 한글 제목을 굽지 않아 오탈자를 수정할 수 있다.
- 이번 개편에는 Microsoft/OpenAI의 공식 로고 파일을 포함하지 않는다. 제품명은 해당 제품의 활용법을 설명하는 텍스트로만 표기한다. 초기 시안의 AI 생성 Excel 형태는 배포 자산에 사용하지 않는다.
- Microsoft 로고·앱 아이콘: 별도 허가 범위를 확인하지 않은 채 장식용으로 추가하지 않는다. https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks
- OpenAI 로고: 사용 조건과 변형/브랜드 혼동 제한을 확인해야 한다. https://openai.com/brand/
- 기존 `branding/work`의 과거 자산은 이번 제작·라이선스 검토 범위와 구분한다.
- `profile/kaltoe-magazine-20261210.png`: OpenAI 내장 이미지 생성 도구로 제작한 매거진 스타일 한글 로고. 사용자가 선택했으며 상표 등록 가능성이나 독점성은 별도 확인 대상이다.
- `music/01.m4a`~`05.m4a`: `music.py`에서 음표·리듬·파형을 직접 합성한 고정 배경음 5곡. 외부 녹음·샘플·가요 파일을 사용하지 않았다. 곡 목록과 제작 정보는 `music/tracks.json`에 보관한다. 제3자 권리와의 우연한 유사성까지 법적으로 보증하는 것은 아니다.

일반 사진 게시물에 인스타 라이브러리 음악을 추가하는 것은 현재 자동 게시 코드에 포함하지 않는다. Meta Audio API는 릴스용이며 Instagram Login 연결은 지원하지 않는다. https://developers.facebook.com/documentation/instagram-platform/content-publishing/audio-api

배포 전에는 실제 렌더 결과에서 로고처럼 보이는 임의 표시나 유명인 유사성을 검토한다. 캡션에 가상 인물 및 AI 이미지 사용 사실을 안내한다.
