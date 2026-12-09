# editstyle

**편집 스타일은 editstyle에, 편집은 쓰던 도구에서.** 이전 이름은 CutAI입니다.

컷의 호흡, 자막, 전환, 오디오, 연출 규칙을 `EDITSTYLE.md`에 저장합니다.
Codex·Claude가 이 스타일을 읽고, 사용자가 연결한 편집기 도구로 다음 영상에
맞게 적용합니다. editstyle 전용 모델이나 API 키는 필요하지 않습니다.

```text
editstyle 스킬 + EDITSTYLE.md
            ↓
       Codex / Claude
            ↓
   사용자가 연결한 편집기 MCP
            ↓
  Premiere / Resolve / CapCut 등
```

편집기 MCP는 별도입니다. editstyle이 설치하거나 실행하지 않으며, 연결된
도구가 없으면 스타일 문서와 편집 지침을 만듭니다. 현재 모든 편집기에서
자동 편집이 검증되었다는 뜻은 아닙니다.

## 스타일을 저장하고 다음 영상에 쓰기

스타일은 일반 Markdown 파일이에요. 편집기나 계정에 묶이지 않아요. 받은 파일의
출처와 규칙을 확인한 뒤 내 보관함에 넣거나, 빈 템플릿으로 내 스타일을 만들 수 있어요.

```bash
# 저장소 루트에서 CLI 설치 (Python 3.10+)
python3 -m pip install .

# 내 스타일 만들기: 파일을 열어 편집 규칙을 적은 뒤 보관
editstyle library new "내 브이로그 스타일" -o my-vlog.md
editstyle library add my-vlog.md --id my-vlog

# 받은 스타일 가져오기: 여기서는 저장소에 포함된 예시 파일 사용
editstyle library add examples/calm-interview.editstyle.md --id calm-interview
editstyle library list "인터뷰"

# 새 작업에 재사용하거나 원본 스타일 파일 공유
editstyle library brief calm-interview --goal "3분 인터뷰에서 답변의 맥락 살리기" -o brief.md
editstyle library export calm-interview -o shared-editstyle.md
```

편집 지침은 쓰던 편집기 옆에서 참고하거나 편집자·AI에게 전달할 수 있어요.
자동으로 타임라인을 만들거나 효과를 적용하지는 않아요. 자동 적용은 별도로 연결한
편집기 도구가 실제로 지원하는 기능에 한해 가능해요.

보관함은 기본적으로 `~/.editstyle/styles/`에 저장돼요. 별도 폴더를 쓰려면
`EDITSTYLE_HOME`에 경로를 지정하세요. 파일을 가져올 때 줄바꿈과 알 수 없는 섹션까지
그대로 남겨요. 같은 ID는 `--replace`를 명시한 경우에만 바뀌어요.

## 레퍼런스 영상으로 초안 만들기

직접 만든 영상이나 사용할 수 있는 로컬 영상에서 편집 리듬을 검토할 초안을 만들어요.
이 명령에만 FFmpeg가 필요해요. macOS에서는 `brew install ffmpeg`로 설치할 수 있어요.

```bash
editstyle draft reference.mp4 --name "레퍼런스 인터뷰" -o reference-style.md
# 후보 타임스탬프를 영상에서 확인하고 Rhythm에 재사용할 규칙을 적은 뒤 저장
editstyle library add reference-style.md --id reference-interview
```

처음 최대 120초를 분석해 장면 변화 후보와 시점을 기록해요. 빠른 움직임이나 플래시도
후보에 포함될 수 있고 실제 컷을 놓칠 수도 있어요. 자막, 색보정, 음악, 전환 방식은
추정하지 않아요. 영상과 로컬 경로는 결과 파일에 들어가지 않고, 영상도 업로드하지 않아요.
초안은 보관함에 자동 저장되지 않아요.

## LLM으로 무한상사 스타일 쓰기

스킬과 조회용 MCP를 연결한 에이전트에게 이렇게 요청해 보세요.

> 무한상사 스타일을 찾아서 OpenFilm에서 내가 선택한 리액션 숏의 줌과 상황 자막 계획을 만들어줘. 아직 적용하지 마.

에이전트는 `editstyle_search_styles` → `editstyle_get_style` →
`editstyle_plan_effects` 순서로 스타일과 프레임 값을 가져올 수 있어요.
선택한 구간과 실제 FPS가 필요하며, 아래 CLI 예제의 번호는 설명용이에요.

```bash
editstyle search "무한상사 리액션"
editstyle get muhan-sangsa-reaction
editstyle plan-effects muhan-sangsa-reaction --start-frame 100 --end-frame 140 --fps 30000/1001

# 또는 검토된 발화·컷 정보로 리액션 컷 선택 (가상 예제)
editstyle plan-scenes muhan-sangsa-reaction examples/muhan-sangsa-scene-target.json \
  --pattern reply-pause-reaction --allow-trial
```

검토된 발화와 컷 정보가 있다면 `plan-scenes`나 MCP의 `editstyle_plan_scenes`로
강조할 컷을 고를 수 있어요. [장면 계획 규격](skills/editstyle/references/scenes.md)을
참고하세요. 예제의 시간과 효과 값은 방송 실측값이 아니에요.

계획은 OpenFilm에 자동으로 쓰이지 않아요. 실제 적용은 연결된 편집 도구가
해당 효과를 지원하고, 사용자가 적용을 요청한 경우에 별도로 진행해요.
[효과 파일 규격](skills/editstyle/references/effects.md)에서 형식과 단위를 확인하세요.

## 스킬로 시작하기

`skills/editstyle/` 전체 폴더를 호스트의 스킬 폴더에 넣습니다. Python이나
MCP 없이도 사용자 브리프·직접 제공한 스타일 문서로 시작할 수 있습니다.

- Codex: `~/.agents/skills/editstyle/`
- Claude Code: `~/.claude/skills/editstyle/`

사용 예:

```text
이 레퍼런스에서 실제로 확인한 편집 스타일을 EDITSTYLE.md로 저장해줘.
확인하지 못한 자막·오디오 설정은 추측하지 마.

내 EDITSTYLE.md로 이 인터뷰의 편집 계획을 만들어줘. 아직 적용하지 마.

이 스타일을 연결된 편집기에 적용해줘. 원본은 남기고 새 타임라인을 만들어줘.
적용한 항목과 지원하지 못한 항목을 구분해줘.
```

[설치와 연결 안내](docs/STYLE_REBOOT.md) · [스킬 본문](skills/editstyle/SKILL.md)

## 스타일 조회용 CLI / MCP · 선택 설치

기본 패키지는 Python 3.10+ 표준 라이브러리만 사용합니다. FFmpeg·Whisper·
편집기를 설치하지 않습니다. 아래 명령은 저장소 루트 기준입니다.

```bash
python3 -m pip install '.[mcp]'
editstyle list
editstyle search "cinematic"
editstyle get cinematic --markdown
editstyle read /absolute/path/EDITSTYLE.md
editstyle-mcp
```

MCP는 개인 보관함과 기본 프리셋의 목록·키워드 검색·원문 조회, 제공된 문서 읽기를 지원합니다. 영상 분석, 모델 호출,
편집기 조작, 파일 저장은 하지 않습니다. 검증된 효과 블록은 프레임 단위 적용 계획으로
변환할 수 있어요. 기본 프리셋의 효과 값은 실측값으로 간주하지 마세요. 내 스타일은 일반 Markdown 파일로 보관합니다.

## 무엇을 확인하나요?

- 레퍼런스를 볼 수 있을 때만 시간 근거를 남기며, 관측·추론·취향·미확인을 구분합니다.
- 편집기 이름이 아닌 실제 연결 도구와 입력 규격을 확인합니다.
- 제안, 실행했지만 미검증, 확인 완료, 미지원, 실패를 구분해 결과를 보고합니다.

이 흐름은 에이전트가 따르는 스킬 지침입니다. 모든 호스트의 동작을 강제하는
샌드박스나 자동 품질 보증 장치는 아닙니다. 편집 결과와 스타일 재현 품질은
실제 영상·편집기에서 별도로 검증해야 합니다.

## 보존한 실험 구현

기존 [BYOK 보조앱](docs/COMPANION.md)과 [Premiere·Resolve 내부 확장](docs/PLUGINS.md)은
실험용으로 보존했습니다. 현재 주력 경로의 필수 구성요소가 아닙니다.
`cutai/`와 `desktop/`의 이전 독립 편집기는 [역사 문서](docs/LEGACY_CUTAI.md)에 남겼습니다.
[제품 방향](docs/PRODUCT_DIRECTION.md)을 참고하세요.

## 개발과 스킬 패키징

```bash
uv sync --extra app --extra mcp --extra dev
uv run python -m unittest tests.test_style_bridge tests.test_skill_bundle -v
python3 scripts/build-skill.py
```

`dist/skills/editstyle-skill.zip`에는 스킬, 스타일 템플릿, 편집기 전달 지침과
기본 프리셋 8개가 포함됩니다. 호스트 자동 설치나 마켓플레이스 등록은 하지 않습니다.
Python wheel에는 경량 `editstyle/` 패키지와 선택 설치용 실험 앱이 포함됩니다.
