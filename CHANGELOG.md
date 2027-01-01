# Changelog

## [0.8.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.7.0...v0.8.0) (2027-01-01)


### Features

* add a quick check for the stop hook and carry Layover's fixes ([#64](https://github.com/olaheavy-dev/house-template-base/issues/64)) ([811a02c](https://github.com/olaheavy-dev/house-template-base/commit/811a02cf050e957a6855a8a7bfa6a0e95d7d4bd3))
* every project gets the Context7 MCP server in .mcp.json ([#56](https://github.com/olaheavy-dev/house-template-base/issues/56)) ([dd76599](https://github.com/olaheavy-dev/house-template-base/commit/dd765997ff91a0908517157c6383d83492a2ecf4))
* let a project choose the folders its stack layers go in ([#65](https://github.com/olaheavy-dev/house-template-base/issues/65)) ([f3e3efa](https://github.com/olaheavy-dev/house-template-base/commit/f3e3efaec277a2de47cdef40bd70f8986b018d30))

## [0.7.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.6.1...v0.7.0) (2026-11-12)


### ⚠ BREAKING CHANGES

* remove the dotnet stack ([#50](https://github.com/olaheavy-dev/house-template-base/issues/50))
* retire the agent_kit option ([#49](https://github.com/olaheavy-dev/house-template-base/issues/49))

### Features

* generated projects follow the shared agent-workflows process, with Code Review Rules and a status.md handover ([#45](https://github.com/olaheavy-dev/house-template-base/issues/45)) ([8bca364](https://github.com/olaheavy-dev/house-template-base/commit/8bca364785ad6a58db41f69770826c234e1bc80f))
* remove the dotnet stack ([#50](https://github.com/olaheavy-dev/house-template-base/issues/50)) ([b828cdb](https://github.com/olaheavy-dev/house-template-base/commit/b828cdb055207d7b5fd0f5ead63049824d17fe15))
* retire the agent_kit option ([#49](https://github.com/olaheavy-dev/house-template-base/issues/49)) ([c1bc3e3](https://github.com/olaheavy-dev/house-template-base/commit/c1bc3e3c611547115316566dab0b6a0ae222db62)), closes [#46](https://github.com/olaheavy-dev/house-template-base/issues/46)

## [0.6.1](https://github.com/olaheavy-dev/house-template-base/compare/v0.6.0...v0.6.1) (2026-11-06)


### Bug Fixes

* template-update keeps going when one layer's update fails ([#37](https://github.com/olaheavy-dev/house-template-base/issues/37)) ([2719694](https://github.com/olaheavy-dev/house-template-base/commit/2719694841ead3771864cf561227de3157b416fe))

## [0.6.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.5.0...v0.6.0) (2026-10-27)


### Features

* block a code-scanning alert of any severity in generated projects and here ([#32](https://github.com/olaheavy-dev/house-template-base/issues/32)) ([c75e1c4](https://github.com/olaheavy-dev/house-template-base/commit/c75e1c4789cdc53322595a39699bf3a0fb6bdff6))

## [0.5.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.4.0...v0.5.0) (2026-10-27)


### Features

* prepare for the dotnet stack with its compose include, the microsoft learn mcp server and sdk updates ([#28](https://github.com/olaheavy-dev/house-template-base/issues/28)) ([0007a55](https://github.com/olaheavy-dev/house-template-base/commit/0007a55b3ed8e149a34035ffbc9e47959d40e6dc))


### Bug Fixes

* leave nuget lock files as nuget writes them ([#30](https://github.com/olaheavy-dev/house-template-base/issues/30)) ([47a7728](https://github.com/olaheavy-dev/house-template-base/commit/47a7728f3e01e628d10a8cc163162cebd0d00a6e))

## [0.4.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.3.0...v0.4.0) (2026-10-27)


### Features

* pass the commit to image builds as GIT_COMMIT ([#26](https://github.com/olaheavy-dev/house-template-base/issues/26)) ([d4c60b2](https://github.com/olaheavy-dev/house-template-base/commit/d4c60b2ffa6a62b7dc7ef3f43cb14c500bed367b))

## [0.3.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.2.2...v0.3.0) (2026-10-26)


### Features

* include the frontend's compose file for nextjs projects ([#24](https://github.com/olaheavy-dev/house-template-base/issues/24)) ([d7ccd53](https://github.com/olaheavy-dev/house-template-base/commit/d7ccd53aa6d4570e047adefcb6f7531b345ac410))

## [0.2.2](https://github.com/olaheavy-dev/house-template-base/compare/v0.2.1...v0.2.2) (2026-10-26)


### Bug Fixes

* install pnpm without Corepack, and give nextjs projects the Next.js DevTools MCP server ([#22](https://github.com/olaheavy-dev/house-template-base/issues/22)) ([b1ae4fb](https://github.com/olaheavy-dev/house-template-base/commit/b1ae4fbc0e3521495df9dc844ccd5bde516c345a))

## [0.2.1](https://github.com/olaheavy-dev/house-template-base/compare/v0.2.0...v0.2.1) (2026-10-26)


### Bug Fixes

* show stack layers a publish-image call that passes zizmor and actionlint ([#20](https://github.com/olaheavy-dev/house-template-base/issues/20)) ([a7019ae](https://github.com/olaheavy-dev/house-template-base/commit/a7019ae34459ed7f76686c4b3e242e4cb12d1f5d))

## [0.2.0](https://github.com/olaheavy-dev/house-template-base/compare/v0.1.4...v0.2.0) (2026-10-25)


### Features

* root compose.yaml that includes each stack layer's compose file ([#18](https://github.com/olaheavy-dev/house-template-base/issues/18)) ([c8089fe](https://github.com/olaheavy-dev/house-template-base/commit/c8089fe9f42b1ae748008b84eb40f0e73e9f2ea3))

## [0.1.4](https://github.com/olaheavy-dev/house-template-base/compare/v0.1.3...v0.1.4) (2026-10-25)


### Bug Fixes

* guard the secrets folder itself, and let a configured token unblock template updates ([#16](https://github.com/olaheavy-dev/house-template-base/issues/16)) ([5288027](https://github.com/olaheavy-dev/house-template-base/commit/5288027525a1154a03ec2af9ac0458d2f82f5d1a))

## [0.1.3](https://github.com/olaheavy-dev/house-template-base/compare/v0.1.2...v0.1.3) (2026-10-25)


### Bug Fixes

* say none when a project uses the base layer alone ([#14](https://github.com/olaheavy-dev/house-template-base/issues/14)) ([a4f41a7](https://github.com/olaheavy-dev/house-template-base/commit/a4f41a7440f98d58a76ceb95355c5066ee96399b))

## [0.1.2](https://github.com/olaheavy-dev/house-template-base/compare/v0.1.1...v0.1.2) (2026-10-25)


### Bug Fixes

* open template-update PRs with a token and keep Actions PR creation off ([#12](https://github.com/olaheavy-dev/house-template-base/issues/12)) ([c290ccf](https://github.com/olaheavy-dev/house-template-base/commit/c290ccffa8ac132cae8954cf9aaee3841d23736a))

## [0.1.1](https://github.com/olaheavy-dev/house-template-base/compare/v0.1.0...v0.1.1) (2026-10-25)


### Bug Fixes

* refuse config overrides, honour push.default and keep eval context in the push guard ([#10](https://github.com/olaheavy-dev/house-template-base/issues/10)) ([4888d75](https://github.com/olaheavy-dev/house-template-base/commit/4888d750769c61b7c31a1f93a3ac8d06ee5a8c40))

## 0.1.0 (2026-10-25)


### Features

* agent rulebook, guardrail hooks and the base copier template ([#1](https://github.com/olaheavy-dev/house-template-base/issues/1)) ([742aa39](https://github.com/olaheavy-dev/house-template-base/commit/742aa390d8a57ffb0e3ffae608e30751730d03a0))
* CI, security and supply-chain workflows for generated projects ([#5](https://github.com/olaheavy-dev/house-template-base/issues/5)) ([e5e7f31](https://github.com/olaheavy-dev/house-template-base/commit/e5e7f31fddb02415e9e083574dd0328e28fed48e))
* repository governance as code for generated projects ([#6](https://github.com/olaheavy-dev/house-template-base/issues/6)) ([75e00c7](https://github.com/olaheavy-dev/house-template-base/commit/75e00c711979fd7b370a7150f7cdda115e1f931e))
* self-test the template, test updates, release with release-please, govern this repo ([#7](https://github.com/olaheavy-dev/house-template-base/issues/7)) ([9bfa011](https://github.com/olaheavy-dev/house-template-base/commit/9bfa011b903efe57baa464a41f32fcbadb27ef97))

## Changelog

Releases are written here by release-please from the Conventional Commit titles merged to main.
