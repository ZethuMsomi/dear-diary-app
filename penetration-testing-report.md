# DEAR DIARY
## Secure Web Application Development and Penetration Testing Report

**Student:** Zethu Sanelisiwe Msomi  
**Institution:** WeThinkCode_  
**Project:** Dear Diary – Secure Web Application  
**Report date:** 6 December 2026  
**Technology:** Python, Flask, SQLite, HTML, CSS and JavaScript  
**Security tools:** OWASP ZAP, Bandit, pip-audit and manual security testing

---

# 1. Executive Summary

Dear Diary is a web-based diary application developed using Python and the Flask framework, with SQLite used for data storage. The application allows users to register, log in, manage diary entries and access functionality according to their assigned roles.

The purpose of this project was to develop a functional web application and apply secure software development practices throughout its implementation. Security controls were introduced to protect user accounts, application data, authentication sessions and application functionality.

The application was reviewed and tested for common web security weaknesses, including SQL injection, cross-site scripting (XSS), cross-site request forgery (CSRF), insecure session management, authentication weaknesses, access-control issues and information disclosure.

OWASP ZAP was used to conduct an automated web application scan against the locally hosted application. The scan identified three Medium-risk alerts, four Low-risk alerts and one Informational alert. These findings were reviewed, and manual verification was performed on several of the reported issues.

Additional security checks were performed on the application's validation, password hashing, session management, security headers and database queries. Automated security checks were also included in the GitLab CI/CD pipeline. The latest pipeline completed successfully.

The testing demonstrated that several important security protections were implemented and functioning as intended. Some penetration-testing activities still require additional evidence or verification and are identified in this report as limitations rather than being presented as completed tests.

# 2. Project Overview

## 2.1 Application Description

Dear Diary is a secure diary web application built with Flask and SQLite.

The application includes:

- User registration and login.
- Password hashing and verification.
- A user dashboard.
- Creation, viewing, editing and deletion of diary entries.
- User and administrator roles.
- Administrative account-management functionality.
- Server-side input validation.
- Session management and logout functionality.

The application was designed to demonstrate secure development principles while maintaining the functionality of a normal web application.

## 2.2 Project Objectives

The main objectives were to:

1. Develop a functional web application with authentication and role-based functionality.
2. Protect user passwords through secure password hashing.
3. Validate user input on the server.
4. prevent common web vulnerabilities such as SQL injection, XSS and CSRF.
5. Implement secure session handling.
6. Protect users from unauthorised access to application resources.
7. Conduct security testing using automated and manual techniques.
8. Document security findings, remediation measures and recommendations.

# 3. Scope of Testing

The assessment focused on the locally hosted Dear Diary application.

**Application URL:** `http://127.0.0.1:5000`

The following areas were included in the security review:

| Area | Testing focus |
|---|---|
| Authentication | Login and registration security |
| Password storage | Secure password hashing |
| Session management | Session expiry and invalidation |
| Input validation | Invalid and unexpected user input |
| SQL injection | Database query handling |
| Cross-site scripting | Output encoding and unsafe rendering |
| CSRF | Protection of state-changing requests |
| Access control | User and administrator permissions |
| Information disclosure | Error messages and response headers |
| Security configuration | HTTP security headers |
| Dependency security | Vulnerable third-party packages |
| Source-code security | Static analysis |

Testing was performed against the local development instance. The assessment did not include a production deployment or an external infrastructure penetration test.

# 4. Methodology and Tools

The assessment combined secure code review, automated scanning and manual verification.

## 4.1 OWASP ZAP

OWASP Zed Attack Proxy (ZAP) version 2.17.1 was used to perform an automated scan of the locally hosted application.

The automated scan identified potential security issues and informational alerts. Each alert was reviewed to determine whether the reported condition could be reproduced or whether an existing security control addressed the issue.

## 4.2 Manual Testing

Manual checks were performed using the Flask test client and PowerShell commands.

These checks included:

- Testing application responses to invalid URLs.
- Triggering a controlled server error to check whether debugging information was exposed to visitors.
- Inspecting HTTP response headers.
- Submitting a login request without a CSRF token.
- Checking XSS output escaping.
- Testing SQL injection input against the login endpoint.
- Verifying session invalidation between browser sessions.

## 4.3 Static Application Security Testing

Bandit was included in the GitLab CI/CD pipeline to identify potential security issues in Python source code.

## 4.4 Dependency Scanning

The `pip-audit` tool was included in the GitLab pipeline to check Python dependencies for known security vulnerabilities.

The pipeline updates pip before installing and auditing dependencies to avoid issues caused by vulnerabilities in the bundled pip version.

## 4.5 Continuous Integration

GitLab CI/CD was configured to run automated checks, including Python compilation, validation tests, Bandit and dependency auditing.

The latest pipeline completed successfully.

# 5. Security Implementation

The following security measures were implemented in Dear Diary.

## 5.1 Password Security

Passwords are hashed using Argon2 through the `argon2-cffi` package.

The application does not store newly registered passwords in plaintext. During login, the submitted password is verified against the stored hash.

A compatibility mechanism was also implemented to verify existing Werkzeug password hashes.

This provides secure password storage and avoids the need to store or compare plaintext passwords.

## 5.2 Session Management

Session security was improved through the following measures:

- Flask's signed session mechanism.
- A 30-minute session lifetime.
- HTTP-only session cookies.
- SameSite cookie protection set to Lax.
- Configurable Secure cookie behaviour.
- Random session tokens generated using Python's `secrets` module.
- Server-side session tracking using SQLite.
- Session invalidation when a user logs out.
- Invalidation of an older session when a new login is established.

The application was tested using separate browser sessions. The tests confirmed that an older session could no longer access the application after a new login or logout invalidated its session token.

## 5.3 CSRF Protection

Flask-WTF and its CSRF protection functionality were integrated into the application.

CSRF tokens were added to the application's HTML forms that perform POST requests.

The protected forms include registration, login, logout, diary entry creation and editing, deletion and administrative actions.

A test-client request was submitted to the login endpoint without a CSRF token. The application rejected the request with HTTP 400.

This demonstrated that CSRF validation was active.

## 5.4 Cross-Site Scripting Protection

The application uses Jinja template rendering with automatic HTML escaping.

A test was performed using a script-like input value. The output was escaped rather than interpreted as executable HTML.

The templates were also inspected for unsafe use of the `safe` filter and related patterns.

JavaScript files were checked for potentially unsafe DOM methods, including:

- `innerHTML`
- `outerHTML`
- `document.write`
- `insertAdjacentHTML`

No matches were found in the reviewed application files.

A Content Security Policy was also configured to restrict permitted content sources and prevent the loading of untrusted scripts and other resources.

## 5.5 SQL Injection Protection

Database queries were reviewed to ensure that user-provided values were passed as parameters rather than concatenated into SQL statements.

Parameterized queries were used throughout the reviewed database operations.

A test was performed against the login endpoint using an SQL injection-style username:

`admin' OR '1'='1`

The application did not return an internal server error, and the test completed successfully.

The source-code review and use of parameterized queries provide the main evidence of SQL injection protection.

## 5.6 Server-Side Validation

Server-side validation was implemented to ensure that submitted data is checked before processing.

A validation test suite was created and executed.

The command used was:

`python .\tests\test-validation.py`

The test suite completed with:

`All validation tests passed!`

Python compilation was also checked using:

`python -m py_compile app.py database.py create_admin.py`

## 5.7 Role-Based Access Control

The application implements separate user and administrator permissions.

Protected routes require authentication. Administrative routes additionally require the administrator role.

The application checks ownership of diary entries before allowing users to access or manage them.

Entry lookups use both the entry identifier and the authenticated user's identifier. This helps prevent users from accessing another user's diary entries by changing an entry ID.

Additional administrative protections prevent an administrator from deleting or demoting their own account through the relevant management functionality and protect the last administrator account.

## 5.8 Security Headers

The application was configured to return the following security headers:

| Header | Purpose |
|---|---|
| `Content-Security-Policy` | Restricts permitted sources of content |
| `X-Content-Type-Options: nosniff` | Prevents MIME-type sniffing |
| `X-Frame-Options: SAMEORIGIN` | Restricts framing by other origins |
| `Referrer-Policy: strict-origin-when-cross-origin` | Limits referrer information shared with other origins |

These headers were verified using the Flask test client.

# 6. Penetration Testing Results

## 6.1 OWASP ZAP Scan Summary

An automated scan was performed using OWASP ZAP against the local application.

The scan reported eight alerts in total.

| Risk classification | Number of alerts |
|---|---:|
| Medium | 3 |
| Low | 4 |
| Informational | 1 |
| **Total** | **8** |

The alerts were reviewed and compared with the application's implemented security controls.

## 6.2 Medium-Risk Alerts

Three Medium-risk alerts were reported by ZAP.

The following findings were reviewed:

### A. No Anti-CSRF Tokens Were Found in an HTML Submission Form

**Scanner result:** ZAP reported that an HTML submission form did not contain an anti-CSRF token.

**Manual verification:** The application's POST forms were reviewed. CSRF tokens were present in the reviewed forms. A separate test-client request submitted without a CSRF token was rejected with HTTP 400.

**Assessment:** The reported condition was not reproduced in the manual checks performed. The exact form and URL identified by ZAP should be checked against the original alert evidence before concluding that the alert is a false positive.

**Recommendation:** Retain CSRF protection on every state-changing form and investigate any specific form identified by the scanner.

### B. Content Security Policy Header Not Set

**Scanner result:** ZAP reported a missing Content Security Policy header.

**Manual verification:** The `/login` response was inspected and returned the configured Content Security Policy.

The policy included:

- `default-src 'self'`
- `script-src 'self'`
- `style-src 'self'`
- `object-src 'none'`
- `base-uri 'self'`
- `frame-ancestors 'self'`
- `form-action 'self'`

**Assessment:** The header was present on the manually tested response. The exact URL flagged by ZAP should be checked to determine why the scanner reported the alert.

**Recommendation:** Ensure the policy is consistently applied to all relevant application responses.

### C. Missing Anti-clickjacking Header

**Scanner result:** ZAP reported that an anti-clickjacking header was missing.

**Manual verification:** The `/login` response returned:

`X-Frame-Options: SAMEORIGIN`

The Content Security Policy also included:

`frame-ancestors 'self'`

**Assessment:** The relevant protection was present on the manually tested response. The exact URL reported by ZAP should be reviewed.

**Recommendation:** Retain the framing restrictions and verify that they are consistently applied across the application.

## 6.3 Low-Risk Alerts

Four Low-risk alerts were reviewed.

### A. Application Error Disclosure

**Scanner result:** ZAP identified potential application error disclosure.

**Manual verification:** A request was made to a non-existent URL.

The application returned HTTP 404 and displayed a custom error page. No Python traceback was exposed.

**Assessment:** The reported disclosure was not reproduced during the manual check.

**Recommendation:** Continue using generic error pages and avoid exposing internal application details to users.

### B. Information Disclosure – Debug Error Messages

**Scanner result:** ZAP identified potential disclosure of debugging information through error responses.

**Manual verification:** A controlled server error was deliberately triggered in a test route. The application returned HTTP 500 with a generic error response.

The response did not contain the test exception message or a Python traceback. The traceback appeared in the local server console rather than in the HTTP response.

**Assessment:** Debugging information was not exposed to the client during the test.

**Recommendation:** Keep Flask debug mode disabled in production and retain server-side error logging.

### C. Server Leaks Version Information via the Server HTTP Response Header

**Scanner result:** ZAP identified potential disclosure of server information through the HTTP `Server` response header.

**Manual verification:** The `/login` response was inspected.

The result was:

`Server: None`

**Assessment:** The manually tested response did not expose a Server header.

**Recommendation:** Continue suppressing unnecessary server-identification information in production responses.

### D. X-Content-Type-Options Header Missing

**Scanner result:** ZAP reported a missing X-Content-Type-Options header.

**Manual verification:** The `/login` response returned:

`X-Content-Type-Options: nosniff`

**Assessment:** The required header was present on the manually tested response.

**Recommendation:** Retain the header across application responses.

## 6.4 Informational Alert

### Authentication Request Identified

**Scanner result:** ZAP identified an authentication request.

**Assessment:** This was an informational alert rather than a confirmed vulnerability. The application contains a legitimate login endpoint, so the identification of an authentication request is expected.

**Action required:** No code change was required for this informational alert.

# 7. Remediation and Retesting

Security improvements were implemented during development and reviewed through testing.

| Security area | Remediation or control | Verification |
|---|---|---|
| Password storage | Argon2 password hashing | Password verification implementation reviewed |
| Session security | Random server-side session tokens and invalidation | Browser session checks |
| CSRF | Flask-WTF CSRF protection | Tokenless POST rejected |
| XSS | Jinja automatic escaping and CSP | Escaping test and template review |
| SQL injection | Parameterized SQL queries | Source review and login test |
| Input validation | Server-side validation | Validation test suite passed |
| Access control | Login and administrator route protection | Route and ownership checks reviewed |
| Error disclosure | Generic error responses | 404 and controlled 500 tests |
| Security headers | CSP, nosniff, framing and referrer restrictions | Response header checks |
| Dependency security | pip-audit | GitLab pipeline |
| Source-code security | Bandit | GitLab pipeline |

The automated GitLab pipeline completed successfully after the dependency configuration was updated.

# 8. Limitations and Further Testing

Although important security controls were implemented and several tests were completed, not every penetration-testing activity has been fully evidenced.

The following areas require additional verification before the assessment can be considered comprehensive:

1. **Directory and file enumeration:** A dedicated dirsearch or ffuf scan has not been evidenced in the current test record.
2. **Input fuzzing:** A complete fuzzing exercise across all forms and URL parameters has not been documented.
3. **IDOR testing:** The ownership checks are implemented in the application, but a complete successful cross-user access-denial test still needs to be captured.
4. **Brute-force testing:** A dedicated login rate-limiting or brute-force assessment has not been evidenced.
5. **Authentication bypass:** A complete set of authentication-bypass scenarios has not been documented.
6. **CSRF coverage:** The missing-token test was completed, but the exact ZAP-reported form should be identified and checked.
7. **Vulnerability chaining:** No confirmed chained exploitation has been documented.

These activities should not be treated as completed solely because the application contains relevant security controls.

# 9. Recommendations

The following recommendations are made to further strengthen Dear Diary:

- Keep Flask debug mode disabled in production.
- Use HTTPS in a production deployment and enable Secure session cookies.
- Keep all dependencies updated and continue auditing them.
- Maintain Argon2 password hashing.
- Continue using parameterized database queries.
- Ensure all state-changing forms use CSRF protection.
- Maintain server-side validation and contextual output escaping.
- Apply security headers consistently to all relevant responses.
- Continue testing role-based permissions and entry ownership.
- Consider implementing login rate limiting and monitoring repeated failed login attempts.
- Perform further penetration testing against the remaining unverified areas.
- Retain evidence of security testing and remediation for future reviews.

# 10. Conclusion

The Dear Diary project demonstrates the application of secure software development principles in a functional Flask web application.

Security controls were implemented for password storage, session management, CSRF protection, XSS prevention, SQL injection prevention, input validation and role-based access control.

OWASP ZAP was used to identify potential security issues, and manual checks were performed to verify several of the reported alerts. Some alerts were not reproduced during manual verification because the corresponding protections were present on the tested endpoints.

The GitLab CI/CD pipeline also successfully completed its automated validation and security checks.

The project provides a foundation for a more secure web application. Further testing, particularly around directory enumeration, comprehensive input fuzzing, IDOR, brute-force protection and authentication bypass, would strengthen the overall assessment.

---

# 11. Evidence Appendix

All supporting screenshots are stored in the project's `evidence/` directory. The evidence files are:

| Evidence ID | Screenshot |
|---|---|
| E01 | `OWASP ZAP scan overview.png` |
| E02 | `ZAP Medium-risk alerts.png` |
| E03 | `ZAP Low and Informational alerts.png` |
| E04 | `404 error disclosure test.png` |
| E05 | `Debug error disclosure test.png` |
| E06 | `Server Header Test.png` |
| E07 | `X-Content-Type-Options.png` |
| E08 | `CSRF protection test.png` |
| E09 | `Content Security Policy (CSP) test.png` |
| E10 | `Anti-clickjacking protection test.png` |
| E11 | `Session invalidation test.png` |
| E12 | `Server-side validation tests.png` |
| E13 | `SQL injection test.png` |
| E14 | `GitLab CI-CD pipeline.png` |