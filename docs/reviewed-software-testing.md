# Reviewed software verification
The hosted Nexora engine inspects files but never runs uploaded software. The optional local runner is a separate manual workflow; it is not a hosted endpoint. Use only a disposable machine or VM without sensitive information and a trusted local Docker installation. Do not use it for hostile or unreviewed code. Containers are not a complete security boundary.

1. Review all source, tests, dependencies and the local image. Copy only the reviewed files into a fresh directory, without credentials, personal data, VCS metadata or other unrelated files.
2. Confirm an appropriate trusted Python image is already available locally. The runner never pulls images. Only standard-library Python unittest is supported.
3. From the repository, run `python tools/run-reviewed-python-tests.py /path/to/reviewed-project --reviewed`. The directory must contain tests/. No network, writable project mount, privileged container or Docker socket is passed. Resource limits and timeout are applied.
4. Review the actual test output, including test count and expected versus observed assertions. An exit code of zero alone is not proof of functional acceptance (including zero discovered tests).
5. Record evidence in the project's Verify stage, tied to the exact delivered file revision. Reinspect and retest after any correction.

No paid service or hosted arbitrary execution is added. Docker availability, local runtime compatibility, dependency-heavy applications and tests for other languages remain separate requirements. This optional runner is not a malware scanner.
