"""
Knowledge Base Documents for ABC Technologies Customer Support System
Contains: Company Policy, Pricing Guide, Technical Manual, FAQ
"""

COMPANY_POLICY = """
COMPANY POLICY DOCUMENT - ABC Technologies

1. REFUND POLICY
   - Customers may request a refund within 30 days of purchase.
   - Annual subscription refunds are prorated based on unused months.
   - Refund requests must be reviewed and approved by a human supervisor.
   - Processing time: 5-7 business days after approval.
   - Refunds are credited back to the original payment method.

2. SUBSCRIPTION CANCELLATION POLICY
   - Customers can cancel their subscription at any time from the account settings.
   - Cancellation takes effect at the end of the current billing cycle.
   - Subscription cancellation requests require human supervisor approval.
   - No charges are applied after cancellation date.
   - Data is retained for 90 days after cancellation.

3. ACCOUNT CLOSURE POLICY
   - Account closure requests require human supervisor approval.
   - All data will be permanently deleted 30 days after account closure.
   - Outstanding invoices must be settled before account closure.
   - Account closure is irreversible after data deletion.

4. COMPENSATION POLICY
   - Compensation may be offered for verified service outages exceeding 4 hours.
   - Compensation requests require escalation to management and human approval.
   - Compensation is provided as account credits or subscription extensions.

5. DATA PRIVACY
   - Customer data is encrypted at rest and in transit.
   - Data is never shared with third parties without explicit consent.
   - Customers can request a data export at any time.

6. SUPPORT HOURS
   - Standard support: Monday to Friday, 9 AM to 6 PM IST.
   - Priority support (Enterprise): 24/7 availability.
   - Response time SLA: 4 hours for critical issues, 24 hours for standard issues.

7. ACCEPTABLE USE POLICY
   - Software must not be used for illegal activities.
   - Users must not attempt to reverse-engineer the software.
   - Sharing login credentials is strictly prohibited.
"""

PRICING_GUIDE = """
PRICING GUIDE - ABC Technologies Cloud Business Management Software

1. SUBSCRIPTION PLANS

   STARTER PLAN - ₹2,999/month (or ₹29,999/year — save 2 months)
   - Up to 5 users
   - 10 GB cloud storage
   - Basic reporting & dashboards
   - Email support
   - Standard integrations (Google, Outlook)
   - Mobile app access

   PROFESSIONAL PLAN - ₹7,999/month (or ₹79,999/year — save 2 months)
   - Up to 25 users
   - 50 GB cloud storage
   - Advanced analytics & custom reports
   - Priority email & chat support
   - All integrations (CRM, ERP, Payment gateways)
   - API access
   - Role-based access control

   ENTERPRISE PLAN - ₹19,999/month (or ₹1,99,999/year — save 2 months)
   - Unlimited users
   - 500 GB cloud storage
   - Full analytics suite + AI insights
   - 24/7 dedicated support manager
   - Custom integrations
   - Single Sign-On (SSO)
   - Advanced security & compliance (ISO 27001)
   - On-premise deployment option
   - Custom SLA

2. ADD-ONS (Available for all plans)
   - Extra storage: ₹500/month per 10 GB
   - Additional users: ₹500/user/month
   - Advanced security module: ₹2,000/month
   - Training & onboarding: ₹10,000 one-time

3. FREE TRIAL
   - 14-day free trial available for Starter and Professional plans.
   - No credit card required for trial.
   - Full feature access during trial period.

4. PAYMENT METHODS
   - Credit/Debit cards (Visa, Mastercard, RuPay)
   - Net banking
   - UPI payments
   - Bank transfer (Enterprise only)
   - GST invoices provided for all plans.

5. DISCOUNTS
   - Non-profits: 30% discount on all plans (verification required)
   - Educational institutions: 25% discount
   - Startups (< 2 years): 20% discount for first year

6. PLAN COMPARISON
   Feature               | Starter | Professional | Enterprise
   Users                 | 5       | 25           | Unlimited
   Storage               | 10 GB   | 50 GB        | 500 GB
   API Access            | No      | Yes          | Yes
   24/7 Support          | No      | No           | Yes
   Custom Integrations   | No      | No           | Yes
   SSO                   | No      | No           | Yes
"""

TECHNICAL_MANUAL = """
TECHNICAL MANUAL - ABC Technologies Platform

1. SYSTEM REQUIREMENTS
   - OS: Windows 10+, macOS 10.14+, Ubuntu 18.04+
   - Browser: Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
   - RAM: Minimum 4 GB (8 GB recommended)
   - Internet: Minimum 10 Mbps broadband connection
   - Mobile: iOS 13+ or Android 9+

2. INSTALLATION & SETUP
   Web Application:
   - No installation required; access via browser at app.abctechnologies.com
   - Recommended: Disable browser extensions that block scripts

   Desktop App (Windows):
   a. Download installer from https://abctechnologies.com/download
   b. Run ABCTech_Setup.exe as administrator
   c. Follow installation wizard
   d. Launch and log in with your credentials

   Desktop App (macOS):
   a. Download ABCTech.dmg from the website
   b. Open DMG and drag to Applications folder
   c. Allow app in System Preferences > Security & Privacy

3. LOGIN ISSUES
   - Forgot Password: Click "Forgot Password" on login page; check email for reset link (valid 24 hrs)
   - Account Locked: Locked after 5 failed attempts; auto-unlocks after 30 minutes or contact support
   - Two-Factor Authentication (2FA): Use authenticator app; backup codes provided at setup
   - SSO Login Issues: Contact your IT administrator or ABC Technologies enterprise support

4. COMMON ERRORS & SOLUTIONS

   ERROR: Application crashes when uploading files
   - Cause 1: File size exceeds limit (max 100 MB per file)
     Solution: Compress file or split into smaller parts
   - Cause 2: Unsupported file format
     Solution: Supported formats: PDF, DOCX, XLSX, CSV, PNG, JPG, MP4 (up to 500MB for video)
   - Cause 3: Browser memory issue
     Solution: Clear browser cache (Ctrl+Shift+Delete), disable extensions, try incognito mode
   - Cause 4: Slow internet connection during upload
     Solution: Use wired connection; retry during off-peak hours
   - Cause 5: Corrupted file
     Solution: Try re-downloading or re-creating the file

   ERROR: Dashboard not loading
   - Clear browser cache and cookies
   - Disable ad-blockers or script blockers
   - Try a different browser
   - Check system status at status.abctechnologies.com

   ERROR: Data not syncing across devices
   - Ensure you are logged into the same account
   - Check internet connection
   - Force-sync: Go to Settings > Sync > Force Sync Now

   ERROR: Reports not generating
   - Check date range is valid (not future dates)
   - Ensure you have permission to access report data
   - Try exporting to CSV first; if that works, the issue is with the PDF renderer

5. CONFIGURATION SETTINGS
   - Email Notifications: Settings > Notifications > Email Preferences
   - User Management: Admin Panel > Users > Add/Remove Users
   - Integration Setup: Settings > Integrations > Select Service > Follow OAuth flow
   - Data Backup: Settings > Data Management > Schedule Backup (daily/weekly/monthly)
   - Timezone: Settings > Account > Regional Settings > Timezone

6. PERFORMANCE OPTIMIZATION
   - Use Chrome or Edge for best performance
   - Limit concurrent browser tabs
   - Enable hardware acceleration in browser settings
   - For large datasets, use pagination (avoid loading all records at once)

7. SECURITY FEATURES
   - All data encrypted with AES-256
   - SSL/TLS 1.3 for all data in transit
   - Regular automated security scans
   - IP whitelisting available for Enterprise plan
   - Audit logs available in Admin Panel

8. API DOCUMENTATION
   - Base URL: https://api.abctechnologies.com/v2
   - Authentication: Bearer token (OAuth 2.0)
   - Rate limits: 1000 requests/hour (Professional), unlimited (Enterprise)
   - Full API docs: https://developers.abctechnologies.com
"""

FAQ_DOCUMENT = """
FREQUENTLY ASKED QUESTIONS (FAQ) - ABC Technologies

Q1: How do I reset my password?
A: Click "Forgot Password" on the login page at app.abctechnologies.com. Enter your registered email address. You will receive a password reset link within 2 minutes. The link expires in 24 hours. If you don't receive the email, check your spam folder or contact support.

Q2: Can I upgrade or downgrade my subscription plan?
A: Yes. Go to Account Settings > Subscription > Change Plan. Upgrades take effect immediately (prorated billing). Downgrades take effect at the next billing cycle. You won't lose any data when changing plans.

Q3: How do I add more users to my account?
A: Go to Admin Panel > Users > Invite User. Enter the email address of the new user. They will receive an invitation email. Users beyond your plan limit are billed as add-ons (₹500/user/month).

Q4: Is my data safe with ABC Technologies?
A: Yes. We use AES-256 encryption for all stored data and TLS 1.3 for data in transit. We are ISO 27001 certified. We never share your data with third parties. Regular security audits are performed.

Q5: What file formats can I upload?
A: Supported formats include PDF, DOCX, XLSX, CSV, PNG, JPG, GIF, and MP4 (for videos). Maximum file size is 100 MB for documents and 500 MB for videos.

Q6: How do I cancel my subscription?
A: Go to Account Settings > Subscription > Cancel Subscription. Cancellation requests require supervisor approval. Your access continues until the end of the current billing period.

Q7: Do you offer a free trial?
A: Yes! We offer a 14-day free trial for Starter and Professional plans. No credit card is required. Sign up at abctechnologies.com/trial.

Q8: How can I get an invoice for my payment?
A: Invoices are automatically generated and sent to your registered email after each payment. You can also download past invoices from Account Settings > Billing > Invoice History. GST invoices are available for Indian customers.

Q9: What happens to my data if I cancel my subscription?
A: Your data is retained for 90 days after cancellation. You can export your data anytime during this period from Settings > Data Management > Export Data. After 90 days, data is permanently deleted.

Q10: How do I contact support?
A: Email: support@abctechnologies.com | Chat: Available in-app | Phone: 1800-ABC-TECH (toll-free, Mon-Fri 9AM-6PM IST) | Enterprise customers: Dedicated support manager assigned.

Q11: My application is running slowly. What should I do?
A: Try these steps: (1) Clear browser cache, (2) Use Chrome or Edge browser, (3) Check internet speed (minimum 10 Mbps needed), (4) Disable unnecessary browser extensions, (5) If issue persists, contact technical support with your account ID.

Q12: Can I use ABC Technologies on mobile?
A: Yes. Download the ABC Technologies app from the App Store (iOS 13+) or Google Play Store (Android 9+). The mobile app supports all core features.

Q13: What integrations are available?
A: We integrate with Google Workspace, Microsoft 365, Slack, Salesforce, QuickBooks, Razorpay, PayU, and more. Enterprise plan includes custom integrations.

Q14: How do I request a refund?
A: Contact our billing support team via email or chat. Refund requests are reviewed and approved by a supervisor. Refunds are processed within 5-7 business days. Eligibility: within 30 days of purchase.

Q15: Is there an offline mode?
A: The desktop app supports limited offline functionality for viewing previously loaded data. Full functionality requires an internet connection.
"""

def get_all_documents():
    """Returns all knowledge base documents as a list of dicts."""
    return [
        {"title": "Company Policy Document", "content": COMPANY_POLICY},
        {"title": "Pricing Guide", "content": PRICING_GUIDE},
        {"title": "Technical Manual", "content": TECHNICAL_MANUAL},
        {"title": "FAQ Document", "content": FAQ_DOCUMENT},
    ]
