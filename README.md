# Notion → Markdown 다운로더

Notion에 작성한 글을 내 컴퓨터에 파일로 저장해 주는 도구입니다.

> **이 도구가 하는 일:** Notion 페이지를 `.md` (마크다운) 형식의 텍스트 파일로 내 컴퓨터에 저장합니다.  
> Notion 서버에 문제가 생기거나, Notion을 그만 써도 내 글이 남습니다.

---

## 시작하기 전에 — 용어 설명

처음 보는 단어들이 많을 수 있으니 먼저 설명합니다.

| 단어 | 쉬운 설명 |
|------|-----------|
| **Python** | 이 도구를 실행하는 데 필요한 프로그램. 마치 게임을 하려면 게임 런처가 필요한 것과 같습니다. |
| **터미널** | 마우스 대신 글자를 입력해서 컴퓨터에 명령을 내리는 창입니다. Windows의 "명령 프롬프트"나 "PowerShell"이 여기에 해당합니다. |
| **마크다운(.md)** | 메모장처럼 읽을 수 있는 텍스트 파일입니다. `# 제목`, `- 목록` 같은 기호로 서식을 표현합니다. |
| **Integration Token** | Notion이 이 도구를 믿을 수 있는지 확인하는 비밀번호 같은 것입니다. |
| **pip** | Python 전용 앱 설치 프로그램입니다. 스마트폰의 앱스토어와 비슷합니다. |
| **.env 파일** | 비밀번호 같은 민감한 정보를 담아두는 텍스트 파일입니다. |

---

## 1단계 — Python 설치 확인

이 도구는 Python이 필요합니다. 아래 방법으로 이미 설치되어 있는지 확인하세요.

**터미널 여는 법 (Windows):**
1. 키보드에서 `윈도우 키 + R` 을 동시에 누릅니다.
2. `cmd` 를 입력하고 엔터를 누릅니다.
3. 검은 창(터미널)이 열립니다.

터미널에 아래 명령을 입력하고 엔터를 누르세요:

```
python --version
```

- `Python 3.8.x` 또는 그 이상의 숫자가 나오면 **설치된 것**입니다. 2단계로 넘어가세요.
- `'python'은(는) 내부 또는 외부 명령...` 같은 오류가 나오면 **설치가 필요**합니다.

**Python 설치 방법:**
1. 웹 브라우저에서 `python.org` 를 검색해서 접속합니다.
2. 노란 `Download Python` 버튼을 클릭합니다.
3. 다운로드된 파일을 실행합니다.
4. **중요:** 설치 화면 맨 아래에 `Add Python to PATH` 체크박스가 있으면 반드시 체크하고 Install을 클릭합니다.
5. 설치 완료 후 터미널을 새로 열고 다시 `python --version`으로 확인합니다.

---

## 2단계 — 이 도구 다운로드

아래 방법 중 편한 것으로 다운로드합니다.

**방법 A — ZIP으로 다운로드 (초보자 추천):**
1. 이 페이지 상단의 초록색 `Code` 버튼 클릭
2. `Download ZIP` 클릭
3. 다운로드된 ZIP 파일을 원하는 폴더에 압축 해제

**방법 B — Git으로 다운로드:**
터미널에서 아래 명령을 입력합니다. (Git이 설치된 경우)

```
git clone https://github.com/사용자명/notionmd.git
cd notionmd
```

---

## 3단계 — 필요한 라이브러리 설치

터미널에서 이 도구가 있는 폴더로 이동한 뒤, 아래 명령을 입력합니다.

```
pip install -r requirements.txt
```

- 여러 줄의 글자가 지나가며 설치됩니다. 마지막에 `Successfully installed` 가 보이면 성공입니다.
- 오류 없이 끝나면 4단계로 넘어갑니다.

> **폴더 이동 방법:** 터미널에서 `cd 폴더경로` 를 입력합니다.  
> 예: `cd C:\Users\홍길동\Downloads\notionmd`

---

## 4단계 — Notion Integration Token 발급

이 도구가 내 Notion에 접근할 수 있도록 "출입증"을 만드는 과정입니다.

1. 웹 브라우저에서 Notion에 로그인합니다.
2. 주소창에 `https://www.notion.so/my-integrations` 를 입력하고 접속합니다.
3. 왼쪽 위의 **`+ New integration`** 버튼을 클릭합니다.
4. 이름을 아무거나 입력합니다. (예: `내 다운로더`)
5. **`Submit`** 버튼을 클릭합니다.
6. 화면에 나타난 **`Internal Integration Token`** (`secret_` 으로 시작하는 긴 문자열)을 복사합니다.  
   (눈 모양 아이콘을 클릭하면 보입니다)

> **토큰 예시:** `secret_AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCd`

### Notion 페이지에 Integration 연결하기

Token을 만들었어도, 다운로드하려는 페이지에 직접 권한을 부여해야 합니다.

1. Notion에서 다운로드할 페이지를 엽니다.
2. 오른쪽 상단의 **`···`** (점 세 개) 버튼을 클릭합니다.
3. **`Connections`** (또는 `연결`)를 클릭합니다.
4. 위에서 만든 Integration 이름을 찾아서 클릭합니다.
5. "Allow access" 확인 창이 뜨면 확인을 클릭합니다.

> 데이터베이스를 다운로드하려면 **데이터베이스 페이지에도** 같은 작업을 해야 합니다.

---

## 5단계 — 환경 설정 파일 만들기

Token을 안전하게 저장할 `.env` 파일을 만듭니다.

### Windows에서 파일 복사

터미널에서 아래 명령을 입력합니다:

```
copy .env.example .env
```

### `.env` 파일 편집

메모장으로 `.env` 파일을 열어 수정합니다.

```
notepad .env
```

파일 내용에서 `your_notion_integration_token_here` 부분을 4단계에서 복사한 Token으로 교체합니다.

**수정 전:**
```
NOTION_TOKEN=your_notion_integration_token_here
OUTPUT_DIR=notes
```

**수정 후 (예시):**
```
NOTION_TOKEN=secret_AbCdEfGhIjKlMnOpQrStUvWxYz1234567890AbCd
OUTPUT_DIR=notes
```

저장하고 메모장을 닫습니다. (`Ctrl + S` → 닫기)

> `.env` 파일은 절대 다른 사람과 공유하지 마세요. 토큰이 유출되면 내 Notion에 타인이 접근할 수 있습니다.

---

## 6단계 — 실행하기

터미널에서 이 도구 폴더 안에 있는 상태에서 아래 명령 중 하나를 입력합니다.

### 접근 가능한 모든 내용 한 번에 다운로드 (가장 간단)

```
python notion_to_md.py --all
```

### 특정 페이지 하나만 다운로드

```
python notion_to_md.py --page 페이지ID
```

### 특정 데이터베이스 전체 다운로드

```
python notion_to_md.py --database 데이터베이스ID
```

---

## 페이지 ID / 데이터베이스 ID 찾는 법

Notion 페이지를 브라우저에서 열었을 때 주소창을 확인합니다.

```
https://www.notion.so/My-Page-Title-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                         이 32자리가 Page ID입니다
```

**예시:**
- 주소: `https://www.notion.so/My-Notes-a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4`
- Page ID: `a1b2c3d4e5f6a1b2c3d4e5f6a1b2c3d4`

이 ID를 그대로 복사해서 사용하면 됩니다.

---

## 전체 옵션 목록

| 옵션 | 설명 |
|------|------|
| `--all` | 접근 가능한 모든 페이지/데이터베이스 다운로드 |
| `--page PAGE_ID` | 특정 페이지 하나 다운로드 |
| `--database DB_ID` | 특정 데이터베이스 다운로드 |
| `--flat` | 데이터베이스별 하위 폴더 없이 하나의 폴더에 저장 |
| `--output 폴더이름` | 저장할 폴더 이름 지정 (기본값: `notes`) |

---

## 실행 결과 예시

성공하면 터미널에 아래와 같이 표시됩니다:

```
Output directory: C:\Project\notionmd\notes

Database: My Notes -> notes/My Notes
  [1] Saved: notes/My Notes/Page One.md
  [2] Saved: notes/My Notes/Page Two.md
  2 pages from this database

Top-level pages:
  [3] Saved: notes/Home.md

Done. Total 3 files downloaded.
```

다운로드된 파일을 열면 맨 위에 아래와 같은 정보가 자동으로 추가됩니다:

```markdown
---
title: "Page One"
notion_id: "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
last_edited: "2026-05-14T10:00:00.000Z"
downloaded_at: "2026-05-15T09:30:00.123456"
---

# 본문 내용...
```

저장된 파일은 `notes` 폴더 안에 있습니다.

---

## 자주 발생하는 오류와 해결법

| 오류 메시지 | 원인 | 해결 방법 |
|------------|------|-----------|
| `'python'은(는) 내부 명령이 아닙니다` | Python이 설치되지 않음 | 1단계로 돌아가서 Python 설치 |
| `ModuleNotFoundError` | 라이브러리가 설치되지 않음 | `pip install -r requirements.txt` 다시 실행 |
| `Unauthorized` 또는 `401` | Token이 잘못되었거나 없음 | `.env` 파일의 Token 값 확인 |
| `object_not_found` 또는 `404` | 페이지에 Integration 연결이 안 됨 | 4단계의 "Notion 페이지에 Integration 연결" 다시 수행 |
| `.env` 파일이 보이지 않음 | 파일 확장자가 숨겨져 있음 | 탐색기 → 보기 → "파일 이름 확장명" 체크 |

---

## 프로젝트 파일 구조

```
notionmd/
├── notion_to_md.py    ← 메인 프로그램 (직접 수정 불필요)
├── requirements.txt   ← 필요한 라이브러리 목록
├── .env.example       ← 환경 설정 예시 파일
├── .env               ← 내 Token 저장 파일 (직접 만들어야 함)
└── notes/             ← 다운로드된 파일이 저장되는 폴더 (자동 생성됨)
```
