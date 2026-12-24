# Contributing

## Setup

Node 24 (see `.nvmrc`; `^22.13.0 || >=24` is accepted) and the pnpm version named in the
`packageManager` field of `package.json`.

```bash
pnpm install --frozen-lockfile
pnpm build
pnpm test
pnpm lint
```

CI runs these on every pull request and every push to `main`.

## Conventions

- TypeScript, strict, ESM only. Relative imports carry the `.js` extension.
- Source is in `<package>/src`, tests in `<package>/test`. A new package also needs a reference in
  the root `tsconfig.json`.
- Lint: ESLint with the recommended and typescript-eslint recommended rules.
- Formatting: Prettier, 100 columns, LF line endings. `pnpm format` applies it. Markdown and the
  task records are not formatted by it.
- Dependencies are pinned to exact versions, and `pnpm-lock.yaml` is committed. No install
  lifecycle scripts.

## Where vendor-specific code may live

`packages/` is agent-neutral: no vendor or agent names, SDKs or assumptions. Anything specific to
an LLM provider goes in `adapters/<provider>/` and implements an interface from `@atltuae/core`.
The dependency points one way: adapters import core, and core never imports an adapter.

## Sign-off

Sign off every commit under the [Developer Certificate of Origin](https://developercertificate.org/)
with `git commit -s`. Contributions are accepted under the repository's MIT licence.
