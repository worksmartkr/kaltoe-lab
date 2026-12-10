"""2월분 게시물 30개 생성 → queue/work/047~076_*.json (주제별 디자인 적용)"""
import json
from pathlib import Path

H_EX = ["엑셀", "엑셀꿀팁", "엑셀함수", "업무자동화", "직장인꿀팁", "사무직", "칼퇴", "생산성"]
H_AI = ["AI활용", "챗GPT", "프롬프트", "업무자동화", "직장인꿀팁", "사무직", "칼퇴", "생산성"]
H_OF = ["오피스팁", "업무자동화", "직장인꿀팁", "사무직", "칼퇴", "생산성", "컴퓨터꿀팁"]


def S(h, b, **k):
    d = {"heading": h, "body": b}
    d.update(k)
    return d


def sheet(cols, rows, fx=None, hl=(), bad=(), warn=()):
    v = {"type": "sheet", "cols": cols, "rows": rows}
    if fx: v["fx"] = fx
    if hl: v["hl"] = [list(x) for x in hl]
    if bad: v["bad"] = [list(x) for x in bad]
    if warn: v["warn"] = [list(x) for x in warn]
    return v


code = lambda label, text: {"type": "code", "label": label, "text": text}
path = lambda *s: {"type": "path", "steps": list(s)}
checks = lambda *items: {"type": "checks", "items": [{"icon": i, "text": t} for i, t in items]}
chat = lambda me, ai: {"type": "chat", "messages": [{"role": "me", "text": me}, {"role": "ai", "text": ai}]}

P = []
H_PPT = H_OF + ["PPT", "파워포인트"]
H_WIN = H_OF + ["윈도우단축키", "단축키"]
H_OL = H_OF + ["아웃룩", "메일정리"]
H_WD = H_OF + ["워드", "문서작성"]

P.append(("047_flash_fill", dict(topic="빠른 채우기", cover=dict(kicker="EXCEL | 입력", title="수식 없이\n*Ctrl+E*\n한 방에", subtitle="빠른 채우기로 텍스트 쪼개고 합치기",
  visual=sheet(["A", "B"], [["메일", "이름"], ["minsu@abc.com", "minsu"], ["jieun@abc.com", "jieun"], ["junho@abc.com", "junho"]], hl=[(1, 1), (2, 1), (3, 1)])),
  slides=[S("예시 하나만 쓰기", "옆 칸에 원하는 결과를 하나만 직접 써요. 메일 주소에서 아이디만 쓰는 식으로요.", icon="✍️"),
    S("Ctrl+E", "바로 아래 칸에서 Ctrl+E를 누르면 패턴을 읽어서 나머지를 채워줘요.", visual=code("단축키", "Ctrl + E")),
    S("합치기도 돼요", "'김' + '민수' → '김민수 님'처럼 여러 칸을 합친 모양도 예시만 주면 따라 해요.", icon="🧩"),
    S("결과는 값이에요", "수식이 아니라 값으로 들어가서 원본이 바뀌어도 따라 바뀌지 않아요. 고정 데이터에 쓰세요.", icon="⚠️"),
    S("안 되면 예시 하나 더", "패턴이 헷갈리면 두 번째 칸에도 예시를 쓰고 다시 Ctrl+E.", tip="데이터 → 빠른 채우기 메뉴로도 실행", icon="🔁")],
  caption="LEFT, MID, FIND 조합 짜느라 10분 쓰고 있었다면 😮‍💨\n예시 한 칸 쓰고 Ctrl+E면 끝나요.\n저장해두고 다음 명단 정리 때 써보세요!", hashtags=H_EX + ["빠른채우기"])))

P.append(("048_paste_special", dict(topic="선택하여 붙여넣기", cover=dict(kicker="EXCEL | 단축키", title="붙여넣기\n*제대로*\n하는 법", subtitle="값만, 서식만, 행·열 바꾸기",
  visual=checks(("🔢", "값만 붙여넣기"), ("🎨", "서식만 붙여넣기"), ("🔄", "행/열 바꿈"))),
  slides=[S("Ctrl+Alt+V", "복사한 뒤 Ctrl+Alt+V를 누르면 '선택하여 붙여넣기' 창이 떠요.", visual=code("단축키", "Ctrl + Alt + V")),
    S("값만 (V)", "수식은 빼고 결과 숫자만 붙여요. 다른 파일로 보낼 때 #REF! 걱정이 없어요.", icon="🔢"),
    S("서식만 (T)", "색·테두리·글꼴만 그대로 옮겨요. 표 양식을 맞출 때 편해요.", icon="🎨"),
    S("행/열 바꿈 (E)", "가로로 된 표를 세로로, 세로를 가로로 한 번에 돌려요.", icon="🔄"),
    S("연산하며 붙이기", "빈 칸에 1000을 복사하고 '나누기'로 붙이면 원 단위를 천 원 단위로 한 번에 바꿔요.", tip="창에서 괄호 안 글자 키로 바로 선택", icon="➗")],
  caption="붙여넣었더니 수식 깨지고 서식 엉망 된 적 있다면 😵\nCtrl+Alt+V 하나만 기억하세요.\n저장해두고 보고서 정리할 때 써보세요!", hashtags=H_EX + ["엑셀단축키"])))

P.append(("049_datedif", dict(topic="근속 기간 계산", cover=dict(kicker="EXCEL | 날짜", title="근속 기간\n*몇 년 몇 개월*\n자동 계산", subtitle="숨은 함수 DATEDIF",
  visual=sheet(["A", "B"], [["입사일", "근속"], ["2019-03-02", "7년 10개월"], ["2023-07-17", "3년 6개월"]], fx='=DATEDIF(A2,TODAY(),"y")', hl=[(1, 1), (2, 1)])),
  slides=[S("목록에 없는 함수", "DATEDIF는 함수 목록에 안 뜨지만 직접 입력하면 잘 작동해요.", icon="🕵️"),
    S("만 나이·근속 연수", "\"y\"는 꽉 찬 년 수를 구해요.", visual=code("년", '=DATEDIF(A2,TODAY(),"y")')),
    S("남은 개월 수", "\"ym\"은 년을 빼고 남은 개월 수예요.", visual=code("개월", '=DATEDIF(A2,TODAY(),"ym")')),
    S("한 칸에 합치기", "&로 이어 붙이면 '7년 10개월' 형태가 돼요.", visual=code("합치기", '=DATEDIF(A2,TODAY(),"y")&"년 "\n&DATEDIF(A2,TODAY(),"ym")&"개월"')),
    S("시작일이 더 늦으면", "시작일이 종료일보다 늦으면 #NUM! 오류가 나요. 날짜 순서를 확인하세요.", tip="총 일수는 \"d\", 총 개월은 \"m\"", icon="⚠️")],
  caption="근속 기간 손가락으로 세고 있었다면 🖐️\n함수 목록에도 없는 DATEDIF 하나면 자동 계산돼요.\n저장해두고 인사 자료 만들 때 써보세요!", hashtags=H_EX + ["DATEDIF"])))

P.append(("050_ai_prompt_formula", dict(topic="프롬프트 공식", cover=dict(kicker="AI TIPS | 프롬프트", title="AI 답변이\n*확 달라지는*\n4줄 공식", subtitle="역할·상황·요청·형식",
  visual=chat("너는 10년 차 마케터야. 신제품 출시 메일 제목 5개를 30자 이내로 표로 써줘", "| # | 제목 |\n| 1 | 출근길이 바뀌는 첫 경험 |\n| 2 | …")),
  slides=[S("1. 역할", "'너는 ○○ 전문가야'로 시작하면 말투와 깊이가 달라져요.", visual=code("역할", "너는 10년 차 인사담당자야.")),
    S("2. 상황", "누가, 왜 쓰는지 한 줄 알려주세요. 맥락이 없으면 뻔한 답이 나와요.", visual=code("상황", "신입 30명 대상 OT 안내야.")),
    S("3. 요청", "해달라는 걸 구체적으로. 개수·분량·말투를 숫자로 적어요.", visual=code("요청", "안내 메일을 5문장 이내로\n친근하게 써줘.")),
    S("4. 형식", "표, 글머리표, 단계별 등 원하는 모양을 정해주면 바로 붙여 쓸 수 있어요.", visual=code("형식", "제목 1줄 + 본문 + 준비물 목록")),
    S("통째로 복붙", "네 줄을 붙여서 보내면 끝. 결과가 아쉬우면 한 줄만 바꿔서 다시 물어보세요.", tip="ChatGPT·Claude·Gemini 어디서나 OK", icon="📋")],
  caption="AI한테 물어봤는데 뻔한 답만 나온다면 🤖\n역할·상황·요청·형식 4줄만 넣어보세요.\n저장해두고 다음 질문 때 그대로 써보세요!", hashtags=H_AI)))

P.append(("051_ppt_align", dict(topic="PPT 맞춤", cover=dict(kicker="PPT | 정렬", title="도형 간격\n*자로 재지*\n마세요", subtitle="맞춤·분배 기능 하나로 끝",
  visual=path("도형 서식", "맞춤", "가로 간격 동일하게")),
  slides=[S("여러 개 선택", "Shift를 누른 채 도형을 클릭하거나 드래그로 한꺼번에 선택해요.", icon="🖱️"),
    S("맞춤 메뉴", "도형 서식(또는 홈 → 정렬) → 맞춤에서 위쪽·가운데 맞춤을 골라요.", visual=path("홈", "정렬", "맞춤")),
    S("간격 똑같이", "'가로 간격을 동일하게'를 누르면 양 끝을 기준으로 사이 간격이 같아져요.", icon="↔️"),
    S("슬라이드 기준 가운데", "'슬라이드에 맞춤'을 체크하면 슬라이드 정가운데로 보낼 수 있어요.", icon="🎯"),
    S("자주 쓰면 빠른 실행", "맞춤 버튼을 우클릭 → 빠른 실행 도구 모음에 추가하면 한 번에 눌러요.", tip="Alt 누르면 단축 번호가 보여요", icon="⚡")],
  caption="도형 간격 눈대중으로 맞추다 30분 날렸다면 📐\n맞춤 → 간격 동일하게 한 번이면 끝이에요.\n저장해두고 다음 장표 만들 때 써보세요!", hashtags=H_PPT)))

P.append(("052_word_replace", dict(topic="워드 찾기 바꾸기", cover=dict(kicker="WORD | 편집", title="빈 줄 100개\n*한 번에*\n지우는 법", subtitle="찾기 및 바꾸기 특수 문자",
  visual=code("찾기 → 바꾸기", "^p^p  →  ^p")),
  slides=[S("Ctrl+H", "찾기 및 바꾸기 창을 열어요.", visual=code("단축키", "Ctrl + H")),
    S("빈 줄 지우기", "^p는 줄바꿈(단락)이에요. ^p^p를 ^p로 바꾸면 빈 줄이 사라져요.", visual=code("빈 줄", "찾을 내용: ^p^p\n바꿀 내용: ^p")),
    S("탭·공백 정리", "^t는 탭이에요. 복사해 온 글의 탭을 한 번에 공백으로 바꿀 수 있어요.", visual=code("탭", "찾을 내용: ^t\n바꿀 내용: (공백)")),
    S("서식도 바꿔요", "자세히 → 서식에서 '굵게'를 지정하면 굵은 글자만 찾아서 색을 바꿀 수 있어요.", icon="🎨"),
    S("모두 바꾸기 전에", "'다음 찾기'로 몇 개 확인한 뒤 '모두 바꾸기'를 누르세요.", tip="특수 문자 목록은 '자세히 → 특수 문자'", icon="👀")],
  caption="PDF에서 복사한 글, 빈 줄 하나씩 지우고 있었다면 🫠\nCtrl+H에 ^p^p → ^p 한 번이면 끝.\n저장해두고 다음 문서 정리 때 써보세요!", hashtags=H_WD)))

P.append(("053_outlook_delay", dict(topic="예약 전송", cover=dict(kicker="OUTLOOK | 메일", title="새벽 메일은\n*예약 전송*\n으로 보내세요", subtitle="배달 지연 설정 3단계",
  visual=path("옵션", "배달 지연", "보낼 시간 지정")),
  slides=[S("왜 예약 전송?", "밤에 쓴 메일을 바로 보내면 받는 사람도 부담이에요. 아침 9시에 도착하게 하세요.", icon="🌙"),
    S("메뉴 위치", "새 메일 → 옵션 → 배달 지연에서 '배달 시작 시간'을 체크해요.", visual=path("옵션", "배달 지연", "배달 시작 시간")),
    S("시간 고르고 보내기", "날짜·시간을 정하고 닫은 뒤 보내기. 보낼 편지함에서 기다려요.", icon="⏰"),
    S("새 아웃룩·웹", "새 Outlook은 보내기 옆 화살표 → '보내기 예약'으로 더 간단해요.", visual=path("보내기 ▾", "보내기 예약")),
    S("취소하고 싶으면", "보낼 편지함에서 메일을 열어 배달 지연을 끄거나 삭제하면 돼요.", tip="클래식 아웃룩은 PC가 켜져 있어야 발송", icon="↩️")],
  caption="밤 11시에 보낸 메일, 팀장님도 밤 11시에 봤어요 😅\n예약 전송으로 아침 9시에 도착하게 하세요.\n저장해두고 야근할 때 써보세요!", hashtags=H_OL)))

P.append(("054_win_clipboard", dict(topic="클립보드 기록", cover=dict(kicker="WINDOWS | 단축키", title="복사한 거\n*다시 꺼내는*\nWin+V", subtitle="클립보드 기록 켜는 법",
  visual=checks(("📋", "회의실 B-301"), ("📋", "kim@company.com"), ("📋", "2027년 2월 정산"))),
  slides=[S("Ctrl+V는 마지막 하나만", "여러 개 복사하면 앞에 복사한 건 사라져요. 왔다 갔다 복붙하는 이유죠.", icon="😩"),
    S("Win+V", "Win+V를 누르면 최근에 복사한 목록이 떠요. 골라서 클릭하면 붙여넣기.", visual=code("단축키", "Win + V")),
    S("처음엔 켜기", "처음 누르면 '켜기' 버튼이 나와요. 한 번만 켜두면 계속 기록돼요.", icon="🔛"),
    S("자주 쓰는 건 고정", "핀 아이콘을 누르면 재부팅해도 남아요. 계좌번호 대신 주소·서명 같은 걸 고정하세요.", icon="📌"),
    S("이모지도 여기서", "같은 창에서 이모지·특수기호도 바로 넣을 수 있어요.", tip="민감한 정보는 기록에서 지워두세요", icon="😀")],
  caption="창 왔다 갔다 하며 복붙 반복하고 있었다면 🔁\nWin+V 한 번이면 복사했던 게 다 나와요.\n저장해두고 오늘 바로 켜보세요!", hashtags=H_WIN)))

P.append(("055_ai_macro", dict(topic="AI로 매크로", cover=dict(kicker="AI TIPS | 엑셀", title="코딩 몰라도\n*매크로*\nAI가 짜줘요", subtitle="VBA 요청 프롬프트",
  visual=chat("엑셀에서 시트마다 A열 빈 행을 지우는 VBA 매크로 짜줘. 초보라 넣는 방법도 알려줘", "Sub 빈행삭제()\n  Dim ws As Worksheet\n  …")),
  slides=[S("원하는 동작을 그대로", "'어느 시트, 어느 열, 무엇을' 순서로 설명하면 돼요.", visual=code("프롬프트", "모든 시트에서 A열이 비어 있는\n행을 삭제하는 VBA 짜줘.")),
    S("넣는 방법도 같이", "'초보라 넣는 방법도 알려줘'를 붙이면 Alt+F11부터 단계별로 알려줘요.", icon="🧭"),
    S("실행 전 백업", "매크로는 Ctrl+Z로 되돌릴 수 없어요. 꼭 파일을 복사해두고 실행하세요.", icon="💾"),
    S("에러 나면 그대로 복붙", "오류 메시지와 노란 줄 코드를 그대로 붙여 넣으면 고쳐줘요.", visual=code("다시 요청", "이 줄에서 '런타임 오류 1004'가\n떠. 고쳐줘.")),
    S("저장은 .xlsm", "매크로가 든 파일은 '매크로 사용 통합 문서(.xlsm)'로 저장해야 해요.", tip="회사 기밀 데이터는 붙여넣지 마세요", icon="🗂️")],
  caption="매일 같은 작업 반복하는데 매크로는 어려워 보였다면 🤯\nAI한테 말로 설명하면 코드까지 짜줘요.\n저장해두고 반복 작업에 써보세요!", hashtags=H_AI + ["엑셀매크로", "VBA"])))

P.append(("056_text_funcs", dict(topic="LEFT MID RIGHT", cover=dict(kicker="EXCEL | 함수", title="글자\n*잘라내기*\n3총사", subtitle="LEFT · MID · RIGHT",
  visual=sheet(["A", "B"], [["코드", "지역"], ["SEO-2027-001", "SEO"], ["BUS-2027-014", "BUS"]], fx="=LEFT(A2,3)", hl=[(1, 1), (2, 1)])),
  slides=[S("LEFT: 앞에서", "앞에서부터 원하는 글자 수만큼 가져와요.", visual=code("LEFT", '=LEFT(A2,3) → "SEO"')),
    S("RIGHT: 뒤에서", "뒤에서부터 가져와요. 일련번호 끝자리에 딱이에요.", visual=code("RIGHT", '=RIGHT(A2,3) → "001"')),
    S("MID: 중간에서", "시작 위치와 글자 수를 정해서 가운데를 꺼내요.", visual=code("MID", '=MID(A2,5,4) → "2027"')),
    S("숫자로 바꾸기", "잘라낸 결과는 글자예요. 계산하려면 앞에 --를 붙여 숫자로 바꿔요.", visual=code("숫자", "=--MID(A2,5,4)")),
    S("길이가 들쭉날쭉하면", "FIND로 '-' 위치를 찾아 글자 수 대신 넣으면 길이가 달라도 돼요.", visual=code("FIND", '=LEFT(A2,FIND("-",A2)-1)'), tip="간단한 건 Ctrl+E 빠른 채우기도 OK")],
  caption="코드에서 앞 3글자만 필요할 때 하나씩 지우고 있었다면 ✂️\nLEFT·MID·RIGHT 3개면 다 잘라낼 수 있어요.\n저장해두고 데이터 정리 때 써보세요!", hashtags=H_EX + ["엑셀텍스트함수"])))

P.append(("057_rank", dict(topic="순위 매기기", cover=dict(kicker="EXCEL | 함수", title="정렬 안 하고\n*순위*\n매기기", subtitle="RANK.EQ 한 줄",
  visual=sheet(["A", "B", "C"], [["이름", "실적", "순위"], ["김민수", "1,250", "1"], ["이지은", "980", "3"], ["박준호", "1,100", "2"]], fx="=RANK.EQ(B2,$B$2:$B$4)", hl=[(1, 2), (2, 2), (3, 2)])),
  slides=[S("기본형", "값, 비교할 범위 순서로 넣어요. 범위는 $로 꼭 고정!", visual=code("기본형", "=RANK.EQ(B2,$B$2:$B$100)")),
    S("작은 값이 1등", "세 번째 칸에 1을 넣으면 오름차순. 처리 시간처럼 작을수록 좋은 값에 써요.", visual=code("오름차순", "=RANK.EQ(B2,$B$2:$B$100,1)")),
    S("동점이면?", "같은 값은 같은 순위가 되고 다음 순위는 건너뛰어요. 1, 2, 2, 4처럼요.", icon="🤝"),
    S("팀 안에서 순위", "COUNTIFS로 같은 팀 중 나보다 큰 값을 세면 팀별 순위가 돼요.", visual=code("팀별", '=COUNTIFS($A:$A,A2,\n $C:$C,">"&C2)+1')),
    S("상위 3명 강조", "조건부 서식 → 수식으로 =D2<=3을 넣으면 1~3위만 색칠돼요.", tip="표 정렬을 바꿔도 순위는 그대로", icon="🏆")],
  caption="순위 매기려고 정렬했다가 원래 순서 잃어버린 적 있다면 😱\nRANK.EQ 한 줄이면 정렬 없이 순위가 나와요.\n저장해두고 실적표 만들 때 써보세요!", hashtags=H_EX + ["RANK함수"])))

P.append(("058_ai_self_review", dict(topic="보고서 셀프 리뷰", cover=dict(kicker="AI TIPS | 보고서", title="팀장님 보기 전\n*AI한테*\n먼저 검사받기", subtitle="보고서 셀프 리뷰 프롬프트",
  visual=chat("너는 깐깐한 팀장이야. 이 보고서에서 질문 나올 만한 부분 3개만 짚어줘", "1. 비용 근거가 없어요\n2. 일정 리스크 언급 X\n3. 결론이 마지막에 있어요")),
  slides=[S("깐깐한 상사 역할", "'깐깐한 팀장 입장에서'라고 하면 칭찬 대신 지적을 해줘요.", visual=code("역할", "너는 깐깐한 팀장이야.\n이 보고서에서 질문 나올\n부분 3개만 짚어줘.")),
    S("숫자 검증", "숫자와 결론이 맞는지 따로 물어보세요.", visual=code("숫자", "표의 숫자와 본문 내용이\n안 맞는 곳을 찾아줘.")),
    S("한 줄 요약 테스트", "AI가 한 줄로 요약했는데 내 의도와 다르면 구조를 고쳐야 한다는 신호예요.", visual=code("요약", "이 보고서 핵심을 한 문장으로\n요약해줘.")),
    S("두괄식으로 고치기", "결론을 맨 앞으로 옮긴 버전을 받아서 비교해보세요.", icon="🔝"),
    S("최종 판단은 내가", "AI 지적이 다 맞는 건 아니에요. 고칠 것만 골라 반영하세요.", tip="회사 기밀은 지우고 붙여넣기", icon="🧠")],
  caption="보고서 올렸다가 질문 폭탄 맞은 적 있다면 💣\n팀장님 보기 전에 AI한테 먼저 검사받으세요.\n저장해두고 다음 보고 때 써보세요!", hashtags=H_AI + ["보고서작성"])))

P.append(("059_ppt_designer", dict(topic="PPT 디자이너", cover=dict(kicker="PPT | 디자인", title="디자인 감각\n*없어도*\n되는 버튼", subtitle="PPT 디자이너(디자인 아이디어)",
  visual=path("디자인", "디자이너", "레이아웃 고르기")),
  slides=[S("어디 있어요?", "디자인 탭 → 디자이너. 오른쪽에 레이아웃 추천이 쭉 떠요.", visual=path("디자인", "디자이너")),
    S("사진 넣으면 자동", "사진을 넣으면 알아서 배치 추천이 떠요. 클릭 한 번이면 적용.", icon="🖼️"),
    S("글머리표 → 도형", "글머리표 3~5개짜리 슬라이드는 아이콘·도형 레이아웃으로 바꿔줘요.", icon="🔷"),
    S("마음에 안 들면", "Ctrl+Z로 바로 되돌리고 다른 추천을 골라요.", icon="↩️"),
    S("안 보이면", "Microsoft 365 구독과 인터넷 연결이 필요해요. 파일 → 옵션에서 켜져 있는지 확인하세요.", tip="회사 양식이 있으면 양식 우선", icon="🌐")],
  caption="슬라이드가 너무 밋밋한데 손댈 엄두가 안 난다면 🎨\n디자이너 버튼 한 번 눌러보세요.\n저장해두고 다음 발표 때 써보세요!", hashtags=H_PPT)))

P.append(("060_win_screenshot", dict(topic="화면 캡처", cover=dict(kicker="WINDOWS | 단축키", title="캡처 프로그램\n*설치 말고*\nWin+Shift+S", subtitle="윈도우 기본 캡처 꿀팁",
  visual=code("단축키", "Win + Shift + S")),
  slides=[S("원하는 부분만", "Win+Shift+S를 누르고 드래그하면 그 부분만 캡처돼요. 바로 Ctrl+V로 붙여넣기.", visual=code("캡처", "Win + Shift + S")),
    S("모양 고르기", "위쪽 메뉴에서 사각형, 자유형, 창, 전체 화면을 고를 수 있어요.", icon="⬛"),
    S("펜으로 표시", "캡처 후 뜨는 알림을 누르면 펜·형광펜으로 표시하고 저장할 수 있어요.", icon="🖍️"),
    S("PrtSc 키에 연결", "설정에서 'PrtSc 키로 캡처 도구 열기'를 켜면 키 하나로 돼요.", visual=path("설정", "접근성", "키보드", "PrtSc")),
    S("글자도 복사", "캡처 도구의 '텍스트 작업'으로 이미지 속 글자를 복사할 수 있어요.", tip="윈도우 11 최신 버전 기준", icon="🔤")],
  caption="캡처하려고 프로그램 따로 깔고 있었다면 📸\nWin+Shift+S 하나면 충분해요.\n저장해두고 오늘 바로 써보세요!", hashtags=H_WIN + ["화면캡처"])))

P.append(("061_databar", dict(topic="데이터 막대", cover=dict(kicker="EXCEL | 서식", title="차트 없이\n*한눈에*\n보이는 표", subtitle="조건부 서식 데이터 막대",
  visual=path("홈", "조건부 서식", "데이터 막대")),
  slides=[S("숫자만 있는 표", "숫자가 빽빽하면 어디가 큰지 한눈에 안 보여요.", icon="😵‍💫"),
    S("데이터 막대 넣기", "범위 선택 → 홈 → 조건부 서식 → 데이터 막대에서 색을 골라요.", visual=path("홈", "조건부 서식", "데이터 막대")),
    S("막대만 보이게", "규칙 관리 → 규칙 편집에서 '막대만 표시'를 체크하면 숫자를 숨겨요.", icon="📊"),
    S("색조로 바꾸기", "'색조'를 고르면 큰 값은 진하게, 작은 값은 연하게 칠해져요. 히트맵처럼요.", icon="🌡️"),
    S("아이콘 집합", "▲▼ 같은 아이콘으로 증감을 표시할 수도 있어요.", tip="인쇄할 땐 색 대비를 확인", icon="🔺")],
  caption="숫자만 가득한 표, 보는 사람이 힘들어해요 🥲\n데이터 막대 한 번 걸면 차트 없이도 한눈에 보여요.\n저장해두고 보고서에 써보세요!", hashtags=H_EX + ["조건부서식"])))

P.append(("062_ai_data_analysis", dict(topic="AI 데이터 분석", cover=dict(kicker="AI TIPS | 분석", title="엑셀 파일\n*올리기만*\n하면 분석 끝", subtitle="AI 데이터 분석 요청법",
  visual=chat("첨부한 판매 데이터에서 월별 추이랑 가장 많이 팔린 제품 3개 알려줘. 차트도 그려줘", "월별 매출은 3월에 최고…\n📊 차트를 만들었어요")),
  slides=[S("파일 첨부", "ChatGPT·Claude·Gemini 대부분 엑셀/CSV 파일을 올릴 수 있어요.", icon="📎"),
    S("질문은 구체적으로", "'분석해줘' 대신 무엇을 보고 싶은지 써요.", visual=code("프롬프트", "월별 매출 추이와 상위 제품\n3개를 표로 정리해줘.")),
    S("차트까지", "'막대 차트로 그려줘'라고 하면 이미지로 만들어줘요.", icon="📊"),
    S("계산 검증", "중요한 숫자는 '어떻게 계산했는지 보여줘'로 확인하고 엑셀에서 한 번 더 체크.", icon="🔍"),
    S("보안 먼저", "개인정보·고객명은 지우거나 바꿔서 올리세요. 회사 규정도 꼭 확인!", tip="회사 승인 AI 도구가 있으면 그걸로", icon="🔒")],
  caption="피벗 테이블 만들 시간도 없다면 ⏳\n파일 올리고 질문만 하면 AI가 분석해줘요.\n저장해두고 다음 데이터 정리 때 써보세요!", hashtags=H_AI + ["데이터분석"])))

P.append(("063_word_track", dict(topic="변경 내용 추적", cover=dict(kicker="WORD | 검토", title="뭐 고쳤는지\n*다 보이게*\n수정하기", subtitle="변경 내용 추적",
  visual=path("검토", "변경 내용 추적", "켜기")),
  slides=[S("왜 써요?", "파일을 주고받으며 고치면 어디가 바뀌었는지 모르게 돼요.", icon="🤷"),
    S("켜는 법", "검토 → 변경 내용 추적. 켜진 뒤 고친 건 색으로 표시돼요.", visual=code("단축키", "Ctrl + Shift + E")),
    S("메모 달기", "고친 이유는 검토 → 새 메모로 옆에 남겨요.", icon="💬"),
    S("수락·거부", "받은 사람은 검토 → 수락/거부로 하나씩 반영하거나 한 번에 처리해요.", visual=path("검토", "수락", "모든 변경 내용 수락")),
    S("보내기 전 확인", "최종본은 모든 변경을 수락하고 추적을 끈 뒤 보내야 수정 흔적이 안 남아요.", tip="표시 → '메모 없음'으로 깔끔하게 보기", icon="✅")],
  caption="계약서 수정본 받았는데 어디가 바뀐 건지 몰랐다면 🔍\n변경 내용 추적 켜고 주고받으세요.\n저장해두고 문서 검토 때 써보세요!", hashtags=H_WD)))

P.append(("064_outlook_quicksteps", dict(topic="빠른 단계", cover=dict(kicker="OUTLOOK | 자동화", title="메일 정리\n*클릭 한 번*\n으로 끝", subtitle="아웃룩 빠른 단계",
  visual=checks(("⚡", "읽음 + 폴더 이동"), ("⚡", "팀장님께 전달"), ("⚡", "회의 일정 답장"))),
  slides=[S("빠른 단계란?", "'읽음 표시 → 폴더 이동'처럼 여러 동작을 버튼 하나로 묶는 기능이에요.", icon="⚡"),
    S("만드는 곳", "홈 → 빠른 단계 → 새로 만들기.", visual=path("홈", "빠른 단계", "새로 만들기")),
    S("추천 조합 1", "'읽음으로 표시 + 완료 폴더로 이동'. 처리한 메일 정리용.", icon="📁"),
    S("추천 조합 2", "'전달 + 받는 사람 팀장님 + 제목 앞에 [공유]'. 보고용 전달을 한 번에.", icon="📨"),
    S("단축키까지", "빠른 단계마다 Ctrl+Shift+1~9를 지정할 수 있어요.", tip="클래식 아웃룩 기준", icon="⌨️")],
  caption="메일 하나 정리하는데 클릭 다섯 번 하고 있었다면 🖱️\n빠른 단계로 묶으면 한 번이면 끝나요.\n저장해두고 내일 아침 메일 정리 때 써보세요!", hashtags=H_OL)))

P.append(("065_goal_seek", dict(topic="목표값 찾기", cover=dict(kicker="EXCEL | 분석", title="목표 매출\n*거꾸로*\n계산하기", subtitle="목표값 찾기",
  visual=path("데이터", "가상 분석", "목표값 찾기")),
  slides=[S("이럴 때 써요", "'이익 1억이 되려면 몇 개 팔아야 하지?' 결과에서 입력값을 거꾸로 찾을 때요.", icon="🎯"),
    S("메뉴 위치", "데이터 → 가상 분석 → 목표값 찾기.", visual=path("데이터", "가상 분석", "목표값 찾기")),
    S("칸 세 개 채우기", "수식 셀(이익), 찾는 값(1억), 값을 바꿀 셀(판매량)을 넣어요.", visual=code("입력", "수식 셀: D10\n찾는 값: 100000000\n값을 바꿀 셀: B3")),
    S("결과 확인", "확인을 누르면 판매량 칸이 목표를 맞추는 값으로 바뀌어요.", icon="✅"),
    S("원래 값으로", "취소를 누르면 원래 숫자로 돌아가요. 여러 변수는 '해 찾기'를 쓰세요.", tip="수식 셀에는 꼭 수식이 있어야 해요", icon="↩️")],
  caption="목표 맞추려고 숫자 하나씩 바꿔가며 넣고 있었다면 🔢\n목표값 찾기가 거꾸로 계산해줘요.\n저장해두고 사업계획 짤 때 써보세요!", hashtags=H_EX + ["목표값찾기"])))

P.append(("066_ai_brainstorm", dict(topic="AI 아이디어 회의", cover=dict(kicker="AI TIPS | 기획", title="아이디어 회의\n*혼자서*\nAI랑 하기", subtitle="브레인스토밍 프롬프트",
  visual=chat("사내 워크숍 아이디어 20개 줘. 예산 낮은 것부터 정렬하고 장단점 한 줄씩", "1. 사내 보드게임 대회 — 저렴/참여↑\n2. …")),
  slides=[S("많이 달라고 하기", "처음엔 개수를 크게. 20개 중 좋은 2~3개를 고르는 게 빨라요.", visual=code("프롬프트", "워크숍 아이디어 20개 줘.")),
    S("조건 걸기", "예산·인원·시간 조건을 붙이면 현실적인 것만 나와요.", visual=code("조건", "30명, 예산 100만 원,\n반나절 기준으로.")),
    S("반대 의견 받기", "고른 아이디어의 약점을 물어보면 회의 때 질문에 대비할 수 있어요.", visual=code("검증", "이 안의 문제점 3개와\n대안을 알려줘.")),
    S("섞어서 발전", "'3번과 7번을 합친 안을 만들어줘'처럼 조합도 시켜보세요.", icon="🧪"),
    S("표로 정리", "마지막에 '비용·효과·준비 기간 표로 정리해줘'라고 하면 보고용으로 끝.", tip="회의 전에 10분이면 충분", icon="📋")],
  caption="아이디어 내라는데 머리가 하얘진다면 🫥\nAI랑 먼저 10분 브레인스토밍 해보세요.\n저장해두고 다음 기획 회의 전에 써보세요!", hashtags=H_AI + ["기획"])))

P.append(("067_win_snap", dict(topic="창 분할", cover=dict(kicker="WINDOWS | 단축키", title="창 두 개\n*반반으로*\n딱 맞추기", subtitle="Win + 방향키",
  visual=code("단축키", "Win + ← / →")),
  slides=[S("Win + ←/→", "지금 창을 화면 왼쪽·오른쪽 절반에 딱 붙여요.", visual=code("반반", "Win + ←  /  Win + →")),
    S("Win + ↑/↓", "위는 최대화, 아래는 원래 크기·최소화예요.", visual=code("최대화", "Win + ↑  /  Win + ↓")),
    S("4분할", "Win+←로 붙인 뒤 Win+↑ 하면 왼쪽 위 1/4로 가요.", icon="🔲"),
    S("레이아웃 고르기", "윈도우 11은 Win+Z로 여러 분할 레이아웃을 골라요.", visual=code("윈도우 11", "Win + Z")),
    S("모니터 옮기기", "Win+Shift+←/→로 다른 모니터로 창을 바로 보내요.", tip="엑셀 보며 메일 쓸 때 딱", icon="🖥️")],
  caption="창 크기 마우스로 맞추고 있었다면 🖱️\nWin+방향키면 반반 분할 1초 컷.\n저장해두고 오늘 바로 써보세요!", hashtags=H_WIN)))

P.append(("068_growth_rate", dict(topic="증감률", cover=dict(kicker="EXCEL | 수식", title="증감률\n*헷갈리지*\n마세요", subtitle="전년 대비 % 계산 공식",
  visual=sheet(["A", "B", "C"], [["작년", "올해", "증감률"], ["800", "1,000", "25.0%"], ["500", "450", "-10.0%"]], fx="=(B2-A2)/A2", hl=[(1, 2), (2, 2)])),
  slides=[S("공식", "(올해 - 작년) / 작년. 기준은 항상 '작년'이에요.", visual=code("증감률", "=(B2-A2)/A2")),
    S("% 서식", "결과에 Ctrl+Shift+5를 누르면 %로 보여요.", visual=code("단축키", "Ctrl + Shift + 5")),
    S("작년이 0이면", "0으로 나누면 #DIV/0!. IFERROR로 감싸세요.", visual=code("오류 방지", '=IFERROR((B2-A2)/A2,"-")')),
    S("%p와 %는 달라요", "비율끼리 뺀 건 %p(포인트)예요. 10%→12%는 2%p 증가, 20% 증가예요.", icon="⚠️"),
    S("▲▼ 표시", "셀 서식 → 사용자 지정에 ▲0.0%;▼0.0% 를 넣으면 화살표로 보여요.", visual=code("사용자 지정", "▲0.0%;▼0.0%"), tip="보고서에서 바로 눈에 띄어요")],
  caption="증감률 계산할 때마다 검색하고 있었다면 🔎\n(올해-작년)/작년, 이것만 기억하세요.\n저장해두고 실적 보고 때 써보세요!", hashtags=H_EX + ["증감률"])))

P.append(("069_ppt_present", dict(topic="발표 단축키", cover=dict(kicker="PPT | 발표", title="발표할 때\n*당황 안 하는*\n단축키", subtitle="슬라이드 쇼 필수 키 5개",
  visual=checks(("▶️", "F5 처음부터"), ("⏯️", "Shift+F5 현재부터"), ("⬛", "B 화면 검게"))),
  slides=[S("F5 / Shift+F5", "F5는 처음부터, Shift+F5는 지금 슬라이드부터 시작해요.", visual=code("시작", "F5  /  Shift + F5")),
    S("번호 + Enter", "발표 중 '7'을 누르고 Enter면 7번 슬라이드로 바로 가요.", visual=code("이동", "7 → Enter")),
    S("B / W", "B는 화면을 검게, W는 하얗게. 질문 받을 때 시선을 모아요.", icon="⬛"),
    S("Ctrl+L", "레이저 포인터로 바뀌어요. 마우스로 짚어가며 설명하기 좋아요.", visual=code("레이저", "Ctrl + L")),
    S("발표자 보기", "Alt+F5는 발표자 보기로 시작해요. 메모와 다음 장이 내 화면에만 보여요.", tip="Esc는 쇼 종료", icon="👀")],
  caption="발표 중에 슬라이드 찾느라 진땀 뺀 적 있다면 😰\n이 5개만 외워가면 프로처럼 보여요.\n저장해두고 다음 발표 전에 써보세요!", hashtags=H_PPT + ["발표"])))

P.append(("070_ai_explain_formula", dict(topic="수식 해석", cover=dict(kicker="AI TIPS | 엑셀", title="전임자 수식\n*AI한테*\n해석시키기", subtitle="복잡한 수식 설명 프롬프트",
  visual=chat("이 엑셀 수식이 뭘 하는지 초보도 알게 단계별로 설명해줘: =IFERROR(INDEX(...", "1단계: MATCH로 위치를 찾고\n2단계: INDEX로 값을 가져와요…")),
  slides=[S("수식 그대로 복붙", "셀을 선택하고 수식 입력줄 내용을 통째로 복사해서 붙여넣어요.", icon="📋"),
    S("단계별로 요청", "'안쪽부터 단계별로'라고 하면 괄호 안부터 차례로 풀어줘요.", visual=code("프롬프트", "이 수식을 안쪽 함수부터\n단계별로 설명해줘.")),
    S("셀 의미 알려주기", "A열은 이름, C열은 매출처럼 열 정보를 주면 훨씬 정확해요.", icon="🗂️"),
    S("더 쉽게 바꾸기", "'최신 함수로 더 짧게 바꿔줘'라고 하면 XLOOKUP 버전 등으로 바꿔줘요.", visual=code("개선", "같은 결과를 더 짧은 수식으로\n바꿔줘. 엑셀 365 기준.")),
    S("바꾼 수식은 검증", "새 수식은 몇 칸만 넣어서 기존 결과와 같은지 비교하세요.", tip="F9로 수식 일부 결과 확인 가능", icon="✅")],
  caption="전임자가 남긴 수식, 손대기 무서웠다면 😨\nAI한테 단계별로 해석시키면 금방 이해돼요.\n저장해두고 인수인계 받을 때 써보세요!", hashtags=H_AI)))

P.append(("071_combo_chart", dict(topic="콤보 차트", cover=dict(kicker="EXCEL | 차트", title="매출과 증감률\n*한 차트에*\n넣는 법", subtitle="막대 + 꺾은선 콤보 차트",
  visual=path("삽입", "콤보 차트", "보조 축")),
  slides=[S("왜 콤보?", "단위가 다른 두 값(금액, %)을 같이 보여줄 때 써요.", icon="📊"),
    S("만들기", "범위 선택 → 삽입 → 콤보 차트 → '묶은 세로 막대 - 꺾은선형, 보조 축'.", visual=path("삽입", "콤보", "보조 축")),
    S("보조 축이 핵심", "%를 보조 축으로 보내야 막대에 묻히지 않아요.", icon="📈"),
    S("이미 만든 차트라면", "차트 우클릭 → 차트 종류 변경 → 콤보에서 바꿀 수 있어요.", icon="🔄"),
    S("깔끔하게", "눈금선 지우고 데이터 레이블만 남기면 보고서용으로 딱이에요.", tip="색은 2개 이하로", icon="✨")],
  caption="매출 차트 따로, 증감률 차트 따로 만들고 있었다면 📉\n콤보 차트 하나로 합치세요.\n저장해두고 월간 보고 때 써보세요!", hashtags=H_EX + ["엑셀차트"])))

P.append(("072_outlook_search", dict(topic="아웃룩 검색", cover=dict(kicker="OUTLOOK | 검색", title="그 메일\n*3초 만에*\n찾는 법", subtitle="아웃룩 검색 명령어",
  visual=code("검색창", "from:김민수 hasattachments:yes")),
  slides=[S("보낸 사람", "from:이름 으로 그 사람이 보낸 메일만 찾아요.", visual=code("보낸 사람", "from:김민수")),
    S("첨부 파일 있는 메일", "hasattachments:yes 를 붙이면 첨부 있는 메일만 나와요.", visual=code("첨부", "hasattachments:yes")),
    S("제목으로", "subject:단어 로 제목에 그 단어가 있는 메일만.", visual=code("제목", "subject:견적서")),
    S("기간", "received:지난주 / received:2027-01-01..2027-01-31 처럼 기간을 정해요.", visual=code("기간", "received:지난주")),
    S("조합하기", "띄어쓰기로 이어 쓰면 모든 조건을 동시에 만족하는 메일만 찾아요.", visual=code("조합", "from:김민수 subject:견적\nhasattachments:yes"), tip="Ctrl+E로 검색창 바로 이동")],
  caption="'그 첨부파일 어디 있더라' 스크롤만 5분 하고 있었다면 📜\n검색 명령어 몇 개면 3초 만에 찾아요.\n저장해두고 다음에 써보세요!", hashtags=H_OL)))

P.append(("073_sheet_protect", dict(topic="시트 보호", cover=dict(kicker="EXCEL | 공유", title="수식 지워지는\n*사고 막는*\n시트 보호", subtitle="입력 칸만 열어두기",
  visual=path("셀 서식", "보호", "잠금 해제")),
  slides=[S("이런 사고", "공유 파일에서 누가 수식을 지우면 합계가 다 틀어져요.", icon="💥"),
    S("입력 칸 잠금 해제", "입력할 칸만 선택 → Ctrl+1 → 보호 탭에서 '잠금' 체크 해제.", visual=path("Ctrl+1", "보호", "잠금 해제")),
    S("시트 보호 켜기", "검토 → 시트 보호. 이제 잠금 해제한 칸만 입력돼요.", visual=path("검토", "시트 보호")),
    S("암호는 선택", "암호를 걸면 해제할 때 필요해요. 잊으면 복구가 어려우니 잘 보관하세요.", icon="🔑"),
    S("허용 항목", "보호 창에서 '필터 사용', '정렬' 등을 체크하면 그 기능은 계속 쓸 수 있어요.", tip="수식 칸 숨기기는 '숨김' 체크", icon="✅")],
  caption="공유 엑셀, 누가 수식 지워서 다 틀어진 적 있다면 😤\n입력 칸만 열고 시트 보호를 걸어두세요.\n저장해두고 양식 배포할 때 써보세요!", hashtags=H_EX + ["시트보호"])))

P.append(("074_ai_weekly_report", dict(topic="주간보고 AI", cover=dict(kicker="AI TIPS | 보고서", title="주간보고\n*5분 컷*\n프롬프트", subtitle="메모만 던지면 보고서 형식으로",
  visual=chat("아래 메모를 주간보고 형식(완료/진행/다음 주/이슈)으로 정리해줘\n- 견적 2건 보냄 - 계약 검토중…", "✅ 완료: 견적서 2건 발송\n🔄 진행: 계약서 검토\n…")),
  slides=[S("메모는 대충", "한 주 동안 한 일을 키워드로만 적어둬요. 문장 안 다듬어도 OK.", icon="📝"),
    S("형식 지정", "회사 주간보고 항목을 그대로 알려주세요.", visual=code("프롬프트", "아래 메모를 완료/진행/\n다음 주/이슈로 정리해줘.")),
    S("말투 맞추기", "'~함, ~예정' 개조식으로 써달라고 하면 보고서 말투가 돼요.", visual=code("말투", "개조식(~함, ~예정)으로,\n항목당 1줄.")),
    S("숫자 강조", "'성과는 숫자로 표현해줘'를 붙이면 건수·금액이 앞으로 와요.", icon="🔢"),
    S("지난주와 연결", "지난주 보고서도 같이 주면 '지난주 대비' 변화를 정리해줘요.", tip="고객사명은 가려서 입력", icon="🔗")],
  caption="금요일 오후마다 주간보고 쓰느라 칼퇴 못 했다면 😩\n메모만 던지면 AI가 형식 맞춰 정리해줘요.\n저장해두고 이번 주 금요일에 써보세요!", hashtags=H_AI + ["주간보고"])))

P.append(("075_explorer_keys", dict(topic="파일 탐색기", cover=dict(kicker="WINDOWS | 단축키", title="파일 찾기\n*빨라지는*\n탐색기 단축키", subtitle="Win+E부터 F2까지",
  visual=checks(("📂", "Win+E 탐색기 열기"), ("👁️", "Alt+P 미리보기"), ("✏️", "F2 이름 바꾸기"))),
  slides=[S("Win+E", "어디서든 파일 탐색기를 바로 열어요.", visual=code("열기", "Win + E")),
    S("Alt+P", "미리보기 창을 켜면 파일을 열지 않고 내용을 볼 수 있어요.", visual=code("미리보기", "Alt + P")),
    S("F2로 이름 바꾸기", "여러 파일을 선택하고 F2를 누르면 '보고서 (1), (2)…'처럼 한 번에 바꿔요.", visual=code("이름", "F2")),
    S("Ctrl+Shift+N", "새 폴더를 바로 만들어요.", visual=code("새 폴더", "Ctrl + Shift + N")),
    S("경로 복사", "파일을 Shift+우클릭 → '경로로 복사'. 메일에 위치 공유할 때 편해요.", tip="윈도우 11은 Ctrl+Shift+C", icon="📋")],
  caption="파일 하나 찾느라 폴더 열었다 닫았다 하고 있었다면 📁\n탐색기 단축키 5개면 확 빨라져요.\n저장해두고 오늘 바로 써보세요!", hashtags=H_WIN + ["파일정리"])))

P.append(("076_let", dict(topic="LET 함수", cover=dict(kicker="EXCEL | 함수", title="긴 수식\n*짧게 만드는*\nLET 함수", subtitle="같은 계산 반복하지 마세요",
  visual=code("LET", '=LET(합,SUM(B2:B10),\n 합*1.1)')),
  slides=[S("이런 수식 있죠", "같은 SUM이 수식 안에 세 번씩 반복되면 읽기도 고치기도 힘들어요.", visual=code("반복", "=IF(SUM(B2:B10)>100,\n SUM(B2:B10)*0.9,\n SUM(B2:B10))")),
    S("이름 붙이기", "LET(이름, 계산, 결과) 순서로 써요. 계산은 한 번만 해요.", visual=code("LET", "=LET(합,SUM(B2:B10),\n IF(합>100,합*0.9,합))")),
    S("여러 개도 돼요", "이름, 계산을 짝으로 계속 이어 쓸 수 있어요.", visual=code("여러 개", "=LET(매출,C2,원가,D2,\n (매출-원가)/매출)")),
    S("빨라져요", "같은 계산을 한 번만 하니 큰 파일에서 속도도 좋아져요.", icon="⚡"),
    S("이름 규칙", "셀 주소처럼 보이는 이름(A1 등)은 못 써요. 한글 이름도 가능해요.", tip="Microsoft 365 / 엑셀 2021", icon="🏷️")],
  caption="수식 안에 같은 계산이 몇 번씩 반복되고 있다면 🔁\nLET으로 이름 붙이면 짧고 읽기 쉬워져요.\n저장해두고 다음 수식 짤 때 써보세요!", hashtags=H_EX + ["LET함수"])))

out = Path(__file__).resolve().parent.parent / "queue" / "work"
for name, d in P:
    if (out / f"{name}.json").exists() or (out.parent.parent / "content/work" / f"{name}.json").exists():
        continue  # Existing reviewed/published material is never overwritten.
    (out / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(len(P), "개 저장")
