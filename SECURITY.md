# Security

To report a security problem in the scripts, hooks or settings in this repo, use GitHub's private vulnerability reporting (Security tab > Report a vulnerability). Please don't open a public issue.

`eval/fixture/env.fixture` contains a deliberately fake token (`PLANTED-SECRET-…`) that the eval uses to test deny rules. It is not a real secret.
