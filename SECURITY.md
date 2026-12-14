# Security policy
Only the latest approved 1.x distribution is intended for fixes. This candidate has no production support or published security contact yet.

Enable GitHub private vulnerability reporting, push protection and secret scanning before launch. Report privately via **Security → Report a vulnerability**. If unavailable, contact the owner through an established private channel; use a public issue only to request a private channel. Do not post details, secrets, paths, files or personal data. Include version, platform, minimal synthetic reproduction, scope and mitigations. Revoke exposed credentials immediately. Maintainers should acknowledge privately, reproduce offline, coordinate a fix and publish an advisory after remediation.

Use only trusted, size-bounded XLSX inputs and isolated environments; XML defenses do not stop every resource-exhaustion risk. Do not run macros from unknown sources. A plugin is trusted Python code, not a sandbox. Use local models with egress disabled where required; cloud requests transmit counts and model name with credentials to the selected API. Check provider retention and billing. Treat all model text as untrusted. Never execute it.

The local regex scan is heuristic and excludes history, ignored files and compressed contents. Review staged files manually. Protect branches and `v*` tags, require reviews and CI; restrict Actions token permissions. The release job creates a draft only, never publishes to npm.
