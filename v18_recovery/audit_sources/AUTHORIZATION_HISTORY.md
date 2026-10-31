# Recovery authorization history

- Original scientific GO: `1ba3e21e14b6cc7c1afe276e92ad60254ce19c317e73598fb7a1207fb4180946`.
- Infrastructure interruption retained 171 complete logical branches and one
  admitted 12-tick partial; original outputs and consumed marker remain sealed.
- First recovery freeze: `25041549208081baec29427fe521c3516f3148fe2085a203e6410048cf4475b8`.
  Root issued a supplemental GO at approximately 22:51 UTC, but messages crossed
  with a pre-execution portability requirement. The executor did not consume it
  and performed no main recovery transitions. Root explicitly revoked/held that
  unconsumed GO before the portability-only amended freeze.
- Superseding recovery freeze requires a new matching explicit root GO. The
  earlier GO cannot authorize the amended hash. Both manifests remain retained.
