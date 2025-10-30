# Privacy Policy - Detailed Answers for Vyoma Legal AI

## 1. Introduction and Scope

**Company/Service Name:** Vyoma Legal AI (or "Vyoma AI")

**Effective Date:** [To be filled - e.g., January 1, 2025]

**Last Updated:** [To be filled - e.g., January 1, 2025]

**Brief Overview:** This Privacy Policy describes how Vyoma Legal AI collects, uses, stores, and protects your personal information when you use our AI-powered legal research assistant service.

**Commitment:** We are committed to protecting your privacy and ensuring the security of your personal data in compliance with Indian data protection laws.

---

## 2. Information Collection

### Types of Data Collected:

**Personal Information:**
- Email address (via Google OAuth)
- Full name (via Google OAuth)
- Profile picture URL (via Google OAuth)
- Google User ID

**Technical Data:**
- IP address
- Session tokens (secure authentication tokens)
- Browser type and version
- Device information
- Cookies and similar tracking technologies

**Usage Data:**
- Chat conversations and messages
- Legal research queries
- Query timestamps
- Session IDs
- Chat history and conversation metadata
- Query balance and usage statistics
- Last login time and last activity time

**Payment Information:**
- Top-up transaction amounts
- Purchase history (queries purchased)
- Transaction timestamps
- Note: We do NOT store credit card numbers or banking details

### How Data is Collected:

1. **Direct Input:** 
   - Legal research queries you submit
   - Chat messages and conversations
   - Account preferences

2. **Automatic Collection:**
   - Session cookies for authentication
   - IP addresses for rate limiting and security
   - Usage analytics (queries used, timestamps)
   - Browser and device information via HTTP headers

3. **Third-Party Sources:**
   - Google OAuth (email, name, profile picture)
   - Google Cloud Vertex AI (for AI processing)

### Categories:

**Personal Data:** Email, name, profile picture, user preferences

**Sensitive Personal Data:** Legal research queries (may contain confidential legal matters), chat conversation history

---

## 3. Purpose of Collection

We collect your data for the following purposes:

1. **Service Delivery:**
   - Provide AI-powered legal research assistance
   - Process and respond to legal queries
   - Maintain conversation context and history

2. **Account Management:**
   - User authentication and authorization
   - Session management
   - Query balance management

3. **Payment Processing:**
   - Process top-up purchases
   - Track query credits and usage
   - Maintain transaction history

4. **Communication:**
   - Service-related notifications
   - Account status updates

5. **Analytics and Improvement:**
   - Monitor service performance
   - Analyze usage patterns
   - Improve AI response quality
   - Rate limiting and abuse prevention

6. **Security:**
   - Prevent unauthorized access
   - Detect and prevent fraud
   - CSRF protection
   - Session security

7. **Legal Compliance:**
   - Comply with applicable laws
   - Respond to legal requests
   - Enforce terms of service

**Note:** We do NOT use your data for marketing purposes unless you explicitly opt-in.

---

## 4. How Information is Used

### Processing Activities:

1. **Authentication Processing:**
   - Verify user identity via Google OAuth
   - Create and manage secure sessions
   - Generate and validate CSRF tokens

2. **Query Processing:**
   - Send legal queries to Google Vertex AI for processing
   - Retrieve relevant legal documents from RAG corpus
   - Generate AI-powered responses
   - Store conversation history

3. **Usage Tracking:**
   - Deduct queries from user balance
   - Track total queries used

### Who Accesses Data:

- **System Administrators:** For maintenance and support
- **Automated Systems:** AI processing, authentication, rate limiting
- **No human review of conversations** unless required for technical support or legal compliance

### Automated Decision-Making:

1. **Rate Limiting:** Automatic blocking after 20 queries/minute
2. **Query Balance:** Automatic service restriction when balance reaches zero
3. **Input Validation:** Automatic rejection of unsafe inputs (code injection, XSS attempts)

### AI Processing:

- All legal queries are processed by Google Gemini 2.0 Flash model via Vertex AI
- Conversation history (last 50 messages) is included for context
- AI responses are generated based on legal document corpus
- No human review of AI-generated responses

---

## 5. Data Sharing and Disclosure

### Third-Party Service Providers:

1. **Google Cloud Platform:**
   - **Purpose:** AI processing, authentication, cloud hosting
   - **Data Shared:** Legal queries, user email, conversation history
   - **Service:** Vertex AI (Gemini 2.0 Flash), Google OAuth

2. **MongoDB:**
   - **Purpose:** Database hosting
   - **Data Shared:** All user data, chats, messages, sessions
   - **Location:** As per your MongoDB deployment (local or cloud)

### Business Partners:

- Currently, we do NOT share data with business partners

### Legal Authorities:

We may disclose your information when required by law:
- Court orders or subpoenas
- Government investigations
- Legal proceedings
- Protection of our rights or safety of others

### Business Transfers:

In case of merger, acquisition, or sale of assets, your data may be transferred to the new entity. You will be notified of any such change.

### CRITICAL STATEMENT:

**We do NOT sell your personal data to third parties under any circumstances.**

---

## 6. International Data Transfers

### Data Transfer Details:

**Primary Storage Location:** India (if MongoDB is hosted locally) OR as per your cloud provider

**International Transfers:**

1. **Google Cloud (Vertex AI):**
   - **Region:** us-central1 (United States) - as per config
   - **Purpose:** AI processing and legal document retrieval
   - **Data Transferred:** Legal queries, conversation context
   - **Safeguards:** Google Cloud's Standard Contractual Clauses (SCCs), ISO 27001 certification

2. **Google OAuth:**
   - **Region:** Global (Google's authentication servers)
   - **Purpose:** User authentication
   - **Data Transferred:** Email, name, profile picture
   - **Safeguards:** Google's Privacy Shield certification, SCCs

### Legal Safeguards:

- Standard Contractual Clauses (SCCs) approved by relevant authorities
- Adequacy decisions where applicable
- Encryption in transit (TLS/HTTPS)
- Vendor security certifications (ISO 27001, SOC 2)

### User Rights:

You have the right to:
- Know where your data is processed
- Object to international transfers
- Request data localization (subject to technical feasibility)

---

## 7. Data Security Measures

### Encryption:

1. **In Transit:**
   - HTTPS/TLS encryption for all data transmission
   - Strict-Transport-Security headers in production
   - Secure WebSocket connections

2. **At Rest:**
   - Session tokens stored securely in database
   - Password hashing (via Google OAuth - no passwords stored locally)
   - Secure cookie storage (HttpOnly, Secure, SameSite flags)

### Access Controls:

1. **Authentication:**
   - Google OAuth 2.0 for user authentication
   - Session-based authentication with 24-hour expiry
   - Automatic session refresh (6-hour threshold)
   - CSRF token protection on all state-changing operations

2. **Authorization:**
   - User-specific data isolation (user_id verification)
   - Chat ownership verification before access
   - Role-based access (currently single-user role)

3. **Rate Limiting:**
   - 20 requests/minute for RAG queries
   - 5 requests/minute for authentication endpoints
   - IP-based rate limiting for login attempts

### Security Audits:

- Regular security reviews (as evidenced by SECURITY_AUDIT.md)
- Input validation to prevent code injection
- XSS protection headers
- CORS protection with allowed origins

### Protection Against Breaches:

1. **Prevention:**
   - Input sanitization and validation
   - SQL injection prevention (using MongoDB with parameterized queries)
   - XSS protection (X-XSS-Protection headers)
   - Clickjacking protection (X-Frame-Options: DENY)
   - Content-Type sniffing prevention

2. **Detection:**
   - Logging of authentication events
   - Session expiry monitoring
   - Automated cleanup of expired sessions (hourly)

3. **Response:**
   - Incident response procedures (to be documented)
   - User notification protocols (see Section 12)

---

## 8. User Rights (DPDP Act 2023 Compliance)

You have the following rights regarding your personal data:

### 1. Right to Access:
- View all your personal information
- Access your chat history and messages
- Review your query usage statistics
- **How to Exercise:** Contact us at [no email to contact to right now]

### 2. Right to Correction:
- Update your name and profile information
- Correct inaccurate data
- **How to Exercise:** Through your account settings or contact us

### 3. Right to Erasure ("Right to be Forgotten"):
- Request deletion of your account
- Delete specific chats and conversations
- Remove shared chat links
- **How to Exercise:** Use in-app delete functions or contact us
- **Note:** Some data may be retained for legal compliance (see Section 10)

### 4. Right to Object:
- Object to specific data processing activities
- Opt-out of analytics (if implemented)
- **How to Exercise:** Contact us with specific objections

### 5. Right to Withdraw Consent:
- Revoke OAuth permissions via Google Account settings
- Delete your account at any time
- Revoke shared chat links
- **How to Exercise:** Account settings or contact us

### 6. Right to Grievance Redressal:
- File complaints about data handling
- **Contact:** Data Protection Officer at [no email to contact to]
- **Response Time:** Within 30 days

---

## 9. Cookies and Tracking

### Cookies We Use:

1. **Essential Cookies:**
   - **session_token:** Authentication cookie
     - **Purpose:** Maintain logged-in session
     - **Duration:** 24 hours
     - **Type:** HttpOnly, Secure (in production), SameSite=Strict
     - **Cannot be disabled:** Required for service functionality

### Third-Party Cookies:

- **Google OAuth:** May set cookies during authentication process
- **Google Cloud:** May set cookies for AI service delivery

### How to Manage Cookies:

1. **Browser Settings:**
   - Chrome: Settings > Privacy and Security > Cookies
   - Firefox: Settings > Privacy & Security > Cookies
   - Safari: Preferences > Privacy > Cookies

2. **Impact of Disabling:**
   - Disabling essential cookies will prevent login and service access
   - You will need to re-authenticate on each visit

### Tracking Technologies:

- **Session Tracking:** For maintaining conversation context
- **Usage Analytics:** Query counts, timestamps (stored in database, not third-party analytics)
- **No third-party analytics:** We do NOT use Google Analytics, Facebook Pixel, or similar tracking

---

## 10. Data Retention

### Retention Periods:

1. **Active User Data:**
   - **Duration:** As long as account is active
   - **Includes:** Profile, chat history, messages, query balance

2. **Inactive Accounts:**
   - **Duration:** 2 years of inactivity
   - **Action:** Account and data deletion after notification

3. **Session Data:**
   - **Duration:** 24 hours (automatic expiry)
   - **Cleanup:** Hourly automated cleanup of expired sessions

4. **Chat Messages:**
   - **Duration:** Until user deletes chat or account
   - **User Control:** Can delete individual chats anytime

5. **Shared Chat Links:**
   - **Duration:** Until revoked by user
   - **User Control:** Can revoke shared links anytime

6. **Transaction History:**
   - **Duration:** 7 years (for tax and legal compliance)
   - **Includes:** Top-up amounts, query purchases

7. **Logs and Security Data:**
   - **Duration:** 90 days
   - **Includes:** Authentication logs, rate limiting data, error logs

### Deletion Process:

1. **User-Initiated Deletion:**
   - Immediate removal from active database
   - Backup retention: 30 days (for recovery)
   - Permanent deletion: After 30 days

2. **Automatic Deletion:**
   - Expired sessions: Hourly cleanup
   - Inactive accounts: After 2 years + 30-day notice

### Backup Retention:

- **Frequency:** Daily backups (recommended)
- **Retention:** 30 days
- **Deletion:** Backups older than 30 days are permanently deleted

---

## 11. Children's Privacy

### Age Restrictions:

- **Minimum Age:** 18 years
- **Service:** Not intended for minors under 18

### Parental Consent:

- **Required:** Yes, for users aged 13-18 (if service is extended to minors)
- **Verification:** Email verification from parent/guardian

### Special Protections:

- We do NOT knowingly collect data from children under 13
- If we discover data from a child under 13, we will delete it immediately
- Parents can request deletion of their child's data

### How to Report:

If you believe a minor has provided information, contact us at [privacy@vyoma-legal.com]

---

## 12. Data Breach Notification

### User Notification:

1. **Timeline:** Within 72 hours of breach discovery
2. **Method:** Email to registered email address
3. **Content:**
   - Nature of the breach
   - Data affected
   - Potential consequences
   - Steps taken to mitigate
   - Recommended user actions

### Regulatory Notification:

- Data Protection Board of India (as required by DPDP Act 2023)
- Timeline: Within 72 hours of breach discovery

### Steps Taken:

1. **Immediate:**
   - Contain the breach
   - Secure affected systems
   - Assess scope of impact

2. **Short-term:**
   - Notify affected users
   - Provide remediation guidance
   - Reset compromised credentials

3. **Long-term:**
   - Conduct security audit
   - Implement additional safeguards
   - Update security policies

---

## 13. Consent Mechanism

### How Consent is Obtained:

1. **Account Creation:**
   - Explicit consent via Google OAuth authorization
   - Acceptance of Terms of Service and Privacy Policy
   - Checkbox confirmation (recommended to add)

2. **Service Usage:**
   - Continued use implies consent to data processing
   - Consent for each query submission

3. **Cookies:**
   - Implied consent for essential cookies
   - Banner notification (recommended to add)

### When Consent is Required:

- Account creation and authentication
- Processing legal queries
- Storing conversation history
- Sharing chat links
- International data transfers
- Any new data processing purposes

### How to Withdraw Consent:

1. **Revoke OAuth:** Google Account settings > Security > Third-party apps
2. **Delete Account:** Contact [no email id to contact to]
3. **Delete Specific Data:** Use in-app delete functions
4. **Stop Service:** Logout and cease using the service

### Explicit vs. Implied Consent:

- **Explicit:** Account creation, OAuth authorization, payment processing
- **Implied:** Continued service usage, cookie acceptance

### Granular Consent:

- Users can consent to specific processing activities
- Can withdraw consent for non-essential processing
- Cannot withdraw consent for essential service functions (authentication, query processing)

---

## 14. Contact Information

### Privacy Inquiries:

**Email:** no email id right now  
**Response Time:** Within 7 business days

### Data Protection Officer (DPO):

**Name:** [To be appointed]  
**Email:** no email id right now 
**Phone:** [To be added]  
**Address:** [Your registered business address]

### General Support:

**Email:** no email id right now  
**Response Time:** Within 48 hours

### Physical Address:

[Your Company Name]  
[Street Address]  
[City, State, PIN Code]  
India

### Grievance Officer (as per IT Act 2000):

**Name:** [To be appointed]  
**Email:** no email id right now  
**Response Time:** Within 30 days

---

## 15. Changes to Policy

### Notification Method:

1. **Email Notification:** To all registered users
2. **In-App Banner:** Prominent notice on login
3. **Website Update:** Updated policy posted with "Last Updated" date

### Effective Date:

- Changes take effect 30 days after notification
- Material changes require re-consent

### User Options:

- **Accept:** Continue using the service
- **Reject:** Delete account and cease service usage
- **Review:** 30-day period to review changes

### Version History:

- All previous versions archived and available upon request
- Change log maintained for transparency

---

## 16. Governing Law and Jurisdiction

### Applicable Laws:

This Privacy Policy is governed by the laws of India, including:

1. **Digital Personal Data Protection Act, 2023 (DPDP Act)**
2. **Information Technology Act, 2000**
3. **Information Technology (Reasonable Security Practices and Procedures and Sensitive Personal Data or Information) Rules, 2011**
4. **Consumer Protection Act, 2019**
5. **Indian Contract Act, 1872**

### Jurisdiction:

- **Courts:** Courts of [Your City], India shall have exclusive jurisdiction
- **Dispute Resolution:** Governed by Indian Arbitration and Conciliation Act, 1996

### International Users:

- If you access the service from outside India, you consent to data transfer to India
- Indian law applies regardless of your location

---

## 17. Compliance Statements

### Regulatory Compliance:

We are committed to compliance with:

1. **Digital Personal Data Protection Act, 2023 (DPDP Act):**
   - Lawful basis for processing (consent)
   - User rights implementation (access, correction, erasure)
   - Data breach notification procedures
   - Cross-border transfer safeguards
   - Grievance redressal mechanism

2. **Information Technology Act, 2000:**
   - Section 43A: Reasonable security practices for sensitive personal data
   - Section 72A: Punishment for disclosure of information in breach of lawful contract
   - Section 79: Intermediary liability provisions

3. **IT (SPDI) Rules, 2011:**
   - Consent requirements for sensitive personal data
   - Purpose limitation and collection limitation
   - Disclosure and transfer restrictions
   - Security practices and procedures

4. **Consumer Protection Act, 2019:**
   - Unfair trade practices prevention
   - Consumer rights protection
   - Transparent pricing and terms

### Certifications:

- [To be obtained: ISO 27001 for Information Security]
- [To be obtained: SOC 2 Type II compliance]

### Audits:

- Annual privacy compliance audits
- Regular security assessments
- Third-party penetration testing (recommended)

### Data Protection Impact Assessment (DPIA):

- Conducted for high-risk processing activities
- Updated annually or when processing changes
- Available upon request to regulatory authorities

---

## Additional Recommendations for Implementation

### Immediate Actions Required:

1. **Create Privacy Policy Page:**
   - Add `/privacy` route in app.py
   - Create `static_ui/privacy.html`
   - Link from login page and footer

2. **Add Consent Checkboxes:**
   - On login page: "I agree to Terms of Service and Privacy Policy"
   - Store consent timestamp in database

3. **Implement Cookie Banner:**
   - Notify users about essential cookies
   - Provide link to privacy policy

4. **Add Data Export Feature:**
   - API endpoint to export user data as JSON
   - Include all chats, messages, and profile data

5. **Appoint DPO/Grievance Officer:**
   - Designate responsible person
   - Set up dedicated email addresses

6. **Create Data Deletion Workflow:**
   - Add "Delete Account" button in settings
   - Implement 30-day grace period
   - Permanent deletion after grace period

7. **Update Terms of Service:**
   - Reference privacy policy
   - Clarify data usage
   - Add dispute resolution clause

8. **Add Privacy Settings Page:**
   - Allow users to view their data
   - Export data functionality
   - Delete account option
   - Revoke shared links

### Legal Review:

- Have this privacy policy reviewed by a legal professional
- Ensure compliance with latest DPDP Act regulations
- Update as regulations evolve

---

## Summary Table: Data Collection & Usage

| Data Type | Purpose | Legal Basis | Retention | Third-Party Sharing |
|-----------|---------|-------------|-----------|---------------------|
| Email | Authentication, Communication | Consent | Until account deletion | Google OAuth |
| Name | Personalization | Consent | Until account deletion | Google OAuth |
| Profile Picture | Display | Consent | Until account deletion | Google OAuth |
| Legal Queries | Service Delivery | Consent | Until chat deletion | Google Vertex AI |
| Chat History | Context, Service Delivery | Consent | Until chat deletion | Google Vertex AI |
| IP Address | Security, Rate Limiting | Legitimate Interest | 90 days | None |
| Session Token | Authentication | Consent | 24 hours | None |
| Query Balance | Service Management | Contract | 7 years | None |
| Transaction History | Legal Compliance | Legal Obligation | 7 years | Payment Gateway (if added) |

---

**Last Updated:** [Date]  
**Version:** 1.0  
**Contact:** no email id right now
