# Compatibility boundaries

Files in this directory are the only supported legacy import boundary for
renamed shared services. They contain no business logic and emit no runtime
warnings. New Functions and tests must import the canonical owner directly.

Removal condition: repository-wide import audit has zero callers of the old
`functions/_shared/*.js` path, the published build has passed two clean
rebuilds, and the old path has been kept through one documented release.

