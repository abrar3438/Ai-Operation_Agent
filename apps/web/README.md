# AI Operations Agent — Web Console

Complete Next.js + TypeScript + Tailwind operator console for the AI Operations Agent. All feature screens implemented and connected to the FastAPI backend.

## Features Implemented

- **App Shell & Navigation** — Responsive `AppShell` with desktop sidebar + mobile dropdown, `SidebarNav` with 5 sections
- **Assistant Console** (`/assistant`) — Request composer with 8,000-char counter, loading/error states, run status banner, final answer rendering, source citations, sanitized tool timeline, approval-required warning linking to `/approvals`
- **Run History** (`/runs`) — Search/filter by status/model, pagination, loading skeletons, empty/error states, run ID/preview/status/duration/tool-count
- **Run Detail / Trace** (`/runs/[runId]`) — Status, terminal reason, request preview, final answer, model/provider labels (no secrets), ordered trace timeline with collapsible sanitized details
- **Approvals Inbox** (`/approvals`) — Pending proposals with action type/business reason/run ID, detail view with sanitized parameters, explicit Approve/Reject with confirmation modal, disabled controls for decided/expired proposals, no optimistic updates
- **Evaluations Dashboard** (`/evals`) — Dataset version, run time, provider/model, task completion rate, safety violations (separated from quality), median/P95 latency, scenario outcome table, known limitations, empty state with run command
- **System Status** (`/status`) — API liveness, readiness diagnostics, PostgreSQL (required) + Redis (optional) health, no secrets/credentials/stack traces
- **Shared Components** — `PageHeader`, `StatusBadge`, `MetricCard`, `EmptyState`, `ErrorState`, `LoadingSkeleton`, `RunTimeline`, `ToolEventRow`, `SourceReference`, `ApprovalDecisionPanel`, `ConfirmDialog`
- **API Client** — Shared `api.ts` with operator auth headers (`X-Operator-Role`), typed responses matching backend contracts

## Local Commands

```bash
npm ci
npm run dev        # http://localhost:3000
npm run lint
npm run typecheck
npm run build
```

## Design & Architecture

- Design tokens follow `docs/DESIGN.md` (`globals.css`)
- Professional, calm operations console: neutral surfaces, restrained blue accent, consistent typography/spacing/borders
- Semantic HTML, accessible labels, keyboard-visible focus styles, responsive at 375px / tablet / desktop
- Console talks to FastAPI backend; never holds model key
- Next.js 16.4.0 (App Router, `output: "standalone"`), React 19, Tailwind 4, TypeScript 5, ESLint 9

## Verification

All frontend checks pass:
- `npm run lint` — 0 errors/warnings
- `npm run typecheck` — passed
- `npm run build` — compiled successfully with partial prerendering and Suspense boundaries