# System Handoff and Deployment Readiness

## Project

Windsor Tuxedo AI-Assisted Scheduling System — Assignment Avengers, MSSE696.

## Local installation

1. Clone the repository.
2. Install Python 3.12 (the validated version is 3.12.10).
3. Create and activate a Python virtual environment.
4. Install dependencies with `python -m pip install -r requirements.txt`.
5. Copy `.env.example` to `.env` for local configuration; do not overwrite existing credentials.
6. Review the environment variables in the [README](../README.md).
7. Start the local application with `python run.py`.

The fake calendar and intent adapters support local demonstrations without external credentials. Fake calendar records are not persistent.

## Microsoft Graph configuration

For live calendar integration, configure a Microsoft Entra application, delegated calendar permissions (`Calendars.ReadWrite`), the target calendar, allowed owner identities, and the Graph environment variables. Use the account type and tenant configuration appropriate for the test account.

Register the exact redirect URI used by the application. The previously verified local integration used `http://localhost:5000/auth/microsoft/callback`. Use the matching hostname in the browser. Complete Microsoft sign-in before exercising the live calendar workflow.

Never commit client secrets, access tokens, API keys or real `.env` files. Use a dedicated test calendar and synthetic customer details for demonstrations.

## Verification commands

```sh
python -m pip check
python -m flake8 app config.py run.py tests
python -m pytest -q -rxX
```

Use `pip-audit` in an isolated audit environment against the installed dependency inventory captured with `python -m pip freeze`. Verify actual SDK initialization as well as mocked adapter behavior. See the [architecture decisions](architecture-decisions.md) for design context.

## Week 8 validation evidence

Date: December 10, 2026. Platform: Windows; Python 3.12.10. Application source baseline: `0dafc2b`.

The fresh installation with seven dependency security updates produced 181 passing tests, one expected concurrency failure, zero unexpected failures, and 96% statement coverage (1,162 statements, 45 missed) in 3.79 seconds. Flake8 reported no errors, `pip check` reported no broken requirements, and `pip-audit` reported no known vulnerabilities in that environment.

The original audit reported 15 findings across seven packages, representing eight distinct advisory IDs. This is a point-in-time dependency assessment, not a guarantee of application security.

A subsequent offline smoke check exposed an OpenAI SDK initialization incompatibility with the resolved HTTPX version. Updating OpenAI from 1.51.0 to 1.55.3 allowed initialization with HTTPX 0.29.0. This check made no external API request. The combined dependency configuration and new regression test were subsequently validated: 182 passed, one expected failure, zero unexpected failures, and 96% statement coverage in 4.45 seconds. Flake8 reported no errors, pip check reported no broken requirements, and the final pip-audit scan detected no known vulnerabilities. Live external-service validation with the upgraded dependencies remains outside this verification.

## Production readiness requirements

- Implement race-safe booking coordination and safe reconciliation of uncertain Graph writes.
- Establish durable idempotency and shared rate limiting.
- Disable or isolate development authentication mechanisms and harden secret management and guest-token lifecycle.
- Configure production WSGI hosting, HTTPS, trusted proxies, monitoring and incident response.
- Conduct production-like load and accessibility acceptance testing.
- Validate live Graph integration with the final production configuration.

The Flask development server is intended for local use only. No production deployment is claimed.

## Acceptance status

The system demonstrates core customer booking and staff calendar workflows with automated and prior live-integration evidence. It is suitable for academic demonstration and continued engineering development. Production readiness is not claimed. The known concurrency expected failure remains open.
