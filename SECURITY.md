# Activity studies and queue

The study and probe commands send synthetic instructions to a loopback
llama.cpp endpoint. They retain full response bodies, including arbitrary
model text. Review new logs before sharing. Export uses trusted local files.
Keep the worker database in an isolated schema without other writers.
Never use this test queue as a production authorization service.

# Trust boundaries

Use synthetic inputs only. Imported adapters execute arbitrary Python with
the caller's privileges. The eight-step limit cannot stop a hanging callable.
Run unfamiliar code separately with resource limits, no credentials and no
network. The loopback adapter needs a trusted inference server.

SQLite triggers reject ordinary event updates and deletes. The database owner
can bypass them. JSON exports are unsigned. Report generation checks matrix
coverage and recomputes verdicts, but cannot establish provenance. Only process
trusted run folders. Reports embed keys, model IDs, usage and traces. Never
use credentials as identifiers. Review all generated content before release.

The demonstration is a static replay with no live execution endpoint.
Host it separately with no authenticated origin privileges. Report security
issues privately to the maintainer before disclosing sensitive details.
