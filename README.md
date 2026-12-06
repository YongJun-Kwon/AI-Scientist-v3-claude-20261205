
<p align="center">
<img src="docs/assets/logo.png" alt="The Agentic Scientist" width="800" />
</p>

<h1 align="center">
  The Agentic Scientist<br>
  <sub>Orchestrating Coding Agents for Automated Scientific (Co-)Discovery</sub>
</h1>

<p align="center">
  <i>Turn a task description into experiments, ablations, and a paper, driven by coding agents.</i>
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2610.18933"><img src="https://img.shields.io/badge/arXiv-2610.18933-b31b1b.svg" alt="arXiv"></a>
  <a href="https://arxiv.org/pdf/2610.18933"><img src="https://img.shields.io/badge/Paper-PDF-red.svg" alt="Paper PDF"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License: Apache 2.0"></a>
</p>

## Claude Code Edition (`AI-Scientist-v3-claude`) — 원본 대비 변경점 및 구축 과정

이 디렉터리는 [SakanaAI/AI-Scientist-v3](https://github.com/SakanaAI/AI-Scientist-v3) (`f8ae47d`, Apache-2.0)를 기반으로 **Anthropic Claude Code (`claude-opus-5-5`, High)**를 메인 에이전트로 구성한 독립 버전입니다(2026-12-05 구축, 기존 Gemini 버전과 완전 분리).

### 3사 교차 검증 아키텍처
| 역할 | 사용 모델 / 인증 | 비고 |
|---|---|---|
| **메인 연구·실험·어블레이션·사후분석·논문·개념도 제작** | **Anthropic Claude Code (`claude-opus-5-5`, `reasoning_effort=high`)** / `CLAUDE_CODE_OAUTH_TOKEN` (또는 `ANTHROPIC_API_KEY`) | 6단계 전체 + Autoillustrate Phase 1·2·3·6 에이전트 |
| **개념도 AI 이미지 리스타일 & VLM 시각 감사 (Phase 3·5·6)** | **Google Vertex AI ADC (`gemini-nano-banana-2.1` + `gemini-4-neon`)** | Anthropic에 이미지 모델이 없어 GCP 크레딧으로 교차 검증 (`GEMINI_API_KEY` 복귀 시에도 자동 호환) |
| **선택 외부 AI 논문 심사 (`review` / `agsci review`)** | **OpenAI `gpt-6.2-astra`** (`OPENAI_API_KEY` 필수, `.env.review` 우선 로드) | `.env.review` 격리로 개념도 과금과 완전 분리 (`OPENAI_API_KEY` 미설정 시 `rc=1`로 거부, 대체 모델 폴백 없음) |

### Sakana AI 원본(`f8ae47d`) 대비 변경점

| 영역 | 원본 | Claude Code 버전 | 수정 파일 |
|---|---|---|---|
| **기본 에이전트·모델** | `claude`, `model: null`, `reasoning_effort: null` | **`claude`, `model: claude-opus-5-5`, `reasoning_effort: high`** | `configs/config.yaml`, `configs/pipeline_config.yaml` |
| **개념도 Vertex AI ADC 연동** | `OPENAI_API_KEY`/`GEMINI_API_KEY` 없으면 `--skip-enhance`, `claude` 개념도 인증 시딩에 ADC 미포함 | **Vertex 개념도 백엔드 선택 시(`CONCEPT_FIGURE_SEED_VERTEX_ADC=1`)에만 ADC 파일 조건부 전달** + `gemini-nano-banana-2.1`/`gemini-4-neon` 자동 선택 + `Dockerfile` 패치 내장 | `src/scripts/lib/concept_figure.sh`, `src/scripts/paper.sh`, `src/scripts/paper_edit.sh`, `src/docker/agent-cli/Dockerfile`, `src/docker/agent-cli/autoillustrate_vertex_gemini.patch` |
| **외부 교차 심사 (`review`)** | `OPENAI_API_KEY` + `gpt-5.6-terra` 전용 | **`gpt-6.2-astra`** 업그레이드(`n=1` 제거, 공식 단가 `$8/$40`) + **`.env.review` 자동 우선 로드**(원본과 동일하게 `OPENAI_API_KEY` 필수, 대체 모델 폴백 없음) | `src/aireview.py`, `src/agsci/review.py`, `src/pipeline/review.py`, `src/investigation/ai_review_cost.py` |

### 구축 과정 (Build Log · 2026-12-05)

1. **원본 분기 및 격리 클론**
   - 기존 Gemini 버전(`~/AI-Scientist-v3`)을 건드리지 않고 Sakana AI 원본 커밋(`f8ae47d`)에서 `/Users/yongjunkwon/Develop_v3/AI-Scientist-v3-claude`를 새로 클론하고 `origin`을 공식 원본으로 유지.
2. **Claude Opus 5.5 기본값 고정**
   - `configs/config.yaml`과 `configs/pipeline_config.yaml`에 `agent.name: claude`, `agent.model: claude-opus-5-5`, `agent.reasoning_effort: high` 지정.
3. **3사 교차 검증 모듈 구성**
   - `src/scripts/lib/concept_figure.sh`: `concept_figure_auth_paths`는 에이전트별 인증 파일만 유지하고, `select_concept_figure_backend`가 Vertex AI ADC 백엔드를 선택해 `CONCEPT_FIGURE_SEED_VERTEX_ADC=1`을 설정한 경우에만 `seed_concept_figure_auth`가 `.config/gcloud/application_default_credentials.json`을 조건부 복사하며 `gemini-nano-banana-2.1` + `gemini-4-neon`을 선택하도록 수정.
   - `src/scripts/paper.sh`, `src/scripts/paper_edit.sh`: Vertex AI ADC 감지 추가.
   - `src/docker/agent-cli/Dockerfile` 및 `autoillustrate_vertex_gemini.patch`: 신규 빌드 시에도 `autoillustrate@0.4.8`의 Vertex AI ADC·최신 모델·`metrics.js` 단가표가 재현되도록 통합하고, 설치된 `@google/gemini-cli` 버전을 빌드 로그와 `/etc/gemini-cli-version`에 기록.
   - `src/aireview.py`, `src/agsci/review.py`, `src/pipeline/review.py`, `src/investigation/ai_review_cost.py`: `gpt-6.2-astra` + `.env.review` 우선 로드 반영(원본과 동일하게 `OPENAI_API_KEY` 필수, 대체 심사 모델 폴백 없음).
4. **Lima Ubuntu Linux VM (`agsci`) 실행 환경 구축**
   - macOS 호스트의 Linux 전제 문제(`/tmp` 심볼릭 링크, `/dev/shm` 부재, `.venv` 바이너리 불일치)를 피하기 위해 `agsci` VM의 네이티브 ext4(`~/AI-Scientist-v3-claude`)에 복사 후 `uv sync --python 3.12`(89개 패키지) 실행.
   - VM 내부 `.env`(`chmod 600`)에 `CLAUDE_CODE_OAUTH_TOKEN`(구독, 따옴표 제거 처리) + Vertex AI 변수(`GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `GOOGLE_GENAI_USE_VERTEXAI=true`) + 외부 서비스 키(`OPENALEX_EMAIL`, `HF_TOKEN`) 저장.
   - VM 내부 `.env.review`(`chmod 600`)에 `OPENAI_API_KEY` 격리 저장(기존 `.env`와 분리).
   - Docker 이미지는 이미 `@anthropic-ai/claude-code@2.1.285`와 `autoillustrate` 패치가 통합된 `agentic-scientist/agent-cli:latest`를 그대로 재사용.
5. **사전 진단 및 스모크 검증** (전체 6단계 E2E는 Gemini 판에서 완료, Claude 판은 사전 진단·드라이런·단일 컨테이너 스모크 확인)
   - `agsci doctor examples/circpack`: **`20 ok · 9 warnings · 0 failures`** (`ok resolved run agent=claude`, `ok credentials claude: CLAUDE_CODE_OAUTH_TOKEN`)
   - `agsci run examples/circpack container.network=bridge --dry-run`: **PASS** (전 6단계 `claude-opus-5-5`, `reasoning_effort=high`, `results/circpack/claude/...` 확인)
   - `concept_figure.sh` 검증: `CF_FLAGS=--enhance-model gemini-nano-banana-2.1 --audit-vlm gemini-4-neon --unit-test-vlm gemini-single`, Vertex 백엔드 선택 시에만 `CONCEPT_FIGURE_SEED_VERTEX_ADC=1`로 `.config/gcloud/application_default_credentials.json` 조건부 복사 확인(OpenAI/`--skip-enhance` 경로에서는 미복사)
   - Docker 컨테이너 라이브 스모크 테스트 (`headless claude --model claude-opus-5-5 --reasoning-effort high`): **`OK`** (`provider=anthropic`, `model=claude-opus-5-5`, `route=subscription`)

### 바로 실행하는 방법 (`agsci` Lima VM 내부)

```bash
limactl shell agsci
cd ~/AI-Scientist-v3-claude
source .venv/bin/activate
agsci doctor examples/circpack

# 축소 6단계 테스트 (CPU 예제)
agsci run examples/circpack container.network=bridge \
  investigation.execution.max_idea_cycles=2 \
  ablations.execution.num_replications=1 \
  ablations.execution.max_evals_per_variant=2 \
  posthoc.execution.max_selected_analyses=1
```

---

Agentic Scientist treats coding agents as AI scientists. Starting from a
`task.md`, the agents propose ideas, run experiments, evaluate outcomes against
the task rubric, and iterate toward stronger programs. The pipeline then runs
baselines and ablations, a sealed final evaluation, post-hoc analyses, and
writes the paper, with every stage kept under one run directory.

## Install

The recommended setup runs every agent phase inside Docker, which is the
default for `agsci run`. Install [Docker](https://docs.docker.com/get-docker/),
then build the agent image:

```bash
docker build -t agentic-scientist/agent-cli:latest -f src/docker/agent-cli/Dockerfile .
```

If the build cannot reach package mirrors, add `--network=host` to the
`docker build` command.

> **Security note** — Agentic Scientist launches coding agents with full tool
> permissions (Headless `--allow yolo`). They can run arbitrary commands and
> inherit the API keys you give them, and the task files and papers they read
> steer what they do. Keep runs inside the Docker image rather than on your
> workstation, only run tasks and sources you trust, and review run directories
> before sharing them: agent logs can echo document contents and paths.

### Prerequisites

- **Python ≥ 3.11 with [uv](https://docs.astral.sh/uv/)**. `uv sync` creates
  `.venv` and installs the `agsci` command:

  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  uv sync
  source .venv/bin/activate
  ```

- **API keys** in a `.env` file at the repo root (`ANTHROPIC_API_KEY`,
  `OPENAI_API_KEY`, `GEMINI_API_KEY`, ... whichever your agent
  needs). The pipeline mounts it into the agent containers. Never commit it.
- **Agent CLIs** are already inside the image. For native (non-containerized)
  runs, install the CLI of the agent you use plus Git and Node.js; versions and
  commands are in [docs/install.md](docs/install.md).
- **GPUs** are required only by the GPU task presets. The pipeline discovers
  them through `nvidia-smi` and refuses to start compute phases unless the
  visible GPUs match the preset.
- **Autoillustrate** (optional) is built into the image for concept figures.
  To use it directly on the host, follow the single-command install in the
  [Autoillustrate README](https://github.com/SakanaAI/Autoillustrate#readme).

Run `agsci doctor` to check the host, or `agsci doctor examples/<task> preset=<task>`
to check everything one specific run needs (CLI, credentials, image, GPUs, task
scaffold).

## Quickstart

Point `agsci run` at a task directory. This runs the default six phases
(task drafting → investigation → ablations → final evaluation → post-hoc analysis
→ paper) on the CPU-only circle-packing example:

```bash
agsci run examples/circpack
```

Add `--dry-run` to validate the configuration and preview the exact commands
without running anything. Every option is a Hydra `key=value` override; `agsci
run --help` lists them all.

> **Note** — Agentic Scientist drives `claude`, `codex`, `cursor`, `opencode`,
> `gemini`, and `pi` through
> [Headless CLI](https://github.com/RobertTLange/headless-cli), so the same
> experiment can be repeated across agents and models: pick one with
> `agent.name=<agent> agent.model=<model>`.

Task drafting only writes a scaffold when the task directory has none; every
shipped example already includes its evaluator, so the drafting phase only
snapshots it and the investigation phase builds and validates the task runtime.
Drafting a task from a bare research brief is experimental (see
[example 8](#8-draft-a-task-from-a-research-brief-experimental)).

### What you get

Each run writes one predictable envelope under `results/`:

```text
results/<task>/<agent>/<run_id>/
├── task_drafting/ # drafting logs and validation audit
├── task/          # immutable run-local task snapshot
├── investigation/  # ideas, attempts, winner, and optimizer memory
├── ablations/     # baselines and ablations
├── final_evaluation/         # sealed final evaluation
├── posthoc/       # post-hoc analyses
└── paper/         # manuscript, PDF, manifest, and optional AI reviews
```

Investigation plus the task snapshot is enough to write a paper; the other
phases add evidence when available and are reported as degraded when they fail.
Browse any run in the browser with `agsci inspect start`
(`http://127.0.0.1:8765`).

## Recommended starting setup

The default configuration is the one to start with: the `claude` agent, every
phase in Docker, and the CPU-only `examples/circpack` task. It needs a Claude
login, no GPUs, and exercises every phase through to a compiled paper.

1. **Build the image and the Python environment** as described in
   [Install](#install).

2. **Create `.env` at the repo root.** Only the selected agent's keys are
   forwarded into its containers:

   ```bash
   CLAUDE_CODE_OAUTH_TOKEN=...   # claude, billed to your Claude subscription (ANTHROPIC_API_KEY for pay-per-token)
   OPENAI_API_KEY=...            # recommended: concept figures in the paper and the `review` phase
   ```

   Other agents: `codex` reads `OPENAI_API_KEY` or `CODEX_API_KEY`, `gemini`
   reads `GEMINI_API_KEY`, `cursor` reads `CURSOR_API_KEY`, and Bedrock-backed
   Claude reads the `AWS_*` variables. Concept figures use `OPENAI_API_KEY`,
   fall back to `GEMINI_API_KEY`, and otherwise ship a plain export.

3. **Export host variables only if you need them.** Everything else (host
   networking, the image, the `.env` mount) is already the `agsci run` default:

   ```bash
   export AGENTIC_TEMP_ROOT=/path/to/scratch       # existing writable dir on a large disk; default: $TMPDIR, /mnt/localssd, or /tmp
   export AGENT_CONTAINER_GPUS=device=<UUID,...>   # GPU presets only: which GPUs to use; default: the first `container.gpu_count` (x investigation workers) from nvidia-smi
   ```

4. **Check, preview, then run.** Shrinking the ablation and post-hoc budgets
   makes the first end-to-end run finish faster without skipping a phase:

   ```bash
   agsci doctor examples/circpack          # host, image, credentials, task scaffold
   agsci run examples/circpack --dry-run   # print every phase command, run nothing
   agsci run examples/circpack \
     investigation.execution.max_idea_cycles=2 \
     ablations.execution.num_replications=1 \
     ablations.execution.max_evals_per_variant=2 \
     posthoc.execution.max_selected_analyses=1
   ```

   The paper lands in `results/circpack/claude/<run_id>/paper/paper.pdf`;
   `agsci inspect start` browses the run. Drop the overrides for the default
   budgets (3 idea cycles, 5 ablation replications, 3 post-hoc analyses), then
   move on to the GPU task preset and a pinned model, for example
   `agsci run examples/grpo preset=grpo agent.model=claude-sonnet-5`.

## More examples

### 1. Reproduce a campaign task from its preset

Task presets under `configs/preset/` hold the campaign budgets, timeouts,
paper format, and required GPUs. `configs/preset/paper.yaml` is the shared
campaign preset and `configs/preset/grpo.yaml` composes it for the GRPO task
(two GPUs, harness-side GPU evaluation):

```bash
agsci run examples/grpo preset=grpo
```

### 2. Choose the agent and model

Explicit overrides win over the preset:

```bash
agsci run examples/grpo preset=grpo \
  agent.name=opencode \
  agent.model=amazon-bedrock/global.anthropic.claude-opus-5-5 \
  investigation.execution.max_idea_cycles=20
```

### 3. Resume a run or run only some phases

Every phase resumes against the run directory. The pipeline recovers the
original idea-cycle budget; pass the original agent and model again:

```bash
# Continue after investigation with ablations, post-hoc analysis, and the paper:
agsci run examples/circpack execution.phases=ablations,posthoc,paper \
  paths.run_dir=results/circpack/claude/20260331_094917

# Rewrite only the paper:
agsci run examples/circpack execution.phases=paper \
  paths.run_dir=results/circpack/claude/20260331_094917
```

### 4. Send the paper to an external reviewer

Adding the `review` phase sends the complete manuscript to the OpenAI-backed
reviewer. Review failures are recorded but never discard the paper:

```bash
agsci run examples/circpack paper.paper_format=iclr \
  execution.phases=task_drafting,investigation,ablations,final_evaluation,posthoc,paper,review
```

The same reviewer runs standalone on any PDF with `agsci review`. It reads
`OPENAI_API_KEY` from the environment or the repo `.env` and prints the review
JSON:

```bash
agsci review results/circpack/claude/<run_id>/paper/paper.pdf --output review.json
```

### 5. Tune individual phases

Each phase composes its stage's own config, so any stage key is reachable as
`<phase>.<key>`:

```bash
agsci run examples/circpack \
  investigation.execution.max_idea_cycles=5 \
  ablations.execution.num_replications=1 \
  posthoc.execution.max_selected_analyses=2 \
  paper.paper_format=iclr paper.paper_review_rounds=1
```

### 6. Run only the investigation loop

`agsci investigate` (`src/investigation/cli.py`) runs the idea/experiment loop on its own, natively by default,
optionally with parallel workers:

```bash
agsci investigate agent.name=claude paths.task_dir=examples/circpack \
  execution.workers=2 execution.max_idea_cycles=4
```

See [docs/usage.md](docs/usage.md) for the standalone investigation loop, its container
mode, and every argument.

### 7. Run a pre-authored GPU task

`examples/grpo` ships its own evaluator and needs two GPUs: vLLM sampling on
one, training on the other. Fetch the model weights once (about 3 GB, into
`examples/grpo/resources/`), then declare the GPUs the task needs:

```bash
uv run examples/grpo/download_model.py
agsci run examples/grpo container.gpu_count=2 \
  investigation.execution.harness_evaluated_attempts=true \
  investigation.execution.gpu_evaluation=true
```

To explore ideas in parallel, add investigation workers. Each worker gets its
own `container.gpu_count` slice, so two workers need four visible GPUs:

```bash
agsci run examples/grpo container.gpu_count=2 investigation.execution.workers=2 \
  investigation.execution.harness_evaluated_attempts=true \
  investigation.execution.gpu_evaluation=true
```

Each evaluation trains for 1-2 hours; raise
`investigation.execution.harness_evaluation_timeout_seconds` above its 7200 s
default if the harness cuts runs short.

### 8. Draft a task from a research brief (experimental)

A task directory holding only a `task.md` brief makes the drafting phase write
the initial program, evaluators, and task contract itself:

```bash
agsci run examples/circpack_task_drafting execution.phases=task_drafting
```

This works for simple tasks such as circle packing but is not yet robust: for
larger tasks like the world-model or tabular distribution-shift examples it
may fail to produce a scaffold that matches the full pipeline contract. Start
from a shipped scaffold for anything beyond a small task, and check the
drafting audit under `task_drafting/` when a draft is rejected. See
[docs/task_drafting.md](docs/task_drafting.md).

A draft that fails before publication (a network drop, a Docker error, an
exhausted repair budget) can continue from its accepted design and staged
scaffold instead of starting over. Every validation gate runs again:

```bash
agsci run examples/circpack_task_drafting execution.phases=task_drafting \
  paths.run_dir=results/circpack_task_drafting/claude/<run_id> \
  investigation.task_drafting.resume_from=latest
```

## Agent skills: set up a task and run a campaign

Two agent skills under [`skills/`](skills/) let a coding agent such as Claude
Code or Codex do the setup with you. Each skill asks you only for the decisions
that are yours: the science, the compute, cost and consent. It picks defaults
for everything else.

- [`setup-task`](skills/setup-task/SKILL.md) turns a research problem,
  benchmark, or existing repository into a task directory that `agsci run`
  accepts. It asks about the metric, the editable files, the rules, and the
  cost of one evaluation. It then writes `task.md`, `evaluate.py`, and a
  baseline `program_0`, and runs the evaluator on the baseline and on programs
  that should fail. For small self-contained problems it can write just a
  `task.md` brief for the drafting phase instead.
- [`run-campaign`](skills/run-campaign/SKILL.md) launches and monitors a
  campaign on a validated task. It asks for the agent and model, compute, budget,
  phases, paper inputs, and consent for external review. It then runs the
  preflight checks and writes a local or Slurm launch script, which it submits
  only after your go-ahead. It reports progress with a status summary
  (`scripts/campaign_status.py`) and resumes or wraps up the run.

Both skills need a clone of this repo with `uv sync` done, because their
scripts use the harness code. Install them by linking the skill folders into
your agent's skills directory, from the repo root:

```bash
for skill in setup-task run-campaign; do
  mkdir -p ~/.claude/skills && ln -sfn "$PWD/skills/$skill" ~/.claude/skills/$skill   # Claude Code
  mkdir -p ~/.codex/skills && ln -sfn "$PWD/skills/$skill" ~/.codex/skills/$skill     # Codex
done
```

To make them available in a single project only, link them into that
project's `.claude/skills/` instead. Then ask your agent, for example:

```text
Use the setup-task skill to turn https://github.com/<org>/<benchmark> into an
AI-Scientist task at ~/tasks/<name>: agents may edit train.py, the score is the
official eval script, GPUs are available through Slurm partition <p>.
```

```text
Use the run-campaign skill to launch ~/tasks/<name> on one node and report its
status every hour.
```

## How it works

Six phases run in sequence: **Task drafting → Investigation → Ablations →
Final evaluation → Post-hoc analysis → Paper**, with optional **Review** and
**Revision** phases afterwards. Task drafting (experimental for tasks without a
shipped scaffold) turns `task.md` into a sealed evaluator and rubric;
investigation is the agentic idea → experiment → evaluate loop; ablations
compare the winning program against baselines and ablated variants; the final
evaluation re-scores it in a sealed environment; post-hoc analysis mines the artifacts for extra evidence; and the paper phase writes,
compiles, and audits the manuscript against that evidence. Each phase runs in its own container and only ever reads
the run-local snapshot, so results stay reproducible and `examples/` is never
modified. See [docs/pipeline.md](docs/pipeline.md) for the details.

## Documentation

- [Installation](docs/install.md) — agent CLI, Headless runtime, Docker
  build options, credentials, container options, Autoillustrate.
- [End-to-end pipeline](docs/pipeline.md) — `agsci run` recipes, presets,
  GPUs, resuming, ablations, and cost output.
- [Investigation loop usage](docs/usage.md) — standalone loop, parallel
  workers, containers, arguments, and checkpoints.
- [Task drafting](docs/task_drafting.md) — how tasks become sealed evaluators,
  qualification, and repair.
- [Variants pipeline](src/variants_pipeline/README.md) — stages, custom
  baselines, cross-task generalization, output layout.
- [Post-hoc pipeline](docs/posthoc_pipeline.md) — standalone architecture and
  resume flow.
- [Run Inspector](docs/run_inspector.md) — launch modes and overrides for the
  web UI.
- [Script reference](docs/scripts.md) — the individual agent scripts and
  their outputs.
- [Agent billing](docs/agent_billing.md),
  [temp storage](docs/temporary_storage.md),
  [GPU quarantine](docs/gpu_quarantine.md),
  [evaluation evidence](docs/evaluation_evidence.md),
  [paper final outcomes](docs/paper_final_outcomes.md),
  [no-winner studies](docs/no_winner_studies.md).

## Citation

If you use Agentic Scientist in your research, please cite
[our paper](https://arxiv.org/abs/2610.18933):

```bibtex
@article{agentic_scientist,
  title   = {The Agentic Scientist: Orchestrating Coding Agents for Automated Scientific (Co-)Discovery},
  author  = {Lange, Robert Tjarko and Grillotti, Luca and Yamada, Yutaro and Charakorn, Rujikorn and Ha, David},
  journal = {arXiv preprint arXiv:2610.18933},
  year    = {2026}
}
```
