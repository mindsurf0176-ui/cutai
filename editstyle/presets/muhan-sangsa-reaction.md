# 무한상사풍 — 면접 리액션 편집

> EDITSTYLE v1
> Tags: 무한도전, 무한상사, 면접, 리액션, 예능, 줌인, variety, reaction
> Source: [오분순삭 · 무한상사식 압박 면접](https://www.youtube.com/watch?v=TFKm7SSfWbY) (MBC 2012-09-29 방송)
> Status: 초반 프레임 표본을 참고한 테스트 프리셋. 아래 효과 값은 실측값이 아니다.

## Rhythm
- 질문과 답변은 의미가 통하게 남긴다. 답변이 예상에서 벗어나는 순간에는 말을 자르기보다 상대방의 표정을 받을 자리를 만든다.
- 대사가 끝난 뒤 0.25초를 출발점으로 삼아, 표정이 잘 읽히는 시점에 리액션 숏으로 컷한다. 침묵이 웃음을 만드는 장면에서는 더 기다린다.

## Transitions
- 화자에서 상대방으로 넘어갈 때는 디졸브 대신 직컷으로 시험한다. 상대방 숏이 없으면 없는 컷을 만들어내지 않는다.

## Subtitles
- 대사 자막과 편집자의 짧은 상황 자막은 별개 레이어로 둔다. 한 장면에 둘이 겹쳐 읽히지 않으면 상황 자막을 생략한다.
- 상황 자막의 시작값: 리액션 컷 뒤 0.12초에 표시, 1.10초 유지, 화면 하단 중앙. 원본 대사나 방송 자막 대신 새 장면에 맞는 문구를 쓴다.

## Effects

아래 JSON은 수동 적용 또는 향후 어댑터용 제안 값이다. editstyle은 값을 검증하고 프레임 단위 계획을 만들지만, OpenFilm에 자동 적용하지 않는다. 모든 오프셋은 **새 영상에서 고른 리액션 컷의 시작** 기준이다.

```editstyle-effects
{
  "version": 1,
  "trigger": "user-selected-reaction-cut",
  "parameterOrigin": "authored-trial-values",
  "effects": [
    {
      "kind": "scale",
      "anchor": "subject-face",
      "keyframes": [
        {"offsetSec": 0, "scaleRelativeToBase": 1.0},
        {"offsetSec": 0.16, "scaleRelativeToBase": 1.12}
      ],
      "holdUntil": "end-of-reaction-shot"
    },
    {
      "kind": "text-overlay",
      "offsetSec": 0.12,
      "durationSec": 1.10,
      "position": "lower-center",
      "exampleText": "그 얘기가 아닌데…"
    }
  ]
}
```

## Rules

`reply-pause-reaction`은 장면 흐름 시험 규칙이다. 100–600ms는 방송에서 측정한 값이 아니고, 검토된 발화와 기존 컷만 선택에 사용한다.

```editstyle-scenes
{
  "version": 1,
  "styleId": "muhan-sangsa-reaction",
  "revision": 1,
  "patterns": [
    {
      "id": "reply-pause-reaction",
      "kind": "reply-pause-reaction",
      "maturity": "candidate",
      "timingOrigin": "authored",
      "evidenceRefs": [],
      "minGapMs": 100,
      "maxGapMs": 600
    }
  ]
}
```

- OpenFilm 복제 프로젝트에서 먼저 한 컷에만 시험한다. 표정을 읽기 어렵거나 얼굴이 프레임 밖으로 나가면 줌을 줄이거나 빼고, 자막을 읽기 전에 컷이 바뀌면 자막 길이 또는 문구를 조절한다.
- 방송 영상, 음원, 효과음, 로고, 원본 문구를 이 프리셋에 포함하지 않는다.

## Evidence
- 관찰: 압박 면접 클립의 약 00:04 프레임에서 영상에 합성된 문구를 확인했다. 약 00:19와 00:22 표본에서는 같은 문구가 읽히지 않았다. 재생 프레임의 표본 확인이며, 자막의 정확한 시작·끝은 측정하지 않았다.
- 미검증: 리액션 컷 전 정적 길이, 줌 비율과 키프레임, 오디오 효과, 다른 회차에서의 반복 여부. 위 숫자들은 OpenFilm에서 원본과 효과 적용본을 비교하기 위한 시작값이다.
- 대조 후보: [MBCentertainment · 무한상사 업무 능력 평가](https://www.youtube.com/watch?v=BjDCzTc0eyI). 이번에는 분석하지 않았다.

## Profile

```editstyle-profile
{
  "version": 1,
  "parameterOrigin": "authored-trial-values",
  "pacing": {
    "trimSilence": false,
    "cutInternalSilence": false,
    "minSilenceSec": 0.6
  },
  "transitions": {
    "defaultCut": "hard"
  },
  "captions": {
    "enabled": true,
    "preset": "bold",
    "position": "bottom"
  }
}
```
