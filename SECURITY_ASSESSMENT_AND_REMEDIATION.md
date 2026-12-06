# Dear Diary – Security Assessment and Remediation Record

## 1. Purpose

This document records the security controls implemented in the Dear Diary web application and the security weaknesses investigated during its development and penetration-testing lifecycle.

The purpose is to demonstrate the relationship between secure development, vulnerability identification, remediation and subsequent verification.

The application was developed using Python, Flask and SQLite. Security was considered throughout development rather than being treated as a final development step.

This document complements the penetration-testing report and supporting evidence screenshots.

## 2. Application Security Overview

Dear Diary is a diary management web application that supports user authentication, diary entry management and role-based access control.

The application includes the following security-related functionality:

- User registration and authentication.
- Password hashing using Argon2.
- Server-side input validation.
- Role-based access control for administrator and regular user accounts.
- CSRF protection using Flask-WTF.
- Protection against SQL injection through parameterised database queries.
- Protection against XSS through contextual output escaping.
- Session management and session invalidation.
- Security response headers.
- Generic error handling to reduce information disclosure.

## 3. Secure Implementation and Remediation

### 3.1 Input Validation

**Security risk before remediation**

Unvalidated user input can allow unexpected or malicious data to enter the application. This can lead to application errors, malicious content being stored or rendered, and unsafe database operations.

**Security control implemented**

Server-side validation was introduced for application inputs. Validation is performed on the server rather than relying exclusively on browser-side restrictions.

**Verification**

Server-side validation tests were performed to check that invalid input was rejected.

**Evidence:** `Server-side validation tests.png`

### 3.2 Password Security

**Security risk before remediation**

Storing passwords in plaintext or using weak hashing methods would expose user credentials if the database were compromised.

**Security control implemented**

Passwords are hashed using Argon2 rather than stored as plaintext. Argon2 uses unique salts and is designed to make offline password guessing more expensive.

**Verification**

The authentication implementation and password storage approach were reviewed as part of the security assessment.

### 3.3 Session Management

**Security risk before remediation**

Poor session management can allow unauthorised users to retain access to authenticated functionality after logout or other security-sensitive events.

**Security control implemented**

Session handling was strengthened, including session invalidation when users log out.

**Verification**

Session invalidation was tested to confirm that an invalidated session could no longer be used to access authenticated functionality.

**Evidence:** `Session invalidation test.png`

### 3.4 Cross-Site Request Forgery (CSRF)

**Security risk before remediation**

Without CSRF protection, an attacker may attempt to make an authenticated user's browser submit an unwanted state-changing request.

**Security control implemented**

Flask-WTF CSRF protection was introduced to protect state-changing form submissions through CSRF tokens.

**Verification**

Manual testing confirmed that a POST request submitted without the required CSRF token was rejected with HTTP 400.

**Evidence:** `CSRF protection test.png`

### 3.5 Cross-Site Scripting (XSS)

**Security risk before remediation**

Displaying untrusted user-supplied content without appropriate output encoding can allow malicious scripts to execute in another user's browser.

**Security control implemented**

User-supplied content is handled using contextual HTML escaping. Flask/Jinja template autoescaping is used to prevent untrusted values from being interpreted as executable HTML or JavaScript.

**Verification**

A manual rendering test confirmed that a script-like input was escaped instead of being rendered as executable markup.

**Evidence:** The XSS verification performed during development.

### 3.6 SQL Injection

**Security risk before remediation**

Constructing SQL statements through direct string interpolation or concatenation with untrusted input can allow attackers to alter the intended database query.

**Security control implemented**

Database interactions involving user input use parameterised SQL queries instead of directly inserting untrusted values into SQL statements.

**Verification**

SQL injection testing was performed against the application. The database query implementation was also reviewed for parameterised query usage.

The HTTP response test was treated as a smoke test rather than conclusive proof that every possible SQL injection payload was blocked.

**Evidence:** `SQL injection test.png`

### 3.7 Error and Information Disclosure

**Security risk before remediation**

Detailed application errors and debug tracebacks can disclose internal implementation details, file paths and other information useful to an attacker.

**Security control implemented**

Error handling was configured to prevent internal exception details from being exposed in normal application responses.

**Verification**

A controlled error test and a request to a nonexistent page were performed. The responses were checked for traceback and internal debugging information.

**Evidence:**
- `404 error disclosure test.png`
- `Debug error disclosure test.png`

### 3.8 Security Response Headers

**Security risk before remediation**

Missing security response headers can reduce browser-side protection against certain classes of attacks.

**Security control implemented**

Security headers were configured, including:

- `X-Frame-Options`
- `X-Content-Type-Options`
- `Content-Security-Policy`
- `Referrer-Policy`

**Verification**

Response headers were manually inspected to confirm the configured protections.

The application returned `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff` and a Content Security Policy containing a `frame-ancestors 'self'` directive in the tested response.

**Evidence:**
- `Anti-clickjacking protection test.png`
- `Content Security Policy (CSP) test.png`
- `X-Content-Type-Options.png`
- `Server Header Test.png`

## 4. OWASP ZAP Assessment

OWASP ZAP was used to scan the application for potential security weaknesses.

The scan identified eight alerts:

| Alert category | Number |
|---|---:|
| Medium | 3 |
| Low | 4 |
| Informational | 1 |
| **Total** | **8** |

The Medium alerts related to CSRF token detection, Content Security Policy and anti-clickjacking protection.

These findings were investigated against the application's manual verification results.

Manual testing confirmed that CSRF protection was active on the tested POST request and that CSP and anti-clickjacking protections were present in the tested response.

The exact URLs and request contexts associated with the scanner alerts must be considered when interpreting these results. The manual checks do not establish that every URL flagged by ZAP was a false positive.

The findings were therefore treated as items requiring investigation rather than automatically classified as confirmed vulnerabilities.

The Low and Informational alerts were also reviewed against the available manual checks, including error disclosure and response header verification.

**Evidence:**
- `OWASP ZAP scan overview.png`
- `ZAP Medium-risk alerts.png`
- `ZAP Low and Informational alerts.png`

## 5. Verification Evidence Register

The following evidence files support the security verification activities:

| Evidence file | Purpose |
|---|---|
| `Server-side validation tests.png` | Input validation |
| `SQL injection test.png` | SQL injection testing |
| `CSRF protection test.png` | CSRF verification |
| `Session invalidation test.png` | Session invalidation |
| `404 error disclosure test.png` | Error disclosure |
| `Debug error disclosure test.png` | Debug information disclosure |
| `Anti-clickjacking protection test.png` | Frame protection |
| `Content Security Policy (CSP) test.png` | CSP verification |
| `X-Content-Type-Options.png` | MIME-sniffing protection |
| `Server Header Test.png` | Server response header inspection |
| `OWASP ZAP scan overview.png` | Automated scan overview |
| `ZAP Medium-risk alerts.png` | Medium-risk findings |
| `ZAP Low and Informational alerts.png` | Low and informational findings |
| `GitLab CI-CD pipeline.png` | CI/CD execution evidence |

## 6. Testing Limitations and Outstanding Assessment Areas

The assessment was performed as a practical security exercise and should not be interpreted as a complete professional penetration test.

The following activities are not established by the available evidence in this record:

- Directory and hidden-file enumeration using dirsearch or ffuf.
- Comprehensive fuzzing of all application inputs.
- Explicit IDOR testing across all relevant resources.
- Systematic brute-force and authentication bypass testing.
- Demonstrated vulnerability chaining.

These activities are recorded as assessment limitations rather than being presented as completed tests.

The application should undergo further security testing before being used to store sensitive real-world information.

## 7. Overall Security Recommendations

The following recommendations support continued security improvement:

1. Maintain server-side validation for every user-controlled input.
2. Continue using adaptive password hashing and secure authentication practices.
3. Protect all state-changing requests against CSRF.
4. Ensure user-controlled output is contextually encoded.
5. Use parameterised database queries for all untrusted values.
6. Review access-control checks whenever application functionality is expanded.
7. Continue testing session invalidation and cookie security.
8. Review security response headers and browser policies.
9. Keep application dependencies updated and monitor known vulnerabilities.
10. Run security tests as part of the development and deployment workflow.

## 8. Conclusion

The Dear Diary capstone demonstrates the integration of secure web application development and practical security assessment.

The development process included implementing authentication, input validation, password hashing, session handling, role-based access control and protections against common web vulnerabilities.

The application was subsequently assessed using OWASP ZAP and manual verification techniques. Findings were investigated, security controls were reviewed and supporting evidence was collected.

The project demonstrates the importance of an iterative security lifecycle in which development, testing, remediation and verification contribute to improving application security.

This document should be read together with `penetration-testing-report.md` and the supporting evidence directory.
