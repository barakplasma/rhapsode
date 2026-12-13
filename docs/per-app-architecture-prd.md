# PRD for per-app architecture diagrams in Rhapsode

## Problem statement

A Homer card identifies an app and opens it. A reader who wants to understand the app's components and request flow has to find its repository, identify the relevant files, and trace the flow manually.

## Solution

An operator can opt an approved app into architecture diagrams by specifying its public GitHub repository, an exact commit, and the files that describe its architecture. Rhapsode generates an interactive Archify diagram and adds an **Architecture** link to the app's Homer card. A reader can follow the diagram's source links to the cited lines at that commit.

## User stories

1. As a dashboard reader, I want an Architecture link on an app's card so I can understand its major components before opening the repository.
2. As a dashboard reader, I want the arrows to show how the app's components interact so I can trace the main request or data path.
3. As a maintainer, I want component links to land on the cited files and lines at an exact commit so I can verify the diagram.
4. As an operator, I want to select the apps that receive diagrams so I can roll out the feature one app at a time.
5. As an operator, I want to choose the source files the agent reads so I can control the scope and keep requests small.
6. As an operator, I want the existing hostname approval to apply to architecture links so a pending or hidden app stays off Homer.
7. As an operator, I want dashboard cards and API links to stay available if source retrieval, generation, or rendering fails.
8. As an operator, I want unchanged inputs to reuse the generated diagram so polling does not make repeated model calls.
9. As an operator, I want to update the configured commit to refresh a diagram and remove its source mapping to withdraw it.
10. As a maintainer, I want the source-only diagram to show the app at the configured commit so readers can distinguish a code snapshot from the currently running deployment.

## Implementation decisions

- The feature starts disabled. A Helm-configurable mapping binds exact hostnames to a public GitHub repository, full commit SHA, and bounded list of evidence files. The app must already pass the dashboard's approval and visibility checks.
- Fetch the configured files without private-repository credentials. Supply only those numbered files and public repository identity to a separate structured model request. The request has no tools. Bound the input size and allow a compact set of node and edge fields.
- Require every component to cite source lines the model received. Validate citation ranges and edge endpoints before invoking Archify. Use the pinned public repository identity to build source URLs.
- Put an Architecture quick link on the same Homer card as the existing app and API links. Serve rendered HTML through an optional Rhapsode Service behind an operator-configured HTTPS URL. The Homer ConfigMap holds links and the existing metadata cache can hold compact diagram specifications.
- Cache by the selected source configuration. Treat generation, source retrieval, and rendering failures as per-app failures, with a retry backoff. Publish an architecture link only for an artifact that was successfully rendered and is currently approved.
- An artifact covers the selected source at its pinned revision. Live Kubernetes routing, private repo access, automatic source discovery, and changes to app repositories are out of scope.

## Acceptance checks

- Default settings produce the existing dashboard output.
- An approved, configured app gets a working Architecture link and an Archify page with source links at the pinned revision. Repeated reconciles reuse unchanged work.
- Invalid citation ranges, unavailable files, or renderer failures produce no Architecture link. The app's ordinary card still appears.
- Pending and hidden apps receive no diagram. Removing a hostname's approval or mapping also withdraws its previously served page, unless another approved mapping for the same source still uses it.
- The Helm chart exposes the artifacts port only when the feature is configured. A deployed HTTP route is configured separately by the operator.

## Testing

Exercise the existing controller reconcile-to-Homer seam with fake source, model and cluster responses. Test source bounds and mapping validation at their external boundaries. Render a representative specification with the pinned Archify runtime and verify the served HTML and its commit-pinned source links.
