# Antigravity Skill Token Saver (스킬·규칙 토큰 절약 가이드)

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0f4c75.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Platform-Google%20Antigravity-1d6e59.svg" alt="Google Antigravity" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20Zero--Dep-394eff.svg" alt="Python 3.10+ Zero-Dep" />
  <a href="https://github.com/antigravity-bot"><img src="https://img.shields.io/badge/Co--built%20with-Google%20Antigravity-4285f4.svg" alt="Google Antigravity" /></a>
</p>

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
</p>

<p>
  <strong>Languages:</strong>
  <a href="./README.md">English</a> ·
  <strong>한국어</strong>
</p>

---

**Google Antigravity**에서 커스텀 스킬(Skills)과 규칙(Rules)이 매 턴 소비하는 **상시 컨텍스트 토큰 부담을 기능·트리거 손실 없이 대폭 줄이는 실전 가이드**, 복붙용 템플릿, 그리고 무의존성 Python 감사 CLI 저장소입니다.

---

## 왜 안 쓰는 스킬(Skill)도 토큰을 먹고 있을까?

Antigravity는 **점진적 공개(Progressive Disclosure)**를 쓰기 때문에 “스킬은 호출하기 전까지 토큰을 아예 안 쓴다”고 오해하기 쉽습니다. **절반만 맞습니다.**

* **`SKILL.md` 전체 본문과 `references/` 파일**은 실제로 호출(자동 발동 또는 `/스킬명`)하기 전까지 로드되지 않습니다.
* **하지만 활성화된 모든 스킬의 YAML 프론트매터(`name`, 파일 경로, `description`) 목록**은 에이전트가 어떤 스킬을 쓸지 판단할 수 있도록 **매 턴 시스템 프롬프트에 상시 주입**됩니다.

| 커스터마이징 유형 | 평소(미호출 시) 매 턴 상시 부담 | 실제 사용 시 추가 부담 |
| :--- | :--- | :--- |
| **Rule** (`GEMINI.md`, `AGENTS.md`, `always_on`) | **파일 본문 전체** 매 턴 주입 (파일당 최대 `24,000`바이트) | 없음 (이미 전부 로드됨) |
| **Rule** (`trigger: model_decision` / `glob`) | 경로 + 짧은 `description`만 주입 | 조건 충족 시 본문 로드 |
| **Rule** (`trigger: manual`) | **0 토큰** (`@` 멘션 전까지 미주입) | `@` 멘션 시 본문 로드 |
| **Skill** (`SKILL.md`, 활성 상태) | **`name` + 경로 + `description`** 매 턴 주입 | 활성화 시 `SKILL.md` 본문 및 참조 파일 로드 |
| **비활성 로컬 플러그인 안의 Skill** | **0 토큰** (플러그인 OFF 시 번들 전체 제외) | ON 토글 시 다음 턴부터 즉시 활성화 |

> [!NOTE]
> Antigravity는 **Rules 전용 예산(`20,000` 토큰)**과 **Other Customizations 예산(Skills 메타데이터·MCP 툴 등 `20,000` 토큰)**을 별도로 관리합니다. 전역 스킬을 20~40개 이상 두고 각 `description`을 800~1,300자씩 길게 써두면, 스킬을 단 하나도 안 쓰는 일반 대화에서도 매 턴 수천 토큰이 고정 소비됩니다.

---

## 상시 토큰을 줄이는 공식 4대 전략

| 전략 | 평소 상시 토큰 | 켜고 끄는 번거로움 | `/스킬명`·자동발동 | 추천 상황 |
| :--- | :---: | :---: | :---: | :--- |
| **1. 용도별 로컬 플러그인 ON/OFF** *(추천)* | **0** (OFF 시) | 클릭 1번 (재시작 불필요) | ON일 때 완벽 지원 | 프로젝트 밖 대화도 많고 테마별로 몰아서 쓸 때 |
| **2. 기능 손실 없는 `description` 압축** | **약 60~75% 절감** | 1회 편집 후 없음 | 항상 지원 | 전역 스킬이나 켠 플러그인의 고정 부담 최소화 |
| **3. 프로젝트 전용 `.agents/skills.json`** | **0** (타 프로젝트) | 프로젝트당 초기 1회 | 해당 프로젝트만 지원 | 특정 프로젝트·기술 스택에서만 쓰는 스킬 |
| **4. 무거운 Rule 분리 (`model_decision`/`manual`)** | 최소 / **0** | 낮음 | 필요 시 / `@` 멘션 | 비대해진 `GEMINI.md` / `AGENTS.md` 다이어트 |

### 가장 효과적인 조합: **전략 1 + 전략 2**

1. **전역에 흩어진 개인 스킬을 용도별 로컬 플러그인 2~3개로 패키징**합니다(`~/.gemini/config/plugins/<pack-name>/`, `plugin.json`에 `"disabled": true` 설정).
   * 서로 연계되는 동반 스킬은 같은 팩에 묶어 둡니다.
   * 이동한 스킬 내부에 `~/.gemini/config/skills/<skill>`처럼 하드코딩된 스크립트 경로나 링크가 있다면 새 플러그인 경로(`~/.gemini/config/plugins/<pack>/skills/<skill>`)로 함께 갱신합니다.
   * **Customizations > Installed** 화면(또는 CLI `agy plugin enable/disable <pack>`)에서 필요할 때만 켜면 **재시작 없이 다음 턴부터 즉시 반영**됩니다.
2. **각 스킬의 YAML `description`을 약 250~380자 선으로 압축**하되 아래 요소는 반드시 보존합니다.
   * 핵심 기능 및 동작 모드(예: Coach vs Production, 읽기 전용 vs 수정)
   * 실제 프롬프트에 등장할 핵심 키워드(제품명·모델명·다국어 트리거)
   * 명확한 `"Use when..."` 발동 조건
   * *(내부 카탈로그, 참고 논문 수, 세부 프레임워크 나열 등은 `SKILL.md` 본문으로 내려 평소 0 토큰으로 유지합니다.)*

### 예시 절감 효과 (가상 10개 스킬 시나리오)

프론트매터가 평균 ~900자씩 작성된 전역 스킬 10개(합계 ~9,000자, 언어 비중에 따라 대략 ~2,500~3,200 토큰)를 정리한 예시입니다.

* **적용 전 (전역 스킬 10개 상시 로드):** 매 턴 ~9,000자 프론트매터 상시 주입
* **적용 후 (`disabled: true` 로컬 플러그인 3개 분리 + `description` ~350자 압축):**
  * **3개 팩 모두 OFF (일반 대화):** **0자 / 0 토큰** (유휴 비용 -100%)
  * **필요한 팩 1개만 ON:** **~1,000~1,400자** (기존 대비 약 85% 절감)
  * **3개 팩 모두 동시 ON:** **~3,500자** (트리거 손실 없이 기존 대비 약 60% 절감)

---

## 저장소 구성

```text
antigravity-skill-token-saver/
├── LICENSE                                  # MIT License
├── README.md                                # 영문 가이드 (기본)
├── README.ko.md                             # 한국어 가이드
├── CONTRIBUTORS.md                          # Human × AI 역할 분담
├── docs/
│   ├── architecture-and-budgets.md          # 공식 20K 예산, 24KB 제한 및 점진적 공개 구조
│   ├── description-compression-guide.md     # Before/After YAML description 압축 플레이북
│   └── migration-checklist.md               # 안전한 플러그인 이전 및 내부 경로 갱신 체크리스트
├── templates/
│   ├── local-plugin-pack/                   # 바로 복사해 쓰는 토글형 로컬 플러그인 템플릿
│   │   ├── plugin.json                      # 기본 OFF ("disabled": true)
│   │   ├── README.md
│   │   └── skills/example-workflow/SKILL.md
│   ├── project-skills.json                  # 프로젝트 전용 .agents/skills.json 템플릿
│   └── model-decision-rule.md               # 점진적 공개용 Rule 템플릿
└── scripts/
    ├── audit_customization_tokens.py        # 무의존성 Python 3.10+ 로컬 토큰·비대화 감사 CLI
    └── test_audit_customization_tokens.py   # 자동 단위 테스트 (가상 픽스처 사용)
```

---

## 빠른 시작: 내 설정 안전하게 감사하기

외부 패키지 설치 없이 Python 3.10+ 표준 라이브러리만으로 로컬 Antigravity 설정을 읽기 전용 감사할 수 있습니다. 기본적으로 홈 디렉터리 경로는 **`~`로 자동 마스킹**되어 OS 사용자 이름이 출력에 노출되지 않습니다.

```bash
# 1. 단위 테스트 실행 (임시 가상 픽스처만 사용 — 실제 설정 미접근)
python scripts/test_audit_customization_tokens.py -v

# 2. 전역 Antigravity 설정(~/.gemini, ~/.agents) 감사
python scripts/audit_customization_tokens.py

# 3. 특정 워크스페이스 포함 및 description 경고 기준 조정 (기본값: 450자)
python scripts/audit_customization_tokens.py --workspace /path/to/project --warn-chars 380

# 4. Markdown 또는 JSON 리포트 출력
python scripts/audit_customization_tokens.py --format markdown
python scripts/audit_customization_tokens.py --format json
```

---

## 기여자 (Contributors)

상세 역할은 [CONTRIBUTORS.md](./CONTRIBUTORS.md)에 정리되어 있습니다.

| Contributor | 역할 | 담당 범위 |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | **Human Creator, Architecture Director & Privacy Reviewer** | Antigravity Rules vs Skills 컨텍스트 예산 병목 발견, 용도별 토글형 로컬 플러그인 + 무손실 `description` 압축 아키텍처 결정, 개인정보·비공개 스킬 미노출 기준 수립 및 MIT 공개 승인 |
| <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) | **AI Research Analyst, Guide Author & Tooling Co-Developer (`Google Antigravity`)** | 공식 Antigravity 예산·점진적 공개 메커니즘 검증, 영문/한국어 가이드 및 템플릿 작성, 무의존성 Python 감사 CLI 구현·테스트, 배포 전 프라이버시 누출 검사 수행 |

---

## 라이선스

**[MIT License](./LICENSE)**로 배포됩니다. Copyright (c) 2026 `hobby-programmer-5000`.

---

<p align="center">
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="22" height="22" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="22" height="22" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
  &nbsp;·&nbsp;
  <sub>Co-built with Google Antigravity · MIT License</sub>
</p>
